import json, glob, os, re, time, urllib.request, urllib.parse, subprocess, html
UA={'User-Agent':'DocVideoBot/1.0 (educational video edit)'}
pool={}
for f in glob.glob('search_*.json'):
    for k,v in json.load(open(f)).items():
        for o in v: pool[o['title']]=o
V={'shuttleA':'Navette Le Shuttle (A)','shuttleB':'Navette Le Shuttle (B)','shuttleC':'Navette Le Shuttle (C)','shuttleD':'Navette Le Shuttle (D)','shuttleE':'Navette Le Shuttle (E)',
'es_speed1':'Eurostar train speeding out Bruxelles','es_speed2':'Eurostar train speeding towards Liege 175756','es_eve':'Eurostar near Eve','es_comfort':'Eurostar, comfort class, towards Rotterdam','es_cafe':'Eurostar café at full speed','es_timelapse':'London to France Eurostar Time Lapse',
'tbm_model':'Hallandsåsen TBM model','tbm_launch':'Launching of the Metro Manila Subway Project','tbm_camp':'Camp Aguinaldo Station Tunnel Boring Machine',
'container':'File:Container ship.webm','telmo':'Cargo ship Telmo','ferry_calais':'Pride of Canterbury (ship, 1991) video in Calais (1)','storm':'Storm on the Black Sea',
'waves1':'File:Ocean surface waves.ogv','waves3':'Ocean surface waves 03','waves5':'Ocean surface waves 05','waves8':'Ocean surface waves 08','fog_ferry':'Fähre Værøy',
'seafloor':'OceanGate Titan submersible ocean floor footage.webm','mons':'Møns Klint lub 2025-07-12 mov03','drip':'hoop house v 01','conveyor':'Coal transportation with conveyor belt',
'rockdrill':'The Story of Rock Drilling','gnss':'Global Navigation Satellite System (GNSS) Satellite Fleet','iss':'Sunrise To Sunset Aboard The ISS','tbm_wheel':'Inhijsen graafwiel tunnelboormachine','tbm_saigon':'Robot khổng lồ thi công nhà ga ngầm','karawanken':'Karawankentunnel','blackwall':'Blackwall Tunnel South 2 North'}
I={'modis':'Strait of Dover MODIS','modis2':'The English Channel (MODIS 2019-02-19)','iss_eng':'ISS039-E-14068','cliffs_ferry':'White Cliffs of Dover from Ferry','cliffs_kent':'White Cliffs of Dover, Kent','cliffs4':'Dover White Cliffs 4','cliffs9':'Dover White Cliffs 9',
'blancnez':'Cap Blanc-Nez vu du Mont','napoleon':'Bonaparte premier Consul Gérard Chantilly','wolseley':'File:Garnet Wolseley.jpg','thatcher':'Margaret Thatcher (1983)','mitterrand':'President François Mitterrand in 1983',
'trafalgar':'Turner, The Battle of Trafalgar (1822)','shakes1849':'Shakespeare Cliff, Dover, 1849','beaumont':'Beaumont-tunnelbohrmaschine','dover1882a':'view from the Admiral','dover1882b':'view showing where th','breakfast1882':'Chanel tunnel breakfast reception, 1882',
'site1991':'Site of the Channel Tunnel Construction in May 1991','exhibit1989':'Entrance to Channel Tunnel Exhibition, 1989','tbm_exhibit':'Folkestone 1992, a Tunnel Borin','contractor_train':"Contractor's train at Channel Tunnel Exhibition",
'memorial':'Channel Tunnel workers memorial','samphire':'Samphire Hoe - 2014 - geograph.org.uk - 4216694','samphire2':'Samphire Hoe country park 01','service_mid':'Channel Tunnel service road midpoint','portal_coq':'Eurotunnel Class 9705 - Sortie Tunnel sous la Manche à Coquelles.',
'tgv_portal':'TGV TMST 3011-2','terminal_hill':'Channel Tunnel terminal from Cheriton Hill - geograph','shuttle_photo':'File:Eurotunnel Shuttle.jpg','terminal_construct':'Channel Tunnel terminal under construction','shakes_modern':'Dover, Shakespeare Cliff - geograph.org.uk - 2598409',
'dover_castle':'Dover Castle, May 2019','along1990':'Along shore from Dover to Shakespeare Cliff, 1990'}
def find(sub):
    c=[t for t in pool if sub in t]
    c.sort(key=lambda t:-(pool[t]['size'] or 0)) 
    return c[0] if c else None
def api(params):
    for k in range(6):
        try:
            time.sleep(1.5)
            return json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params),headers=UA),timeout=60))
        except Exception as e:
            time.sleep(8*(k+1))
def dl(url,path):
    r=subprocess.run(['curl','-sfL','-A',UA['User-Agent'],'--retry','4','--retry-delay','5','-o',path,url]); return r.returncode==0 and os.path.getsize(path)>10000
os.makedirs('assets',exist_ok=True)
credits=json.load(open('credits.json')) if os.path.exists('credits.json') else {}
for kind,D in (('v',V),('i',I)):
    for k,sub in D.items():
        if any(glob.glob(f'assets/{k}.*')): continue
        t=find(sub)
        if not t: print('NOTFOUND',k,sub); continue
        o=pool[t]; url=o['url'].split('?')[0]
        meta=api({'action':'query','format':'json','titles':t,'prop':'imageinfo','iiprop':'url|extmetadata','iiurlwidth':3200,'iiextmetadatafilter':'LicenseShortName|Artist|Credit'})
        if not meta: print('META FAIL',k); continue
        ii=list(meta['query']['pages'].values())[0]['imageinfo'][0]; m=ii.get('extmetadata',{})
        artist=re.sub('<[^>]+>','',html.unescape(m.get('Artist',{}).get('value',''))).strip()
        credits[k]={'title':t,'page':ii.get('descriptionurl'),'license':m.get('LicenseShortName',{}).get('value'),'artist':artist}
        ok=False
        if kind=='v':
            base=url.replace('/commons/','/commons/transcoded/',1); name=url.rsplit('/',1)[1]
            for suf in ('1080p.vp9.webm','720p.vp9.webm','1080p.webm','720p.webm'):
                if dl(f'{base}/{name}.{suf}',f'assets/{k}.webm'): ok=True; break
            if not ok and (o['size'] or 0)<400e6: ok=dl(url,f'assets/{k}.'+name.rsplit('.',1)[1])
        else:
            tu=(ii.get('thumburl') or url).split('?')[0]
            ext=tu.rsplit('.',1)[1].lower(); ext='jpg' if ext in('jpeg','tif','tiff') else ext
            ok=dl(tu,f'assets/{k}.{ext}')
        print(k, 'OK' if ok else 'FAIL', t[:60], credits[k]['license'], flush=True)
        json.dump(credits,open('credits.json','w'),indent=1)
