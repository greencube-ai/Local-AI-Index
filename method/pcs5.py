"""log(speed) = model part + computer part, on models that fit in the fast memory. Small enough to run in the browser: two numbers per model, one per computer plus its memory speed."""
import json, math, sys, collections, statistics as st
import numpy as np
sys.stdout.reconfigure(encoding='utf-8')
P = json.load(open('data/page5a.json', encoding='utf-8')); D = {d['n']: d for d in P['dev']}
KS = ['PC card', 'workstation card', 'several cards', 'laptop', 'Mac', 'linked computers', 'mini PC', 'built-in graphics', 'no graphics card', 'phone']
def fits(m, d): return m['g'] + 1 <= d['v'] if d['v'] else True
def server(v): return all('server software' in r[1] for r in v['r'])
pairs = [(m['k'], x, math.log(z['t']), z['n'], m) for m in P['mod'] for x, z in m['v'].items() if fits(m, D[x]) and not (D[x]['k'] == 'built-in graphics' and all(r[1] == 'llamafile' for r in z['r']))]
LB = lambda x: math.log(D[x]['b'] / 300)
def F(m, x):
    g = m['g']; return [1.] + [float(D[x]['k'] == q) for q in KS[1:]] + [LB(x), math.log(g / 5), float(m['moe']), float(m['moe']) * math.log(g / 5), min(0., math.log(g / 2)), min(0., math.log(g / 2)) * LB(x), float(D[x]['k'] in ('several cards', 'linked computers')) * math.log(g / 30)]
def solve(pr, lam_m=.15, lam_d=.25):
    ks = sorted({p[0] for p in pr}); xs = sorted(D); mi = {k: i for i, k in enumerate(ks)}; di = {x: i for i, x in enumerate(xs)}; nk, nx = len(ks), len(xs)
    nf = len(F(pr[0][4], pr[0][1])); A = np.zeros((len(pr), nf + nk + nx)); y = np.array([p[2] for p in pr]); w = np.array([1 / (.03 + .06 / min(p[3], 8)) for p in pr])
    for r, p in enumerate(pr): A[r, :nf] = F(p[4], p[1]); A[r, nf + mi[p[0]]] = 1; A[r, nf + nk + di[p[1]]] = 1
    reg = np.r_[np.full(nf, 1e-3), np.full(nk, 1 / lam_m ** 2 / 4), np.full(nx, 1 / lam_d ** 2)]; reg[1:len(KS)] = 3.   # a kind with few tests stays close to a PC card
    be = np.linalg.solve((A * w[:, None]).T @ A + np.diag(reg), (A * w[:, None]).T @ y); f = lambda m, x: float(np.dot(F(m, x), be[:nf]) + (be[nf + mi[m['k']]] if m['k'] in mi else 0) + be[nf + nk + di[x]])
    return f, be, mi, di, nf, nk
if __name__ == '__main__':
    import random; random.seed(1); print('pairs', len(pairs), 'computers', len({p[1] for p in pairs}), 'models', len({p[0] for p in pairs}))
    idx = list(range(len(pairs))); random.shuffle(idx); err = []
    for fo in [idx[i::10] for i in range(10)]:
        s = set(fo); f = solve([p for i, p in enumerate(pairs) if i not in s])[0]; err += [(f(pairs[i][4], pairs[i][1]) - pairs[i][2], pairs[i]) for i in fo]
    q = lambda e: f'{len(e)} pairs: half within {math.exp(st.median(abs(x) for x in e))-1:.0%}, 80% within {math.exp(sorted(abs(x) for x in e)[int(len(e)*.8)])-1:.0%}, lean {math.exp(st.median(e))-1:+.0%}'
    print('hidden pairs, all', q([e for e, _ in err]))
    for kd in KS:
        z = [e for e, p in err if D[p[1]]['k'] == kd]; print(f'  {kd:20}', q(z) if z else '-')
    z = [e for e, p in err if p[4]['g'] >= 60]; print('  models over 60 GB   ', q(z))
    for n, key in (('whole computer hidden', 1), ('whole model hidden', 0)):
        e = []
        for x in sorted({p[key] for p in pairs}): f = solve([p for p in pairs if p[key] != x])[0]; e += [(f(p[4], p[1]) - p[2], p) for p in pairs if p[key] == x]
        print(n, q([a for a, _ in e]))
        for kd in KS:
            z = [a for a, p in e if D[p[1]]['k'] == kd]
            if z: print(f'  {kd:20}', q(z))
        z = [a for a, p in e if p[4]['g'] >= 60]; print('  models over 60 GB   ', q(z))
    print('worst:', *[(p[4]['n'], p[1], round(math.exp(p[2]), 1), 'guess', round(math.exp(p[2] + e), 1), 'n', p[3]) for e, p in sorted(err, key=lambda t: -abs(t[0]))[:25]], sep='\n  ')
