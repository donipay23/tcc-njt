import os
from edl import SHOTS
from engine import shot_key
miss=[(k,s.kind,s.src,round(s.dur,1)) for k,s in enumerate(SHOTS) if not os.path.exists('shots/'+shot_key(s)+'.mp4')]
print(len(SHOTS)-len(miss),'/',len(SHOTS),'remaining secs',round(sum(m[3] for m in miss)))
