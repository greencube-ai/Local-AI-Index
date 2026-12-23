"""Everything the new Index page shows, worked out from speed_all3.json + joined2.json + the raw score files."""
import json,re,sys,collections,statistics as st
sys.path.insert(0,'.'); sys.stdout.reconfigure(encoding='utf-8')
from names import model_key
import hw
for s_ in (): pass
J=json.load(open('data/joined5.json',encoding='utf-8')); S=json.load(open('data/speed_all5.json',encoding='utf-8'))
for s in S: s['device']=hw.POOL.get(s['device'],s['device']); s['kind']=hw.KIND.get(s['device'],s['kind'])
def bits(q):
    q=q.lower(); m=re.search(r'(?:i?q|int|oq|fp)(\d+)|(\d+)(?:\.\d+)?[- ]?(?:bit|bpw)',q); return float(m.group(1) or m.group(2)) if m else 4.0 if 'p4' in q else None
size=lambda m:(m['q4'][2] if m['q4'] else (m['params'] or 0)*.6)/1e9
own=lambda m:all(str(b).split(':')[-1].split('/')[0].lower()==m['id'].split('/')[0].lower() for b in (m['finetune'] or []))
BAD=re.compile(r'(?i)ltx|minimax-h3|omni|transcrib|dspark|-draft|ocr|embed|rerank|tts|audio|unquantized|-unpacked|mobile-transformers|-pt$|-base$|guard|translate|math|-vl-|voxtral|code-base|-mopd$|-vision-exp|-preview$(?<!5-preview)(?<!flash-preview)|r1-zero|-sante|-fin$|note-prev')
WANT={'tencent/Hy4','XiaomiMiMo/MiMo-V2.6-Pro-RL','mistralai/Mistral-Large-4-1T-A52B','baidu/ERNIE-5.5-Flash-Preview','MiniMaxAI/MiniMax-M3.1-Flash','inclusionAI/Ling-3.1-flash','Qwen/Qwen3.8-2.4T-A95B','ornith-ai/Ornith-1.5-397B','Amazon-FMR/Ergo-bf16','tencent/Hy4-flash','nex-agi/Nex-N2.5-Pro','moonshotai/Kimi-K2.7-Code','nvidia/NVIDIA-Nemotron-3.5-Super-VL-120B-A12B-BF16','RadixArk/DaisyRose-27B','RecursiveSI/flint'}   # scored, but nobody has published a home speed yet
WANT|={'deepseek-ai/DeepSeek-V4-Pro-0813'}|{i for i in json.load(open('data/want6.json')) if 'prev' not in i.lower() or 'Xing' in i}
M={k:m for k,m in J.items() if m['id'] in WANT or .2<size(m)<=1700 and own(m) and not BAD.search(m['id'])}
good=[s for s in S if not s['flag'] and not s['spec'] and s['mk'] in M]
four=[s for s in good if bits(s['quant'])==4]
print('rows on listed models',len(good),'at 4-bit',len(four))
if __name__=='__main__':
    n=collections.Counter(s['mk'] for s in four); org=collections.Counter(M[k]['id'].split('/')[0] for k in M if n[k] or any(q.startswith(('arena','euro')) for q in M[k]['quality']))
    print(len(org),org.most_common(40))
    print(len([k for k in M if n[k]]),'with 4-bit speed'); print([(M[k]['id'],round(size(M[k]),1),n[k]) for k in sorted(M,key=lambda k:-n[k])[:130] if n[k]])
    d=collections.defaultdict(set); [d[(s['kind'],s['device'])].add(s['mk']) for s in four]
    print([(k[1],len(v)) for k,v in sorted(d.items(),key=lambda t:-len(t[1])) if len(v)>2])

# ---------- build ----------
import csv
from urllib.parse import urlparse
BAD2=re.compile(r'(?i)heretic|uncensored|abliterat|blend|qwythos|starling|derestricted|-reap-|jablit|lilicorr|zephyr|steam|agnes|swift1')
M={k:m for k,m in M.items() if not BAD2.search(m['id'])}
MAKER={'Qwen':'Alibaba','google':'Google','mistralai':'Mistral','ibm-granite':'IBM','allenai':'Ai2','LiquidAI':'Liquid AI','microsoft':'Microsoft','nvidia':'NVIDIA','deepseek-ai':'DeepSeek','meta-llama':'Meta','meta-models':'Meta','CohereLabs':'Cohere','ornith-ai':'Ornith AI','openbmb':'OpenBMB','zai-org':'Z.ai','HuggingFaceTB':'Hugging Face','tencent':'Tencent','tiiuae':'TII','arcee-ai':'Arcee AI','01-ai':'01.AI','swiss-ai':'Swiss AI','RekaAI':'Reka','nex-agi':'Nex AGI','inclusionAI':'Ant Group','utter-project':'EuroLLM','thinkingmachines':'Thinking Machines','openai':'OpenAI','RecursiveSI':'Recursive','Amazon-FMR':'Amazon','RadixArk':'RadixArk','poolside':'Poolside','moonshotai':'Moonshot AI','LGAI-EXAONE':'LG','mistral-community':'Mistral','v2ray':'Mistral','MiniMaxAI':'MiniMax','XiaomiMiMo':'Xiaomi','stepfun-ai':'StepFun','meituan-longcat':'Meituan','reflection':'Reflection','baidu':'Baidu','xai-org':'xAI','Aleph-Alpha':'Aleph Alpha','IFM':'MBZUAI','Nanbeige':'Nanbeige','upstage':'Upstage','skt':'SK Telecom','XingChen-AGI':'XingChen','sarvamai':'Sarvam','internlm':'Shanghai AI Lab','InternScience':'Shanghai AI Lab','sensenova':'SenseTime','jdopensource':'JD','IQuestLab':'IQuest','KRAFTON':'Krafton','Motif-Technologies':'Motif','maxwell-model':'Maxwell','naver-hyperclovax':'Naver','dots-studio':'dots'}
def nm(i):
    n=i.split('/')[-1]
    for _ in range(3): n=re.sub(r'(?i)[-_](it|instruct|hf|bf16|chat|qat|q4_0)$','',n)
    n=re.sub(r'(?i)-(instruct)(?=-)','',n); n=re.sub(r'^(NVIDIA|Meta)-(?=Nemotron|Llama)','',n); n=re.sub(r'-(2[456]\d\d)$',r' (\1)',n)
    n=re.sub(r'-(RL)$','',n); n=re.sub(r'-17B-(16E|128E)$','',n); n=re.sub(r'(816B)-A42B$',r'\1',n); n=re.sub(r'-(0731|0813|0905|0324|1017)$',r' (\1)',n)
    n=n.replace('-',' ').replace('_','.'); n=re.sub(r'(?<=\d )flash$|(?<=Hy4 )flash$','Flash',n); n=re.sub(r' 1T A52B$','',n)
    n=re.sub(r'(?i)^gpt oss','gpt-oss',n); n=re.sub(r'(?i)(\d)b\b',r'\1B',n); n=re.sub(r'\b(gemma|granite|phi|aya|expanse|flint)\b',lambda m:m.group(0).title(),n)
    return re.sub(r'^internlm','InternLM',re.sub(r'\bh (small|tiny|micro)\b',r'H \1',n.replace('0414','(0414)').replace('OLMo 2 0425 1B','OLMo 2 1B').replace('OLMo 2 0325 32B','OLMo 2 32B').replace('MoVA ','').replace('K EXAONE','K-EXAONE')))
def host(s):
    if s['src']=='GreenCube': return 'GreenCube'
    h=urlparse(s['url'] or '').netloc.replace('www.','')
    if h=='github.com':
        p=s['url'].split('/')[3:5]; return {'ggml-org':'llama.cpp community tests'}.get(p[0],'GitHub: '+'/'.join(p))
    return {'omlx.ai':'oMLX users','localscore.ai':'LocalScore','llm-speed.com':'llm-speed','hardware-corner.net':'Hardware Corner','llmcheck.net':'LLMCheck','reddit.com':'Reddit posts','x.com':'Posts on X','dev.to':'DEV posts','huggingface.co':'Hugging Face posts','kextcache.com':'Kextcache','':re.sub(r' \((maker|others, origin not named)\)','',s['src'])}.get(h,h)
HOME={'oMLX users':'https://omlx.ai/benchmarks','LocalScore':'https://www.localscore.ai','Local AI Registry':'https://github.com/0xSero/local-ai-registry','LocalLLMAdvisor':'https://huggingface.co/datasets/LocalLLMAdvisor/local-llm-advisor-benchmarks','Khadim Hussain':'https://huggingface.co/datasets/khadim-hussain/llama-bench-consumer-gpus','Khadim':'https://khadim.tech/llm-benchmarks/data','Nitish Goud':'https://huggingface.co/datasets/Nitish-Goud/local-llm-8gb-vram-benchmark','john-rocky':'https://github.com/john-rocky/apple-silicon-llm-bench','Elvatis':'https://huggingface.co/datasets/elvatis-com/rtx-2080-ti-llm-speeds','iBlessi':'https://huggingface.co/datasets/iBlessi/rtx-5080-llm-throughput','LewisAIStudio':'https://huggingface.co/datasets/LewisAIStudio/cpu-only-ollama-speed','deivilsan':'https://huggingface.co/datasets/deivilsan/llama-cpp-rx550-4gb-gguf-benchmarks','tahircengiz':'https://huggingface.co/datasets/tahircengiz/strix-halo-llm-benchmarks','GEEKOM':'https://huggingface.co/datasets/geekom-ai/a9-mega-local-llm-benchmarks','Hardware Corner':'https://www.hardware-corner.net/gpu-llm-benchmarks/','llama.cpp community tests':'https://github.com/ggml-org/llama.cpp/discussions/15013','llm-speed':'https://llm-speed.com','Kextcache':'https://kextcache.com/local-llm-benchmarks/'}
def eng(e):
    e=str(e).lower()
    for a,b in (('omlx','oMLX'),('ollama','Ollama'),('lm studio','LM Studio'),('llamafile','llamafile'),('llama','llama.cpp'),('mlx','MLX'),('exl','ExLlama'),('vllm','vLLM, server software'),('sglang','SGLang, server software'),('litert','LiteRT'),('greencube','GreenCube')):
        if a in e: return b
    return e.split(' ')[0].title() if e and e!='nan' else 'app not stated'
VR=hw.MEM
GRP={'PC card':'Desktop graphics cards','laptop':'Laptop graphics cards','Mac':'Macs','mini PC':'Mini PCs with big memory','several cards':'Several cards in one PC','linked computers':'Computers linked together','workstation card':'Workstation and server cards','built-in graphics':'No separate graphics card','no graphics card':'No separate graphics card','phone':'Phones'}
MEMOVER={'Qwen/Qwen4-35B-A3B':(23,'The download is 35 GB, but part of it is a lookup table that stays on the disk. Unsloth lists 21 to 25 GB of memory at 4-bit.')}
if __name__=='__main__':
    four=[s for s in S if not s['flag'] and not s['spec'] and s['mk'] in M and bits(s['quant'])==4]
    # the same result collected by two lists: same model, computer, speed and web page. Keep the copy that says most
    seen={}; 
    for s in sorted(four,key=lambda s:-(bool(s['ctx'])+bool(s['pp'])+bool(s['date']))):
        u=(s['url'] or '').split('?')[0].rstrip('/'); seen.setdefault((s['mk'],s['device'],round(s['tps'],1),u),[]).append(s)
    twice=set()
    for k,v in seen.items():
        if k[3]: twice|={id(s) for s in v[1:] if s['src']!=v[0]['src']}
    print('counted twice, removed:',len(twice)); four=[s for s in four if id(s) not in twice]
    # rule 3: under half a token a second the model was running from the disk because it didn't fit in memory: not a speed of the computer
    TOPM={'Mac':lambda n:512 if 'Ultra' in n and n[7] in '35' else 192 if 'Ultra' in n else 128 if 'Max' in n else 64 if 'Pro' in n else 32,'mini PC':lambda n:192 if '495' in n else 128}; disk=lambda s:s['tps']<.5 or s['kind'] in TOPM and size(M[s['mk']])>TOPM[s['kind']](s['device'])
    swap=[s for s in four if disk(s)]; four=[s for s in four if not disk(s)]; print('set aside, ran from the disk:',len(swap))
    short=lambda s:not s['ctx'] or s['ctx']<=8192
    # rule 1: an app that reaches under 30% of what a graphics card's memory allows (dense models, 3.5B up, fully on the card) is not using that card properly: set its results there aside
    BW=hw.BWS; MOE=json.load(open('data/moe.json',encoding='utf-8')); ef=collections.defaultdict(list)
    for s in four:
        m=M[s['mk']]; sz=m['params']/2/1e9
        if s['kind'] in('PC card','workstation card') and s['device'] in BW and m['params']>=3.5e9 and short(s) and MOE.get(m['id']) is not True and not re.search(r'(?i)a\d+(\.\d+)?b|gpt-?oss|moe|flash|mixtral|e[24]b',m['id']) and sz*1.15+1<=VR.get(s['device'],0): ef[(host(s),s['device'])].append(s['tps']*sz/BW[s['device']])
    SLOW={k for k,v in ef.items() if st.median(v)<.3}; aside=[s for s in four if (host(s),s['device']) in SLOW]; four=[s for s in four if (host(s),s['device']) not in SLOW]
    print('set aside, card not used properly:',len(aside),sorted(SLOW))
    server=lambda s:bool(re.search(r'vllm|sglang|tensorrt|tgi',s['engine'],re.I))   # rule 2: server software counts only when no home app was tested
    by=collections.defaultdict(list); [by[(s['mk'],s['device'])].append(s) for s in four]
    tests={'chat':'arena_overall','code':'arena_coding','es':'arena_spanish','de':'arena_german','fr':'arena_french','eu':'euroeval_european'}
    import pandas as pd
    from names import resolver
    f=resolver({k:(m['id'],m['params']) for k,m in J.items()}); q=collections.defaultdict(dict)
    d=pd.read_parquet('data/raw/arena_text.parquet'); pub=str(d['leaderboard_publish_date'].max())[:10] if 'leaderboard_publish_date' in d else ''
    print('arena published',pub,list(d.columns))
    for t,c in tests.items():
        if c.startswith('arena'):
            cat=c.split('_')[1]
            for x in d[d.category==cat].itertuples():
                k=f(x.model_name)
                if k in M: q[t][k]=max(q[t].get(k,0),x.rating)
        else:
            for x in list(csv.reader(open('data/raw/euroeval/european.csv',encoding='utf-8')))[2:]:
                k=f(re.sub('<[^>]+>','',x[1])); v=re.match(r'[\d.]+',x[2])
                if k in M and v: q[t][k]=min(q[t].get(k,99),float(v.group(0)))
    rank={t:{k:i+1 for i,k in enumerate(sorted(v,key=lambda k:v[k]*(1 if t=='eu' else -1)))} for t,v in q.items()}
    vec={k:st.median(m['quality']['vectara']) for k,m in J.items() if 'vectara' in m['quality']}
    devs=collections.defaultdict(set); kind={}
    for s in four: devs[s['device']].add(s['mk']); kind[s['device']]=s['kind']
    kind.update(hw.KIND)
    useD=list(hw.KIND)
    print('computers with results we do not list:',sorted([(len(v),x,kind[x]) for x,v in devs.items() if x not in hw.KIND],reverse=True)[:40])
    speed={}
    for (k,x),v in by.items():
        if x not in useD: continue
        a=[s for s in v if short(s) and not server(s)] or [s for s in v if not server(s)] or [s for s in v if short(s)] or v; t=sorted(s['tps'] for s in a); pp=[s['pp'] for s in a if s['pp'] and s['pp']>0]; lg=[s['tps'] for s in v if s['ctx'] and s['ctx']>=32768]
        g=collections.defaultdict(list)
        for s in v: g[(host(s),eng(s['engine']),0 if not s['ctx'] else 1 if short(s) else 2)].append(s)
        rows=[[h,e,c,len(w),round(st.median(s['tps'] for s in w),1),round(st.median([s['pp'] for s in w if s['pp']]) ) if any(s['pp'] for s in w) else 0,max((s['date'] for s in w if re.match(r'20\d\d',s['date'] or '')),default='')[:7],(HOME.get(h) if h in ('oMLX users','GreenCube') or len(w)>3 else None) or next((s['url'] for s in w if s['url'].startswith('http')),'') or HOME.get(h,'')] for (h,e,c),w in g.items()]
        rows.sort(key=lambda r:(r[0]!='GreenCube',-r[3]))
        lo,hi=(t[int(len(t)*.1)],t[min(len(t)-1,int(len(t)*.9))])
        speed.setdefault(k,{})[x]=dict(t=round(st.median(t),1),lo=round(lo,1),hi=round(hi,1),n=len(t),p=round(st.median(pp)) if pp else 0,l=round(st.median(lg),1) if len(lg)>1 else 0,u=int(any(s['src']=='GreenCube' for s in v)),r=rows[:6])
    keys=[k for k in M if k in speed or M[k]['id'] in WANT or any(k in q[t] for t in ('chat','eu'))]
    out=[]
    for k in keys:
        m=M[k]; o=MEMOVER.get(m['id']); a=re.search(r'(\d+(?:\.\d+)?)B-A(\d+(?:\.\d+)?)B',m['id'],re.I)
        out.append(dict(k=k,id=m['id'],n=nm(m['id']),m=MAKER.get(m['id'].split('/')[0],m['id'].split('/')[0]),d=m['created'][:7],dl=round(size(m),1),g=o[0] if o else round(size(m),1),note=o[1] if o else '',est=0 if m['q4'] else 1,lic=str(m['licence'] or ''),moe=int(MOE.get(m['id']) is True or bool(a) or 'gpt-oss' in m['id'] or '-1T-' in m['id'] or (m['params'] or 0)>1e11 and not re.search(r'(?i)mistral-?(medium|large)|llama-?3.*405b|command-a-(0|r)|c4ai|devstral',m['id'])),par=round((m['params'] or (1e12 if '-1T-' in m['id'] else 0))/1e9,1),pop=round(m['gguf_downloads']/1e3),q={t:rank[t][k] for t in tests if k in rank[t]},s={t:round(q[t][k],2 if t=='eu' else 0) for t in tests if k in q[t]},h=round(vec[k],1) if k in vec else None,v=speed.get(k,{})))
    D=[dict(n=x,g=GRP[kind[x]],k=kind[x],v=VR.get(x,0),c=len(devs[x]),b=hw.BWS[x]) for x in useD]
    used=[s for s in four if s['device'] in useD]; hs=collections.Counter(host(s) for s in used)
    meta=dict(aside=len(aside),swap=len(swap),tests=len(used),models=len(out),tested=len([1 for o in out if o['v']]),devices=len(D),nq={t:len(v) for t,v in rank.items()},hosts=[(h,n,HOME.get(h) or next((s['url'] for s in used if host(s)==h and s['url'].startswith('http')),'')) for h,n in hs.most_common()],arena=pub)
    json.dump(dict(meta=meta,dev=D,mod=out),open('data/page5a.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
    import os; print(os.path.getsize('data/page5a.json')); print(meta); print([x for x in devs if kind[x]=='PC card' and x in useD and x not in VR],[x['n'] for x in D if x['k']=='laptop' and not x['v']])
    for dv in ('RTX 3060','Apple M4 Pro'):
        print('\n==',dv)
        for o in sorted([o for o in out if dv in o['v']],key=lambda o:o['q'].get('chat',999)): z=o['v'][dv]; print(f"{o['n']:38}{o['m']:12}{o['g']:5} chat#{o['q'].get('chat')} code#{o['q'].get('code')} es#{o['q'].get('es')} eu#{o['q'].get('eu')} | {z['t']} ({z['lo']}-{z['hi']}) n{z['n']} pp{z['p']} long{z['l']} us{z['u']} {z['r'][:3]}")
    print('\ntop chat',[(o['n'],o['q']['chat'],o['s']['chat'],o['g']) for o in sorted(out,key=lambda o:o['q'].get('chat',999))[:25]])
