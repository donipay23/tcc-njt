import json, glob, os, re, html, subprocess, sys, urllib.parse
from concurrent.futures import ThreadPoolExecutor
exec(open('fetch.py').read().split("def find(sub):")[0].split("pool={}")[0])  # imports, UA
pool={}
for f in glob.glob('search_*.json'):
    for k,v in json.load(open(f)).items():
        for o in v: pool[o['title']]=o
src=open('fetch.py').read()
V=eval(src.split("V=",1)[1].split("\nI=")[0]); I=eval(src.split("\nI=",1)[1].split("\ndef find")[0])
def find(sub):
    c=[t for t in pool if sub in t]; c.sort(key=lambda t:-(pool[t]['size'] or 0)); return c[0] if c else None
import time
def dl(url,path):
    for k in range(8):
        r=subprocess.run(['curl','-sL','-A','ChannelTunnelDocEdit/1.0 (non-commercial educational video; low-rate batch download)','-o',path,'-w','%{http_code}',url],capture_output=True,text=True)
        code=r.stdout.strip()
        if code=='200' and os.path.getsize(path)>10000: time.sleep(2); return True
        if code in ('404','400','403'): return False
        time.sleep(15*(k+1))
    return False
def job(args):
    kind,k,sub=args
    if glob.glob(f'assets/{k}.*'): return k,'skip',None
    t=find(sub)
    if not t: return k,'NOTFOUND',None
    o=pool[t]; url=o['url'].split('?')[0]; name=url.rsplit('/',1)[1]
    cred={'title':t,'license':o['lic'],'artist':re.sub('<[^>]+>','',html.unescape(o.get('artist') or '')).strip(),'page':'https://commons.wikimedia.org/wiki/'+urllib.parse.quote(t.replace(' ','_'))}
    ok=False
    if kind=='v':
        base=url.replace('/commons/','/commons/transcoded/',1)
        for suf in ('1080p.vp9.webm','720p.vp9.webm','1080p.webm','720p.webm'):
            if dl(f'{base}/{name}.{suf}',f'assets/{k}.part'): os.rename(f'assets/{k}.part',f'assets/{k}.webm'); ok=True; break
        if not ok and (o['size'] or 0)<400e6:
            ext=name.rsplit('.',1)[1]
            if dl(url,f'assets/{k}.part'): os.rename(f'assets/{k}.part',f'assets/{k}.{ext}'); ok=True
    else:
        ext=name.rsplit('.',1)[1].lower()
        if (o['w'] or 0)>1920 or ext in('tif','tiff'):
            thumb=url.replace('/commons/','/commons/thumb/',1)+'/'+('lossy-page1-' if ext in ('tif','tiff') else '')+'1920px-'+name+('.jpg' if ext in('tif','tiff') else '')
            if dl(thumb,f'assets/{k}.part'): ok=True; ext='jpg' if ext in('tif','tiff','jpeg') else ext
        if not ok and ext not in ('tif','tiff') and dl(url,f'assets/{k}.part'): ok=True
        if ok: os.rename(f'assets/{k}.part',f'assets/{k}.{"jpg" if ext=="jpeg" else ext}')
    return k,'OK' if ok else 'FAIL',cred
jobs=[('i',k,v) for k,v in I.items()] if 'i' in sys.argv[1] else []
jobs+=[('v',k,v) for k,v in V.items()] if 'v' in sys.argv[1] else []
creds=json.load(open('credits_all.json')) if os.path.exists('credits_all.json') else {}
with ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 3) as ex:
    for k,st,c in ex.map(job,jobs):
        print(k,st,flush=True)
        if c: creds[k]=c; json.dump(creds,open('credits_all.json','w'),indent=1)
