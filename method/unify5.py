"""One row per measured single-user writing speed, from every usable source, then de-duplicated."""
import csv, glob, io, json, os, re, sys
from collections import Counter, defaultdict
import pandas as pd
sys.path.insert(0, '.')
sys.stdout.reconfigure(encoding='utf-8'); csv.field_size_limit(10**8)
R = 'data/raw/'; S = 'data/sets/'
rows, dropped = [], Counter()
def num(x):
    m = re.fullmatch(r'\s*~?(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*', str(x))
    if m: return (float(m[1]) + float(m[2])) / 2
    try: v = float(str(x).replace('~', '').replace(',', '').split()[0]); return v if v == v else None
    except Exception: return None
def add(src, lic, model, quant, dev, tps, engine='', url='', spec=False, n=1, date='', flag='', pp=None, ctx=None):
    if any(w in (str(url) + ' ' + str(src)).lower() for w in ('llmcheck', 'siliconscore', 'silicon score')): return  # sources we could not verify
    t = num(tps)
    if not model or str(model) == 'nan' or t is None or t <= 0: dropped['no model or speed'] += 1; return
    if not dev or str(dev) == 'nan': dropped['no device'] += 1; return
    rows.append(dict(src=src, lic=lic, model=str(model), quant='' if str(quant) == 'nan' else str(quant), dev=str(dev), tps=t, engine=str(engine), url=str(url), spec=bool(spec), date=str(date)[:10], flag=flag, pp=num(pp), ctx=num(ctx), cnt=int(num(n) or 1)))
J = lambda p: json.load(open(p, encoding='utf-8'))
C = lambda p: csv.DictReader(open(p, encoding='utf-8-sig', errors='replace'))
L = lambda p: (json.loads(l) for l in open(p, encoding='utf-8') if l.strip())
SPEC = re.compile(r'spec|draft|mtp|eagle|dflash|dspark|medusa', re.I)
a = J(R + 'atlas.json'); a = a if isinstance(a, list) else next(v for v in a.values() if isinstance(v, list))
for x in a:
    if num(x.get('batch')) and num(x.get('batch')) > 1 and num(x.get('batch')) < 512: dropped['several users at once'] += 1; continue
    if re.search(r'vllm|sglang|tensorrt|tgi', str(x.get('backend')), re.I) and num(x.get('batch')) != 1: dropped['server engine, users not stated'] += 1; continue
    dev = x['hardware'] + (f" {x.get('ram_gb')}GB" if x['hardware'][:1] == 'M' and x.get('ram_gb') else '')
    if re.match(r'llama 7B', str(x['model'])) and re.search(r'llama\.cpp/discussions/(4167|10879|15013|15021)\b', str(x.get('source_url'))): x['model'] = 'llama-2-7b'   # those three score boards all run Llama 2 7B Q4_0
    add('Token Atlas', 'per source', x['model'], x.get('quant'), dev, x.get('tps'), x.get('backend'), x.get('source_url'), SPEC.search(str(x.get('notes')) + str(x['model'])), 1, x.get('date'), ','.join(x.get('flags') or []), x.get('pp_tps'), x.get('ctx'))
for x in C(R + 'builds.csv'):
    if x['status']: dropped['source marked it'] += 1; continue
    add('RigBase', 'CC BY 4.0', x['model'], x['quant'], x['gpus'], x['tps'], x['engine'], x['source'], bool(re.search(r'mtp|spec|draft|dflash|dspark|eagle', x['spec_decode'] + ' ' + x['quant'] + ' ' + x['engine'], re.I)) and x['spec_decode'] != 'off', 1, pp=x['prefill_tps'], ctx=x['prefill_tokens'])
for x in C(R + 'rigbench.csv'): add('RigBench', 'per source', x['model'], x['quant'], x['hardware'], x['tg_tps'], x['backend'], x['source_url'], SPEC.search(x['notes'] + x['method']), date=x['first_seen'], pp=x['pp_tps'])
REC = {}
for x in L(S + '0xSero__local-ai-registry/data_recipes.jsonl'): REC[x['id']] = bool(re.search(r'speculat|draft|mtp|eagle|dflash|dspark', json.dumps({k: v for k, v in x.items() if k != 'facts'}), re.I))
for x in L(S + '0xSero__local-ai-registry/data_benchmarks.jsonl'):
    m = x['metrics']
    if (m.get('max_concurrency') or 1) > 1: dropped['several users at once'] += 1; continue
    add('Local AI Registry', 'MIT', x['model']['name'], x['model_instance'].get('precision'), x['hardware']['name'], m.get('peak_decode_tok_s'), x['engine']['name'], '', bool(SPEC.search(x['id'])) or REC.get(x['recipe_id'], False), x['hardware']['count'], x['measured_at'])
for x in C(S + 'khadim-hussain__llama-bench-consumer-gpus/data_measurements.csv'): add('Khadim Hussain', 'CC BY 4.0', x['model'], x['quant'], x['hardware'], x['tg_tps'], x['engine'], x.get('source_url', ''), False, x['gpu_count'], x['retrieved'], pp=x['pp_tps'], ctx=num(x['context_depth']) + 512 if num(x['context_depth']) is not None else None)
for x in C(S + 'LocalLLMAdvisor__local-llm-advisor-benchmarks/own_measurements.csv'): add('LocalLLMAdvisor', 'CC BY 4.0', x['model'], x['quant'], x['device_raw'], x['tg_tps'], x['engine'], '', False, x['device_count'], x['date'], pp=x['pp_tps'], ctx=num(x['depth']) + 512 if num(x['depth']) is not None else None)
for x in L(S + 'elvatis-com__rtx-2080-ti-llm-speeds/data_speed.jsonl'): add('Elvatis', 'CC BY 4.0', x.get('modelRepo') or x['modelFile'], x['quant'], 'RTX 2080 Ti', x['decodeTokS'], x['engine'], '', x.get('draftFile'))
for x in C(S + 'Nitish-Goud__local-llm-8gb-vram-benchmark/benchmark_runs.csv'): add('Nitish Goud', 'CC BY 4.0', x['model'], x['quantization'], 'RTX 5060 Laptop', x['tokens_per_sec'], 'Ollama', date=x['timestamp'], ctx=x['prompt_actual_tokens'])
for x in C(S + 'iBlessi__rtx-5080-llm-throughput/rtx-5080-llm-throughput.csv'): add('iBlessi', 'CC BY 4.0', x['model'], x['quantization'], 'RTX 5080', x['median_decode_tok_s'], 'Ollama', date=x['capture_date_utc'], pp=x['median_prefill_tok_s'], ctx=x['prompt_tokens'])
for x in C(S + 'LewisAIStudio__cpu-only-ollama-speed/cpu_only_ollama.csv'): add('LewisAIStudio', 'CC BY 4.0', x['model'], x['quant'], 'Core i5-6500T (no graphics card)', x['write_tok_s'], 'Ollama', date=x['measured'], pp=x['prompt_tok_s'], ctx=x['prompt_tokens'])
for x in C(S + 'deivilsan__llama-cpp-rx550-4gb-gguf-benchmarks/data_throughput.csv'): add('deivilsan', 'MIT', x['model_repo'], x['file_or_quant'], 'RX 550', x['tg_tps'], 'llama.cpp', pp=x['pp_tps'])
for x in L(S + 'redaipl__modele-obslugujace-jezyk-polski-rtx-5090/odpowiedzi.jsonl'): add('redaipl', 'CC BY 4.0', x['model'], '', 'RTX 5090', x['tok_s'], 'Ollama')
for x in C(S + 'geekom-ai__a9-mega-local-llm-benchmarks/data_a9-mega-local-llm-benchmarks.csv'): add('GEEKOM (maker)', 'MIT', x['model'], '', 'Ryzen AI Max+ ' + x['device_sku'], x['decode_tokens_per_s'], 'llama.cpp', '', x['draft_model'])
for x in C(S + 'tahircengiz__strix-halo-llm-benchmarks/results_measurements.csv'): add('tahircengiz', 'CC BY 4.0', x['model'], '', 'Ryzen AI Max+ 395', x['decode_tok_s'], 'llama.cpp ' + x['backend'])
for x in C(S + 'john-rocky__apple-silicon-llm-bench/results_summary_device-runs.csv'):
    if x['task'] == 'short-chat': add('john-rocky', 'MIT', x['model_id'], x['quantization'], {'iPhone18,1': 'iPhone 17 Pro', 'Mac16,9': 'Mac16,9 (M4 Max)', 'SM-S942Q': 'Galaxy SM-S942Q', 'arm64': 'arm64 Mac'}.get(x['device'], x['device']), x['decode_tps'], x['runtime'])
for x in C(R + 'kext.csv'): add('Kextcache', 'CC BY 4.0', x['model'], x['quant'], 'RX 5700 XT', x['tg_tps'], 'llama.cpp Vulkan', 'https://kextcache.com/local-llm-benchmarks/')
for x in J(R + 'siliconscore.json'): add('Silicon Score', 'not stated', x['model'], x['quantization'], x['chip'], x['avg_tok_s'], x['runtime'], x['source_url'])
for x in C('data/new/llmspeed.csv'):
    if x['workload'] != 'chat-short': continue
    add('llm-speed', 'CC BY 4.0', x['model'], x['quant'], x['hardware'], x['decode_tps'], x['runtime'], x['run_url'], SPEC.search(x['model']), 1, x['date'], pp=x['prefill_tps'], ctx=x['prompt_tokens'])
for x in C('data/new/khadim_all.csv'):
    if x['by_us'] == 'true' or x['concurrency'] != '1' or x['gpu_count'] != '1' or not x['tg_tps']: continue
    add('Khadim (others, origin not named)', 'not stated', x['hf_id'] or x['model'], x['quant'], x['hardware'], x['tg_tps'], x['engine'])
MAL = {'M': 'qwen3:14b', 'L': 'qwen3.8:27b'}
for f in glob.glob('data/new/maluramichael__runs__2026-11-03*'):
    d = J(f)
    for k, t in d['tests'].items():
        e, c, *rest = k.split('/')
        if rest == ['speed', 'warm'] and t['status'] == 'ok' and c in MAL: add('maluramichael', 'CC BY 4.0', MAL[c], d['models'][e + '/' + c]['quant'], d['system']['gpus'][0]['name'], t['values'].get('gen_tps'), e, 'https://github.com/maluramichael/llm-benchmarks', False, 1, t['finished_at'])
chip = bits = None; hdr = []
for l in open([f for f in glob.glob('data/answers/raw_githubusercontent_com_weklund*')][0], encoding='utf-8'):
    m = re.match(r'### (M\d \w+) (\d+)GB', l); chip = m.group(0)[4:].strip() if m else chip
    if m: bits = 'int4'
    if 'int8 speed' in l: bits = 'int8'
    c = [y.strip() for y in l.strip().strip('|').split('|')]
    if 'Gen tok/s' in c: hdr = c; continue
    if chip and hdr and l.startswith('|') and len(c) == len(hdr) and not set(c[0]) <= set('-:'): add('mlx-coding-bench', 'MIT', re.sub(r'\s*\([^)]*(dense|MoE)\)', '', c[0]), bits, chip, dict(zip(hdr, c))['Gen tok/s'].strip('*'), 'MLX', 'https://github.com/weklund/mlx-coding-bench', False, 1, '2026-07')

for x in C('data/localscore_checked.csv'):   # only rows whose own page was opened and matched
    if 'localscore.ai/result' not in x['link']: continue
    p = x['placement'] == 'processor only'
    add('LocalScore (each page checked)', 'not stated', x['model'], 'Q4_0' if x['quant'] == 'Q4_0' else 'Q4_K_M', ('CPUONLY ' if p else '') + x['computer'], x['gen'], x['engine'], x['link'], False, 1, re.sub(r'(\d\d)/(\d\d)/(\d{4}).*', r'\3-\1-\2', x['date']), pp=x['pp'])
ENG = {'e2b': 'google/gemma-4-E2B-it', 'e4b': 'google/gemma-4-E4B-it', '12b': 'google/gemma-4-12B-it'}
for p in J('data/pcs.json')['pcs']:
    for x in p['runs']:
        if 'writes' not in x or x['on'] not in ('card', 'split', 'cpu') or (x['on'] == 'cpu' and p['vram']): continue
        dv = p['gpu'] if x['on'] != 'cpu' else 'CPUONLY ' + p['cpu'].split(',')[0] + (' laptop' if p['cpu'].startswith('Intel,') else '')
        add('GreenCube', 'ours', ENG[x['engine']], 'Q4', dv, sum(x['writes']) / 2, 'GreenCube' if x['method'] != 'bench' else 'llama.cpp', 'https://greencube.app/local-ai-index/methods', False, 1, x['date'], pp=sum(x['reads']) / 2 if x.get('reads') else None, ctx=None)
H_ = 'https://heretik.io/best-local-llm-512gb-m5-ultra-part-1/'; H2 = 'https://heretik.io/best-local-llm-512gb-m5-ultra-part-2/'; GE = 'https://www.jeffgeerling.com/blog/2025/15-tb-vram-on-mac-studio-rdma-over-thunderbolt-5/'; AI1 = 'https://ailone.io/en/dgx-spark-cluster/'
for src, mdl, qn, dv, v_, en, u, sp, dt in [
 ('heretik.io', 'GLM-5.3', '4-bit', 'Apple M5 Ultra', 25.9, 'mlx-lm', H_, 0, '2026-11-29'), ('heretik.io', 'GLM-5.3', '4-bit', '2x Apple M5 Ultra', 33.0, 'mlx-lm', H_, 0, '2026-11-29'), ('heretik.io', 'GLM-5.3', '4-bit', '4x Apple M5 Ultra', 38.8, 'mlx-lm', H_, 0, '2026-11-29'), ('heretik.io', 'GLM-5.3', '8-bit', '4x Apple M5 Ultra', 30, 'mlx-lm', H_, 0, '2026-11-29'),
 ('heretik.io', 'DeepSeek-V4.1-Flash-1017', 'oQ4e', '2x Apple M5 Ultra', 62.5, 'oMLX', H_, 0, '2026-11-29'), ('heretik.io', 'Muse-Spark-Open-816B-A42B', '4-bit', '2x Apple M5 Ultra', 20.7, 'mlx-lm', H_, 0, '2026-11-29'), ('heretik.io', 'Kimi-K3.1-Pro', '2-bit', '4x Apple M5 Ultra', 19, 'mlx-lm', H2, 0, '2026-12'), ('heretik.io', 'Kimi-K3.1-Pro', 'original, 1.56 TB', '4x Apple M5 Ultra', 2.9, 'mlx-lm', H_, 0, '2026-11-29'),
 ('Jeff Geerling', 'Qwen3-235B-A22B', '8-bit', '2x Apple M3 Ultra', 26.2, 'exo', GE, 0, '2025-12-18'), ('Jeff Geerling', 'Qwen3-235B-A22B', '8-bit', '4x Apple M3 Ultra', 31.9, 'exo', GE, 0, '2025-12-18'), ('Jeff Geerling', 'DeepSeek-V3.1', '8-bit', '2x Apple M3 Ultra', 27.8, 'exo', GE, 0, '2025-12-18'), ('Jeff Geerling', 'DeepSeek-V3.1', '8-bit', '4x Apple M3 Ultra', 32.5, 'exo', GE, 0, '2025-12-18'), ('Jeff Geerling', 'Kimi-K2-Thinking', '4-bit', '2x Apple M3 Ultra', 21.6, 'exo', GE, 0, '2025-12-18'), ('Jeff Geerling', 'Kimi-K2-Thinking', '4-bit', '4x Apple M3 Ultra', 28.3, 'exo', GE, 0, '2025-12-18'),
 ('exo', 'DeepSeek-V3', '4-bit', '8x Apple M4 Pro', 5.37, 'exo', 'https://blog.exolabs.net/day-2/', 0, '2024-12'), ('exo', 'Llama-3.3-70B-Instruct', '4-bit', '8x Apple M4 Pro', 3.89, 'exo', 'https://blog.exolabs.net/day-2/', 0, '2024-12'),
 ('ailone.io', 'DeepSeek-V4-Flash', '', '2x DGX Spark', 47.3, 'vLLM', AI1, 1, '2026-08-18'), ('ailone.io', 'GLM-5.3-Flash', '', '2x DGX Spark', 24.3, 'vLLM', AI1, 1, '2026-10'), ('ailone.io', 'GLM-5.3-Flash', '', '2x DGX Spark', 36.0, 'TensorFold', AI1, 1, '2026-10'), ('ailone.io', 'Qwen3.8-Flash-Next', '', '2x DGX Spark', 37.9, 'vLLM', AI1, 1, '2026-10'), ('ailone.io', 'MiniMax-M2.7', 'AWQ 4-bit', '2x DGX Spark', 42.5, 'vLLM', AI1, 0, '2026-08')]:
    add(src, 'page read by hand', mdl, qn, dv, v_, en, u, sp, 1, dt)
# owners' own posts that our blog guides link to, read by hand on 8 Dec; only plain runs at a stated 4-bit. Left out: an engine maker's numbers for its own engine and for the one it compares against
for src, mdl, qn, dv, v_, en, u, ctx, dt in [
 ('Posts on X', 'Qwen/Qwen4-35B-A3B', 'Q4_K_M', 'RTX 5060', 30, 'llama.cpp', 'https://x.com/hiwise_aigc/status/2130294794169807320', None, '2026-12'),
 ('Posts on X', 'Qwen/Qwen4-35B-A3B', 'UD-Q4_K_M', 'RTX 5060 Ti', 37.3, 'llama.cpp', 'https://x.com/AIPracticalNote/status/2130272968446226876', 131000, '2026-12'),
 ('GitHub', 'thinkingmachines/Inkling-2-Mini', 'Q4', 'RTX 3060', 22.5, 'llama.cpp', 'https://github.com/jakejharris/jjh-inkling-2-mini-12gb', 16000, '2026-12'),
 ('DEV', 'Qwen/Qwen3.8-27B', 'Q4_K_M', 'RTX 4090', 48.9, 'llama.cpp', 'https://dev.to/tps_bench_ff02724955399bc/qwen38-27b-q4km-on-an-rtx-4090-489-toks-and-our-first-scored-run-4j4d', None, '2026'),
 ('OpenClaw DC', 'Qwen/Qwen3.8-27B', 'Q4_K_M', 'RTX 3090', 41, 'llama.cpp', 'https://openclawdc.com/blog/qwen-3-8-27b-rtx-3090/', None, '2026')]:
    add(src, 'page read by hand', mdl, qn, dv, v_, en, u, False, 1, dt, ctx=ctx)
BLOCK = ('llm-bench.io',)   # terms forbid automated access and republishing
n0 = len(rows); rows = [r for r in rows if not any(b in r['url'] for b in BLOCK)]; dropped['terms forbid reuse'] += n0 - len(rows)
from names import model_key, device, resolver
from names2 import rig, WMEM, TYPE
ms = J('data/models5.json'); BY = {}
for m in ms:
    k = model_key(m['id'])
    if k not in BY or (m['gguf_downloads'] or 0) > (BY[k]['gguf_downloads'] or 0): BY[k] = m
find = resolver({k: (m['id'], m['params']) for k, m in BY.items()})
BW = {'Apple M6': 170, 'NVIDIA RTX Spark N1X': 300, 'RTX 4070 Laptop': 256, 'RTX 4090 Laptop': 576, 'RTX 5090 Laptop': 896, 'RTX 5070 Ti Laptop': 672, 'RTX 4060 Laptop': 256, 'RTX 3060 Laptop': 336, 'RTX 3070 Laptop': 448, 'RTX 3080 Laptop': 448, 'RTX 4090 D': 1008, 'RTX 2060': 336, 'RTX 2060 Super': 448, 'RTX 2070 Super': 448, 'RTX 2080': 448, 'RTX 2080 Super': 496, 'GTX 1080 Ti': 484, 'GTX 1060': 192, 'GTX 1050 Ti': 112, 'GTX 1650': 192, 'RX 6800': 512, 'RX 6600M': 224, 'RX 6650 XT': 280, 'RX 580': 256, 'RX 7700 XT': 432, 'Radeon 780M (built in)': 120, 'Radeon 860M (built in)': 128, 'Intel Arc 140T (built in)': 134, 'Core Ultra 9 285H (processor only)': 134, 'Intel Core Ultra 5 125U (processor only)': 120, 'Core I5 6500T (processor only)': 34, 'Apple M1': 68, 'Apple M2': 100, 'Apple M3': 100, 'Apple M4': 120, 'Apple M5': 154, 'Apple M1 Pro': 200, 'Apple M2 Pro': 200, 'Apple M3 Pro': 150, 'Apple M4 Pro': 273, 'Apple M5 Pro': 307, 'Apple M1 Max': 400, 'Apple M2 Max': 400, 'Apple M3 Max': 400, 'Apple M4 Max': 546, 'Apple M5 Max': 614, 'Apple M1 Ultra': 800, 'Apple M2 Ultra': 800, 'Apple M3 Ultra': 819, 'Apple M5 Ultra': 1228, 'NVIDIA DGX Spark': 273, 'AMD Ryzen AI Max+ (Radeon 8060S)': 256, 'RX 550': 112, 'RX 5700 XT': 448, 'RX 6600': 224, 'GTX 1660 Super': 336, 'GTX 1660': 192, 'RX 7900 XTX': 960, 'RX 6800 XT': 512, 'RX 6900 XT': 512, 'RX 6700 XT': 384, 'Arc A770': 560, 'RTX 2080 Ti': 616, 'RTX 3060': 360, 'RTX 3060 Ti': 448, 'RTX 3070': 448, 'RTX 3080': 912, 'RTX 3080 Ti': 912, 'RTX 3090': 936, 'RTX 3090 Ti': 1008, 'RTX 4060': 272, 'RTX 4060 Ti': 288, 'RTX 4070': 504, 'RTX 4070 Super': 504, 'RTX 4070 Ti': 504, 'RTX 4070 Ti Super': 672, 'RTX 4080': 717, 'RTX 4080 Super': 736, 'RTX 4090': 1008, 'RTX 5060': 448, 'RTX 5060 Ti': 448, 'RTX 5060 Laptop': 448, 'RTX 4050 Laptop': 192, 'RTX 5070': 672, 'RTX 5070 Ti': 896, 'RTX 5080': 960, 'RTX 5090': 1792, 'RX 7900 XTX': 960, 'RX 7900 XT': 800, 'RX 7800 XT': 624, 'RX 9070 XT': 640, 'RX 9070': 640, 'RX 9060 XT': 320, 'Arc B580': 456, 'Arc A770': 560, 'RTX 2080 Ti': 616, 'AMD Ryzen AI Max+ (Radeon 8060S)': 256, 'NVIDIA DGX Spark': 273,
 'Apple M1': 68, 'Apple M1 Pro': 200, 'Apple M1 Max': 400, 'Apple M1 Ultra': 800, 'Apple M2': 100, 'Apple M2 Pro': 200, 'Apple M2 Max': 400, 'Apple M2 Ultra': 800, 'Apple M3': 100, 'Apple M3 Pro': 150, 'Apple M3 Max': 400, 'Apple M3 Ultra': 819, 'Apple M4': 120, 'Apple M4 Pro': 273, 'Apple M4 Max': 546}
def bits(q):
    q = q.lower(); m = re.search(r'(?:i?q|int|oq|fp)(\d+)|(\d+)[- ]?bit', q)
    if m: return float(m.group(1) or m.group(2))
    return 16.0 if 'bf16' in q or q == 'f16' else 4.0 if 'p4' in q else None
MOE = J('data/moe.json'); seen = {}; why = Counter(); bad = []
for r in rows:
    if r['model'] == 'deepseek-coder-v2': r['model'] = 'DeepSeek-Coder-V2-Lite-Instruct'   # the plain Ollama name is the 16B one
    g = rig(r['dev'], r['cnt']); d0 = device(r['dev'])
    if d0[0] and not (g and g[2] > 1): r['device'], r['kind'], r['n'], r['base'] = d0[0], d0[1], 1, d0[0]
    elif g: r['base'], r['n'] = g[0], g[2]; r['device'] = g[0] if g[2] == 1 else f'{g[2]}x {g[0]}'; r['kind'] = g[1] if g[2] == 1 or g[1] == 'data centre' else 'several cards' if TYPE.get(g[1]) == 'cards' else 'linked computers' if TYPE.get(g[1]) else 'other'
    else: r['device'], r['kind'] = None, d0[1]
    r['mk'] = find(r['model']); r['model_key'] = r['mk'] or model_key(r['model'])
    if not r['device']: why[r['kind'] or 'unusual setup'] += 1; continue
    k = (r['device'], r['model_key'], re.sub(r'\W', '', r['quant'].lower()), round(r['tps'], 1))
    if k in seen: dropped['duplicate'] += 1; continue
    seen[k] = r; m = BY.get(r['mk']); b = bits(r['quant'])
    if m and m['params'] and b and MOE.get(m["id"]) is not True and (r['base'] in BW or r['base'] in WMEM) and not r['spec'] and not r['flag'] and not re.search(r'a\d+(\.\d+)?b|gpt-?oss|moe|flash|mixtral|e[24]b|sage|air|scout|coder-?next', m['id'].lower()) and not (m['params'] > 1e11 and not re.search(r'mistral-?(medium|large)|llama-?3.*405b|command-a|devstral', m['id'].lower())):
        lim = r['n'] * (BW.get(r['base']) or WMEM[r['base']][1]) / (m['params'] * b / 8 / 1e9)
        if r['tps'] > lim: r['flag'] = 'faster than memory allows'; bad.append((round(r['tps'] / lim, 1), r['src'], r['model'][:45], r['quant'], r['device'], r['tps']))
U = list(seen.values()); good = [r for r in U if not r['flag'] and not r['spec']]
print('sources', Counter(r['src'] for r in good).most_common()); print('set aside', dict(dropped), dict(why))
print('personal-device rows', len(U), 'plain and believable', len(good), '| impossible', len(bad), Counter(b[1] for b in bad)); [print('  ', b) for b in sorted(bad, reverse=True)]
med = defaultdict(list)
for r in good: med[(r['model_key'], r['device'])].append(r)
print('pairs', len(med), 'models', len({k[0] for k in med}), 'devices', len({k[1] for k in med}), '| one run only', sum(len(v) == 1 for v in med.values()))
kd = {r['device']: r['kind'] for r in good}
for t in sorted(set(kd.values())): q = [k for k in med if kd[k[1]] == t]; print(f"  {t:22} pairs {len(q):5} models {len({k[0] for k in q}):4} devices {len({k[1] for k in q}):3}", Counter(k[1] for k in q).most_common(8))
mm = [r for r in good if r['mk']]; print('models matched to a real published model', len({r['mk'] for r in mm}), 'rows', len(mm)); print('unmatched most common', Counter(r['model_key'] for r in good if not r['mk']).most_common(45))
json.dump(U, open('data/speed_all5.json', 'w', encoding='utf-8'), ensure_ascii=False)

al = defaultdict(Counter)
for r in good:
    if r['mk'] and model_key(r['model']) != r['mk']: al[r['mk']][r['model']] += 1
print('matched by a near-name rule, to eyeball:'); [print('  ', k, dict(v.most_common(5))) for k, v in sorted(al.items())]
