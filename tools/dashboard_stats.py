#!/usr/bin/env python3
"""Collect Twisted Metal: Black recomp progress into small JSON files for the dashboard.

Run from anywhere:  python3 tools/dashboard_stats.py
Reads recomp/dashboard/notes.json (kept by hand) and the run logs recomp/boot*.log.
Writes recomp/dashboard/{layers,current,changes,speed,trace}.json, each {rows, meta}.
Only numbers, dates and step names are written: no machine paths, no game content.

Speed: each run log has a [perf] line every 2 s of host time (speed = emulated vsyncs
per second against the PS2's 59.94) and a [run:tick] line with the vsync count. Runs
that took the scripted route to the first match (a press at vsync 4200) reach the match
at about vsync 4780: their speed is the median of the 2-s windows from vsync 4900 on,
"low" the slowest of those windows. Other runs count every window after the first.

Drawing, from the log: "GPU only" unless the CPU took over drawing ("[gs] drawing on the
CPU again", from the 2-s window it happened in) or a frame dump made it draw everything
([framedump] lines); "forced" when a test kept GPU-only drawing on and only logged the
reads that would have stopped it. GPU-only drawing is what makes 4x fast; CPU drawing
is slow there.
A press of Triangle (pad bit 0x1000) in the scripted route turns on the rear view.
"""
import datetime
import json
import os
import re
import statistics

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'recomp', 'dashboard')
MATCH_FROM_VSYNC = 4900


def p(*parts):
    return os.path.join(ROOT, *parts)


def read(path):
    try:
        with open(path, errors='replace') as f:
            return f.read()
    except FileNotFoundError:
        return ''


notes = json.loads(read(p('recomp', 'dashboard', 'notes.json')) or '{}')

layer_rows = [{'order': i + 1, 'layer': l['layer'], 'status': l['status'], 'when': l.get('when', ''),
               'detail': l.get('detail', '')} for i, l in enumerate(notes.get('layers', []))]

task = notes.get('current', {})
current_rows = [{'order': i + 1, 'step': s['step'], 'status': s['status'], 'detail': s.get('detail', ''),
                 'task': task.get('task', ''), 'why': task.get('why', ''), 'updated': task.get('updated', '')}
                for i, s in enumerate(task.get('steps', []))]

change_rows = sorted(notes.get('changes', []), key=lambda c: c['when'], reverse=True)


def run_windows(text):
    """[(t, vsync, speed %, vif1 %)] for each [perf] line, with the vsync of the last tick before it."""
    ticks = [(float(t), int(v)) for t, v in re.findall(r'\[run:tick\] tick=\d+ t=([\d.]+) .*? vsync=(\d+)', text)]
    out = []
    for line in re.findall(r'^\[perf\] .*$', text, re.M):
        m = re.search(r't=([\d.]+) speed=([\d.]+)%', line)
        if not m:
            continue
        t, speed = float(m.group(1)), float(m.group(2))
        vif = re.search(r' vif1=(\d+)%', line)
        before = [v for tt, v in ticks if tt <= t + 0.5]
        out.append((t, before[-1] if before else 0, speed, int(vif.group(1)) if vif else None))
    return out


def run_row(name):
    path = p('recomp', name)
    text = read(path)
    windows = run_windows(text)
    if len(windows) < 2:
        return None, windows
    routed = re.search(r'^\[autopress\] vsync=4200 ', text, re.M) is not None
    in_match = [w for w in windows if w[1] >= MATCH_FROM_VSYNC] if routed else []
    use = in_match if len(in_match) >= 3 else windows[1:]
    speeds = [w[2] for w in use]
    at = datetime.datetime.fromtimestamp(os.path.getmtime(path), datetime.timezone.utc)
    trip = text.find('[gs] drawing on the CPU again')
    if '[framedump]' in text:
        drawing = 'CPU (frame dump)'
    elif trip >= 0:
        before = re.findall(r'^\[perf\] t=([\d.]+)', text[:trip], re.M)
        drawing = f'CPU from {round(float(before[-1])) if before else 0} s'
    elif '[gpuonly] would trip' in text:
        drawing = 'GPU only (forced)'  # PS2X_GPUONLY_DEBUG=2: reads of GPU-drawn pixels only logged
    else:
        drawing = 'GPU only'
    row = {'run': name[:-4], 'at': at.strftime('%Y-%m-%dT%H:%M:%SZ'),
           'phase': 'match' if use is in_match else 'boot, menus and movies',
           'speed_pct': round(statistics.median(speeds), 1), 'low_pct': round(min(speeds), 1),
           'windows': len(use), 'seconds': round(windows[-1][0]), 'last_vsync': max(w[1] for w in windows),
           'drawing': drawing,
           'rear_view': re.search(r'^\[autopress\] .*bit 0x1000 ', text, re.M) is not None,
           'note': notes.get('runs', {}).get(name[:-4], '')}
    return row, (windows if use is in_match else [])


left_out = notes.get('left_out', {})
logs = sorted((f for f in os.listdir(p('recomp')) if re.fullmatch(r'boot\d+\.log', f)),
              key=lambda f: int(re.search(r'\d+', f).group()))
speed_rows, trace_rows = [], []
for name in logs:
    if name[:-4] in left_out:
        continue
    row, match_windows = run_row(name)
    if row:
        speed_rows.append(row)
        if match_windows:  # the newest match run's own 2-s windows
            trace_rows = [{'run': row['run'], 't': round(t, 1), 'vsync': v, 'speed_pct': s, 'vif1_pct': vif}
                          for t, v, s, vif in match_windows]
speed_rows.sort(key=lambda r: r['at'])

with open(os.path.abspath(__file__)) as f:
    own_code = f.read()
now = datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
meta = [
    {'label': 'dashboard_stats.py', 'value': own_code, 'type': 'code', 'lang': 'python'},
    {'label': 'Input', 'value': 'recomp/dashboard/notes.json (kept by hand), run logs recomp/boot*.log'},
    {'label': 'Left out', 'value': '; '.join(f'{k}: {v}' for k, v in left_out.items()) or 'none'},
    {'label': 'Generated', 'value': now},
]
os.makedirs(OUT, exist_ok=True)
for name, rows in (('layers', layer_rows), ('current', current_rows), ('changes', change_rows),
                   ('speed', speed_rows), ('trace', trace_rows)):
    with open(os.path.join(OUT, f'{name}.json'), 'w') as f:
        json.dump({'rows': rows, 'meta': meta}, f, indent=1)
done = sum(r['status'] == 'done' for r in layer_rows)
last = next((r for r in reversed(speed_rows) if r['phase'] == 'match'), None)
print(f'{now}: {done}/{len(layer_rows)} layers done, {len(speed_rows)} runs'
      + (f', newest match run {last["run"]} {last["speed_pct"]}% (low {last["low_pct"]}%)' if last else ''))
