# Twisted Metal: Black recomp: notes

Newest first within each section. Engine lessons that would help any game also go
to the fork's `main` (as a fix) and get a line here.

## Status

- 2026-12-20: **saves work** (item 21): settings and unlocks saved to the card and
  read back at the next boot, the "does not exist" screens right on an empty card,
  no engine change. Writing a story game is the one path not run yet: it needs a
  won level, so the first play session that saves one is the check. The story
  movie's sound also plays to its end (item 18). Next: speed in heavy fights.
- 2026-12-20: **sound fixes from the player's report ("some issues, especially with
  the sound").** The end of every movie with sound no longer repeats its last
  128 ms (item 18), and the sound chip now has reverb, which the game turns on in
  its matches for nearly every sound (item 19). What else was checked, and found to
  be the game's own: item 20. The play copy is now engine d6a23d3.
- 2026-12-20: **the menus after a match run at full speed again** (they had dropped
  to 14%, item 16) and **the keyboard controls follow the game's own** (the player
  could not shoot: fire was on Shift, item 17). Every PS2 button was checked in a
  match. The play copy is now engine 2722b35.
- 2026-12-20: **the crash in the menus is fixed** (the car select screen ended the
  game after about eight cars; item 15). The play copy is now engine 1cf7088: movie
  sound and this fix. The movies' last half second still repeats a short loop: the
  fix tried for it hung the car select screen (item 14), so it was set aside.
- 2026-12-20: **the movies have sound** (opening movies and the story movie,
  bit-exact against the files while the game feeds it; item 14). Their last half
  second repeats a short loop: fix in test. Not in the play copy yet.
- 2026-12-20: **ready to play from the Mac app** (`Twisted Metal Black.app`, or
  `play_tmb.command`): see "Playing" below. The play copy is the verified build
  (engine 2ab9fdf): the match at full speed, movies without sound, saving untested.
- 2026-12-20: **a match is playable at full speed.** The first story match (Junkyard
  Dog, level 1) runs at 100% in the default view, at 4x resolution through the GPU
  redraw, with the CPU drawing only what the game reads back. Heavy moments (a
  fight close by) dip to 84-96%; with the rear view on (Triangle) 67-100%. The
  limit there is VU1 work on the DMA worker. Took: translating the VU1 programs,
  held DMAC interrupts, three GPU-only fixes and a GPU blend fix (items 10-13).
  Sound plays (not listened to yet); saves untested. Next: sound, saves.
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

## Playing (2026-12-20)

The same kit as Manhunt's, game names changed:

- `Twisted Metal Black.app` (made by `tools/make_app.sh`; not in git, as it holds
  this folder's path) or `play_tmb.command` (shows the output in Terminal too).
  Both run `tools/launch.sh`: it backs up the memory card to
  `recomp/cards/auto-<date>` (the ten newest kept; `tools/card.sh list` / `load`),
  makes `controls.txt` from `tools/controls_default.txt` the first time, records
  the session to `recomp/sessions/` (the five newest kept), then runs the play copy
  with sound on.
- The play copy, `recomp/play/ps2EntryRunner` with `BUILD.txt`, is the last build
  that was checked; rebuilds don't touch it. `tools/update_play_copy.sh` replaces
  it after a check (it refuses while the game is running). First copy: engine
  2ab9fdf, built from the committed files while unchecked work sat aside. Second
  (2026-12-20 12:25): engine 1cf7088, movie sound and the menu crash fix. Third
  (2026-12-20 13:38): engine 2722b35, the menus after a match at full speed. Fourth
  (2026-12-20 14:58): engine d6a23d3, movie endings without the stutter, reverb.
- Keyboard (`controls.txt`, made from `tools/controls_default.txt`; the table at its
  top): drive W A S D or the arrows, gas Z (twice: turbo), turbo B, brake C, tight
  turn X, machine gun SPACE or J, fire weapon F or K, weapons Q / E (or U / O), rear
  view V or R, pause ESC or P, camera TAB + down, HUD TAB + right; menus: RETURN or X
  to choose, BACKSPACE or V back. Window keys: picture 7, resolution 8, texture
  filter 9, texture pack 0, save state F5, load F9, slot F6, fullscreen F11 or
  Cmd+F. The player's first `controls.txt` (the old layout) is kept as
  `recomp/sessions/controls_before_20261220.txt`. A connected controller works as
  on the PS2.
- Session logs are the first place to look when the player reports a problem: the
  first crash (item 15) was the last line of `recomp/sessions/play_20261220_120954.log`.
- The player's card is `recomp/game/mc0` (and `mc1`), empty on 2026-12-20. Test
  runs keep using `recomp/testcard`. Before building or running anything, check
  that the player isn't playing: `pgrep -lx ps2EntryRunner` also finds the play copy.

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
10. **The match ran at 20-36%.** The game thread waited 98% of the time in
    `particleDraw` → `sceGsSyncPath` for the DMA worker, which spent 75% in the VU1
    interpreter (about 1M instruction pairs per frame). Fix: the VU1 programs are
    translated ahead of time, as for Manhunt (RECOMP_LEARNINGS section on VU1). TMB
    uses only 2 micro-memory images with 68 entry points: 364 blocks, 3,462 pairs,
    one block refused (D/T bit). Checked with `PS2X_VU1AOT_CHECK=16`: 20.7 million
    blocks compared, no difference. The translation is game content and stays out
    of git: to rebuild it, run with `PS2X_VU1CAPTURE=recomp/vu1capture` through the
    menus and a match, then `python3 tools/vu1_aot.py recomp/vu1capture
    PS2Recomp/ps2xRuntime/src/lib/vu/aot` and build. (A recipe, as Manhunt has
    with `tools/vu1_recipe.py`, would rebuild it without playing: a list of
    addresses and hashes, so it needs the user's OK before it is committed.)
11. **With VU1 translated, the match froze within seconds** (pc 0x1e99f0, in
    `particleDraw`, waiting for two flags). `hier` turns the VIF1 DMA interrupt off
    (`DisableDmac(1)`), kicks VIF1 DMA, and at the end turns it back on; the handler
    (`hierDmaHandler`) sends the queued chains and clears the flags. Faster VU1 made
    the transfer finish while the interrupt was off, and the engine dropped it. On a
    PS2 the channel's status bit stays set and the interrupt comes as soon as it is
    enabled again. Fix (main, 6282b05): such interrupts are held and delivered on
    `EnableDmac` (`PS2X_DMAC_HELD=0`: the old behaviour).
    Related, not fixed: the recompiler translates every `bc0f`/`bc0t` (branch on
    CPCOND0, which follows the DMA channels' status) as never/always taken. TMB uses
    them in `hierTraverseAsm`, `hierCheckVifComplete`, `hierWaitForVif1` and libdma's
    wait loops; it works because the code also checks the status registers.
12. **Then 33-68%: GPU-only drawing kept stopping.** At 4x the CPU only draws what
    the game reads back (NEW_GAME.md, GPU-only drawing); three reads stopped that
    for the rest of the session (`PS2X_GPUONLY_DEBUG=1` names the pages and their
    writer, `=2` only logs):
    - T8H textures (256x128 at tbp 512 and others) live in the unused top byte of
      the 24-bit depth buffer and frame buffers, which the GPU "drew". Z24 and CT24
      never write that byte.
    - The lens flares: `particleLensFlareTestZbuffer` projects each light to the
      screen and reads 4x4 depth values there with `sceGsExecStoreImage` (Z32, from
      (x-2, y)) to see whether something hides it.
    - A texture slot drawn from just before its upload arrived, over pages the
      level intro's screen (fbp 371, 640x448) used 20 s before: leftover pixels, on
      a PS2 too.
    Fix (main, c2bc569): top-byte pages tracked apart; small reads open "read-back
    windows" where the CPU keeps drawing every primitive clipped to a 48-pixel
    margin around the read, so the next reads there are exact (the first one reads
    the depth clear: the flare shows for one frame); textures over pages the GPU
    last drew over 2 s ago read as left over. Result: 100% in the default view.
13. **White patches on the ground and over the rear view** (the GPU picture only;
    the CPU picture of the same frame was right). Found with `PS2X_FRAMEDUMP=v5000`
    (new: by vsync) and window shots at the same vsync: a 48-triangle mesh in front
    of the car with a T8 32x32 texture, blended (Cd - 0) * As + Cd: the headlight
    pool, which brightens the ground. The GPU redraw cannot express a factor above
    1 and drew it unblended. Fix (main, bde838a): the shader outputs the factor as
    the colour and GL blends Cs * Cd + Cd.
14. **The movies were silent** (2026-12-20; `[perf] level=-99dB` through the opening
    movies, and `[spu2] auto-DMA PCM input on core 0 is not emulated`). The movie
    player is Sony's ezmpeg sample (`readMpeg`, `videoDec*`, `audioDec*`):
    `pcmCallback` copies the PSS sound (an `SShd`/`SSbd` header, then 16-bit PCM in
    512-byte left/right runs) into an EE ring, and `audioDecSendToIOP` moves it into
    989snd's 24 KB IOP buffer. 989snd sets BVOL from the game's movie volume and MMIX
    bits 6-7, then plays the buffer with libsd's `sceSdBlockTrans(0, 0x13, buffer,
    0x6000)`: looping, two 12 KB halves, by auto-DMA (ADMAS, then DMA channel 4).
    The IOP emulator moved such a DMA at once and dropped it. Fix (main, 5a3bdad):
    the SPU2 plays an auto-DMA transfer as a stream, pulling each 1 KB block as the
    block before it starts, mixing at BVOL where MMIX allows, and completing the DMA
    once it has pulled the last block (libsd then starts the other half).
    Checked with `PS2X_ADMA_DUMP` against the movies' own PCM (`tools/adma_check.py`):
    the Incognito logo, the intro and 12.9 s of the first story movie, bit-exact
    while the game feeds it, at the game's volume (BVOL 0x7efa).
    The end of each movie was wrong: the last 0.7 s (logo) and 0.46 s (intro)
    replayed the IOP buffer's last 128 ms. `readMpeg` sends sound only while it still
    has data to demux, and the MPEG stand-in took the whole read buffer per
    `sceMpegDemuxPssRing` call (~200 sectors, ~20 pictures decoded ahead), so the
    last demux came ~0.6 s before the last picture. The Windows recomp found the
    same (its notes, "Movie sound"). Tried: take a sector at a time up to the
    existing 8-pictures-ahead limit (`[MPEG:programEnd] decoded=7` instead of 19).
    It hung the car select screen (boot53): when the player changes car mid-clip,
    `updateMpegMovieDecoding` calls `videoDecAbort`, then `videoDecFlush` (a
    sequence end code into the game's video input buffer), then waits at 0x1def08
    until `videoDecIsFlushed` or the decoder thread's state is 3. On the PS2 that
    end code ends the decoding. The stand-in decodes the demuxed stream and never
    sees it, so the decoder thread waited in `sceMpegGetPicture` for pictures the
    game had stopped demuxing; taking the whole buffer had always left it pictures
    to finish on (it checks for the abort after each picture). Set aside, the patch
    kept outside git: it needs the stand-in to end a movie the game flushes early.
    Fixed another way (item 18): the sound is sent on while the last pictures play.
15. **Crash in the menus: "EE invocation stack space exhausted"** (2026-12-20, the
    player's first session: the car select screen, after scrolling through about
    eight cars, 42 s in). Each car plays a short movie (`CI2_CS.PSS`, ...) and the
    movie player creates a decoder thread for each. The EE scheduler runs interrupt
    handlers and callbacks on 16 KB guest stacks cached per (thread id, depth), from
    a 256 KB area (16 stacks), never freed; thread ids rotate, so every new thread
    that ran a handler took a new stack. Fix (main, c991e23): a deleted thread's
    stacks go to a free list that later threads take first. Checked (boot54): 54
    car changes, most cutting a movie short: 3 stacks reserved in all, no error,
    full speed.
16. **The menus after a match ran at 14%** (2026-12-20, the player's second session,
    `recomp/sessions/play_20261220_125150.log`: `[slowloop]` passes of ~230 ms with
    "920 frame uploads (920 KB)", `hdwait` ~2 s per 2 s). The title movie behind the
    menus is decoded on the CPU and written to GS memory as 16x16 blocks, one image
    transfer each (920 for 640x368). After a match the GPU redraw treats the movie
    buffer as a frame buffer, so it replayed each block as its own upload and copy
    draw. Fix (main, 3408350): the uploads into one frame buffer up to the next draw
    go to the GPU joined into strips, then rectangles, in their order: one upload a
    picture (two when the window took the stream mid-picture). A randomized check
    against the one-by-one path (20,000 runs) found no difference. Checked: boot63
    quits a match to the title, which runs at 99-101% (before: 14%), no slow passes.
17. **"Can't shoot"** (the same session). The game was fine: the keys were the
    engine's defaults, made for Manhunt: fire weapon on left Shift, machine gun on
    right Shift (Shift pressed five times can also bring up macOS's Sticky Keys
    question), SPACE a second X. New `tools/controls_default.txt`, laid out after
    the game's own CLASSIC controls (Options > Controls, then left/right on
    CONTROLS): L2 fire weapon, R2 machine gun, L1/R1 weapon select, Triangle rear
    view, Square gas (twice: turbo), Circle brake, X tight turn, d-pad
    forward/reverse/steer, R3 turbo, Select + down camera, Select + right HUD. The
    window keys moved from G H T Y (next to the fire keys) to 7 8 9 0. Each PS2 button
    checked in a match with scripted presses and window pictures: L2 fires (the
    count drops, an explosion), R2 fires (tracers, casings), L1/R1 change the weapon,
    Triangle shows the rear view, Start pauses (boot58, boot63); d-pad up drives,
    left steers, Circle lights the brake lights, d-pad down reverses (reversing
    lights), R3 and Square twice use turbo (the bar drops), X turns tight (boot64);
    Select + down changes the camera, Select + right the HUD (boot63). The keys file
    loads without warnings (boot65).
18. **The end of every movie with sound stuttered** (2026-12-20, the player's report
    after the third play copy). A recording of the sound chip's output
    (`PS2X_SPU2_WAV`, new) compared with the files (scratch tools: per-block
    alignment of the recording against the PSS sound): the Incognito logo matched
    at 70-77 dB up to 7.19 s of its 8.04 s, then jumped back 128 ms and repeated
    that piece until the picture ended. Every movie goes through
    `playMpegMovieWithDB`, then `updateMpegMovieDecoding` once a frame (`readMpeg`
    has the same code but nothing calls its `playMpegMovie`). It sends the sound to
    989snd's 24 KB IOP buffer (`proceedAudio`) only while it still has data to
    demultiplex; once all of it is, it waits for the last pictures (each frame:
    `videoDecIsFlushed`, `videoDecGetState`, `switchThread`) and sends nothing, so
    the IOP plays its buffer around. The MPEG stand-in is 17-19 pictures ahead at
    that point (`[MPEG:programEnd] decoded=19`), so the wait was most of a second.
    Fix (game branch, d74172c): `videoDecIsFlushed` called from that wait (return
    address 0x1df15c) for a movie with sound (gp-0x350C) sends the thread to
    `proceedAudio` first, with the return address set back to the call (0x1df154
    has an entry point), so 989snd's RPC can wait safely inside it; the second time
    round it runs the game's function. Checked (boot69, boot71): the logo's sound
    plays to 7.92 s and stops with the picture (all 1543168 bytes sent), the intro
    to its end; menus, car select and the match as before. The menus' clips
    (`TTL_GM`, `GM_CS1`, the car clips) have no sound and are left alone. A story
    movie played to its end (boot74, Junkyard Dog's `X01A.PSS`, 92.16 s, at 65-100%
    speed as the Mac was in use): all 17694720 bytes of its sound sent, 0.3 s before
    the last picture; the recording holds its last 3 s (55 dB against the file),
    then a 170 ms reverb tail and silence, no repeat.
19. **No reverb** (same report). `[spu2:uses]` (new: what the sound driver turned on
    that the chip emulation lacks, every 10 s when it changes) showed effects on for
    both cores all the time, with nearly every voice sent to them in the match and
    an effect return volume (EVOL) of 0x3332 there (0x3064 in the menus, one
    voice); no noise, pitch modulation or volume sweeps. The chip had no reverb, so
    that part of the sound was missing. Fix (main, 3402909): the PS1's reverb
    (psx-spx), run by each core in its effect area at 24 kHz a channel with the
    hardware's 39-tap half-band filter. The game asks for libsd's Studio Medium
    preset (`[spu2:reverb]` logs the registers: psx-spx's table times 4). A Python
    model of the same algorithm with those settings, fed one click: the other side
    after 0.1 s, 60 dB down within 0.7 s, stable. Recorded: the reverb adds 6-25 dB
    below the direct sound in the menus; the match at full speed, no gaps (boot72).
20. **Checked and left as they are** (same report): the clipping in the match (the
    mix past full scale on up to 0.3% of samples in a heavy fight, the player's
    session up to 1529 per 10 s) is the game's own mix: master volumes 0x3FFF (full,
    as PCSX2 reads them), core 1 takes core 0 at AVOL 0x7FFF, so the chip's two-stage
    routing gives the same level as the emulation's sum; the Windows recomp's
    recordings clip as much, on its emulated and its native mixer. At full speed
    the sound has no gaps (boot71: none from boot to the match; boot72: one of 21 ms
    as the match loaded). Gaps and a pitch wobble (up to ±5%) come only when the
    game drops below full speed (the player's session: 6 s of a heavy fight at
    69-78%): that is the VU1 work in heavy fights, a later speed step.
21. **Saves** (2026-12-20): they work, no change needed. Each test on a fresh copy of
    the empty test card (`recomp/testcards/<name>`, git-ignored; `PS2X_MC_ROOT=<it>/mc0`).
    The game keeps everything in `BASCUS-97101/` on the card in slot 1 or 2:
    `icon.sys` (964 bytes), `LISTICON.ICO` (74918), `BASCUS-97101` (the story games:
    8 bytes when there are none) and `globalFile` (settings and unlocks, 72 bytes; its
    first byte says which parts were saved: 3 both, 2 unlocks only). At boot it reads
    `globalFile` before the title.
    - Options > LOAD SETTINGS on an empty card: "TWISTED METAL GAME SETTINGS DO NOT
      EXIST ... IN MEMORY CARD SLOT 1" (boot75), as on a PS2.
    - Options > DIFFICULTY HARD > SAVE SETTINGS > slot 1: the folder and the four
      files made, back to Options without an error (boot76). Booting with that card:
      Options shows HARD (boot77).
    - Story match quit from the pause menu with unsaved unlocks (the flag at
      `shell`+0x1A188, `shell` = 0x40BCC0, set with `PS2X_POKEV="5000:425e48=1"`, as a
      pickup or a destroyed object sets it in play): the game offered the save, X
      twice saved `globalFile` with the unlocks, skipping the settings part (a seek
      over it) (boot78). Booting with that card: Options shows the defaults (boot79);
      LOAD GAME > slot 1 reads `BASCUS-97101` and says "TWISTED METAL STORY DATA
      DOES NOT EXIST" (boot80), right for a card with no story game.
    - Not tested: writing a story game. The game offers it when a level ends
      (`wonLevelOverlay`, `lostLevelOverlay`) and around the story movies
      (`uiPlayMidgameMovie`, `uiPlayEndMovie`); all of them go through
      `UiMemCard::saveGame` and the same card calls. Check the first play session
      that saves one (`[MC] Open ... 'BASCUS-97101/BASCUS-97101' flags=0x2..`, then
      a write larger than 8 bytes).

Measuring: run with the display asleep, as `tools/run_boot.py` assumes. With the
display on and the runner's window behind another app (a video playing), macOS slows
the runner down (App Nap: boot51 ran the match at 9%, the game thread "busy" but
getting little CPU), and the window may show up on the screen in use.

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

`6282b05` (2026-12-20): a DMAC interrupt that arrives while its channel's handler is
off (`DisableDmac`) is delivered on `EnableDmac`, if the status bit is still set.
Manhunt: re-test scenes with heavy VIF1 traffic; `PS2X_DMAC_HELD=0` compares.

`bde838a` (2026-12-20): the GPU redraw blends (Cd - 0) * C + Cd (C = As or FIX)
instead of drawing such primitives unblended. Any blend still drawn unblended is now
named once in the log (`[hires] blend A=.. B=.. C=.. D=.. drawn unblended`): worth a
look in Manhunt's log.

`c2bc569` (2026-12-20): GPU-only drawing stops less: top bytes of CT24/Z24 pages,
read-back windows for reads of up to 32x32 pixels (`PS2X_READBACK_WINDOWS=0` turns
them off), textures over pages the GPU last drew over 2 s ago. Also
`PS2X_FRAMEDUMP=v<n>`. Manhunt never stopped GPU-only drawing, so little should
change; its frame reads (`sceGsExecStoreImage`) now keep GPU-only on when small.

`08bfedd`, `5a3bdad` (2026-12-20): auto-DMA sound input started by IOP code
(libsd's `sceSdBlockTrans` run as the game's own module), with `PS2X_ADMA_DUMP`
and a count of samples the mix clips (`[spu2] the mix went past full scale`); and a
debug-counter fix for the read-back windows. Manhunt plays its movie sound through
the EE-side sceSdRemote stand-in, not through libsd on the IOP, so its movies
should not change; its save states still load (the SPU2 section only gained fields
at its end). Worth a look in Manhunt's log: the clipping count.

`c991e23` (2026-12-20): a deleted thread's invocation stacks (the 16 KB guest stacks
interrupt handlers and callbacks run on) are reused; before, each new thread id took
a new one and the sixteen ran out ("EE invocation stack space exhausted"). Any game
that creates and deletes threads as it goes (one per movie, per load) needs it.
Save states: the scheduler section gained a field at its end; older states load.

`3408350` (2026-12-20): the GPU redraw sends a frame buffer's uploads that lie edge to
edge (up to the next draw) to the GPU together, as strips and then rectangles, in
their order. A movie picture written as 16x16 blocks went up as 920 uploads and copy
draws (~230 ms a frame on the M4); now one. Manhunt: worth a look at anything that
writes pictures into a frame buffer the redraw tracks (movies once a level has run,
loading screens); `[slowloop]` lines show "frame uploads" per pass.

`29bded7` (2026-12-20): `PS2X_AUTOPRESS` takes `L3` and `R3` (the sticks pushed in).

`6eec6fd` (2026-12-20): SPU2 diagnostics. `PS2X_SPU2_WAV=<file>` records the sound
chip's mix (48 kHz 16-bit stereo, up to 20 minutes, playable at any moment);
`[spu2:uses]` lines (every 10 s of sound, when they change) show what the sound
driver turned on that is not emulated or only in part. Worth a look in Manhunt's
log: whether its driver uses noise, pitch modulation or volume sweeps.

`3402909` (2026-12-20): SPU2 reverb (item 19). Any game whose sound driver turns
effects on (ATTR bit 7, voices in VMIXEL/ER, EVOL) now has its reverb; before, that
part of the sound was silent. Manhunt: worth a listen (its echoes, if it uses any);
`[spu2:reverb]` lines show the preset it asks for. Its save states still load (the
reverb's small state is not saved).

## New test switches

- `PS2X_SHOT_CIRCUITS=1` (with `PS2X_SHOT_VSYNC`): `_c1/_c2.png` and `_c1a/_c2a.png`
  (alpha as grey), what each display circuit reads before the merge.
- `PS2X_VSYNC_CAPTURE=0`: present live GS memory instead of the vblank copy.
- `PS2X_VIF1_BADCODE=file`: the VIF1 stream at the first impossible code.
- `PS2X_MPEG_ES_DUMP=file`: the video stream given to the MPEG decoder.
- `PS2X_TMB_NOWHEEL=0`: let the game talk to the (absent) wheel driver.
- `PS2X_MAIN_PRIORITY0=1`: keep the main thread at priority 0 (before 2268c10).
- `PS2X_DMAC_HELD=0`: drop DMAC interrupts that arrive while disabled (before 6282b05).
- `PS2X_READBACK_WINDOWS=0`: small reads of GPU-only pixels stop GPU-only drawing
  (before c2bc569).
- `PS2X_FRAMEDUMP=v<n>`: the frame dump from emulated vsync n, for 6 vsyncs.
- `PS2X_ADMA_DUMP=file`: the auto-DMA sound stream as read (48 kHz 16-bit stereo,
  at most 200 s), for `tools/adma_check.py DUMP MOVIE.PSS...`.
- Standard route to the first match (vsync-based, the same in every run):
  `PS2X_AUTOPRESS="v2000:X,v2600:X,v3400:X,v4200:X"` (ONE PLAYER, Story, Junkyard
  Dog, skip the story movie); the match starts at about vsync 4780. In the game's
  default (CLASSIC) controls add `v4900:U:400` or `S` (drive), `L2` (fire weapon),
  `R2:150` (machine gun), `L1`/`R1` (weapon), `T:20` (rear view), `O` (brake), `R3`
  (turbo), `X` with `L`/`R` (tight turn). Quit to the title from the match:
  `ST`, then `D`, `X`, `U`, `X` 100 vsyncs apart (QUIT, then YES; NO is the default).
- `PS2X_AUTOPRESS` buttons `L3`, `R3` (from 29bded7).
- Window pictures in a match need `PS2X_SHOT_WINDOW=1`: in GPU-only drawing the
  `vsync_*.png` pictures are the CPU's stale picture; `window_*.png` is what shows.
- `PS2X_KEYMAP` is read from the runner's folder (`recomp/game`): give a full path.
- `PS2X_SPU2_WAV=file` (from 6eec6fd): the sound chip's mix as a WAV file (give a
  full path; test runs only, it is game sound).
- `PS2X_TMB_MOVIE_SOUND_END=0`: the movies' sound stops at the last demux again
  (before d74172c); `PS2X_TMB_MOVIE_TRACE=1` logs each look at the decoder while a
  movie's last pictures play.

## Progress dashboard

A private dashboard page (the Data artifact type) shows the bring-up layers, the
current task's steps, speed per test run, the newest match run every 2 seconds and a
dated change log. Its data lives in `recomp/dashboard/`:

- `notes.json`, kept by hand: layers, current task and steps, change log, notes on
  single runs, runs left out (and why).
- `python3 tools/dashboard_stats.py` turns it and the run logs into `layers`, `current`,
  `changes`, `speed` and `trace.json` (each `{rows, meta}`, the script's own code in
  `meta`). Speed of a run that took the standard route = the median of its 2-s windows
  from vsync 4900 on; the drawing mode (GPU only, CPU again, frame dump, forced) and
  the rear view come from the log.
- To update the page: upload the five files to the artifact (new addresses into
  `assets.json`), `python3 tools/dashboard_docs.py`, then write
  `recomp/dashboard/store/*.json` to the artifact's store (git-ignored). The page
  itself is `recomp/dashboard/index.html`.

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
