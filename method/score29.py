"""Local AI Index scores, 29 Dec 2026. The scoring of scores5.py + OpenWeights Bench (as on 25 Dec), with fresh files and three neutral boards we never used:
Open LLM Leaderboard v2 (Hugging Face), EvalPlus, BigCodeBench, the MMLU-Pro board (TIGER-Lab); and the results on the makers' own pages (cardnums.json), always kept as the makers' numbers.
Run in W:  PYTHONPATH=../PA python -X utf8 ../score29.py PAGE OUT [check]      check = also hide results and guess them (slow)"""
import csv, json, os, re, sys
PAGE, OUT = sys.argv[1:3]; CHECK = 'check' in sys.argv; PLAIN = 'plain' in sys.argv; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, '.')
src = open('scores5.py', encoding='utf-8').read().split("if __name__ == '__main__':\n    F, pct, real")[0].replace("if __name__ == '__main__':", 'if False:')
SITE = json.load(open(PAGE, encoding='utf-8')); NEW = here + '/new/'
ROWS = json.load(open(NEW + 'owb_leaderboard.json', encoding='utf-8'))['models']; MATCH = json.load(open(here + '/research/web/owb_match.json', encoding='utf-8')); MATCH.update(json.load(open(here + '/owb_match_new.json')) if os.path.exists(here + '/owb_match_new.json') else {})
CATS = ('reasoning', 'math', 'coding', 'instruction', 'knowledge', 'long_context', 'multilingual', 'tool_use')
EV = json.load(open(here + '/fresh/evals.json', encoding='utf-8'))
if os.path.exists(NEW + 'evals.json'):
    for i, e in json.load(open(NEW + 'evals.json', encoding='utf-8')).items():
        if len(e) >= len(EV.get(i, [])): EV[i] = e
CARD = {} if PLAIN or 'neutral' in sys.argv else json.load(open(here + '/cardnums.json', encoding='utf-8'))
CARD = {t: {k: v for k, v in x.items() if v[1] == 'own'} for t, x in CARD.items()}      # only what a maker says about its own model: a rival's comparison table is neither official nor neutral
def cut(mark, text):
    global src; a = src.index(mark); src = src[:a] + text + src[a:]
cut('f = resolver(', '''
for m_ in SITE['mod']:
    if m_['k'] not in J: J[m_['k']] = {'id': m_['id'], 'params': m_['par'] * 1e9 or None, 'created': m_['d'] + '-15', 'evals': [], 'quality': {}}
    if m_['k'] not in L: L[m_['k']] = m_
for m_ in J.values():
    if len(EV.get(m_['id'], [])) >= len(m_['evals']): m_['evals'] = EV.get(m_['id'], [])
''')
src = src.replace("ALIAS = {", "ALIAS = {'mistral-5-0-flash': 'mistral5flashpreview', 'mistral-5-0-nano': 'mistral5nanopreview', ", 1)
cut('# the same test from two outside sources', '''
T('owb', 'reasoning', 'OpenWeights Bench'); OWB = {}
for r in ROWS:
    c = r.get('categories') or {}
    if not r.get('ranked') or not r.get('is_latest') or any(c.get(x) is None for x in CATS): continue
    k = MATCH.get(r['slug']) or f(r['display_name']); k = '?owb-' + r['slug'] if not k or k in L and r['slug'] not in MATCH else k; OWB[r['slug']] = k
    put('owb', r['display_name'], lg(sum(c[x] for x in CATS) / len(CATS) / 100), k)
if not PLAIN:
    ID = {m_['id'].lower(): k_ for k_, m_ in L.items()}
    # Open LLM Leaderboard v2: one tester, the same settings for every model. A model tested in two number formats keeps its better result
    ol = pd.read_parquet(NEW + 'openllm2.parquet'); ol = ol[ol['fullname'].str.lower().isin(ID) & ~ol['Flagged'].astype(bool)]
    for c_, t_, fam_, n_ in (('IFEval Raw', 'ol_if', 'instructions', 'Open LLM Leaderboard, instructions'), ('MMLU-PRO Raw', 'ol_know', 'knowledge', 'Open LLM Leaderboard, knowledge'), (None, 'ol_rest', 'reasoning', 'Open LLM Leaderboard, reasoning')):
        T(t_, fam_, n_)
        for x in ol.to_dict('records'):
            v_ = x[c_] if c_ else (x['BBH Raw'] + x['MATH Lvl 5 Raw'] + x['GPQA Raw'] + x['MUSR Raw']) / 4
            if v_ and v_ > 0: put(t_, None, lg(v_), ID[x['fullname'].lower()])
    hf_ = lambda u: ID.get(str(u or '').lower().split('huggingface.co/')[-1].strip('/'))
    T('evalplus', 'code', 'EvalPlus'); T('bigcode', 'code', 'BigCodeBench')
    for n_, x in json.load(open(NEW + 'evalplus.json', encoding='utf-8')).items():
        p_ = x['pass@1']; k_ = hf_(x.get('link'))
        if k_ and p_.get('humaneval+') : put('evalplus', None, lg(p_['humaneval+'] / 100), k_)
    for n_, x in json.load(open(NEW + 'bigcode.json', encoding='utf-8')).items():
        p_ = [v for v in x['pass@1'].values() if v]; k_ = hf_(x.get('link'))
        if k_ and p_: put('bigcode', None, lg(sum(p_) / len(p_) / 100), k_)
    for x in csv.DictReader(open(NEW + 'mmlupro.csv', encoding='utf-8-sig')):
        k_ = f(re.sub(r'\\((BF16|FP8|Thinking|11/25|12/25)\\)|-NonThinking|-Thinking$', '', x['Models']))
        try: v_ = float(x['Overall'])
        except ValueError: continue
        if k_ in L and v_ > 0: t_ = 'mmlupro' if 'TIGER' in x['Data Source'] else 'mmlupro_mk'; T(t_, 'knowledge', 'MMLU-Pro' + ('' if t_ == 'mmlupro' else ', maker’s number'), t_ != 'mmlupro'); put(t_, None, lg(v_ if v_ <= 1 else v_ / 100), k_)
NAMES_ = {'aime25': ('maths', 'AIME 2025'), 'hmmt25': ('maths', 'HMMT 2025'), 'ifeval': ('instructions', 'IFEval'), 'mmlu': ('knowledge', 'MMLU'), 'math500': ('maths', 'MATH-500'), 'lcb': ('code', 'LiveCodeBench'), 'humaneval': ('code', 'HumanEval'), 'mbpp': ('code', 'MBPP'), 'bfcl': ('code', 'BFCL, using tools')}
for t_, ks_ in CARD.items():
    b_ = 'gpqa' if t_ == 'gpqa' else t_; n_ = NAMES_.get(t_) or next(v[1:] for v in HF.values() if v[0] == b_); T(b_ + '_mk', n_[0], n_[1] + ', maker’s number', True)
    for k_, x in ks_.items():
        if k_ in L and k_ not in X.get(b_ + '_mk', {}): put(b_ + '_mk', None, lg(x[0] / 100), k_)
''')
src = src.replace("('tb21_mk', 'tb20_mk')]", "('tb21_mk', 'tb20_mk'), ('bfcl', 'bfcl_mk'), ('hmmt_mk', 'hmmt25_mk'), ('humaneval_mk', 'mbpp_mk'), ('evalplus', 'humaneval_mk'), ('ol_know', 'ol_rest'), ('aime26_mk', 'aime25_mk')]").replace("MK_OF = {", "MK_OF = {**({'bfcl': 'bfcl_mk'} if CARD else {}), ")
src = src.replace("    k = MK_OF.get(t); ri", "    k = MK_OF.get(t); k = k if k in tj else None; ri")
exec(compile(src, 'scores29', 'exec'))
# ---- one trusted outside tester is enough. When the maker's own numbers and the outsiders' point to scores more than GAP apart, the outsiders win
GAP = 10; F0 = fit(OB); BI = [t for t, _, _ in BASKET]
def alone_(own):
    O = OB.copy()
    for j_, t in enumerate(TT):
        for k in X[t]:
            if k in mi and ((t in MK or k in own_col.get(t, ())) != own): O[mi[k], j_] = False
    W_ = G * O * (F0[3] ** 2 / F0[4]); v0 = np.where(has, F0[6], 1.); m0 = np.where(has, C @ F0[5], 0.); V_ = 1 / (1 / v0 + W_.sum(1)); E_ = V_ * (m0 / v0 + (G * O * (np.where(O, Z, 0) - F0[2]) * (F0[3] / F0[4])).sum(1)); FF = (E_, V_, *F0[2:])
    return np.mean([100 * ex(fill(O, FF, t)[0]) for t in BI], 0), V_
gm, vm = alone_(True); go, vo = alone_(False); GUARD = []
if CARD:
    for k in L:
        if k not in mi: continue
        ts, out = sources(k); i = mi[k]
        if out and len(ts) > len(out) and abs(gm[i] - go[i]) > GAP and vo[i] < .12:
            for t in ts:
                if t not in out and t in tj: OB[i, tj[t]] = False
            GUARD.append((round(float(gm[i])), round(float(go[i])), L[k]['n'], len(out), k))
    for t in list(X):
        for q in GUARD:
            if q[4] in X[t] and (t in MK or q[4] in own_col.get(t, ())): del X[t][q[4]]
    print('maker and outsiders more than', GAP, 'apart, maker left out:', len(GUARD), sorted(GUARD, reverse=True))
Fx, pct, real, sc, er = result(); R_ = lambda x, y: float(np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1])
res = {}
for k in L:
    if k not in mi: continue
    i = mi[k]; ts, out = sources(k)
    res[k] = dict(n=L[k]['n'], s=round(float(sc[i]), 1), se=round(float(max(er[i], 0 if out else 4.6)), 1), ns=len(ts), no=len(out), t=[round(float(p)) for p in pct[i]], tr=[int(r) for r in real[i]], p=[float(p) for p in pct[i]], out=[FAM[t][1] for t in out],
                  tn=sorted({FAM[t][1].replace(', maker’s number', '*').replace(', other testers', '') for t in ts if t not in ('swev', 'ifbench')} | {FAM[t][1] + ('' if k in XOUT[t] else '*') for t in ts if t in ('swev', 'ifbench')}))
vc = [k for k in res if res[k]['no'] >= 2 and k in VOTES['arena']]; v1 = [k for k in res if res[k]['no'] == 1 and k in VOTES['arena']]; v0 = [k for k in res if res[k]['no'] == 0 and k in VOTES['arena']]
print('models', len(MM), 'tests', len(TT), '| listed with a score', len(res), '| outside testers 2+', sum(r['no'] >= 2 for r in res.values()), '1:', sum(r['no'] == 1 for r in res.values()), '0:', sum(r['no'] == 0 for r in res.values()))
for n_, v in (('2+', vc), ('1', v1), ('0, only the maker', v0)): print('people’s votes agree, outside testers', n_, round(R_([res[k]['s'] for k in v], [VOTES['arena'][k] for k in v]), 3) if len(v) > 4 else '-', len(v))
_, V, a, b, s, *_ = Fx
for t in ('owb', 'ol_if', 'ol_know', 'ol_rest', 'evalplus', 'bigcode', 'mmlupro', 'bfcl', 'bfcl_mk', 'gpqa_mk', 'mmlupro_mk', 'ifeval_mk', 'lcb_mk', 'aime25_mk', 'mmlu_mk', 'math500_mk', 'humaneval_mk'):
    if t in tj: j = tj[t]; print(f'  {t:13} listed {sum(k in L for k in X[t]):4} explained {b[j]**2/(b[j]**2+s[j]):.0%}')
if 'bias' in sys.argv:
    own_ = [t for t in TT if t in MK or t in ('swev', 'ifbench')]; ks = [k for k in L if k in mi and len(sources(k)[1]) >= 3 and sum(k in X[t] and (t in MK or k in own_col.get(t, ())) for t in own_) >= 2]; np.random.default_rng(5).shuffle(ks); B_ = []
    for q in range(6):
        h = ks[q::6]; O1 = OB.copy(); O2 = OB.copy()
        for k in h:
            for j_, t in enumerate(TT):
                mk_ = t in MK or k in own_col.get(t, ())
                if mk_: O2[mi[k], j_] = False
                else: O1[mi[k], j_] = False
        F1, F2 = fit(O1, 40), fit(O2, 40)
        for k in h:
            g1 = np.mean([100 * ex(fill(O1, F1, t)[0][mi[k]]) for t, _, _ in BASKET]); g2 = np.mean([100 * ex(fill(O2, F2, t)[0][mi[k]]) for t, _, _ in BASKET]); B_.append((round(float(g1 - g2), 1), round(float(g1)), round(float(g2)), L[k]['n'], L[k]['m'], L[k]['par']))
    B_.sort(reverse=True); d_ = np.array([x[0] for x in B_]); print('makers alone against outsiders alone:', len(B_), 'models, middle', round(float(np.median(d_)), 1), 'half within', round(float(np.median(abs(d_))), 1), '80%', round(float(np.quantile(abs(d_), .8)), 1))
    for lo, hi in ((0, 5), (5, 16), (16, 60), (60, 1e5)): z = [x[0] for x in B_ if lo <= x[5] < hi]; print('  size', lo, hi, len(z), 'middle', round(float(np.median(z)), 1) if z else '-', 'worst', max(z, default=0))
    print('  high', B_[:16]); print('  low', B_[-8:])
e = {}
if CHECK: e = {k: x for x, k in whole_check()}; ab = np.abs(list(e.values())); print('score hidden and guessed:', len(e), 'half within', round(float(np.median(ab)), 2), '80%', round(float(np.quantile(ab, .8)), 2), 'lean', round(float(np.mean(list(e.values()))), 2))
json.dump(dict(res=res, hid=e, votes={k: VOTES['arena'][k] for k in vc}, basket=[[x[1], x[2]] for x in BASKET]), open(OUT, 'w', encoding='utf-8'))

if 'h2h' in sys.argv:
    ok_ = [t for t in TT if t in OUTS]; by_ = {m['n']: k for k, m in L.items()}; H_ = {}
    def duel_(a, b):
        w = l = d = 0
        for t in ok_:
            if t == 'euro_english' and a in X.get('euro_european', {}) and b in X.get('euro_european', {}) or t == 'gpqa_hf' and a in X['gpqa_diamond'] and b in X['gpqa_diamond']: continue
            if a in X[t] and b in X[t] and a not in own_col.get(t, ()) and b not in own_col.get(t, ()): x, y = X[t][a], X[t][b]; w += x > y; l += x < y; d += x == y
        return [int(w), int(l), int(d)]
    for q in list(SITE['h2h']) + ['Kimi K3.1 Pro|DeepSeek V4.1 Flash (1214)', 'Kimi K3.1 Pro|Mistral 5 Flash (Preview)', 'Muse Glimmer 1.5 30B|Qwen4 35B A3B', 'Muse Glimmer 1.5 30B|Qwen3.8 27B']:
        a, b = q.split('|'); H_[q] = duel_(by_[a], by_[b]); print(q, SITE['h2h'].get(q), '->', H_[q])
    json.dump(H_, open(here + '/h2h29.json', 'w', encoding='utf-8'), ensure_ascii=False)
