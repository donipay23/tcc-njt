import json, re, difflib
rec=json.load(open('recog2.json'))
txt=open('script2.txt').read()
rep={'1st':'first','1990':'nineteen ninety','1802':'eighteen oh two','1880s':'eighteen eighties','1970s':'nineteen seventies','1975':'nineteen seventy five','1980s':'nineteen eighties','1986':'nineteen eighty six','François':'francois','1991':'nineteen ninety one','1994':'nineteen ninety four','1996':'nineteen ninety six','6th':'sixth'}
paras=[p.strip() for p in txt.split('\n') if p.strip()]
# sentences
sents=[]; words=[]
chap=0
for p in paras:
    if p=='---': chap+=1; continue
    for s in re.split(r'(?<=[.?!])\s+(?=[A-Z])|(?<=\.\.\.)\s+', p):
        if not s.strip(): continue
        si=len(sents); sents.append({'text':s,'chap':chap})
        t=s
        for k,v in rep.items(): t=t.replace(k,v)
        for w in re.findall(r"[a-z']+", t.lower().replace('-',' ')):
            words.append((w,si))
A=[w for w,_ in words]; B=[w for w,_,_ in rec]
sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
t=[None]*len(A)
for a,b,n in sm.get_matching_blocks():
    for i in range(n): t[a+i]=(rec[b+i][1],rec[b+i][2])
print('matched',sum(x is not None for x in t),'/',len(A))
# interpolate
idx=[i for i,x in enumerate(t) if x]
import bisect
for i in range(len(A)):
    if t[i] is None:
        j=bisect.bisect(idx,i); lo=idx[j-1] if j>0 else None; hi=idx[j] if j<len(idx) else None
        if lo is None: t[i]=(0,0)
        elif hi is None: t[i]=(t[lo][1],t[lo][1])
        else:
            f=(i-lo)/(hi-lo); s=t[lo][1]+(t[hi][0]-t[lo][1])*f; t[i]=(s,s)
for si,s in enumerate(sents):
    ws=[t[i] for i,(w,k) in enumerate(words) if k==si]
    s['start']=round(ws[0][0],2); s['end']=round(ws[-1][1],2)
json.dump(sents,open('sents2.json','w'),indent=0)
for i,s in enumerate(sents): print(i,s['chap'],s['start'],s['end'],s['text'][:60])
