"""One place for turning model and device names into shared keys. Rules are general, never per model."""
import re
Q = r'(ud|iq\d\w*|q\d(_[a-z0-9]+)*|oq[\d.]+e?|bf16|f16|fp16|fp8|f32|int4|int8|mxfp4\w*|nvfp4\w*|[2-8]bit|[2-8]bpw|dwq|optiq|mlx|awq|gptq|gguf|exl2|exl3|imatrix|i1|mtp|qat|unquantized|ternary|crack)'
W = r'(it|instruct|chat|hf|self|hosted|latest)'
LOOSE = r'-(2[456]\d\d|0[1-9][0-3]\d|1[0-2][0-3]\d|preview|thinking)(?=$|-)'
def model_key(n, loose=False):
    n = str(n).strip().split('/')[-1].split('--')[-1].lower(); n = re.sub(r'\.gguf.*', '', n); n = re.sub(r'\([^)]*\)|<[^>]+>', ' ', n)
    n = re.sub(r'[:_ ]', '-', n); n = re.sub(r'(?<=\d)-(?=bit\b)', '', n)
    n = re.sub(r'^(nvidia|meta|ibm|google|microsoft|mistralai|openai|unsloth|mtplx|mlx-community)-', '', n)
    q = Q.replace('_', '-')
    for _ in range(3): n = re.sub(r'-' + q + r'(?=$|-)', '', n)
    for _ in range(3): n = re.sub(r'-' + W + r'(?=$|-)', '', n)
    if loose: n = re.sub(LOOSE, '', n)
    n = re.sub(r'^meta-?(?=llama)', '', n); n = re.sub(r'\.0(?=$|-)', '', n)
    return re.sub(r'[^a-z0-9.]', '', n)
def resolver(known):
    """known: {key: (full id, parameter count)}. Exact key first. Otherwise the single known model that differs only by dots,
    an active-size part (a3b), a release date / preview word, or a stated size that agrees with the real parameter count."""
    ext = {}
    for k, (i, p) in known.items():
        l = model_key(i, True)
        for a in {k, l}:
            b = re.sub(r'a\d+(\.\d+)?b', '', a)
            for v in {a, b, a.replace('.', ''), b.replace('.', '')}:
                if v != k and v not in known: ext.setdefault(v, set()).add(k)
    def dates(x):
        return {d[-4:] for d in re.findall(r'(?<!\d)(?:20\d{6}|2[456](?:0[1-9]|1[0-2])|(?:0[1-9]|1[0-2])[0-3]\d)(?!\d|b)', str(x).lower())}
    def f(n):
        k = g(n)
        if not k: return None
        i = known[k][0]; a, b = dates(n), dates(i)
        if (a and a != b) or ('preview' in str(n).lower()) > ('preview' in i.lower()): return None
        return k
    def g(n):
        k = model_key(n); l = model_key(n, True) if re.search('preview|thinking', str(n).lower()) else k
        for t in dict.fromkeys((k, k.replace('.', ''), l, l.replace('.', ''))):
            if t in known: return t
            if len(ext.get(t, ())) == 1: return next(iter(ext[t]))
        m = re.search(r'(?<=\D\d)(\d+(?:\.\d+)?)b$', k)
        if m and (t := k[:m.start()]) in known and known[t][1] and abs(known[t][1] / 1e9 / float(m.group(1)) - 1) < .2: return t
        return None
    return f
def device(d):
    """(clean name, kind) ; kind None means too vague or several cards"""
    if str(d).startswith('CPUONLY '):
        c = re.sub(r'\(r\)|\(tm\)|\bcpu\b|@.*|\(.*?\)|w/.*|with radeon.*|\d+-core processor|\d+p\+\d+e.*', ' ', str(d)[8:], flags=re.I)
        return re.sub(r'\s+', ' ', c).strip() + ' (processor only)', 'no graphics card'
    s = str(d).lower(); s = re.sub(r'\(tm\)|\(r\)|®|™|nvidia|geforce|\bamd\b|intel|apple|graphics', ' ', s).replace('_', ' ').replace('-', ' ').replace('×', 'x'); s = re.sub(r'\s+', ' ', s)
    if re.search(r'emulated|modified|egpu|oculink', s): return None, 'unusual setup'
    if re.search(r'(?<![\w.])([2-9]|\d\d) ?x ?(rtx|rx|gtx|nv|v620|b70|r9700|evga|gmk|arc|m\d|tesla|pro|[ahlb]\d|\d{4})|\brpc\b|\d{4}( ti)? ?x ?[2-9]\b|/2x|^2 gmk|\d{4}.*\+.*(tesla|r9700|\d{4} ?ti|quadro)', s): return None, 'several cards'
    cards = re.findall(r'(?:rtx|gtx|rx|arc) ?(?:pro )?[ab]?\d{3,4}', s)
    if len(set(x.replace(' ', '') for x in cards)) > 1: return None, 'several cards'
    m = None if re.search(r'ryzen|radeon|bosgame', s) else re.search(r'\bm([1-9]) ?(ultra|max|pro)?\b', s)
    if m and not cards: return ('Apple M' + m.group(1) + (' ' + m.group(2).title() if m.group(2) else '')), 'Mac'
    if re.search(r'8065s', s): return 'AMD Ryzen AI Max+ 495 (Radeon 8065S)', 'mini PC'
    if 'adreno x' in s: return 'Snapdragon X2 (Adreno X2-90)', 'laptop'
    if re.search(r'spark n1x|\bn1x\b', s): return 'NVIDIA RTX Spark N1X', 'mini PC'
    if re.search(r'dgx ?spark|\bgb10\b', s): return 'NVIDIA DGX Spark', 'mini PC'
    if re.search(r'8060s|max ?\+|maxplus|strix ?halo|gfx1151', s) and not re.search('8065s|495', s): return 'AMD Ryzen AI Max+ (Radeon 8060S)', 'mini PC'
    lap = ' Laptop' if re.search(r'laptop|mobile|max ?q|\d{4}(?: ti)?m\b|notebook', s) else ''
    m = re.search(r'\b(rtx|gtx) ?(\d{3,4}) ?(ti)? ?(super)?( ?d\b)?', s) or re.search(r'^\s*()([2-5]0[5-9]0) ?(ti)? ?(super)?()', s)
    if m and not re.search(r'rtx (pro|a\d|[2-6]000|3500|4500|5880)|ada|quadro', s):
        n = m.group(2); return f"{(m.group(1) or 'rtx').upper()} {n}" + (' Ti' if m.group(3) else '') + (' Super' if m.group(4) else '') + (' D' if m.group(5) else '') + lap, 'laptop' if lap else 'PC card'
    m = re.search(r'\brx ?(vega ?\d\d|\d{3,4}) ?(xtx|xt|gre)?( ?(m|s)\b)?', s) or re.search(r'^\s*(7900|9070|6800) ?(xtx|xt|gre)?()()', s)
    if m: l = m.group(4) == 'm' or (m.group(4) == 's' and m.group(1) in ('7600', '7700')); return 'RX ' + m.group(1).title() + (' ' + m.group(2).upper() if m.group(2) else '') + ('M' if l else ''), 'laptop' if l else 'PC card'
    if re.search(r'arc ?pro|\bb[5-7]0\b', s): return None, 'server or workstation'
    m = re.search(r'arc ?(1[34]0[tv]|b390)', s)
    if m: return 'Intel Arc ' + m.group(1).upper() + ' (built in)', 'built-in graphics'
    m = re.search(r'arc ?([ab]\d{3})(m)?\b|^\s*([ab][3-7][5-8]0)\b', s)
    if m: return 'Arc ' + (m.group(1) or m.group(3)).upper() + ('M' if m.group(2) else ''), 'laptop' if m.group(2) else 'PC card'
    m = re.search(r'\b(6[68]0m|7[468]0m|8[4689]0m|8065s)\b', s) or (re.search('hx ?370', s) and re.match('(890m)', '890m'))
    if m: return 'Radeon ' + m.group(1).upper() + ' (built in)', 'built-in graphics'
    if re.search(r'iphone|galaxy|pixel|snapdragon|dimensity|adreno|hexagon|oneplus|oppo|a1\d pro', s): return s.strip(), 'phone'
    m = re.search(r'(core (?:ultra )?(?:i?[3579])[ ]?\d{3,5}\w*|ryzen \d \d{4}\w*|\bn\d{3}\b|threadripper[\w ]*?\d{4}wx|raspberry ?pi ?\d)', s)
    if m: return m.group(1).title() + ' (processor only)', 'no graphics card'
    return None, 'server or workstation' if re.search(r'a\d{2,4}|h\d00|tesla|quadro|pro|ada|^\W*[tlpkv]\d|mi\d|titan|firepro|instinct|[2-6]000', s) else 'unclear name'
