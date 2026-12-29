"""Names -> the 697 models on the page. Exact names only, plus the old careful near-name rules; extra spellings listed by hand."""
import json,re,sys,os
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H+'/../2026-12-13')
from names import model_key,resolver
PG=json.load(open(H+'/page.697.json',encoding='utf-8'))['mod']; KN={}
for m in PG: KN.setdefault(model_key(m['id']),(m['id'],(m['par'] or 0)*1e9)); 
K2={model_key(m['id']):m['k'] for m in PG}; NK={model_key(m['n']):m['k'] for m in PG}; r_=resolver(KN)
OTHER=re.compile(r'(?i)heretic|uncensored|abliterat|derestrict|-reap|draft|dflash|eagle|distill|merge|finetun|lora|opus|fable|-base\b|coder390|efficientthink|swift|thinkingcap')
HAND={'flint40ba2.5b':'flint','cascade330ba3b':'nemotroncascade330ba3b'}
def find(n):
    n=str(n); o=find1(n)
    if o: return o
    if model_key(n) in HAND and any(m['k']==HAND[model_key(n)] for m in PG): return HAND[model_key(n)]
    d=re.sub(r'(?<=\d)-(?=\d(?:-|$|\d?b))','.',n)
    return find1(d) if d!=n else None
def find1(n):
    k=r_(n); i=KN[k][0] if k else ''
    if not k and model_key(n) in NK: k=None; o=NK[model_key(n)]; i=next(m['id'] for m in PG if m['k']==o)
    else: o=K2.get(k)
    if o and {x.lower() for x in OTHER.findall(n)}-{x.lower() for x in OTHER.findall(i)}: return None
    return o
def bits4(q):
    q=str(q).lower(); m=re.search(r'(?:i?q|int|oq|fp)(\d+)|(\d+)(?:\.\d+)?[- ]?(?:bit|bpw)',q); return (float(m.group(1) or m.group(2)) if m else 4.0 if 'p4' in q else None)==4
