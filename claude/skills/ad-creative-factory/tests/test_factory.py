"""Тесты ad-creative-factory: сборка, валидаторы ловят нарушения, записи без просмотра не проходят."""
import json, os, shutil, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path
S = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(S / 'scripts'))
PY = sys.executable


def sh(script, *a, **env):
    return subprocess.run([PY, str(S / 'scripts' / script), *map(str, a)], capture_output=True, text=True, env={**os.environ, **env})


class Playable(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t = Path(tempfile.mkdtemp()); c = json.loads((S / 'assets/playable-starter/config.example.json').read_text()); c['store_android'] = 'https://play.google.com/store/apps/details?id=com.test.game'; c['concepts'] = ['dodge']
        (cls.t / 'c.json').write_text(json.dumps(c)); r = sh('build_playable.py', '--config', cls.t / 'c.json', '--out', cls.t / 'o'); assert r.returncode == 0, r.stderr + r.stdout
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.t)
    def hashes(self): return [x['sha256'] for x in json.loads((self.t / 'o/manifest.json').read_text())]

    def test_deterministic(self):
        a = self.hashes(); sh('build_playable.py', '--config', self.t / 'c.json', '--out', self.t / 'o'); self.assertEqual(a, self.hashes())
    def test_valid(self):
        for s, p in (('google', 'google-ads/dodge.zip'), ('unity', 'unity-ads/dodge/index.html'), ('applovin', 'applovin/dodge/index.html')):
            r = sh(f'validate_{s}_playable.py', self.t / 'o' / p); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def bad(self, net, mutate, expect, runtime=False):
        if net == 'google':
            f = self.t / 'bad.zip'
            with zipfile.ZipFile(self.t / 'o/google-ads/dodge.zip') as z, zipfile.ZipFile(f, 'w') as o:
                for n in z.namelist(): o.writestr(n, mutate(n, z.read(n).decode()))
        else:
            f = self.t / 'bad' / 'index.html'; f.parent.mkdir(exist_ok=True); f.write_text(mutate('index.html', (self.t / f'o/{net}/dodge/index.html').read_text()))
        r = sh({'google': 'validate_google_playable.py', 'unity-ads': 'validate_unity_playable.py', 'applovin': 'validate_applovin_playable.py'}[net], f, *([] if runtime else ['--static-only'])); self.assertEqual(r.returncode, 1, r.stdout); self.assertIn('✗ ' + expect, r.stdout)
    def test_google_no_orientation(self): self.bad('google', lambda n, t: t.replace('ad.orientation', 'x'), 'meta ad.orientation')
    def test_google_no_exitapi(self): self.bad('google', lambda n, t: t.replace('exitapi.js', 'q.js'), 'ExitApi тегом')
    def test_google_unclosed(self): self.bad('google', lambda n, t: t.replace('</button>\n<script', '\n<script'), 'все теги закрыты')
    def test_unity_external(self): self.bad('unity-ads', lambda n, t: t.replace('<body>', '<body><img src="https://cdn.example.org/a.png">'), 'всё встроено')
    def test_unity_big(self): self.bad('unity-ads', lambda n, t: t + ' ' * 5_000_000, 'вес')
    def test_applovin_autoredirect(self): self.bad('applovin', lambda n, t: t.replace('</body>', "<script>addEventListener('pointerdown',()=>mraid.open('https://play.google.com/store/apps/details?id=a.b'))</script></body>"), 'portrait: первый тап', True)
    def test_unity_early_start(self): self.bad('unity-ads', lambda n, t: t.replace('</body>', "<script>setInterval(()=>window.__frames=(window.__frames||0)+1,30)</script></body>"), 'portrait: до показа', True)
    def test_applovin_network(self): self.bad('applovin', lambda n, t: t.replace('</body>', "<script>fetch('https://track.example.org/x').catch(()=>0)</script></body>"), 'portrait: нет сетевых', True)
    def test_unity_audio(self): self.bad('unity-ads', lambda n, t: t.replace('</body>', "<script>new AudioContext()</script></body>"), 'portrait: тишина', True)


class Research(unittest.TestCase):
    def setUp(self): self.t = Path(tempfile.mkdtemp())
    def tearDown(self): shutil.rmtree(self.t)
    def test_view_requires_sheet(self):
        (self.t / 'evidence').mkdir(); (self.t / 'evidence/candidates.jsonl').write_text(json.dumps({'id': 'abc123', 'sheet': ''}) + '\n'); (self.t / 'v.json').write_text(json.dumps([{'creative_id': 'abc123'}]))
        r = sh('benchmark_research.py', 'view', '--file', self.t / 'v.json', MARKETING_INTEL=str(self.t)); self.assertEqual(r.returncode, 1); self.assertIn('не подтверждён', r.stdout)
    def test_check_blocked(self):
        r = sh('benchmark_research.py', 'check', MARKETING_INTEL=str(self.t)); self.assertEqual(r.returncode, 2, r.stdout)
    def test_schema(self):
        from benchmark_research import validate_entry
        self.assertTrue(validate_entry({'creative_id': 'x'}))


class Video(unittest.TestCase):
    """Синтетический дубль -> ролик -> QA: длина, формат, идемпотентность, ловля чёрного старта."""
    @classmethod
    def setUpClass(cls):
        cls.t = Path(tempfile.mkdtemp())
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc2=s=1920x1080:r=30:d=20', '-f', 'lavfi', '-i', 'sine=440:d=20', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuvj420p', '-c:a', 'aac', str(cls.t / 'a.mp4')], check=True)
        b = {'game': {'name': 'T'}, 'languages': ['en'], 'concepts': [{'id': 'c1', 'meaning': 'm', 'caption': {'en': 'RUN!'}, 'payoff': {'en': 'WIN'}, 'cta': {'en': 'PLAY'}, 'durations': [10], 'ratios': ['9:16'], 'mechanic_in_game': 'x', 'evidence': [], 'segments': [{'file': 'a.mp4', 'in': 0, 'out': 2, 'beat': 'hook'}, {'file': 'a.mp4', 'in': 4, 'out': 10, 'beat': 'conflict'}, {'file': 'a.mp4', 'in': 12, 'out': 15, 'beat': 'payoff'}]}]}
        (cls.t / 'b.json').write_text(json.dumps(b))
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.t)
    def test_render_and_validate(self):
        a = ['render_creatives.py', '--brief', self.t / 'b.json', '--project', self.t, '--out', self.t / 'v']
        r = sh(*a); self.assertIn('OK', r.stdout, r.stderr); f = self.t / 'v/c1_9x16_10s_en.mp4'
        from lib.common import probe
        p = probe(f); self.assertEqual((p['w'], p['h']), (1080, 1920)); self.assertAlmostEqual(p['dur'], 10, delta=.2)
        self.assertIn('= ', sh(*a).stdout)
        q = sh('validate_creatives.py', '--dir', self.t / 'v', '--network', 'google_ads_app'); self.assertIn('✗ c1: форматы', q.stdout); self.assertEqual(q.returncode, 1)
    def test_black(self):
        d = self.t / 'bl'; d.mkdir(); subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'color=black:s=1080x1920:r=30:d=12', '-c:v', 'libx264', '-preset', 'ultrafast', '-pix_fmt', 'yuv420p', str(d / 'x_9x16_a.mp4')], check=True)
        q = sh('validate_creatives.py', '--dir', d, '--network', 'applovin'); self.assertIn('первый кадр не чёрный', q.stdout)


if __name__ == '__main__': unittest.main()
