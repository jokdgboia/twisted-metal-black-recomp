#!/bin/sh
# Builds "Twisted Metal Black.app" in the project folder: double-click it to
# play without Terminal. It runs tools/launch.sh (card backup, controls.txt,
# session log in recomp/sessions/, then the play copy). The project folder's
# path is stored in the app (so the app is not committed), and the app can be
# moved (e.g. to Applications) or kept in the Dock. Run again after moving the
# project folder. (Adapted from the Manhunt recomp's tools.)
set -e
ROOT=$(cd "$(dirname "$0")/.." && pwd)
APP="$ROOT/Twisted Metal Black.app"
case "$APP" in
*/"Twisted Metal Black.app") rm -rf "$APP" ;;
esac
mkdir -p "$APP/Contents/MacOS" "$APP/Contents/Resources"

cat > "$APP/Contents/Info.plist" <<'PLIST'
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key><string>Twisted Metal Black</string>
    <key>CFBundleDisplayName</key><string>Twisted Metal Black</string>
    <key>CFBundleIdentifier</key><string>local.recomp.twistedmetalblack</string>
    <key>CFBundleVersion</key><string>1</string>
    <key>CFBundleShortVersionString</key><string>1.0</string>
    <key>CFBundlePackageType</key><string>APPL</string>
    <key>CFBundleExecutable</key><string>TwistedMetalBlack</string>
    <key>CFBundleIconFile</key><string>TwistedMetalBlack</string>
    <key>LSMinimumSystemVersion</key><string>13.0</string>
    <key>LSApplicationCategoryType</key><string>public.app-category.games</string>
    <key>NSHighResolutionCapable</key><true/>
</dict>
</plist>
PLIST

# The launcher: the project folder stored at build time (the folder around the
# app as a fallback); exec keeps the game in the app's own process (one Dock icon).
cat > "$APP/Contents/MacOS/TwistedMetalBlack" <<LAUNCH
#!/bin/sh
TMB_ROOT="$ROOT"
[ -d "\$TMB_ROOT/recomp" ] || TMB_ROOT=\$(cd "\$(dirname "\$0")/../../.." && pwd)
export TMB_ROOT
exec "\$TMB_ROOT/tools/launch.sh"
LAUNCH
chmod +x "$APP/Contents/MacOS/TwistedMetalBlack"

# Icon: drawn here (a tyre with an orange rim light on a dark tile).
ICONSET=$(mktemp -d)/TwistedMetalBlack.iconset
mkdir -p "$ICONSET"
python3 - "$ICONSET" <<'PY'
import math
import sys
from PIL import Image, ImageDraw
out = sys.argv[1]
def draw(size):
    s = 1024
    img = Image.new('RGBA', (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((40, 40, s - 40, s - 40), radius=200, fill=(20, 18, 18, 255))
    c = s // 2
    def disc(r, colour):
        d.ellipse((c - r, c - r, c + r, c + r), fill=colour)
    disc(370, (58, 56, 58, 255))          # tyre
    for i in range(20):                    # tread blocks
        a = 2 * math.pi * i / 20
        pts = []
        for da, r in ((-0.07, 330), (0.07, 330), (0.05, 382), (-0.05, 382)):
            pts.append((c + r * math.cos(a + da), c + r * math.sin(a + da)))
        d.polygon(pts, fill=(88, 86, 88, 255))
    disc(250, (232, 110, 24, 255))         # orange rim light
    disc(226, (176, 178, 184, 255))        # wheel
    for i in range(5):                     # spokes cut-outs
        a = 2 * math.pi * i / 5 - math.pi / 2
        x, y = c + 140 * math.cos(a), c + 140 * math.sin(a)
        d.ellipse((x - 52, y - 52, x + 52, y + 52), fill=(40, 38, 40, 255))
    disc(62, (90, 90, 96, 255))            # hub
    return img.resize((size, size), Image.LANCZOS)
for base in (16, 32, 128, 256, 512):
    draw(base).save(f'{out}/icon_{base}x{base}.png')
    draw(base * 2).save(f'{out}/icon_{base}x{base}@2x.png')
PY
/usr/bin/iconutil -c icns "$ICONSET" -o "$APP/Contents/Resources/TwistedMetalBlack.icns"
rm -rf "$(dirname "$ICONSET")"
touch "$APP"
echo "made $APP"
