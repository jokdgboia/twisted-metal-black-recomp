# Twisted Metal: Black recomp: notes

Newest first within each section. Engine lessons that would help any game also go
to the fork's `main` (as a fix) and get a line here.

## Status

- 2026-12-19: set up. The disc is extracted, the function map is done, the program
  is translated and the runner builds (`ps2EntryRunner`, 71 MB, no errors). Nothing
  has run yet: first boot is next.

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
