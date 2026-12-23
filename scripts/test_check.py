import json, unittest
import check

def ask(**k):
    d = {'Graphics card or chip': 'RTX 3060', 'RAM, in GB': '32', 'RAM type and speed': 'DDR4-3200', 'System': 'Windows', 'Model file': 'Qwen3.5-9B-Q4_K_M.gguf', 'App and version': 'llama.cpp', 'Test output': '_No response_',
         'Writing speed, tokens per second': '_No response_', 'Reading speed, tokens per second': '_No response_', 'One check': '- [x] This was a plain run', 'Credit': 'Use my GitHub name'}
    d.update(k); return '\n\n'.join(f'### {q}\n\n{a}' for q, a in d.items())
def js(tg, **k):
    base = dict(gpu_info='NVIDIA GeForce RTX 3060', cpu_info='AMD Ryzen 5 5600X', model_filename='C:\\models\\Qwen3.5-9B-Q4_K_M.gguf', model_type='qwen35 9B Q4_K - Medium', model_size=5680000000, n_gpu_layers=99, n_cpu_moe=0)
    base.update(k); return '```text\n' + json.dumps([{**base, 'n_prompt': 512, 'n_gen': 0, 'avg_ts': 1800.5}, {**base, 'n_prompt': 0, 'n_gen': 128, 'avg_ts': tg}]) + '\n```'
W = 'Writing speed, tokens per second'

class Check(unittest.TestCase):
    def status(self, **k): return check.judge(ask(**k))[0]
    def test_json_output(self):
        s, _, _, r = check.judge(ask(**{'Test output': js(54.2)})); self.assertEqual((s, r['computer'], r['model'], r['writes_tokens_per_second'], r['reads_tokens_per_second'], r['file_type']), ('ok', 'RTX 3060', 'Qwen3.5 9B', '54.2', '1800.5', 'Q4_K_M'))
    def test_table_output(self):
        t = '| model | size | params | backend | ngl | test | t/s |\n| --- | ---: | ---: | --- | --: | ---: | ---: |\n| qwen35 9B Q4_K - Medium | 5.29 GiB | 9.00 B | Vulkan | 99 | pp512 | 1711.20 ± 3.1 |\n| qwen35 9B Q4_K - Medium | 5.29 GiB | 9.00 B | Vulkan | 99 | tg128 | 52.77 ± 0.4 |'
        s, _, _, r = check.judge(ask(**{'Test output': t})); self.assertEqual((s, r['writes_tokens_per_second'], r['reads_tokens_per_second']), ('ok', '52.77', '1711.2'))
    def test_typed_speed(self): self.assertEqual(self.status(**{W: '51,5 tok/s'}), 'ok')
    def test_faster_than_memory(self): self.assertEqual(self.status(**{W: '190'}), 'fix')
    def test_far_from_others(self): self.assertEqual(self.status(**{W: '9'}), 'look')
    def test_new_computer(self): self.assertEqual(self.status(**{'Graphics card or chip': 'Voodoo 2', W: '9'}), 'look')
    def test_new_model(self): self.assertEqual(self.status(**{'Model file': 'Mystery-7B-Q4_K_M.gguf', W: '40'}), 'look')
    def test_a_changed_copy_is_another_model(self): self.assertEqual(self.status(**{'Model file': 'Qwen3.5-9B-abliterated-Q4_K_M.gguf', W: '50'}), 'look')
    def test_names_people_type(self):
        ms = check.table('models.csv')
        for n, want in (('unsloth_Qwen3.5-9B-UD-Q4_K_XL.gguf', 'Qwen3.5 9B'), ('qwen3.5:9b', 'Qwen3.5 9B'), ('gemma-4-E4B-it-Q4_K_M.gguf', 'Gemma 4 E4B'), ('Llama-3.2-3B-Instruct-Q4_K_M.gguf', 'Llama 3.2 3B'), ('gpt-oss-20b-mxfp4.gguf', 'gpt-oss 20B'), ('Qwen4 35B A3B', 'Qwen4 35B A3B'), ('Muse-Glimmer-1.5-30B-UD-Q4_K_XL.gguf', 'Muse Glimmer 1.5 30B')):
            self.assertEqual((check.model(n, ms) or {}).get('model'), want, n)
    def test_nothing_measured(self): self.assertEqual(self.status(), 'fix')
    def test_not_a_plain_run(self): self.assertEqual(self.status(**{W: '50', 'One check': '- [ ] This was a plain run'}), 'fix')
    def test_card_and_output_disagree(self): self.assertEqual(self.status(**{'Graphics card or chip': 'RTX 4090', 'Test output': js(54)}), 'look')
    def test_broken_output(self): self.assertEqual(self.status(**{'Test output': '[{"avg_ts": "x"}, 3, {bad'}), 'fix')
    def test_laptop_card_is_not_the_desktop_one(self):
        pcs = [c['computer'] for c in check.table('computers.csv')]
        self.assertEqual(check.computer('NVIDIA GeForce RTX 4060 Laptop GPU', pcs), 'RTX 4060 Laptop'); self.assertEqual(check.computer('rtx 4060', pcs), 'RTX 4060'); self.assertEqual(check.computer('AMD Radeon RX 6600', pcs), 'RX 6600')
        self.assertEqual(check.computer('Apple M4 Pro', pcs), 'Apple M4 Pro'); self.assertEqual(check.computer('M4 Pro', pcs), 'Apple M4 Pro'); self.assertEqual(check.computer('RTX 3060 12GB', pcs), 'RTX 3060')
        self.assertEqual(check.computer('Intel(R) Arc(TM) B580 Graphics', pcs), 'Arc B580')
    def test_every_model_finds_itself(self):
        ms = check.table('models.csv'); wrong = [(m['model_id'], (check.model(m['model_id'].split('/')[-1] + '-Q4_K_M.gguf', ms) or {}).get('model_id')) for m in ms]
        self.assertEqual([w for w in wrong if w[0] != w[1]], [])
    def test_answer_carries_no_links_or_mentions(self):
        s, p, a, r = check.judge(ask(**{'Graphics card or chip': '@everyone [x](https://bad.example) <img src=x>', W: '5'})); out = check.message(s, p, a, r)
        self.assertNotIn('@', out); self.assertNotIn('](', out); self.assertNotIn('<', out)
    def test_no_spreadsheet_formulas(self):
        import subprocess, sys, tempfile, os
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'i.md')
            with open(p, 'w', encoding='utf-8') as fh: fh.write(ask(**{'RAM type and speed': '=HYPERLINK("x")', W: '50'}))
            out = subprocess.run([sys.executable, check.__file__, p, '--row', 'someone', '--link', 'https://github.com/x/1'], capture_output=True, text=True, encoding='utf-8').stdout
        self.assertNotIn('=HYPER', out); self.assertEqual(out.count('\n'), 1); self.assertTrue(out.strip().endswith('someone,https://github.com/x/1'))
    def test_our_own_open_tests_pass(self):
        """plain 4-bit tests already in the Index must not be refused as impossible"""
        bad = []
        for t in check.table('tests.csv'):
            if check.bits(t['file_type']) != 4: continue
            s, p, *_ = check.judge(ask(**{'Graphics card or chip': t['computer'], 'Model file': t['model_id'].split('/')[-1] + '-Q4_K_M.gguf', W: t['writes_tokens_per_second']}))
            if s == 'fix': bad.append((t['model'], t['computer'], t['writes_tokens_per_second'], p))
        self.assertLess(len(bad), 1, bad[:12])

if __name__ == '__main__': unittest.main()
