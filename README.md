# Darts

Throw virtual darts with your real hand, seen by the camera, in front of a fancy-dress crowd and a caller in a gold jacket.

**Download the latest version:** https://github.com/theboyjones-oss/darts/releases/latest/download/Darts.apk

The camera picture is only ever looked at on the device.

## What is where


- `www/js/hand.js`: hand points to grip, aim and throw. No screen code
- `www/js/tracker.js`, `worker.js`: camera, Google's hand and body trackers, and the zoom that makes it work across a room
- `www/js/scene.js`, `board.js`, `main.js`, `sound.js`: the 3D set, the rules, the game flow, the sounds
- `www/js/crowd.js`: the bouncing crowd, the arena cutaway and the confetti
- `art/set.py`, `art/fans.py`: the wall, board, slates, crowd and caller, built in Blender
- `sound/crowd.py`: mixes the crowd from public-domain recordings. `sound/caller.py`, `shape.py`: the caller's lines and how they are shouted. `sound/pack.py`: packs them up
- `tests/`: made-up throws (`throws.mjs`), real tracked hands (`film.py`, `dump.py`, `replay.mjs`), the whole game played from film (`play.py`), the crowd and caller (`party.py`), scoring and finishes (`board.mjs`)
- `build.sh 2 0.2`: signed Darts.apk, version code 2, version 0.2. `bundle.sh`: the web version in `dist/`

The signing key is private and must never be added here.
