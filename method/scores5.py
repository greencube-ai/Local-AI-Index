"""The score, draft 5: the share of questions a model gets right, averaged over a fixed basket of public tests.
A test the model has not taken is filled in from the tests it has taken (one-factor model, missing data, EM), plus the maker's own number for the same test, corrected for how makers' numbers run."""
import csv, json, math, re, sys, collections, statistics as st
import numpy as np, pandas as pd
sys.path.insert(0, '.'); sys.stdout.reconfigure(encoding='utf-8')
from names import model_key, resolver
J = json.load(open('data/joined5.json', encoding='utf-8')); P = json.load(open('data/page5a.json', encoding='utf-8')); L = {m['k']: m for m in P['mod']}
f = resolver({k: (m['id'], m['params'] or 0) for k, m in J.items()})
EFF = re.compile(r'(?i)[_ (-]+(none|minimal|low|medium|high|xhigh|max|unknown|self-hosted|\d+k?)\)?$')
# the testers' names for a few models, which do not say the size or say where it was run
ALIAS = {'kimi-k3.1-pro-together': 'kimik3.1pro', 'hy4-fp8-modal': 'hy4', 'fireworks/kimi-k2p5': 'kimik2.5', 'mistral-large-4-0-oss': 'mistrallarge41ta52b', 'mistral-large-4-0': 'mistrallarge41ta52b', 'mistral-large-2512': 'mistrallarge3675b2512', 'mistral-medium-2604': 'mistralmedium3.5128b', 'mistral-small-3.2-2506': 'mistralsmall3.224b2506', 'mistral-small-3-2501': 'mistralsmall24b2501',
         'nemotron-3-super': 'nemotron3super120ba12b', 'nemotron-3-ultra': 'nemotron3ultra550ba55b', 'kimi-k2-thinking-turbo': 'kimik2thinking', 'kimi-k2-0711-preview': 'kimik2', 'parasail-qwen3-235b-a22b-instruct-2507': 'qwen3235ba22b2507', 'beam-1.0': 'beam1501ba23b', 'mimo-v2.6-pro': 'mimov2.6prorl', 'mimo-v2.6-flash': 'mimov2.6flashrl', 'muse-glimmer': 'museglimmer30b', 'devstral-small-2512': 'devstralsmall224b2512', 'open-mistral-nemo-2407': 'mistralnemo2407', 'open-mixtral-8x7b': 'mixtral8x7bv0.1'}
assert all(v in J for v in ALIAS.values())
key = lambda n: ALIAS.get(EFF.sub('', str(n))) or ALIAS.get(str(n)) or f(re.sub('<[^>]+>', '', str(n))) or f(EFF.sub('', re.sub('<[^>]+>', '', str(n)))) or '?' + model_key(re.sub(r'<[^>]+>|\(val\)|#.*', '', str(n)))
lg = lambda p: math.log(min(.99, max(.01, p)) / (1 - min(.99, max(.01, p)))); ex = lambda z: 1 / (1 + np.exp(-z))
X = collections.defaultdict(dict); FAM = {}; MK = set()
def put(t, n, v, k=None):
    if v is None or v != v: return
    if t.startswith('gpqa') and v < lg(.13): return          # four answers to choose from: far below one in four is a broken run
    k = k or key(n); X[t][k] = max(X[t].get(k, -1e9), v)
def T(t, fam, name, maker=False): FAM[t] = (fam, name); (MK.add(t) if maker else None)
d = pd.read_parquet('data/raw/arena_text.parquet'); VOTES = collections.defaultdict(dict)
for c, t in (('overall', 'arena'), ('coding', 'arena_code')):
    for x in d[d.category == c].itertuples(): k = key(x.model_name); VOTES[t][k] = max(VOTES[t].get(k, 0), x.rating)
for t, n in (('english', 'EuroEval, English'), ('european', 'EuroEval, all languages')):
    T('euro_' + t, 'language', n)
    for x in list(csv.reader(open(f'data/raw/euroeval/{t}.csv', encoding='utf-8')))[2:]:
        v = re.match(r'[\d.]+', x[2])
        if v: put('euro_' + t, x[1], -math.log(float(v.group(0))))
T('ugi', 'knowledge', 'UGI general knowledge')
for x in csv.DictReader(open('data/raw/ugi.csv', encoding='utf-8-sig')):
    try: put('ugi', x['author/model_name'], lg(float(x['NatInt 💡']) / 100))
    except ValueError: pass
EP = {'gpqa_diamond': ('mean_score', 'knowledge', 'GPQA Diamond'), 'otis_mock_aime_2024_2025': ('mean_score', 'maths', 'OTIS Mock AIME'), 'math_level_5': ('mean_score', 'maths', 'MATH level 5'), 'dtbench_external': ('Accuracy', 'reasoning', 'DTBench'), 'lmca_external': ('Score', 'reasoning', 'LMCA'), 'weirdml_external': ('Accuracy', 'code', 'WeirdML'), 'live_bench_external': ('Global average', 'reasoning', 'LiveBench'), 'fictionlivebench_external': ('8k token score', 'knowledge', 'Fiction.LiveBench'), 'balrog_external': ('Average progress', 'reasoning', 'BALROG'), 'simpleqa_verified': ('mean_score', 'knowledge', 'SimpleQA Verified'), 'chess_puzzles': ('mean_score', 'reasoning', 'Chess puzzles'), 'simplebench_external': ('Score (AVG@5)', 'reasoning', 'SimpleBench'), 'swe_bench_verified': ('mean_score', 'code', 'SWE-bench Verified, Epoch'),
      'ale_bench_external': ('Performance', 'code', 'ALE-Bench'), 'apex_agents_external': ('Pass@1 score', 'code', 'APEX-Agents'), 'arc_agi_external': ('Score', 'reasoning', 'ARC-AGI 1'), 'arc_agi_2_external': ('Score', 'reasoning', 'ARC-AGI 2'), 'deepswe_external': ('Pass@1', 'code', 'DeepSWE leaderboard'), 'forecastbench_external': ('Overall score', 'reasoning', 'ForecastBench'), 'frontiercode_external': ('Main score', 'code', 'FrontierCode'), 'frontiermath_tiers_1_3_v2': ('mean_score', 'maths', 'FrontierMath, tiers 1 to 3'), 'frontiermath_tier_4_v2': ('mean_score', 'maths', 'FrontierMath, tier 4'),
      'mystery_game_puzzles': ('mean_score', 'reasoning', 'Mystery game puzzles'), 'proofbench_external': ('Accuracy', 'maths', 'ProofBench'), 'surface_evolver_bench_external': ('Mean score', 'code', 'Surface Evolver Bench'), 'furniture_assembly': ('mean_score', 'reasoning', 'Furniture assembly'), 'gbaeval_external': ('Overall score', 'code', 'GBAEval'), 'terminalbench_external': ('Accuracy mean', 'code', 'Terminal-Bench 1'), 'aider_polyglot_external': ('Percent correct', 'code', 'Aider Polyglot')}
for file, (c, fam, n) in EP.items():
    T(file, fam, n); df = pd.read_csv(f'data/epoch/{file}.csv')
    if c not in df: print('column missing', file, list(df.columns)[:12]); continue
    for x in df.to_dict('records'):
        v = x.get(c)
        if x.get('Model version') == x.get('Model version') and isinstance(v, (int, float)) and v == v: put(file, x['Model version'], v / 1000 if file.startswith('ale') else lg(v / 100 if v > 1 else v))
T('bfcl', 'code', 'BFCL, using tools')
for x in csv.DictReader(open('data/raw/bfcl.csv', encoding='utf-8-sig')):
    try: put('bfcl', re.sub(r'\((FC|Prompt|.*thinking.*|.*)\)', '', x['Model']).strip(), lg(float(x['Overall Acc'].strip('%')) / 100))
    except (ValueError, TypeError): pass
HF = {('TIGER-Lab/MMLU-Pro', 'mmlu_pro'): ('mmlupro', 'knowledge', 'MMLU-Pro'), ('Idavidrein/gpqa', 'diamond'): ('gpqa', 'knowledge', 'GPQA Diamond'), ('SWE-bench/SWE-bench_Verified', 'swe_bench_%_resolved'): ('swev', 'code', 'SWE-bench Verified'), ('ScaleAI/SWE-bench_Pro', 'SWE_Bench_Pro'): ('swepro', 'code', 'SWE-bench Pro'), ('cais/hle', 'hle'): ('hle', 'knowledge', 'Humanity’s Last Exam'),
      ('harborframework/terminal-bench-2.1', 'terminalbench_2_1'): ('tb21', 'code', 'Terminal-Bench 2.1'), ('harborframework/terminal-bench-2.0', 'terminalbench_2'): ('tb20', 'code', 'Terminal-Bench 2.0'), ('SWE-bench/SWE-bench_Multilingual', 'swe_bench_multilingual_%_resolved'): ('sweml', 'code', 'SWE-bench Multilingual'), ('allenai/IFBench_test', 'prompt_level_loose'): ('ifbench', 'instructions', 'IFBench'), ('MathArena/aime_2026', 'MathArena/aime_2026'): ('aime26', 'maths', 'AIME 2026'), ('MathArena/hmmt_feb_2026', 'MathArena/hmmt_feb_2026'): ('hmmt', 'maths', 'HMMT 2026'),
      ('datacurve/deep-swe', 'deep_swe'): ('deepswe', 'code', 'DeepSWE'), ('SeerRay-Lab/TAE-Bench', 'teb191'): ('tae', 'code', 'TAE-Bench'), ('claw-eval/Claw-Eval', 'general'): ('claw', 'code', 'Claw-Eval'), ('hkust-nlp/Toolathlon', 'toolathlon_verified'): ('toolathlon', 'code', 'Toolathlon'), ('openai/gsm8k', 'gsm8k'): ('gsm8k', 'maths', 'GSM8K'), ('MBZUAI/longshot-bench', 'overall'): ('longshot', 'knowledge', 'LongShOT'), ('LEXam-Benchmark/LEXam', 'open_question'): ('lexam', 'knowledge', 'LEXam law exams'), ('LEXam-Benchmark/LEXam', 'mcq_4_choices'): ('lexamq', 'knowledge', 'LEXam law questions'), ('joelniklaus/LEXam-hard', 'lexam_hard'): ('lexamh', 'knowledge', 'LEXam hard'),
      ('llamaindex/ExtractBench', 'mean'): ('extract', 'instructions', 'ExtractBench'), ('LiquidAI/ifstruct-v1.0', 'ifstruct_v1'): ('ifstruct', 'instructions', 'IFStruct'), ('internlm/WildClawBench', 'overall'): ('wildclaw', 'code', 'WildClawBench'), ('harborframework/terminal-bench', 'terminalbench_4_1'): ('tb41', 'code', 'Terminal-Bench 4.1'), ('harborframework/terminal-bench', 'terminalbench_4'): ('tb4', 'code', 'Terminal-Bench 4'), ('vals-ai/vals_index', 'overall'): ('vals', 'code', 'Vals Index'), ('google/physical-engineerings-last-exam', 'overall-score'): ('ple', 'knowledge', 'Physical Engineering’s Last Exam'), ('IntelligenceLab/Long-Horizon-Terminal-Bench', 'lhtb2_solved'): ('lhtb', 'code', 'Long-Horizon Terminal-Bench')}
AA = re.compile('artificial', re.I); ml = collections.defaultdict(list); RAWV = collections.defaultdict(list)
for m in J.values():
    for e in m['evals']: q = e.get('data') or {}; dd = q.get('dataset') or {}; v = q.get('value'); RAWV[(dd.get('id'), dd.get('task_id'))].append(v) if isinstance(v, (int, float)) else None
# 0.9 in a test whose other results are written like 5.2 or 38.5 means 0.9%, not 90%. Only a long number such as 0.64943 is a share
PCT = {i: sum(x > 1 for x in v) >= len(v) / 2 for i, v in RAWV.items()}; share = lambda v, i: v if v <= 1 and (not PCT[i] or len(repr(v).split('.')[-1]) > 2 and v > .01) else v / 100
SMALL = [(i, sorted(x for x in v if x <= 1), PCT[i]) for i, v in RAWV.items() if i in HF and any(x <= 1 for x in v) and any(x > 1 for x in v)]
for k, m in J.items():
    for e in m['evals']:
        q = e.get('data') or {}; dd = q.get('dataset') or {}; s = q.get('source') or {}; v = q.get('value'); i = (dd.get('id'), dd.get('task_id'))
        if i not in HF or not isinstance(v, (int, float)) or AA.search(str(s)) or AA.search(str(q.get('notes'))) or (i[0] == 'ScaleAI/SWE-bench_Pro' and re.search(r'pro v2', str(q.get('notes')), re.I)): continue   # v2 is another, easier set of tasks
        t, fam, n = HF[i]; org = m['id'].split('/')[0].lower(); mk = org in str(s.get('url', '')).lower() or 'model card' in str(s.get('name', '')).lower() or not s
        t = t + '_mk' if mk else t; T(t, fam, n + (', maker’s number' if mk else ''), mk); put(t, None, lg(share(v, i)), k)
# the same test from two outside sources is one test
for k, v in X.pop('gpqa', {}).items(): X['gpqa_hf'][k] = v
T('gpqa_hf', 'knowledge', 'GPQA Diamond, other testers')
# coding and instructions: few outside testers, so one column each: an outside number where there is one, else the maker's. Said so on the page
XOUT = {t: set(X.get(t, {})) for t in ('swev', 'ifbench')}
for t in ('swev', 'ifbench'):
    n_ = sum(k in L for k in X.get(t, {})); X[t] = {**X.get(t + '_mk', {}), **X.get(t, {})}; X.pop(t + '_mk', None); print(t, 'outside numbers for', n_, 'listed, with makers', sum(k in L for k in X[t]))
T('swev', 'code', 'SWE-bench Verified'); T('ifbench', 'instructions', 'IFBench')
cnt = collections.Counter(k for t in X.values() for k in t)
X = {t: {k: v for k, v in q.items() if cnt[k] > 1 or k in L} for t, q in X.items()}
X = {t: q for t, q in X.items() if sum(k in L for k in q) >= 5 and sum(cnt[k] > 1 for k in q) >= 8}
TT = list(X); MM = sorted({k for q in X.values() for k in q}); mi = {k: i for i, k in enumerate(MM)}; tj = {t: j for j, t in enumerate(TT)}
Y = np.full((len(MM), len(TT)), np.nan)
for j, t in enumerate(TT):
    for k, v in X[t].items(): Y[mi[k], j] = v
MU = np.nanmean(Y, 0); SD = np.nanstd(Y, 0); Z = (Y - MU) / SD; OB = ~np.isnan(Z)
# near-copies of one another share their weight: two EuroEval tables; a maker's number and an outside number for the same test
G = np.ones(Z.shape)
for x, y in [('euro_english', 'euro_european'), ('gpqa_diamond', 'gpqa_mk'), ('mmlupro', 'mmlupro_mk'), ('gpqa_diamond', 'gpqa_hf'), ('lexam', 'lexamq'), ('tb41', 'tb4'), ('tb21_mk', 'tb20_mk')]:
    if x in tj and y in tj: o = OB[:, tj[x]] & OB[:, tj[y]]; G[o, tj[x]] *= .5; G[o, tj[y]] *= .5
# ---- starting guess for a model: its size and its age
lp = np.array([math.log(J[k]['params']) if k in J and J[k].get('params') else np.nan for k in MM]); dt = np.array([(lambda c: int(c[:4]) + int(c[5:7]) / 12 - 2026)(J[k]['created']) if k in J and J[k].get('created') else np.nan for k in MM])
has = ~np.isnan(lp) & ~np.isnan(dt); C = np.c_[np.ones(len(MM)), np.where(has, lp - 23, 0), np.where(has, np.minimum(0, lp - 25), 0), np.where(has, dt, 0)]
def fit(OB, it=120):
    p = Z.shape[1]; z = np.where(OB, Z, 0); a = np.zeros(p); b = np.ones(p) * .8; s = np.ones(p) * .4; m0 = np.zeros(len(Z)); v0 = np.ones(len(Z))
    for n in range(it):
        W = G * OB * (b * b / s); V = 1 / (1 / v0 + W.sum(1)); E = V * (m0 / v0 + (G * OB * (z - a) * (b / s)).sum(1)); E2 = V + E * E
        for j in range(p):
            o = OB[:, j]; g = G[o, j]; m = g.sum()
            if o.sum() < 4: continue
            S1 = (g * E[o]).sum(); S2 = (g * E2[o]).sum() + 1; y = z[o, j]; sy = (g * y).sum(); B = (m * (g * y * E[o]).sum() + m * .8 - S1 * sy) / max(1e-9, m * S2 - S1 * S1)
            b[j] = max(.05, B); a[j] = (sy - b[j] * S1) / m; s[j] = max(.05, ((g * ((y - a[j] - b[j] * E[o]) ** 2 + b[j] ** 2 * V[o])).sum() + .6) / (m + 3))
        # centre and scale, then refit the starting guess
        mu, sd = E.mean(), math.sqrt(E2.mean() - E.mean() ** 2); a += b * mu; b *= sd; E = (E - mu) / sd; V = V / sd ** 2
        w = np.where(has, 1 / (V + .3), 0); be = np.linalg.solve((C * w[:, None]).T @ C + np.eye(C.shape[1]) * 1e-3, (C * w[:, None]).T @ E); r = E - C @ be; vv = max(.1, float((w * (r * r + V)).sum() / w.sum()))
        m0 = np.where(has, C @ be, 0.); v0 = np.where(has, vv, 1.)
    W = G * OB * (b * b / s); V = 1 / (1 / v0 + W.sum(1)); E = V * (m0 / v0 + (G * OB * (z - a) * (b / s)).sum(1))
    return E, V, a, b, s, be, vv
# ---- the basket: one well-known test per skill
BASKET = [('gpqa_diamond', 'Science', 'GPQA Diamond'), ('otis_mock_aime_2024_2025', 'Maths', 'OTIS Mock AIME'), ('mmlupro', 'General knowledge', 'MMLU-Pro'), ('swev', 'Coding', 'SWE-bench Verified'), ('bfcl', 'Using tools', 'BFCL'), ('ifbench', 'Following instructions', 'IFBench')]
MK_OF = {'gpqa_diamond': 'gpqa_mk', 'mmlupro': 'mmlupro_mk'}
def fill(OB, F, t):
    """best guess, in logits, for every model on test t, from the factor and the maker's number for the same test"""
    E, V, a, b, s, *_ = F; j = tj[t]; y = a[j] + b[j] * E; var = s[j] + b[j] ** 2 * V
    k = MK_OF.get(t); ri = Z[:, j] - y; y0 = y; mk = np.zeros(len(y), bool)
    if k in tj:
        q = tj[k]; both = OB[:, j] & OB[:, q]; rq = Z[:, q] - (a[q] + b[q] * E); mk = OB[:, q]
        rho = float((ri[both] * rq[both]).sum() / ((rq[both] ** 2).sum() + 2.)) if both.sum() else 0.; rho = min(1., max(rho, .25 * SD[q] / SD[j]))
        y = np.where(mk, y0 + rho * np.where(mk, rq, 0), y); var = np.where(mk, var * .7, var)
    return MU[j] + SD[j] * y, SD[j] * np.sqrt(var)
if __name__ == '__main__':
    F = fit(OB); E, V, a, b, s, be, vv = F; print('models', len(MM), 'listed', sum(k in L for k in MM), 'tests', len(TT), '| size', be[1].round(2), be[2].round(2), 'per year', be[3].round(2), 'spread', round(math.sqrt(vv), 2))
    for j, t in enumerate(TT): print(f"{t:26} {FAM[t][1]:44} models {len(X[t]):4} listed {sum(k in L for k in X[t]):3} pull {b[j]:.2f} noise {math.sqrt(s[j]):.2f} explained {b[j]**2/(b[j]**2+s[j]):.0%}")
    print('--- hide a fifth of the results of each basket test, refit, predict them')
    rng = np.random.default_rng(1); tot = []
    for t, skill, n in BASKET:
        j = tj[t]; ix = [mi[k] for k in X[t] if k in J]; rng.shuffle(ix); er = []; pr = []; ac = []; base = []
        for q in range(5):
            h = ix[q::5]; O = OB.copy(); O[h, j] = False; Fq = fit(O, 40); g, _ = fill(O, Fq, t); m0 = ex(Y[[i for i in ix if i not in h], j]).mean()
            for i in h: pr.append(100 * ex(g[i])); ac.append(100 * ex(Y[i, j])); base.append(abs(100 * m0 - ac[-1]))
        e = np.abs(np.array(pr) - np.array(ac)); tot += list(e); print(f"{n:22} {len(ix):3} models: half within {np.median(e):.1f} points, 80% within {np.quantile(e, .8):.1f}, always saying the average {np.median(base):.1f}, rank agreement {np.corrcoef(pd.Series(pr).rank(), pd.Series(ac).rank())[0,1]:.2f}, lean {np.mean(np.array(pr)-np.array(ac)):+.1f}")
    print('all', round(float(np.median(tot)), 1), round(float(np.quantile(tot, .8)), 1))

STRAIGHT = ('gpqa_diamond', 'otis_mock_aime_2024_2025', 'mmlupro')
def straight(F, t, use=None, lam=3.):
    """guesses for hidden results run a little low or high on a test: a straight-line correction, learned on hidden results only"""
    use = OB if use is None else use; j = tj[t]; ix = np.array([mi[k] for k in X[t] if k in J and use[mi[k], j]]); np.random.default_rng(1).shuffle(ix); g = np.zeros(len(ix))
    for q in range(5):
        h = ix[q::5]; O = use.copy(); O[h, j] = False; z, _ = fill(O, fit(O, 40), t); g[q::5] = z[h]
    c = g.mean(); A = np.c_[np.ones(len(g)), g - c]; be = np.linalg.solve(A.T @ A + np.diag([lam, lam * g.var()]), A.T @ (Y[ix, j] - g)); return lambda x: x + be[0] + be[1] * (x - c)
def result(nsim=4000):
    """score (mean % right over the basket), its error, how many of the basket are real, all tests taken"""
    F = fit(OB); E, V, a, b, s, *_ = F; rng = np.random.default_rng(7); real = np.zeros((len(MM), len(BASKET)), bool); pct = np.zeros((len(MM), len(BASKET))); sim = np.zeros((nsim, len(MM)))
    dE = rng.standard_normal((nsim, len(MM))) * np.sqrt(V)
    for i, (t, _, _) in enumerate(BASKET):
        j = tj[t]; g, sd = fill(OB, F, t); g = straight(F, t)(g) if t in STRAIGHT else g; real[:, i] = OB[:, j]; pct[:, i] = 100 * ex(np.where(OB[:, j], Y[:, j], g))
        sh = SD[j] * b[j] * dE + rng.standard_normal((nsim, len(MM))) * SD[j] * math.sqrt(s[j]); sim += np.where(OB[:, j], pct[:, i], 100 * ex(g + sh)) / len(BASKET)
    return F, pct, real, pct.mean(1), sim.std(0)
# who tested it: results from somebody other than the maker
OUTS = {t for t in TT if t not in MK}; own_col = {t: {k for k in X[t] if k not in XOUT[t]} for t in ('swev', 'ifbench')}
def sources(k):
    ts = [t for t in TT if k in X[t]]; out = [t for t in ts if t in OUTS and k not in own_col.get(t, ())]; return ts, out
def whole_check():
    """hide every basket result of a model at once, work its score out from its other tests, compare with the real ones"""
    js = [tj[t] for t, _, _ in BASKET]; ks = [i for i in range(len(MM)) if OB[i, js].sum() >= 3 and OB[i].sum() - OB[i, js].sum() >= 2 and MM[i] in J]; np.random.default_rng(3).shuffle(ks); e = []
    for q in range(8):
        h = ks[q::8]; O = OB.copy(); O[np.ix_(h, js)] = False; F = fit(O, 40); G_ = {}
        for t, _, _ in BASKET: z, _ = fill(O, F, t); G_[t] = straight(F, t, O)(z) if t in STRAIGHT else z
        for i in h: r_ = [t for t, _, _ in BASKET if OB[i, tj[t]]]; e.append((100 * float(np.mean([ex(G_[t][i]) - ex(Y[i, tj[t]]) for t in r_])), MM[i]))
    return e
if __name__ == '__main__':
    F, pct, real, sc, er = result(); dep = OB.sum(1); R_ = lambda x, y: float(np.corrcoef(pd.Series(x).rank(), pd.Series(y).rank())[0, 1])
    e = whole_check(); ab = np.abs([x for x, _ in e]); print('whole score hidden:', len(e), 'models, half within', round(float(np.median(ab)), 1), '80%', round(float(np.quantile(ab, .8)), 1), 'lean', round(float(np.mean([x for x, _ in e])), 1), 'worst', sorted(((round(x, 1), k) for x, k in e), key=lambda z: -abs(z[0]))[:6])
    S_ = sorted([k for k in MM if k in L], key=lambda k: -sc[mi[k]]); n = 0
    print('rank model score ± | real of 7 | tests, by outsiders |', ' '.join(b[1][:8].rjust(9) for b in BASKET))
    for k in S_:
        i = mi[k]; ts, out = sources(k); ok = len(ts) >= 2 and len(out) >= 1; n += ok
        print(f"{n if ok else '-':>3} {L[k]['n'][:32]:33}{sc[i]:5.1f} {er[i]:4.1f} | {real[i].sum()} | {len(ts):2} {len(out):2} | " + ' '.join((f'{p:4.0f}' + ('*' if r_ else ' ')) for p, r_ in zip(pct[i], real[i])) + f" | {L[k]['g']} GB")
    vc = [k for k in S_ if k in VOTES['arena'] and len(sources(k)[0]) > 1 and sources(k)[1]]; print('agrees with votes it never saw', round(R_([sc[mi[k]] for k in vc], [VOTES['arena'][k] for k in vc]), 2), len(vc), '| ranked', n, 'of', len(S_), '| middle ±', np.median([er[mi[k]] for k in S_]).round(1))
