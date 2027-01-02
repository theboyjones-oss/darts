# Darts With Dave!

Throw virtual darts with your real hand, seen by the camera, with Dave from SpeedQuiz as the compère, and a cartoon crowd you can switch on in the menu. One player or two.

**Download the latest version:** https://github.com/theboyjones-oss/darts/releases/latest/download/Darts-With-Dave.apk

The camera picture is only ever looked at on the device.

## What is where


- `www/js/hand.js`: hand points to grip, aim and throw. No screen code
- `www/js/tracker.js`, `worker.js`: camera, Google's hand and body trackers, and the zoom that makes it work across a room
- `www/js/scene.js`, `board.js`, `main.js`, `sound.js`: the 3D set, the rules, the game flow, the sounds
- `www/js/crowd.js`: the bouncing crowd, the arena cutaway and the confetti
- `www/js/smoke.js`: the T20 that goes up in smoke
- `www/js/dave.js`: Dave, drawn and animated as he is in SpeedQuiz
- `art/set.py`: the wall, board and slates, built in Blender. `art/toons.py`: the 36 people in the crowd. `art/fans.py`: the first crowd, no longer used
- `sound/crowd.py`: mixes the crowd from public-domain recordings. `sound/lines.py`: cuts a long Voicebox export of Dave into lines, polishes them (`polish.py`) and checks the words. `sound/pack.py`: packs them up. `sound/caller.py`: the first caller, no longer used
- `tests/`: made-up throws (`throws.mjs`), real tracked hands (`film.py`, `dump.py`, `replay.mjs`), the whole game played from film (`play.py`), the crowd and Dave (`party.py`), two players (`two.py`), the crowd switch and where Dave stands (`quiet.py`), touch throws (`touch.py`), the app and the web version throwing alike (`feel.py`), the lit double (`double.py`), the smoke (`smoke.py`), scoring and finishes (`board.mjs`)
- `build.sh 17 0.17`: signed Darts-With-Dave.apk, version code 17, version 0.17. `bundle.sh`: the web version in `dist/`

The signing key is private and must never be added here.

## Opponents

Eleven cartoon opponents, from Colin Peabody (level 1) to Joost Bakker (level 11). The first five are good and the other six are very good. `RIVALS` in `www/js/rival.js` holds how far each one's darts stray, and the most darts they ever need for 501 and 301. `node tests/rivals.mjs` shows how well each one plays. The drawings are in `www/js/players.js`, along with nineteen more people who aren't in the game.

## World Championship

A knockout for you and all eleven opponents (`www/js/cup.js`): round one, quarter-finals, semi-finals and final, every leg 501 finishing on a double. The best four opponents start in the quarter-finals. Progress is saved after every leg. `tests/cup.mjs` checks the draws, `tests/cup.py` plays a whole championship, and `tests/cuphand.py` does it by camera.

In the championship, opponents play a little below the standard you've been playing at lately, and never above their own (`www/js/form.js`). That gives players of most standards about an even chance of winning it; `node tests/form.mjs` measures it. In ordinary games they always play to their own standard.
