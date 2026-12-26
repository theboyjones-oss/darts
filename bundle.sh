#!/bin/bash
# Bundles the game into dist/
set -e; cd "$(dirname "$0")"; W=dist; B=node_modules/.bin/esbuild; rm -rf $W; mkdir -p $W; cp -r www/index.html www/style.css www/licences.txt www/fonts www/vision www/art www/sound $W/
$B www/js/main.js --bundle --format=iife --target=chrome95 --outfile=$W/game.js --log-level=warning ${MIN:---minify-syntax --minify-whitespace}
$B www/js/worker.js --bundle --minify --format=iife --target=chrome95 --define:import.meta.url='""' --outfile=$W/worker.js --log-level=warning
# Google's tracker tries to send usage statistics home. This game sends nothing, so that address is taken out.
sed -i 's#https://odml.pa.googleapis.com/v1/log#data:,#g' $W/worker.js; if grep -q "pa.googleapis" $W/worker.js; then echo "statistics address still there"; exit 1; fi
