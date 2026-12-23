"""page5a.json -> page5.json: the score, worked-out speeds as small numbers for the browser, big models on big machines, app comparison, our own tests."""
import json, math, re, collections, statistics as st, sys, runpy
import numpy as np, pandas as pd
from scores5 import *
import scores5 as SC, pcs5, hw
from pagedata5 import bits, eng, host, HOME
R_ = lambda x, y: float(np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1]); Dv = {d['n']: d for d in P['dev']}; js = lambda p: json.load(open(p, encoding='utf-8'))
# ---- score
_, pct, real, sc, er = result(); SK = ['sci', 'math', 'know', 'cod', 'tool', 'inst']; rank_ok = []
for k, m in L.items():
    m['ns'] = 0; m['q'].pop('all', None)
    if k not in mi: continue
    i = mi[k]; ts, out = sources(k); m['s']['all'] = round(sc[i], 1); m['se'] = round(float(er[i]), 1); m['ns'] = len(ts); m['no'] = len(out); m['tn'] = sorted({FAM[t][1].replace(', maker’s number', '*').replace(', other testers', '') for t in ts if t not in ('swev', 'ifbench')} | {FAM[t][1] + ('' if k in XOUT[t] else '*') for t in ts if t in ('swev', 'ifbench')})
    m['t'] = [round(float(p)) for p in pct[i]]; m['tr'] = [int(r) for r in real[i]]
    if len(out) >= 2: rank_ok.append(k)
    else: m['early'] = 1 if out else 2          # 1: one outside test only. 2: only the maker's own numbers
rank_ok.sort(key=lambda k: -sc[mi[k]]); P['meta']['nq']['all'] = len(rank_ok)
for n, k in enumerate(rank_ok): L[k]['q']['all'] = n + 1
for j, u in enumerate(SK):
    o = sorted(rank_ok, key=lambda k: -pct[mi[k], j]); P['meta']['nq'][u] = len(o)
    for n, k in enumerate(o): L[k]['q'][u] = n + 1
vc = [k for k in rank_ok if k in VOTES['arena']]; e = whole_check(); ab = sorted(abs(x) for x, _ in e)
P['meta'].update(scored=sum('all' in m['s'] for m in P['mod']), solid=len(rank_ok), agree=round(R_([sc[mi[k]] for k in vc], [VOTES['arena'][k] for k in vc]), 2), nagree=len(vc), serr=round(float(np.median([er[mi[k]] for k in rank_ok]))), hid50=round(float(np.median(ab)), 1), hid80=round(float(np.quantile(ab, .8)), 1), nhid=len(e), basket=[[b[1], b[2], int(sum(real[mi[k], j] for k in rank_ok))] for j, b in enumerate(BASKET)])
hs = [m for m in P['mod'] if m['h'] is not None]; P['meta']['nq']['fact'] = len(hs)
for m in hs: m['q']['fact'] = 1 + sum(z['h'] < m['h'] for z in hs)
TASK = {r['id']: r.get('task') or '' for r in js('data/models5.json')}
for m in P['mod']: m['see'] = int(TASK.get(m['id'], '') in ('image-text-to-text', 'any-to-any'))
# ---- worked-out speeds. First set aside results three times away from what the same model and computer do elsewhere (few tests only)
pr = pcs5.pairs; odd = []; HO = {h: [n, u] for h, n, u in P['meta']['hosts']}
def gone(m, x):
    for r in m['v'].pop(x)['r']: HO[r[0]][0] -= r[3]
for _ in range(2):
    f, be, M_, D_, nf, nk = pcs5.solve(pr); bad = {(p[0], p[1]) for p in pr if abs(f(p[4], p[1]) - p[2]) > math.log(2.75) and p[3] <= 4}; odd += [(L[k]['n'], x, L[k]['v'][x]['t'], round(math.exp(f(L[k], x)), 1), L[k]['v'][x]['n']) for k, x in bad]; pr = [p for p in pr if (p[0], p[1]) not in bad]
    for k, x in bad: gone(L[k], x)
# a speed the memory cannot deliver: a whole model has to be read once for every token
for m in P['mod']:
    for x in list(m['v']):
        if not m['moe'] and m['v'][x]['t'] > 1.15 * hw.BWS[x] / m['g'] and x not in hw.CNT: odd.append((m['n'], x, m['v'][x]['t'], 'over the limit', round(hw.BWS[x] / m['g'], 1))); gone(m, x)
pr = [p for p in pr if p[1] in L[p[0]]['v']]; f, be, M_, D_, nf, nk = pcs5.solve(pr); P['meta']['odd'] = len(odd); print('set aside as odd', len(odd), *odd, sep='\n  ')
idx = list(range(len(pr))); np.random.default_rng(1).shuffle(idx); ee = []
for fo in [idx[i::10] for i in range(10)]:
    s_ = set(fo); g_ = pcs5.solve([p for i, p in enumerate(pr) if i not in s_])[0]; ee += [abs(g_(pr[i][4], pr[i][1]) - pr[i][2]) for i in fo]
P['meta']['e50'], P['meta']['e80'] = [round(100 * (math.exp(sorted(ee)[int(len(ee) * q)]) - 1)) for q in (.5, .8)]; print('hidden pairs', len(ee), 'half within', P['meta']['e50'], '80%', P['meta']['e80'])
names = ['one'] + pcs5.KS[1:] + ['lb', 'lg', 'moe', 'moelg', 'sm', 'smlb', 'multi']; B_ = dict(zip(names, be[:nf])); timed = {p[0] for p in pr}; nm_ = collections.Counter(p[1] for p in pr)
for x, d in Dv.items(): d['x0'] = round(float(B_['one'] + B_.get(d['k'], 0) + be[nf + nk + D_[x]] + B_['lb'] * pcs5.LB(x)), 3); d['nt'] = nm_[x]
for m in P['mod']:
    g = m['g']; m['m0'] = round(float(B_['lg'] * math.log(g / 5) + m['moe'] * (B_['moe'] + B_['moelg'] * math.log(g / 5)) + B_['sm'] * min(0, math.log(g / 2)) + (be[nf + M_[m['k']]] if m['k'] in M_ else 0)), 3); m['m1'] = round(float(B_['smlb'] * min(0, math.log(g / 2))), 3); m['m2'] = round(float(B_['multi'] * math.log(g / 30)), 3); m['nt'] = int(m['k'] not in timed)
    for x, d in list(Dv.items())[::17]: w = d['x0'] + m['m0'] + m['m1'] * pcs5.LB(x) + (m['m2'] if d['k'] in ('several cards', 'linked computers') else 0); assert abs(w - f(m, x)) < .01, (m['n'], x, w, f(m, x))
# ---- too big for the card: part of it sits in RAM
import spill5
SR = spill5.rows(P); sh = spill5.fit(SR); sk_ = {r[0] for r in SR}; e_ = []
for c in {r[1] for r in SR}: h_ = spill5.fit([r for r in SR if r[1] != c]); e_ += [abs(h_(r[0], r[4]) - r[2]) for r in SR if r[1] == c]
P['meta']['s50'], P['meta']['s80'] = [round(100 * (math.exp(float(np.quantile(e_, q))) - 1)) for q in (.5, .8)]; print('spills', len(SR), 'card never seen: half within', P['meta']['s50'], '80%', P['meta']['s80'])
for m in P['mod']:
    if m['k'] in sk_: m['sp'] = round(math.exp(sh(m['k'], m['g'])), 1)
# ---- big models on big machines: every version, also when the app guesses ahead
MAXM = {'Apple M1': 16, 'Apple M1 Pro': 32, 'Apple M1 Max': 64, 'Apple M1 Ultra': 128, 'Apple M2': 24, 'Apple M2 Pro': 32, 'Apple M2 Max': 96, 'Apple M2 Ultra': 192, 'Apple M3': 24, 'Apple M3 Pro': 36, 'Apple M3 Max': 128, 'Apple M3 Ultra': 512, 'Apple M4': 32, 'Apple M4 Pro': 64, 'Apple M4 Max': 128, 'Apple M5': 32, 'Apple M5 Pro': 64, 'Apple M5 Max': 128, 'Apple M5 Ultra': 512, 'Apple M6': 32}
DCM = {'H100': 80, 'H200': 141, 'H20': 96, 'B200': 180, 'B300': 288, 'MI355X': 288, 'MI300X': 192}; SZ = {0: 1, 1: .35, 2: .55, 3: .78, 4: 1, 5: 1.25, 6: 1.5, 8: 1.9, 16: 3.7}
def cap(x):
    c, b = (int(x.split('x ')[0]), x.split('x ', 1)[1]) if re.match(r'\d+x ', x) else (1, x)
    return c, b, c * (MAXM.get(b) or DCM.get(b) or hw.MEM.get(b) or (128 if b in hw.MINI else 0))
act = lambda i: (lambda a: float(a[1]) if a else None)(re.search(r'-A(\d+(?:\.\d+)?)B', i)); big = collections.defaultdict(lambda: collections.defaultdict(list)); drop = collections.Counter()
for s in js('data/speed_all5.json'):
    m = L.get(s['mk'])
    if not m or m['g'] < 55 or s['flag'] or s['tps'] < 1: continue
    c, b, mem = cap(s['device']); q = (s['quant'] or '').lower(); bt = 4 if 'mxfp4' in q or 'gpt-oss' in m['id'] and q and bits(q) else 8 if q.startswith('original') else int(bits(q) or 0)
    if bt not in SZ: bt = min(SZ, key=lambda z: abs(z - bt))
    if not mem: drop['machine not listed'] += 1; continue
    if m['g'] * SZ[bt] > mem * (1.0 if b in MAXM or b in hw.MINI else 1.04): drop['does not fit'] += 1; continue
    a = act(m['id']); bw = hw.BWS.get(b) or 3000
    if not s['spec'] and a and s['tps'] > 1.5 * c * bw / (a * .56 * SZ[bt]): drop['faster than the memory'] += 1; print('  too fast', m['n'], s['device'], s['tps']); continue
    big[m['k']][s['device']].append((bt, int(bool(s['spec'])), s))
BIG = []
for k, v in big.items():
    rows = []
    for x, z in v.items():
        near = lambda b: 1.5 if b == 0 else abs(b - 4); bt = min({(near(b), b) for b, _, _ in z})[1]; pl = [s for b, sp, s in z if b == bt and not sp]; gu = [s for b, sp, s in z if b == bt and sp]; use = pl or gu; c, b, mem = cap(x); t = round(st.median(s['tps'] for s in use), 1); best = min(use, key=lambda s: abs(s['tps'] - t))
        rows.append([x, c, hw.KIND.get(b, 'data centre'), t, bt, int(not pl), round(st.median(s['tps'] for s in gu), 1) if pl and gu and st.median(s['tps'] for s in gu) > 1.1 * t else 0, len(pl) + len(gu), host(best), best['url'] or HOME.get(host(best), '')])
    if rows: BIG.append(dict(k=k, r=sorted(rows, key=lambda r: -r[3])))
BIG.sort(key=lambda b: -(L[b['k']]['s'].get('all') or 0)); P['big'] = BIG; print('big models', len(BIG), 'rows', sum(len(b['r']) for b in BIG), dict(drop))
for b in BIG: print(' ', L[b['k']]['n'], L[b['k']]['g'], 'GB |', '; '.join(f"{r[0]} {r[3]}{'+' if r[5] else ''} {r[4]}bit{' ('+str(r[6])+'+)' if r[6] else ''} n{r[7]}" for r in b['r']))
# ---- apps: same model, same computer, 4-bit, short chats, llama.cpp = 100
S = [s for s in js('data/speed_all5.json') if not s['flag'] and not s['spec'] and s['mk'] in L and bits(s['quant']) == 4 and (not s['ctx'] or s['ctx'] <= 8192) and s['tps'] >= .5]
EN = lambda s: (lambda e: 'llama.cpp' if e in ('Cuda', 'Vulkan', 'Metal', 'Rocm', 'Sycl') else e.split(',')[0])(eng(s['engine'])); g = collections.defaultdict(lambda: collections.defaultdict(list)); kd = {}
for s in S:
    if host(s) == 'LocalScore' and s['kind'] in ('PC card', 'workstation card'): continue          # known not to use newer cards properly: would flatter every other app
    g[(s['mk'], s['device'])][EN(s)].append(s['tps']); kd[s['device']] = s['kind']
ratio = lambda a, sel: sorted(st.median(v[a]) / st.median(v['llama.cpp']) for (k, x), v in g.items() if a in v and 'llama.cpp' in v and sel(kd[x])); apps = []
for where, sel in (('Macs', lambda k: k == 'Mac'), ('PCs', lambda k: k not in ('Mac', 'phone', 'linked computers', 'data centre'))):
    for a in ('oMLX', 'MLX', 'LM Studio', 'Ollama', 'vLLM', 'SGLang', 'ExLlama', 'llamafile'):
        r = ratio(a, sel)
        if r: apps.append(dict(w=where, a=a, r=round(100 * st.median(r)), lo=round(100 * r[len(r) // 4]), hi=round(100 * r[min(len(r) - 1, 3 * len(r) // 4)]), n=len(r)))
for a in apps: print(a)
P['apps'] = apps
# ---- our own blind test and our own app runs: unchanged since draft 4
O = js('data/page4.json'); P['blind'] = O['blind']; P['ours'] = O['ours']; byn = {m['n']: m for m in P['mod']}; mine = [r for r in O['blind'] if r[0] in byn]; P['meta']['nq']['own'] = len(mine); print('blind, on the page', len(mine), 'of', len(O['blind']), [r[0] for r in O['blind'] if r[0] not in byn])
for r in mine: byn[r[0]]['q']['own'] = 1 + sum(sum(z[1:]) > sum(r[1:]) for z in mine); byn[r[0]]['s']['own'] = sum(r[1:])
P['meta']['tested'] = sum(bool(m['v']) for m in P['mod']); P['meta']['hosts'] = sorted([[h, n, u] for h, (n, u) in HO.items() if n > 0], key=lambda h: -h[1]); P['meta']['tests'] = sum(h[1] for h in P['meta']['hosts'])
keep = {b['k'] for b in P['big']}; gone_ = [m['n'] for m in P['mod'] if not m['v'] and not m['ns'] and m['k'] not in keep and not any(m['q'].get(t) for t in ('chat', 'eu', 'own'))]; print('no test and no speed, left out', gone_); P['mod'] = [m for m in P['mod'] if m['n'] not in gone_]
json.dump(P, open('data/page5.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'))
import os; print(os.path.getsize('data/page5.json') // 1024, 'KB', {k: v for k, v in P['meta'].items() if k != 'hosts'})
