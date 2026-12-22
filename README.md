# Twisted Metal: Black recomp

A native Mac (Apple silicon) build of Twisted Metal: Black for the PS2 (USA,
SCUS-97101), made with [PS2Recomp](https://github.com/jokdgboia/PS2Recomp/tree/twistedmetalblack-recomp):
the game's program is translated to C++ and runs without an emulator.

**Status: playable, still in progress.** It boots to the menus, plays the movies with
their sound and runs the first story level at full speed at 4x resolution; the
heaviest fights still dip below full speed. Settings and unlocks save to the memory
card (saving a story game is not tested yet). Progress and findings are in
[NOTES.md](NOTES.md).

This repository holds the tools, notes and configuration. It contains no game data:
you need your own copy of the game.

The same engine fork runs [Manhunt](https://github.com/jokdgboia/manhunt-recomp) start
to finish; its notes cover how a game is brought up.
