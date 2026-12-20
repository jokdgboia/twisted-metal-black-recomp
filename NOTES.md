# Twisted Metal: Black recomp: notes

Newest first within each section. Engine lessons that would help any game also go
to the fork's `main` (as a fix) and get a line here.

## Status

- 2026-12-20: **a match runs in 3D, but at 20% speed.** Scripted presses go ONE
  PLAYER → Story → Junkyard Dog → the story movie (skipped with X) → the level intro
  (the driver's story card, level 1 of 8, Zorko Bros. Scrap & Salvage) → the match:
  the car, the yard and the HUD (radar, health, weapons) all look right. The 3D
  runs at ~20% of real speed: the game thread spends 98% of its time on VIF1/VU1
  work. Next: translate the VU1 programs (Manhunt: ~2x), then measure again.
- 2026-12-19: **reaches the title menu at full speed.** Boot, the copyright screen,
  the Incognito movie, then the title: logo, ONE PLAYER / MULTI-PLAYER / OPTIONS /
  MOVIES / LOAD GAME and the button legend over the Sweet Tooth picture, as in the
  real game. About 30 s from start to the menu (vsync 1800). Next: going into the
  menus with the pad, the movies between them, a match.
- 2026-12-19: set up. The disc is extracted, the function map is done, the program
  is translated and the runner builds (`ps2EntryRunner`, 71 MB, no errors).

## Bring-up: problems and fixes (2026-12-19)

In the order they came up (NEW_GAME.md section 5: first picture, menus, movies, ...).

1. **Boot hung in MTAPMAN** (multitap). Run as the game's real module in the IOP
   emulator, its port open waits for SIO2 hardware that is not there. Fix (main):
   the `sceMtap*` library calls are answered on the EE side (ports open, no multitap).
   `recomp/config.toml` was regenerated so the six functions bind to those handlers.
2. **989SND printed garbage arguments.** The IOP emulator started modules with the
   argument byte count and raw bytes instead of `start(argc, argv)`. Fix (main);
   989SND now prints `Streaming = 59, 60, 61, 62`.
3. **Boot hung in `lgDevInit`** (Logitech wheel): with no USB host the wheel driver
   never starts its RPC server and the bind waits forever. Fix (game override,
   `tmb_overrides.cpp`): the nine wheel library entry points return 0
   (`PS2X_TMB_NOWHEEL=0` turns it off).
4. **The copyright movie looked dark and smeared.** Not a bug: the shots landed in
   the movie's own fade transitions. Checked against an ffmpeg decode of the stream
   in `COPYRT.PSS` (`PS2X_MPEG_ES_DUMP` writes what the decoder was given; frame 130:
   max 18 / mean 3.23 in the reference, 18 / 3.22 in GS memory). The real problem was
   placement: the screen uses both display circuits (PMODE 0xFF03), circuit 1 a menu
   layer (fbp 371, 640x448 at DY 50) over circuit 2 the movie/picture layer (fbp 140,
   640x368 at DY 90), and the merge drew both from the top left. Fix (main): each
   circuit at its DISPLAY position. The GPU (hires) window copy holds one buffer, so
   for such screens the window shows the merged PS2-sized picture.
5. **A band of texture memory under the title picture.** Circuit 2's DISPLAY said
   2048 lines: `setPMODE__F12PMODESetting` builds it from `sceMpeg.width/height`,
   which the libmpeg HLE's `sceMpegReset` zeroed. Fix (main): reset keeps them, like
   libmpeg. (The same HLE also writes 0 to 0x171904, a leftover hard-coded address;
   in TMB that is code, which the translated program never reads: harmless, left.)
6. **Teal garbage over the title.** The menu layer was never cleared:
   `sceGsSetDefClear` was empty and `sceGsPutDrawEnv` applied 8 fixed register pairs,
   while TMB's `ieGsPutDrawEnv` patches the GIF tag's NLOOP to 16 or 22 (drawing
   environment plus clear) and relies on libgraph sending tag + NLOOP quadwords.
   Fix (main): both as libgraph does them.
7. **From ~26 s on, speed 25-80% and VU1 "reserved instruction" errors** (oversized
   XGKICK tags). The VIF1 parser lost the command boundaries: a GIF IMAGE packet sent
   through DIRECT may continue in the next DIRECT's data, and the parser instead read
   the VIF codes after the DIRECT as image data (texture bytes then ran as VIF codes:
   MSCAL past the end of VU1 code). `PS2X_VU1_EXACT=1` still failed, which ruled out
   the VU1 translation. Fix (main): image data owed by PATH2 comes only from the next
   DIRECT payloads, and a DIRECT cut by the end of a transfer continues in the next.
   Since then: 100% speed, no VU1 errors.
8. **The title menu text never showed** (only the picture). Two causes:
   - The libgraph image functions: `sceGsSetDefLoadImage`/`StoreImage` wrote a private
     12-byte record, but TMB's texture code (`texmSetupTexture`, `fontInit`) builds its
     uploads around libgraph's real 6-quadword packet and sends it itself. Fix (main):
     the four functions rebuilt from the libgraph code in TMB's program (0x203F30-
     0x204A64; `tools/eedis.py` skips functions bound to stubs, so a raw disassembly).
   - Presentation timing. TMB draws its menu layer in place, one field at a time:
     each frame it sets SCANMSK to 2 or 3 (only odd or even lines), clears that field
     right after the vblank (`timer1Handler` waits in `sceGsSyncV`, then
     `ieGsPutDrawEnv` with the clear) and redraws it at the end of the frame (`hier`,
     `fontDmaFontData`), while the TV shows the other field (FIELD-mode interlace).
     The engine ignores SCANMSK, so the clear wipes both fields, and the presenter
     copied GS memory just after each vblank: always right after the clear. Fix
     (main): at each vblank start a marker goes into the DMA/GS stream behind
     everything sent before it, the GS worker copies GS memory there, and the window
     shows that copy (`PS2X_VSYNC_CAPTURE=0`: the old way). SCANMSK stays unemulated
     on purpose: full progressive frames look better than woven fields.

9. **Skipping the story movie froze on its last frame** (speed 86%). X during a
   movie makes `updateMpegMovieDecoding` call `videoDecAbort`, then spin on
   `switchThread()` (`RotateThreadReadyQueue(1)`) until the decode thread ends. The
   decode thread is priority 1; the main thread was priority 0 in the engine, so it
   never let it run. On a PS2, libkernl's `InitThread` (called from crt0) ends with
   `ChangeThreadPriority(GetThreadId(), 1)`; the engine's stand-in skipped that.
   Fix (main, 2268c10): `InitThread` puts the main thread at priority 1.

How these were found: `PS2X_FRAMEDUMP` (every draw of one frame), `PS2X_PROBE`
(what covers one pixel), the new `PS2X_SHOT_CIRCUITS` (each circuit and its alpha),
`PS2X_WRITEWATCH`, `PS2X_VIF1_BADCODE`, and the game's own symbols.

## Engine fixes on `main` (Manhunt can merge them)

`97ac456..1f47101`, eight commits: IRX argv; sceMtap; sceMpegReset keeps the size
(+ `PS2X_MPEG_ES_DUMP`); VIF1 DIRECT continuation (+ `PS2X_VIF1_BADCODE`, XGKICK
tag print); libgraph clear / draw environment / image functions; circuit placement
and the hires fallback for merged screens; the vblank capture; `PS2X_SHOT_CIRCUITS`.
Worth a Manhunt re-test after merging: its movies (sceMpegReset), anything that reads
the frame back (it uses `sceGsSetDefStoreImage`/`sceGsExecStoreImage`), VIF1 DIRECT
texture uploads, and the presentation in general (vblank capture; compare with
`PS2X_VSYNC_CAPTURE=0`). The game branch is `main` + `tmb_overrides.cpp`.

`2268c10` (2026-12-20): `InitThread` puts the main thread at priority 1, as libkernl
does. Manhunt's crt0 calls the same `InitThread`, so this changes Manhunt too: its
main thread now shares priority 1 with the threads the game creates (and the
engine's time slices between equal priorities). Worth a full Manhunt re-test;
`PS2X_MAIN_PRIORITY0=1` gives the old behaviour to compare.

## New test switches

- `PS2X_SHOT_CIRCUITS=1` (with `PS2X_SHOT_VSYNC`): `_c1/_c2.png` and `_c1a/_c2a.png`
  (alpha as grey), what each display circuit reads before the merge.
- `PS2X_VSYNC_CAPTURE=0`: present live GS memory instead of the vblank copy.
- `PS2X_VIF1_BADCODE=file`: the VIF1 stream at the first impossible code.
- `PS2X_MPEG_ES_DUMP=file`: the video stream given to the MPEG decoder.
- `PS2X_TMB_NOWHEEL=0`: let the game talk to the (absent) wheel driver.
- `PS2X_MAIN_PRIORITY0=1`: keep the main thread at priority 0 (before 2268c10).

## Reference: the Windows recomp

`reference/TMB_Recomp` (git-ignored) is a read-only clone of TheBozos/TMB_Recomp, a
Windows recomp of the same game, used only for hints. Its `docs/RECOMP_NOTES.md` met
several of the same problems (cleared menu layer, sceMpegReset, libgraph image
packets) and lists what is ahead: movies that never end (every PSS is N sectors plus
the 4-byte program end code), 989snd's RPC servers needing their own thread (level
load hang), matches in interlaced FRAME mode on 640x256 buffers (`sceGsResetGraph`
must set SMODE1/SMODE2), masked DMAC completions staying pending (a freeze in
`particleDraw`), and `sceGsStoreImage`'s 0x70-byte layout (a lens flare crash).

## Setup (2026-12-19)

What was done, so it can be repeated:

1. `python3 tools/iso9660.py "Twisted Metal - Black.iso" cat /SYSTEM.CNF` →
   `BOOT2 = cdrom0:\SCUS_971.01;1`, `VER = 1.00`, `VMODE = NTSC`.
   `extract /SCUS_971.01 extracted/ps2`, `extract-all recomp/game` (757 files, 3.8 GB).
2. Engine: cloned from the Manhunt checkout (no download), origin set to the GitHub
   fork, upstream `ran-j/PS2Recomp`, remote `manhunt` = the Manhunt checkout. Branch
   `twistedmetalblack-recomp` from `main` 9346757. The libraries the build needs are
   copy-on-write clones (`cp -Rc`, no extra disk space) of the Manhunt build's, in
   `PS2Recomp/out/build/_deps/`. Configure line (offline, Release, M4, no PGO yet):

   ```sh
   T=$PWD/PS2Recomp; args=""
   for n in sse2neon elfio toml11 fmt libdwarf rabbitizer raylib imgui rlimgui nlohmann_json; do
     args="$args -DFETCHCONTENT_SOURCE_DIR_$(echo $n | tr a-z A-Z)=$T/out/build/_deps/$n-src"; done
   cmake -S PS2Recomp -B PS2Recomp/out/build -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release \
     -DPS2X_TARGET_CPU=apple-m4 -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
     -DPS2X_BUILD_TEST=OFF -DPS2X_BUILD_STUDIO=OFF $args
   ```

   imgui, rlImGui and rabbitizer must sit at `out/build/_deps/<name>-src`: the CMake
   files use that path directly. The raylib copy already has the engine's
   "don't wake the display" patch applied.
3. Analyzer: `ps2_analyzer extracted/ps2/SCUS_971.01 recomp/config.toml`: 352 library
   functions bound to engine handlers.
4. Ghidra (12.2, JDK 25, PS2 extension, all in `~/Desktop/manhunt.nosync/third_party`),
   37 seconds:

   ```sh
   G=recomp/ghidra; mkdir -p $G/project
   caffeinate -i ~/Desktop/manhunt.nosync/third_party/ghidra_12.2_PUBLIC/support/analyzeHeadless \
     "$PWD/$G/project" tmb -import "$PWD/extracted/ps2/SCUS_971.01" -processor r5900:LE:32:default \
     -scriptPath "$PWD/PS2Recomp/ps2xRecomp/tools/ghidra" -postScript ExportPS2Functions.java \
     "$PWD/$G/tmb_ghidra.toml" "$PWD/$G/tmb_functions.csv" \
     -log "$PWD/$G/headless.log" -scriptlog "$PWD/$G/script.log" > $G/headless.out 2>&1
   ```

   (Delete `recomp/ghidra/project` before running it again.) 3,612 functions.
5. `python3 tools/merge_stubs.py` → `recomp/ghidra/tmb_merged.toml` (paths relative to
   the repo root): 56 function ends capped at the next function, 3 small gaps filled,
   354 library bindings.
6. `ps2_recomp recomp/ghidra/tmb_merged.toml` (4 s, 25,372 files), `sync_runner.sh`,
   then the runner build: 2.5 minutes from scratch (Manhunt's took about 7).

## The program

- **It has symbols**: 3,568 named functions (GCC 2.9x C++ names, such as
  `UpdateDeath__9FinalBoss`, `playerUpdateInputs__7Vehicle`) and `.mdebug` debug
  info. Names make hooks and debugging much easier than on Manhunt, where everything
  was `FUN_xxxxxxxx`.
- One loaded segment at 0x00100000, 6.5 MB in memory. `.text` 0x00100000-0x0022A35C
  (1.2 MB, about a third of Manhunt's code), `.vutext` (VU microcode, 43 KB) at
  0x0022A360, data from 0x00234D00, `.bss` 2.4 MB.
- Library bindings: the program's symbols start with `_` (`_EnableIntc`,
  `_sceSifSendCmd`) while the engine's handlers don't; both tools bind them to the
  same handler (the merge lists 40 "conflicts" that differ only by that `_`). Some
  are internal functions whose arguments differ from the public one the handler
  expects (`_sceSifSendCmd`, `_sceSifLoadModule`, `_printf_r`, `_sceMpegFlush`,
  `_sceCdRI`): suspect them first if IOP calls, printing, movies or the disc ID act up.
- The translator warns 296 times, mostly unresolved `jr`/`jalr` in kernel and SIF
  code (fallback entries added, usually harmless).

## The disc

- `IOPRP213.IMG`: the game reboots the IOP with this replacement module image at start
  (Manhunt didn't). The engine's `sceSifRebootIop` resets its IOP side and reports
  success.
- IOP modules in `MOD/`: `989SND.IRX` (989 Studios' own sound driver: the EE side is
  the `snd_*` functions), `LIBSD`, `SNDBGET`, `PADMAN` + `MTAPMAN` (multitap: up to 4
  players), `MCMAN`/`MCSERV`, `SIO2MAN`, `USBD` + `USBMLOAD` + `USBKEYBD` (USB keyboard)
  and `LGDEV` (a Logitech USB device). The engine has its own versions of padman,
  mcman/mcserv, sio2man, libsd and usbd; the others run as the game's real modules in
  the IOP emulator or fall back to generic stand-ins. Sound is the most likely
  problem area.
- Movies: `MOV/*.PSS` (MPEG-2, as on Manhunt; the credits alone are 188 MB).
- Game data: cars `ACAR/`, `PCAR/` (`.NGP` models, `.TEX` textures), levels `LVL/`,
  front end `SHELL/`, sound `SND/`, `VAG/`. `ZZZDUMMY.BIN` (30 MB) is disc filler.
