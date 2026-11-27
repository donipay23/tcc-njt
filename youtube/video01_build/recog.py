import os, json
from pocketsphinx import Decoder, get_model_path
mp=os.path.join(get_model_path(),'en-us')
d=Decoder(hmm=os.path.join(mp,'en-us'), lm=os.path.join(mp,'en-us.lm.bin'), dict=os.path.join(mp,'cmudict-en-us.dict'), loglevel='ERROR')
raw=open('vo16k.raw','rb').read()
sil=[tuple(map(float,l.split()[:2])) for l in open('silences.txt')]
# cut points at silence middles, chunks ~<=25s
cuts=[0.0]; 
for s,e in sil:
    m=(s+e)/2
    if m-cuts[-1]>8: cuts.append(m)
cuts.append(len(raw)/32000)
out=[]
for a,b in zip(cuts,cuts[1:]):
    seg=raw[int(a*16000)*2:int(b*16000)*2]
    d.start_utt(); d.process_raw(seg,full_utt=True); d.end_utt()
    for s in d.seg():
        if s.word.startswith('<') or s.word.startswith('[') or s.word=='(NULL)': continue
        out.append((s.word.split('(')[0], a+s.start_frame/100, a+s.end_frame/100))
json.dump(out,open('recog.json','w'))
print(len(out)); print(' '.join(w for w,_,_ in out[:60]))
