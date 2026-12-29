"""Adds speed tests to the page data. Usage: speeds29.py IN.json OUT.json
Old rows (13 Dec) matched again against today's list + new sources. A cell already on the page changes only if its old numbers can be rebuilt exactly from the saved rows."""
import sys,os,json,re,csv,math,collections,statistics as st
IN,OUT=map(os.path.abspath,sys.argv[1:3]); H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H+'/../2026-12-13'); sys.path[:0]=[H,'.']; sys.stdout.reconfigure(encoding='utf-8'); csv.field_size_limit(10**8)
from names import device,model_key; from names2 import rig,WMEM
import hw; from match29 import find,bits4,OTHER
S=H+'/sets/'; J=lambda p:json.load(open(p,encoding='utf-8')); C=lambda p,**k:csv.DictReader(open(p,encoding='utf-8-sig',errors='replace'),**k)
def num(x):
    try: v=float(str(x).replace(',','').replace('~','').split()[0]); return v if v==v and v>0 else None
    except Exception: return None
P=J(IN); PG={m['k']:m for m in P['mod']}; DV={d['n']:d for d in P['dev']}; why=collections.Counter(); new=[]
SPEC=re.compile(r'spec|draft|mtp|eagle|dflash|dspark|medusa',re.I); BLOCK=('llm-bench.io','llmcheck','siliconscore','silicon-score','benchmarks-by-vram','discord.com','discord.gg')
def add(src,model,quant,dev,tps,engine='',url='',spec=False,cnt=1,date='',pp=None,ctx=None,key=None):
    t=num(tps)
    if not t or any(b in (str(url)+src).lower() for b in BLOCK): why['no speed / blocked source']+=1; return
    if spec: why['guesses ahead']+=1; return
    if not bits4(quant): why['not stated 4-bit']+=1; return
    k=key or find(model)
    if not k or k not in PG: why['model not on the page']+=1; MISS[str(model)]+=1; return
    n=int(num(cnt) or 1); d0=device(dev); g=rig(dev,n)
    if d0[0] and not(g and g[2]>1) and n==1: x=d0[0]
    elif g: x=g[0] if g[2]==1 else f'{g[2]}x {g[0]}'
    else: why['computer unclear']+=1; NOD[str(dev)]+=1; return
    x=hw.POOL.get(x,x)
    if x not in DV: why['computer not listed']+=1; NOD[x]+=1; return
    new.append(dict(src=src,k=k,model=str(model),quant=str(quant),device=x,tps=t,engine=str(engine),url=str(url or ''),date=str(date or '')[:10],pp=num(pp),ctx=num(ctx)))
MISS=collections.Counter(); NOD=collections.Counter()
SELF={'fastllm','basalt','tensorfold','qengine','ninfer','infernix','voltaxceed'}
# ---- sources
for r in C(S+'rigbase__rigbase-local-llm-benchmarks/builds.csv'):
    if r['status'] or r['source_checked_by_rigbase']!='yes': continue
    if re.search(r'concurren|parallel|\d+ users|aggregate|batch(?!ed prompt)',r['how_measured']+' '+r['context'],re.I) and not re.search(r'single|one user|1 user|concurrency 1\b|1 stream',r['how_measured']+r['context'],re.I): why['maybe several users']+=1; continue
    c=num(r['prefill_tokens']) or num(r['ttft_prompt_tokens']); add('RigBase',r['model'],r['quant'],r['gpus'],r['tps'],r['engine'],r['source'],bool(SPEC.search(r['spec_decode']+' '+r['quant']+' '+r['engine'])) and r['spec_decode'] not in('off','none') or bool(SPEC.search(r['engine']+r['quant'])),1,'',r['prefill_tps'],c)
for r in J(H+'/regrows.json'):
    if (r['out'] or 999)<16 or r['tps']<=0: why['answer too short']+=1; continue
    if r['repo'] is None and 'ollama' in r['engine'].lower(): why['lab batch with a huge chat window, off the card']+=1; continue      # 1 Sep 2026: Gemma 4 12B at 3.6 on a 16 GB card, Qwen3.8 27B at 0.1
    mi=r['mi'] or ''; q=mi.split('--')[-1]; g=set(x.lower() for x in OTHER.findall(mi))-set(x.lower() for x in OTHER.findall(r['mid'] or ''))
    if g: why['changed copy of the model']+=1; continue
    add('Local AI Registry',r['mid'],q,re.sub(r'-(\d+)gb$','',r['hw']),r['tps'],r['engine'],r['url'] if str(r['url']).startswith('http') and 'local-ai-registry' not in r['url'] else '',r['spec'],r['cnt'],r['date'],r['pp'],r['ctx'])
for f in ('own_measurements.csv','own_measurements_multigpu.csv'):
    for r in C(S+'LocalLLMAdvisor__local-llm-advisor-benchmarks/'+f): add('LocalLLMAdvisor',r['model'],r['quant'],r['device_raw'],r['tg_tps'],r.get('engine') or 'llama.cpp','',False,r['device_count'],r['date'],r['pp_tps'],num(r['depth']) or r['pp_n'])
for r in C(S+'khadim-hussain__llama-bench-consumer-gpus/data_measurements.csv'):
    if (num(r['concurrency']) or 1)==1: add('Khadim Hussain',r['model'],r['quant'],r['hardware'],r['tg_tps'],r['engine'],r.get('source_url',''),bool(num(r.get('n_cpu_moe'))),r['gpu_count'],r['retrieved'],r['pp_tps'],num(r['context_depth']) or r['prompt_tokens'])
for r in C(S+'redai/ranking.csv',delimiter=';'):
    t,g=num(r['tok_s']),num(r['plik_gb'])
    if not g or t*g/1792>.85: why['Ollama guessing ahead, or a small-part model']+=1; continue      # Ollama guesses ahead by itself for the newest models: above .85 of the memory limit
    add('redAi Lab',r['model'],r['kwantyzacja'],'RTX 5090',t,'Ollama','https://redai.pl/lab/modele-obslugujace-jezyk-polski-rtx-5090/',False,1,'2026-11',None,100)
for r in C(S+'john-rocky__apple-silicon-llm-bench/results_summary_device-runs.csv'):
    if r['task']=='short-chat': add('john-rocky',r['model_id'],r['quantization'],{'iPhone18,1':'iPhone 17 Pro','Mac16,9':'M4 Max','SM-S942Q':'Galaxy SM-S942Q'}.get(r['device'],'?'),r['decode_tps'],r['runtime'],'',SPEC.search(r['model_id']+r['campaign']),1,r['timestamp'],r['prefill_tps'],r['prompt_tokens'])
for r in C(S+'razruns__apple-silicon-benchmarks/summaries_latest.csv'):
    if r['test_case'] in('2K uncached','8K uncached','32K uncached','64K uncached','128K uncached') and not r['draft_model']: add('razruns',r['model_name'],r['quant'],r['chip'],r['decode_tok_s'],r['runtime'],'https://huggingface.co/datasets/razruns/apple-silicon-benchmarks',SPEC.search(r['server_flags']+r['notes']),1,r['date_local'],r['prefill_tok_s'],r['prompt_tokens'])
for r in C(S+'localllmrig__localllmrig-open-data/data_community-measurements.csv'):
    if re.search(r'Q4|4-bit|int4',r['note'],re.I) and not re.search(r'MTP|draft|specul',r['note'],re.I): add('localLLMrig',r['model_id'],'Q4',re.sub(r'\+.*|\(.*','',r['hardware']),r['tok_s'],'Ollama' if 'llama' in r['note'].lower() and 'ollama' in r['note'].lower() else 'llama.cpp' if 'llama.cpp' in r['note'].lower() else '',r['source_url'],False,1,r['published'])
for r in C(S+'dev72372672__local-llm-gpu-inference-speed-benchmarks-tokens-per-second/reports.csv'):
    if r['checked_by_hand']!='True' or r['many_requests_at_once']=='True' or not re.search(r'no draft|without|plain',r['notes'],re.I): continue
    add('Hugging Face posts',r['model'],r['quant'],r['device'],r['tokens_per_second'],r['engine'],r['thread'],False,r['device_count'] or 1,r['posted'],None,r['context_tokens'])
for r in C(S+'deivilsan__llama-cpp-rx550-4gb-gguf-benchmarks/data_throughput.csv'): add('deivilsan',r['model_repo'],r['file_or_quant'],'RX 550',r['tg_tps'],'llama.cpp',pp=r.get('pp_tps'))
print('new rows usable',len(new),dict(why)); print('sources',collections.Counter(r['src'] for r in new).most_common()); print('models not on the page',MISS.most_common(70)); print('computers left out',NOD.most_common(40))
# ---- old rows
old=[]
for s in J('data/speed_all5.json'):
    if s['flag'] or s['spec'] or not s['device'] or not bits4(s['quant']): continue
    x=hw.POOL.get(s['device'],s['device']); k=find(s['model'])
    if x in DV and k: old.append(dict(src=s['src'],k=k,model=s['model'],quant=s['quant'],device=x,tps=s['tps'],engine=s['engine'],url=s['url'] or '',date=s['date'],pp=s['pp'],ctx=s['ctx'],was=s['mk']))
have=set(); O=collections.defaultdict(list); N=collections.defaultdict(list); key=lambda r:(r['k'],r['device'],round(r['tps'],1))
for r in old: O[(r['k'],r['device'])].append(r); have.add(key(r))
dup=0
for r in new:
    if key(r) in have: dup+=1; continue
    have.add(key(r)); N[(r['k'],r['device'])].append(r)
print('already had',dup,'| new',sum(map(len,N.values())),'in',len(N),'cells')
import pagehost
from pagehost import host,eng,HOME
fx=pagehost.fix
short=lambda s:not s['ctx'] or s['ctx']<=8192; server=lambda s:bool(re.search(r'vllm|sglang|tensorrt|tgi',s['engine'],re.I))
def cell(v):
    a=[s for s in v if short(s) and not server(s)] or [s for s in v if not server(s)] or [s for s in v if short(s)] or v; t=sorted(s['tps'] for s in a); pp=[s['pp'] for s in a if s['pp']]; lg=[s['tps'] for s in v if s['ctx'] and s['ctx']>=32768]; g=collections.defaultdict(list)
    for s in v: g[(host(s),eng(s['engine']),0 if not s['ctx'] else 1 if short(s) else 2)].append(s)
    rows=[[h,e,c,len(w),round(st.median(s['tps'] for s in w),1),round(st.median([s['pp'] for s in w if s['pp']])) if any(s['pp'] for s in w) else 0,max((s['date'] for s in w if re.match(r'20\d\d',s['date'] or '')),default='')[:7],(HOME.get(h) if h in('oMLX users','GreenCube') or len(w)>3 else None) or next((s['url'] for s in w if s['url'].startswith('http')),'') or HOME.get(h,'')] for (h,e,c),w in g.items()]
    rows.sort(key=lambda r:(r[0]!='GreenCube',-r[3])); return dict(t=round(st.median(t),1),lo=round(t[int(len(t)*.1)],1),hi=round(t[min(len(t)-1,int(len(t)*.9))],1),n=len(t),p=round(st.median(pp)) if pp else 0,l=round(st.median(lg),1) if len(lg)>1 else 0,u=int(any(s['src']=='GreenCube' for s in v)),r=rows[:6]),collections.Counter(host(s) for s in v)
def twice(v):
    seen={}; out=[]
    for s in sorted(v,key=lambda s:-(bool(s['ctx'])+bool(s['pp'])+bool(s['date']))):
        u=s['url'].split('?')[0].rstrip('/'); q=(round(s['tps'],1),u)
        if u and q in seen and seen[q]!=s['src']: continue
        seen.setdefault(q,s['src']); out.append(s)
    return [s for s in out if s['tps']>=.5]
HO=collections.Counter({h[0]:h[1] for h in P['meta']['hosts']}); HU={h[0]:h[2] for h in P['meta']['hosts']}
ON13={m['k'] for m in J('data/page5.json')['mod']}
# the same filter the public data repo uses on visitors' results
sys.path.insert(0,'C:/dev/local-ai-index/scripts'); os.chdir('C:/dev/local-ai-index'); import check,test_check; from functools import lru_cache
@lru_cache(None)
def possible(i,x,t): return check.judge(test_check.ask(**{'Graphics card or chip':x,'Model file':i.split('/')[-1]+'-Q4_K_M.gguf',test_check.W:str(t)}))[0]!='fix'
FAST=0; THROWN=[]; ADDED=[]; rep=dict(new=[],grown=[],kept=0,off=[]); slow=lambda m,x,v:(not m['moe'] and DV[x]['k'] in('PC card','workstation card') and (m['par'] or 0)>=3.5 and m['g']+1<=(DV[x]['v'] or 0) and v['t']*m['g']/hw.BWS[x]<.3)
for (k,x) in sorted(set(O)|set(N)):
    m=PG[k]; o,n=twice(O[(k,x)]),[s for s in N[(k,x)] if s['tps']>=.5]; base=m['v'].get(x)
    lim=1.15*hw.BWS[x]/m['g']*(DV[x]['v'] and x in hw.CNT and hw.CNT[x][0] or 1)
    ok=lambda s:(m['moe'] or s['tps']<=lim) and possible(m['id'],x,round(s['tps'],2))
    if not base and k not in ON13 or N[(k,x)]: bad_=[s for s in (n if base or k in ON13 else o+n) if not ok(s)]; FAST+=len(bad_); THROWN+=[{**s,'why':'faster than memory allows'} for s in bad_]
    if DV[x]['k'] in('Mac','mini PC') and m['g']>({'Ultra':512,'Max':128,'Pro':64}.get(x.split()[-1],32) if DV[x]['k']=='Mac' else 128): continue
    if base:
        n=[s for s in n if ok(s)]
        if not n: continue
        c,h=cell(o) if o else (None,None)
        if not c or (c['t'],c['lo'],c['hi'],c['n'])!=(base['t'],base['lo'],base['hi'],base['n']): rep['kept']+=1; continue
        z=cell(o+n)[0]; z['u']=base['u'] or z['u']; h2=cell(n)[1]
        if slow(m,x,cell(n)[0]) : THROWN+=[{**s,'why':'app not using the card properly'} for s in n]; rep['off'].append((m['n'],x,cell(n)[0]['t'],'far under what the card allows',cell(n if base else v)[0]['n'])); continue
        
        if z['n']<base['n']: rep['kept']+=1; continue      # one home test does not replace several server tests
        rep['grown'].append((m['n'],x,base['t'],z['t'],base['n'],z['n'])); m['v'][x]=z; HO.update(h2); ADDED+=n
    else:
        v=[s for s in o+n if ok(s)]
        if o and k in ON13 and any(s['was']==k for s in o): continue     # the 13 Dec rules set this cell aside: leave it out
        if not v: continue
        z,h=cell(v)
        if slow(m,x,z): THROWN+=[{**s,'why':'app not using the card properly'} for s in v]; rep['off'].append((m['n'],x,z['t'],'far under what the card allows',cell(n if base else v)[0]['n'])); continue
        if m.get('m0') is not None and m.get('nt')==0:
            d=DV[x]; e=math.exp(d['x0']+m['m0']+m['m1']*math.log(d['b']/300)+(m['m2'] if d['k'] in('several cards','linked computers') else 0))
            if m['g']+1<=(d['v'] or 9e9) and z['n']<=4 and abs(math.log(z['t']/e))>math.log(2.75): THROWN+=[{**s,'why':'about three times away from everything else known'} for s in v]; rep['off'].append((m['n'],x,z['t'],'others point to',round(e,1))); continue
        rep['new'].append((m['n'],x,z['t'],z['n'],[r[0] for r in z['r']],bool(m.get('nt',1)))); m['v'][x]=z; HO.update(h); ADDED+=v
for h in HO: HU.setdefault(h,HOME.get(h) or next((s['url'] for s in new if host(s)==h and s['url'].startswith('http')),''))
far=[a for a in rep['off'] if 'far' in a[3]]; P['meta']['bad']+=FAST; P['meta']['aside']+=sum(t['why'].startswith('app') for t in THROWN); P['meta']['odd']+=len(rep['off'])-len(far); print('left out: too fast',FAST,'card not used',sum(a[4] for a in far),'odd',len(rep['off'])-len(far))
tot=sum(HO.values()); P['meta']['hosts']=[[h,n,HU[h]] for h,n in HO.most_common() if n>0]
print('tests',P['meta']['tests'],'->',tot); P['meta']['tests']=tot
b4=P['meta']['tested']; P['meta']['tested']=sum(bool(m['v']) for m in P['mod']); print('models with a speed',b4,'->',P['meta']['tested'],'| new cells',len(rep['new']),'| grown',len(rep['grown']),'| left as is',rep['kept'],'| set aside',len(rep['off']))
mv=[g for g in rep['grown'] if abs(math.log(g[3]/g[2]))>math.log(1.15)]; print('grown cells that moved over 15%:',len(mv)); [print('  ',g) for g in mv]
print('first speed ever:'); [print('  ',g) for g in rep['new'] if g[5]]
print('set aside:'); [print('  ',g) for g in rep['off']]
json.dump(P,open(OUT,'w',encoding='utf-8'),ensure_ascii=False,separators=(',',':')); json.dump(rep,open(OUT+'.report.json','w',encoding='utf-8'),ensure_ascii=False)

json.dump([{**a,'host':host(a),'id':PG[a['k']]['id'],'name':PG[a['k']]['n']} for a in ADDED],open(H+'/added29.json','w',encoding='utf-8'),ensure_ascii=False); print('rows added',len(ADDED)); assert len(ADDED)==tot-7864

json.dump([{**a,'host':host(a),'name':PG[a['k']]['n']} for a in THROWN],open(H+'/thrown29.json','w',encoding='utf-8'),ensure_ascii=False); print('thrown',collections.Counter(a['why'] for a in THROWN))
