#!/bin/bash
# keep rendering footage shots whose assets are ready, until all shots exist
cd "$(dirname "$0")"
while true; do
  python3 render_shots.py ready 2 2>&1 | grep -v Fontconfig
  read n total < <(python3 -c "
import os
from edl import SHOTS
from engine import shot_key
print(sum(os.path.exists('shots/'+shot_key(s)+'.mp4') for s in SHOTS), len(SHOTS))" 2>/dev/null)
  echo "progress $n/$total"
  [ "$n" -ge "$total" ] && break
  sleep 60
done
