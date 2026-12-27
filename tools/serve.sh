#!/bin/sh
# Vietiniai serveriai patikroms: 8765 = šaltinis, 8803 = dist (tools/build). Paleisti kiekvienos patikros komandos pradžioje: . tools/serve.sh
R=/home/claude/eurolygos-fantasy; mkdir -p /tmp/w2
for f in "$R"/*; do n=$(basename "$f"); [ "$n" = index.html ] || ln -sfn "$f" "/tmp/w2/$n"; done
ln -sfn "$R/dist/index.html" /tmp/w2/index.html
curl -s -o /dev/null localhost:8765/index.html || (cd "$R" && setsid nohup python3 -m http.server 8765 >/dev/null 2>&1 &)
curl -s -o /dev/null localhost:8803/index.html || (setsid nohup python3 "$R/tools/gz.py" /tmp/w2 8803 >/dev/null 2>&1 &)
sleep 1
