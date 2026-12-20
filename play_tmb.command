#!/bin/sh
# Double-click to play the recompiled Twisted Metal: Black (opens in Terminal,
# then the game window). "Twisted Metal Black.app" (tools/make_app.sh) starts it
# without Terminal.
#
# A connected game controller works. Keyboard (change it in controls.txt): WASD
# left stick, IJKL right stick, arrow keys D-pad, X or Space = Cross, C or Esc =
# Circle, Z = Square, V = Triangle, Q = L1, E = R1, Left Shift = L2, Right
# Shift = R2, Enter = Start, Tab = Select. Cmd+F or F11: fullscreen.
# G changes the picture: soft (like a TV, the default), smooth, sharp.
# The game is drawn at 4x the PS2's resolution on the GPU ("resolution" in
# controls.txt, 1 = off); H switches to the PS2's own picture and back.
#
# It runs recomp/play/ps2EntryRunner: a copy of the last build Claude verified,
# which later rebuilds don't touch (a running game can crash if its program
# file is rebuilt underneath it). Claude updates that copy after each check.
#
# The memory card is backed up before each session (recomp/cards, see
# tools/card.sh). Each session's output is saved in recomp/sessions/ (the five
# newest are kept). If something goes wrong, note roughly when: the log shows
# what the game was doing then (a freeze leaves "[stall]" lines).
ROOT=$(cd "$(dirname "$0")" && pwd)
# Card backup, controls (controls.txt), session log: see tools/launch.sh.
exec "$ROOT/tools/launch.sh" --terminal
