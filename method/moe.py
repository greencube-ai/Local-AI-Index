"""Which models are mixture-of-experts, read from each maker's own config.json (gated ones fall back to a local-file copy's tags)."""
import sys; sys.path.insert(0,'.')
import json,urllib.request,sys,concurrent.futures as cf,re
sys.stdout.reconfigure(encoding='utf-8')
ms=json.load(open('data/models_fixed.json',encoding='utf-8'))
def g(m):
    try:
        c=json.load(urllib.request.urlopen(urllib.request.Request(f"https://huggingface.co/{m['id']}/raw/main/config.json",headers={'User-Agent':'Mozilla/5.0 (data refresh)'}),timeout=40))
        s=json.dumps(c); n=[int(x) for x in re.findall(r'"(?:num_experts|num_local_experts|n_routed_experts|moe_num_experts|num_moe_experts|n_experts)": (\d+)',s)]
        return m['id'],max(n,default=0)>1 or 'moe' in s.lower()[:4000]
    except Exception as e: return m['id'],None
S=json.load(open('data/speed_all2.json',encoding='utf-8')); used={r['mk'] for r in S if r['mk']}
from names import model_key
T=[m for m in ms if model_key(m['id']) in used]; print(len(T))
with cf.ThreadPoolExecutor(6) as ex: R=dict(ex.map(g,T))
json.dump(R,open('data/moe.json','w')); print('moe',sum(v is True for v in R.values()),'dense',sum(v is False for v in R.values()),'unreadable',sum(v is None for v in R.values()),[k for k,v in R.items() if v is None][:40])
