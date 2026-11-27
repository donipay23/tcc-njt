import json, os, glob, re, html, urllib.request, urllib.parse, time
from edl import SHOTS
pool={}
for f in glob.glob('search_*.json'):
    for k,v in json.load(open(f)).items():
        for o in v: pool[o['title']]=o
src=open('fetch.py').read()
V=eval(src.split("V=",1)[1].split("\nI=")[0]); I=eval(src.split("\nI=",1)[1].split("\ndef find")[0]); V.update(I)
def find(sub):
    c=[t for t in pool if sub in t]; c.sort(key=lambda t:-(pool[t]['size'] or 0)); return c[0] if c else None
used=sorted({os.path.splitext(s.src)[0] for s in SHOTS if s.src} | {'thatcher','mitterrand'})
titles={u:find(V[u]) for u in used}
meta={}
tl=list(titles.values())
for i in range(0,len(tl),40):
    p={'action':'query','format':'json','titles':'|'.join(tl[i:i+40]),'prop':'imageinfo','iiprop':'extmetadata','iiextmetadatafilter':'LicenseShortName|Artist|Credit'}
    for k in range(5):
        try:
            d=json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(p),headers={'User-Agent':'ChannelTunnelDocEdit/1.0 (non-commercial educational video)'}),timeout=60)); break
        except Exception as e: time.sleep(20*(k+1)); d=None
    for pg in (d or {}).get('query',{}).get('pages',{}).values():
        m=pg.get('imageinfo',[{}])[0].get('extmetadata',{})
        meta[pg['title']]=m
def clean(x): return re.sub(r'\s+',' ',re.sub('<[^>]+>','',html.unescape(x or ''))).strip()
lines=['# Credits — "How They Dug a Tunnel Under the Sea"','',
'Footage and images: Wikimedia Commons (licences below). CC BY / CC BY-SA / GFDL items need this attribution in the YouTube description.',
'Motion graphics, maps (GLOBE land-mask data), sound effects and music bed: created for this video.','']
for u in used:
    t=titles[u]; m=meta.get(t,{})
    art=clean(m.get('Artist',{}).get('value')) or clean(pool[t].get('artist')) or 'Unknown'
    lic=clean(m.get('LicenseShortName',{}).get('value')) or pool[t]['lic']
    lines.append(f"- \"{t.replace('File:','')}\" by {art[:120]} — {lic} — https://commons.wikimedia.org/wiki/{urllib.parse.quote(t.replace(' ','_'))}")
open('CREDITS.md','w').write('\n'.join(lines)+'\n')
print('\n'.join(lines))
