# Darts

Throw virtual darts with your real hand, seen by the camera, in front of a cartoon crowd in fancy dress, with Dave from SpeedQuiz as the compère. One player or two.

**Download the latest version:** https://github.com/theboyjones-oss/darts/releases/latest/download/Darts.apk

The camera picture is only ever looked at on the device.

## What is where


- `www/js/hand.js`: hand points to grip, aim and throw. No screen code
- `www/js/tracker.js`, `worker.js`: camera, Google's hand and body trackers, and the zoom that makes it work across a room
- `www/js/scene.js`, `board.js`, `main.js`, `sound.js`: the 3D set, the rules, the game flow, the sounds
- `www/js/crowd.js`: the bouncing crowd, the arena cutaway and the confetti
- `www/js/dave.js`: Dave, drawn and animated as he is in SpeedQuiz
- `art/set.py`: the wall, board and slates, built in Blender. `art/toons.py`: the 36 people in the crowd. `art/fans.py`: the first crowd, no longer used
- `sound/crowd.py`: mixes the crowd from public-domain recordings. `sound/lines.py`: cuts a long Voicebox export of Dave into lines, polishes them (`polish.py`) and checks the words. `sound/pack.py`: packs them up. `sound/caller.py`: the first caller, no longer used
- `tests/`: made-up throws (`throws.mjs`), real tracked hands (`film.py`, `dump.py`, `replay.mjs`), the whole game played from film (`play.py`), the crowd and Dave (`party.py`), two players (`two.py`), scoring and finishes (`board.mjs`)
- `build.sh 4 0.4`: signed Darts.apk, version code 4, version 0.4. `bundle.sh`: the web version in `dist/`

The signing key is private and must never be added here.
