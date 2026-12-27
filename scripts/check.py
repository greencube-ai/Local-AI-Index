"""Check one speed test sent through the form: can the computer's memory really deliver it, and does it agree with
what other people measured? Plain Python, nothing to install.

  python scripts/check.py issue.md               read a form, print the answer
  python scripts/check.py issue.md --row NAME    print the row for community/speeds.csv, credited to NAME

What a result means:
  ok     believable, ready to add
  look   a person should look at it first (new computer, new model, or far from other tests)
  fix    something is missing or can't be right, and the message says what
"""
import csv, functools, json, os, re, sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MARGIN = 1.15       # memory can't beat its own limit, but file sizes and memory speeds are rounded
FAR = 2.75          # this many times away from other tests is worth a second look
FIELDS = ['computer', 'ram', 'ram_speed', 'system', 'app', 'model', 'file_type', 'writes_tokens_per_second', 'reads_tokens_per_second', 'layers_on_card', 'by', 'link']


@functools.lru_cache(None)
def table(name):
    with open(os.path.join(ROOT, 'data', name), encoding='utf-8') as f: return list(csv.DictReader(f))


def plain(s): return re.sub(r'[^a-z0-9]', '', str(s).lower())


def num(s):
    m = re.search(r'\d+(?:[.,]\d+)?', str(s)); return float(m[0].replace(',', '.')) if m else None


def form(text):
    """the form arrives as '### Question' followed by the answer"""
    out = {}
    for part in re.split(r'^### ', text.replace('\r\n', '\n'), flags=re.M)[1:]:
        q, _, a = part.partition('\n'); a = a.strip()
        out[q.strip()] = '' if a in ('_No response_', 'None') else a
    return out


def bench(text):
    """llama-bench output, as JSON (-o json) or as its normal table"""
    got = {}
    m = re.search(r'\[\s*\{.*\}\s*\]', text, re.S)
    if m:
        try: runs = json.loads(m[0])
        except ValueError: runs = []
        for r in (r for r in runs if isinstance(r, dict)):
            t = r.get('avg_ts')
            if not isinstance(t, (int, float)): continue
            if r.get('n_gen') and not r.get('n_prompt'): got['writes'] = t
            if r.get('n_prompt') and not r.get('n_gen'): got['reads'] = t
            got.update(computer=str(r.get('gpu_info') or r.get('cpu_info') or ''), model=os.path.basename(str(r.get('model_filename', '')).replace('\\', '/')), kind=str(r.get('model_type', '')),
                       size=(r.get('model_size') or 0) / 1e9 or None, layers=r.get('n_gpu_layers'), cpu_moe=r.get('n_cpu_moe') or 0)
        if got: return got
    head = None
    for line in text.splitlines():
        c = [x.strip() for x in line.strip().strip('|').split('|')]
        if 't/s' in c and 'test' in c: head = c; continue
        if not head or len(c) != len(head) or set(c[0]) <= set('-: '): continue
        r = dict(zip(head, c)); t = num(r['t/s'])
        if re.fullmatch(r'tg\d+', r['test']): got['writes'] = t
        if re.fullmatch(r'pp\d+', r['test']): got['reads'] = t
        s = re.match(r'([\d.]+) ([GM])iB', r.get('size', ''))
        got.update(kind=r.get('model', ''), size=float(s[1]) * (1.0737 if s[2] == 'G' else .0010486) if s else None, layers=num(r.get('ngl', '')))
    return got


def computer(name, known):
    """'NVIDIA GeForce RTX 3060' or 'rtx 3060 12gb' -> the name used in computers.csv"""
    t = re.sub(r'\((?:r|tm)\)|nvidia|geforce|amd|radeon(?= (?:rx|pro))|intel|graphics|\bgpu\b|\b\d+ ?gb\b|vulkan\d*|cuda\d*', ' ', name.lower())
    t = plain(t); names = {plain(re.sub(r'(?i)^(nvidia|apple) ', '', k)): k for k in known}
    return names.get(t) or names.get(re.sub(r'^apple', '', t))


KIND = r'(?i)(?:ud[-_])?(?:i?q[1-8](?:_[a-z0-9]+)*|bf16|f16|mxfp\d|nvfp\d|\d+[-_ ]?bit)'
EXTRA = r'(?i)\b(it|instruct|chat|hf|gguf|mlx|unsloth|bartowski|lmstudio|community|ggml|org|qat|latest|imatrix|[0-9]{5}|of)\b'


def model(name, known):
    """a file name like 'Qwen3.5-9B-Q4_K_M.gguf' -> its row in models.csv. Anything left over in the name ('abliterated',
    'mini') means it is another model, and then a person looks"""
    short = lambda s: plain(re.sub(EXTRA, ' ', re.sub(KIND, ' ', s).replace('_', ' ')))
    t = os.path.basename(name.replace('\\', '/')); whole = {short(t), plain(re.sub(r'(?i)[-_.]gguf$', '', t))}
    ids = lambda m: {short(m['model_id'].split('/')[-1]), plain(m['model_id'].split('/')[-1])}   # the file name in the link first, then the name we show
    return next((m for m in known if whole & ids(m)), None) or next((m for m in known if whole & {short(m['model'])}), None)


def bits(s):
    m = re.search(r'(?i)(?:i?q|int|fp)(\d)|(\d+)[- ]?bit', s); return int(m[1] or m[2]) if m else None


def active(m):
    """the share of a mixture-of-experts model that is read for each word: 'A3B' of 35B"""
    a = re.search(r'(?i)-A(\d+(?:\.\d+)?)B', m['model_id']); p = num(m['billion_parameters'])
    return float(a[1]) / p if a and p else None


def judge(text):
    f = form(text); b = bench(f.get('Test output', '')); say = []; bad = []; look = []
    pcs = {c['computer']: c for c in table('computers.csv')}; models = table('models.csv')
    typed = f.get('Graphics card or chip', ''); pc = computer(typed, pcs) or computer(b.get('computer', ''), pcs)
    file = b.get('model') or f.get('Model file', ''); m = model(file, models) or model(f.get('Model file', ''), models)
    writes = b.get('writes') or num(f.get('Writing speed, tokens per second', '')); reads = b.get('reads') or num(f.get('Reading speed, tokens per second', ''))
    kind = re.search(KIND, file + ' ' + b.get('kind', '')); kind = kind[0].strip('_-. ') if kind else ''
    if not writes: bad.append('I could not find a writing speed. Paste the whole llama-bench output, or type the number in "Writing speed".')
    if not (typed or b.get('computer')): bad.append('Which graphics card or chip is it?')
    if not file: bad.append('Which model file did you run? The full file name is best.')
    if '- [x]' not in f.get('One check', '').lower(): bad.append('Was it a plain run, with no draft model, MTP or other speed-up that guesses ahead? Those are faster, so they can\'t go next to plain runs.')
    if typed and b.get('computer') and pc and computer(b['computer'], pcs) not in (None, pc): look.append(f'The form says {typed}, the output says {b["computer"]}.')
    if not bad:
        if not pc: look.append(f'"{typed or b.get("computer")}" is not in our list of computers yet, so it needs to be added.')
        if not m: look.append(f'I don\'t know the model in "{file}" yet, so it needs to be added.')
        if not f.get('RAM type and speed'): say.append('If you know the type and speed of your RAM (for example DDR5-6000), please add it. It matters a lot when part of the model sits in RAM.')
        q = bits(kind); size = b.get('size') or (num(m['billion_parameters']) * (q or 4) / 8 if m else None)      # without the real file size, the smallest it could be
        if pc and m and size:
            kind_ = m['mixture_of_experts']; share = 1 if kind_ == 'no' else active(m)
            if share is None: say.append('This is a mixture-of-experts model and its active size isn\'t in its name, so I could not work out a speed limit.' if kind_ == 'yes' else 'This model reads only part of its file for each word, so I could not work out a speed limit.')
            else:
                top = num(pcs[pc]['memory_bandwidth_gb_per_s']) / (size * share)
                if writes > top * MARGIN: bad.append(f'{writes:g} tokens a second is faster than the memory of the {pc} can deliver for this file (about {top:.0f} at most). The usual reasons are a draft model or MTP left on, a smaller file, or the reading speed copied by mistake.')
                else: say.append(f'The memory of the {pc} could deliver about {top:.0f} tokens a second for this file at most, so {writes:g} is possible.')
        if pc and m and q == 4 and not bad:
            old = [r for r in table('speeds.csv') if r['model_id'] == m['model_id'] and r['computer'] == pc]
            if old:
                o = float(old[0]['writes_tokens_per_second']); n = int(old[0]['tests'])
                say.append(f'The Index has {o:g} tokens a second for this pair, from {n} test{"s" if n > 1 else ""}.')
                if not 1 / FAR < writes / o < FAR: look.append(f'That is {max(writes / o, o / writes):.1f} times away from the {o:g} we have, so we want to understand why first.')
            else: say.append('Nobody has timed this pair before. You are the first.')
        elif pc and m and q != 4: say.append('The main table compares 4-bit files. This one is kept and shown in the data, next to its file type.')
    status = 'fix' if bad else 'look' if look else 'ok'
    row = dict(computer=pc or typed or b.get('computer', ''), ram=f.get('RAM, in GB', ''), ram_speed=f.get('RAM type and speed', ''), system=f.get('System', ''), app=f.get('App and version', '') or ('llama-bench' if b else ''), model=m['model'] if m else file, file_type=kind,
               writes_tokens_per_second=f'{writes:.2f}'.rstrip('0').rstrip('.') if writes else '', reads_tokens_per_second=f'{reads:.1f}' if reads else '', layers_on_card='' if b.get('layers') is None else f"{b['layers']:g}" + (f", {b['cpu_moe']} with experts in RAM" if b.get('cpu_moe') else ''))
    return status, bad + look, say, row


def message(status, points, say, row):
    top = {'ok': 'Thank you! This looks right.', 'look': 'Thank you! Somebody will look at this one by hand.', 'fix': 'Thank you! One more thing before we can add it.'}[status]
    safe = lambda s: re.sub(r'[`|<>\[\]@\n]', ' ', str(s))[:160]      # the form is written by strangers: no links, mentions or HTML in our answer
    L = [top, ''] + [f'- {safe(p)}' for p in points + say]
    L += ['', '| Computer | Model | File type | Writes, tokens/s | Reads, tokens/s |', '|---|---|---|---|---|', '| ' + ' | '.join(safe(row[k]) or '-' for k in ('computer', 'model', 'file_type', 'writes_tokens_per_second', 'reads_tokens_per_second')) + ' |']
    if status == 'fix': L += ['', 'You can edit the form above and it is checked again.']
    return '\n'.join(L) + '\n'


if __name__ == '__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    with open(sys.argv[1], encoding='utf-8') as fh: status, points, say, row = judge(fh.read())
    if '--row' in sys.argv:
        row.update(by=sys.argv[sys.argv.index('--row') + 1], link=sys.argv[sys.argv.index('--link') + 1] if '--link' in sys.argv else '')
        w = csv.writer(sys.stdout, lineterminator='\n')
        w.writerow([re.sub(r'^[=+\-@\t]+', '', re.sub(r'\s+', ' ', str(row.get(k, ''))))[:200] for k in FIELDS])      # no spreadsheet formulas
    else: print(f'status={status}\n' + message(status, points, say, row))
