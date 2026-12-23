"""Adds to names.device: workstation cards, several cards in one PC, and linked computers. (name, kind, how many, base name, base kind)"""
import re
from names import device, resolver, model_key
WS = [  # pattern on a cleaned lower-case name, our name, memory GB, memory speed GB/s
 (r'rtx ?pro ?6000', 'RTX PRO 6000', 96, 1792), (r'rtx ?pro ?5000', 'RTX PRO 5000', 48, 1344), (r'rtx ?pro ?4500', 'RTX PRO 4500', 32, 896), (r'rtx ?pro ?4000', 'RTX PRO 4000', 24, 672),
 (r'rtx ?6000 ?ada|rtx 6000 ada', 'RTX 6000 Ada', 48, 960), (r'(quadro )?rtx ?8000', 'Quadro RTX 8000', 48, 672), (r'(rtx ?)?a6000', 'RTX A6000', 48, 768), (r'(rtx ?)?a5000', 'RTX A5000', 24, 768), (r'(rtx ?)?a4500', 'RTX A4500', 20, 640), (r'(rtx ?)?a4000', 'RTX A4000', 16, 448),
 (r'titan rtx', 'TITAN RTX', 24, 672), (r'\bp40\b', 'Tesla P40', 24, 347), (r'\bp100\b', 'Tesla P100', 16, 732), (r'v100.*32', 'Tesla V100 32 GB', 32, 900), (r'\bt4\b', 'Tesla T4', 16, 320), (r'\bl4\b', 'NVIDIA L4', 24, 300), (r'\bl40s?\b', 'NVIDIA L40S', 48, 864),
 (r'b70\b', 'Arc Pro B70', 32, 608), (r'b60\b', 'Arc Pro B60', 24, 456), (r'(pro |arc )b50\b', 'Arc Pro B50', 16, 224), (r'r9700\b', 'Radeon AI PRO R9700', 32, 640), (r'\bmi50\b', 'Instinct MI50', 32, 1024),
 (r'a100.*80', 'A100 80 GB', 80, 2039), (r'h100', 'H100', 80, 3350), (r'h200', 'H200', 141, 4800), (r'\bb200\b', 'B200', 180, 8000), (r'\bh20\b', 'H20', 96, 4000), (r'\bb300\b', 'B300', 288, 8000), (r'mi355x', 'MI355X', 288, 8000), (r'mi325x', 'MI325X', 256, 6000)]
DC = {'A100 80 GB', 'H100', 'H200', 'B200', 'B300', 'H20', 'MI355X', 'MI325X', 'NVIDIA L40S'}
WMEM = {n: (v, b) for _, n, v, b in WS}
clean = lambda d: re.sub(r'\s+', ' ', re.sub(r'\(tm\)|\(r\)|®|™|nvidia|geforce|\bamd\b|intel|blackwell|generation|workstation edition|max-?q|-(?=[a-z0-9])', ' ', str(d).lower()).replace('_', ' ').replace('×', 'x')).strip()
def one(d):
    s = clean(d)
    n, k = device(d)
    if n: return n, k
    if k not in ('server or workstation', 'unclear name') or re.search(r'laptop|mobile|emulated|modified|ryzen|xeon|grid|vgpu', s): return None, k
    for p, name, v, b in WS:
        if re.search(p, s): return name, 'data centre' if name in DC else 'workstation card'
    return None, k
def rig(d, count=None):
    """several equal cards or computers; mixed ones are left out"""
    s = str(d).replace('×', 'x'); n = int(count or 1); base = s
    m = re.match(r'\s*(\d+) ?x? ?(?=(?:NVIDIA |Zotac |EVGA |Intel |AMD |Apple |Nvidia )?(?:RTX|rtx|GTX|RX|Arc|Tesla|Radeon|M\d|GB10|Quadro|H\d\d|A\d\d|B\d\d|R9700|V100|P40|MI\d|DGX|TITAN|Titan|L4|GMK))', s)
    if n == 1 and m and int(m[1]) > 1: n = int(m[1]); base = s[m.end():]
    elif n == 1 and (m2 := re.search(r'(RTX \d{4}(?: Ti)?) x ?(\d)\b', s)): n = int(m2[2]); base = m2[1]
    if n > 1 and re.search(r'\+|;|/\d|,\s*(?:rtx|rx)|one board|\bused card', base, re.I) and not re.search(r'\+ (epyc|threadripper|ryzen)', base, re.I): return None
    base = re.sub(r'\+ (epyc|threadripper|ryzen).*|\(.*', '', base, flags=re.I) if 'V100' not in base else base
    if 'GB10' in base: base = 'DGX Spark'
    b, k = one(base)
    return (b, k, n) if b else None
TYPE = {'PC card': 'cards', 'workstation card': 'cards', 'mini PC': 'minis', 'Mac': 'macs', 'data centre': 'server'}
if __name__ == '__main__':
    for t in ['2x Nvidia GB10 (unified, DGX Spark)', '4x Apple M5 Ultra (unified, Mac Studio)', '2x RTX 3090 (used)', '4x RTX 3090, RTX 4090, RTX 4080', '2xR9700', 'RTX 5090 ×2', '2x RTX 3090 + EPYC 7663', 'RTX PRO 6000 Blackwell Max-Q', '8x NVIDIA H100 80GB HBM3', '2 x RTX 3060', '2x Tesla V100 32 GB (PG500-216, sm_70)', 'Arc Pro B70', 'Intel Arc Pro B70 32 GB', '2 A10', 'RTX 5070 Ti 16 GB + RTX 4060 Ti 16 GB', '5x RTX3090', 'amd-radeon-ai-pro-r9700', 'nvidia-rtx-pro-6000-blackwell-max-q', 'nvidia-tesla-p40', 'AMD Radeon AI PRO R9700 32 GB (640 GB/s)', '6x RTX 4090', 'RTX 4090', 'nvidia-rtx-a2000', 'RTX 6000 Ada Generation', '3x RTX PRO 4000 Blackwell', '4x H200 NVL', 'RTX Pro 6000 (Blackwell)']: print(t, '->', rig(t))
