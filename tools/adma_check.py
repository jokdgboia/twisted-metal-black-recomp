#!/usr/bin/env python3
"""Compare the sound the SPU2 played from auto-DMA (PS2X_ADMA_DUMP=file) with the
sound of the movies, read straight from their PSS files.

Usage: python3 tools/adma_check.py DUMP MOVIE.PSS [MOVIE.PSS ...]

PSS sound lives in private stream 1 packets (a 4-byte sub-stream header each):
an SShd header (type, rate, channels, interleave), SSbd (data size), then 16-bit
PCM in runs of `interleave` bytes per channel. For each movie this finds where
its sound starts in the dump (FFT cross-correlation of the left channel) and
reports how well the dump matches from there: the gain, the SNR after the gain,
and the 256-frame blocks that do not match (glitches at buffer boundaries show
up there). Prints numbers only.
"""
import struct
import sys

import numpy as np


def pss_audio(path):
    """(rate, left, right) of a PSS file's sound, or None if it has none."""
    d = open(path, 'rb').read()
    out = bytearray()
    p = 0
    while p + 4 <= len(d):
        if d[p:p + 3] != b'\x00\x00\x01':
            nxt = d.find(b'\x00\x00\x01\xba', p + 1)  # resync on the next pack
            if nxt < 0:
                break
            p = nxt
            continue
        sid = d[p + 3]
        if sid == 0xB9:  # end of program stream
            break
        if sid == 0xBA:  # pack header (MPEG-2): 14 bytes and stuffing
            p += 14 + (d[p + 13] & 7)
            continue
        size = int.from_bytes(d[p + 4:p + 6], 'big')
        if sid == 0xBD:
            header = d[p + 8]
            out += d[p + 9 + header + 4:p + 6 + size]
        p += 6 + size
    j = out.find(b'SShd')
    if j < 0:
        return None
    kind, rate, channels, interleave = struct.unpack_from('<IIII', out, j + 8)
    k = out.find(b'SSbd', j)
    size = struct.unpack_from('<I', out, k + 4)[0]
    data = bytes(out[k + 8:k + 8 + size])
    unit = interleave * channels
    data = data[:len(data) // unit * unit]
    best = None
    for order in ('<i2', '>i2'):
        s = np.frombuffer(data, order).astype(np.int32).reshape(-1, channels, interleave // 2)
        left = s[:, 0, :].reshape(-1)
        smooth = np.mean(np.abs(np.diff(left))) if len(left) > 1 else 0
        if best is None or smooth < best[0]:
            best = (smooth, order, s)
    _, order, s = best
    left = s[:, 0, :].reshape(-1)
    right = s[:, 1 % channels, :].reshape(-1)
    print(f'  sound: type {kind}, {rate} Hz, {channels} ch, interleave {interleave:#x}, '
          f'{len(left) / rate:.2f} s, samples {"big" if order == ">i2" else "little"}-endian')
    return rate, left, right


def locate(dump_left, template):
    """Offset in the dump where the template correlates best, and that correlation (0..1)."""
    n = len(dump_left) + len(template)
    size = 1 << (n - 1).bit_length()
    a = np.fft.rfft(dump_left.astype(np.float64), size)
    b = np.fft.rfft(template[::-1].astype(np.float64), size)
    corr = np.fft.irfft(a * b, size)[len(template) - 1:len(dump_left)]
    at = int(np.argmax(corr))
    window = dump_left[at:at + len(template)].astype(np.float64)
    norm = np.sqrt(np.sum(window ** 2) * np.sum(template.astype(np.float64) ** 2)) or 1.0
    return at, float(corr[at] / norm)


def main():
    if len(sys.argv) < 3:
        raise SystemExit(__doc__)
    dump = np.fromfile(sys.argv[1], '<i2').astype(np.int32).reshape(-1, 2)
    print(f'dump: {len(dump) / 48000:.2f} s, peak {np.max(np.abs(dump)) if len(dump) else 0}')
    for path in sys.argv[2:]:
        print(path.rsplit('/', 1)[-1])
        audio = pss_audio(path)
        if audio is None:
            print('  no sound in the file')
            continue
        rate, left, right = audio
        loud = np.nonzero(np.abs(left) > 200)[0]
        if len(loud) == 0:
            print('  silent sound track')
            continue
        start = int(loud[0])
        template = left[start:start + 2 * rate]
        at, corr = locate(dump[:, 0], template)
        offset = at - start  # dump index of the movie's first sample
        lo = max(0, -offset)
        hi = min(len(left), len(dump) - offset)
        if hi <= lo or corr < 0.5:
            print(f'  not found in the dump (best correlation {corr:.2f})')
            continue
        movie = np.stack([left[lo:hi], right[lo:hi]], axis=1).astype(np.float64)
        played = dump[offset + lo:offset + hi].astype(np.float64)
        gain = float(np.sum(played * movie) / (np.sum(movie * movie) or 1.0))
        error = played - gain * movie
        snr = 10 * np.log10(np.sum((gain * movie) ** 2) / max(np.sum(error ** 2), 1e-9))
        blocks = len(movie) // 256
        bad = []
        for b in range(blocks):
            e = np.sum(error[b * 256:(b + 1) * 256] ** 2)
            m = np.sum((gain * movie[b * 256:(b + 1) * 256]) ** 2)
            if e > max(m * 0.01, 256 * 4.0):
                bad.append(b)
        print(f'  found at {offset / 48000:.2f} s in the dump (correlation {corr:.3f}), '
              f'{(hi - lo) / rate:.2f} s of it played')
        print(f'  gain {gain:.3f}, SNR {snr:.1f} dB, {len(bad)} of {blocks} blocks of 256 frames differ'
              + (f' (first at {(lo + bad[0] * 256) / rate:.2f} s into the movie)' if bad else ''))


if __name__ == '__main__':
    main()
