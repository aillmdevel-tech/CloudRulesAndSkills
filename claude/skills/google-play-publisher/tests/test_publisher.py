"""Тесты google-play-publisher: поддельный Play API, согласие, пакеты, медиаплан, разбор выгрузок."""
import datetime as dt, hashlib, http.server, json, os, re, struct, subprocess, sys, tempfile, threading, unittest, zipfile, shutil
from pathlib import Path
S = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(S / 'scripts')); PY = sys.executable
from lib import stats, axml
from lib.approval import check_approval


def sh(script, *a, **env): return subprocess.run([PY, str(S / 'scripts' / script), *map(str, a)], capture_output=True, text=True, env={**os.environ, **env})
def now(h=0): return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=h)).isoformat()


class Fake(http.server.BaseHTTPRequestHandler):
    """Мини-Play: edit виден остальным только после commit."""
    def log_message(self, *a): pass
    def do(self):
        s = self.server; n = int(self.headers.get('Content-Length') or 0); body = self.rfile.read(n); p = re.sub(r'^/upload', '', self.path).split('?')[0].split('/applications/com.t.game/')[1]; s.calls.append((self.command, p)); out = {}
        if p == 'edits': s.edit = json.loads(json.dumps(s.live)); out = {'id': 'e1'}
        elif p.endswith(':validate'): pass
        elif p.endswith(':commit'): s.live = s.edit; s.commits += 1
        elif p.endswith('/bundles') and self.command == 'GET': out = {'bundles': s.edit['bundles']}
        elif p.endswith('/bundles'): b = {'versionCode': len(s.edit['bundles']) + 1, 'sha256': hashlib.sha256(body).hexdigest()}; s.edit['bundles'].append(b); out = b
        elif p.endswith('/tracks'): out = {'tracks': [{'track': k, 'releases': v} for k, v in s.edit['tracks'].items()]}
        elif '/tracks/' in p:
            t = p.split('/')[-1]
            if self.command == 'PUT':
                if s.fail: self.send_response(403); self.end_headers(); self.wfile.write(b'{"error":"owner x@y.com forbidden"}'); return
                s.edit['tracks'][t] = json.loads(body)['releases']
            elif t not in s.edit['tracks']: self.send_response(404); self.end_headers(); return
            out = {'track': t, 'releases': s.edit['tracks'][t]}
        d = json.dumps(out).encode(); self.send_response(200); self.send_header('Content-Length', str(len(d))); self.end_headers(); self.wfile.write(d)
    do_GET = do_POST = do_PUT = do_DELETE = do


class Publish(unittest.TestCase):
    def setUp(self):
        self.t = Path(tempfile.mkdtemp()); self.srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), Fake); self.srv.live = {'bundles': [], 'tracks': {}}; self.srv.calls = []; self.srv.commits = 0; self.srv.fail = False
        threading.Thread(target=self.srv.serve_forever, daemon=True).start(); self.env = {'PLAY_API_BASE': f'http://127.0.0.1:{self.srv.server_port}', 'PLAY_TEST_SKIP_AAB': '1', 'PUBLISH_OUTPUT': str(self.t)}; self.aab = self.t / 'a.aab'; self.aab.write_bytes(b'aab-bytes')
    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); shutil.rmtree(self.t)
    def approve(self, **kw):
        d = {'action': 'release', 'package': 'com.t.game', 'aab_sha256': hashlib.sha256(self.aab.read_bytes()).hexdigest(), 'track': 'internal', 'status': 'completed', 'user_fraction': None, 'approved_by': 'Alex', 'approved_at': now(-1), 'expires_at': now(5), 'statement': 'да', **kw}; f = self.t / 'ap.json'; f.write_text(json.dumps(d)); return f
    def rel(self, *x, track='internal', status='completed'): return sh('publish_play.py', 'release', '--package', 'com.t.game', '--slug', 'g', '--aab', self.aab, '--track', track, '--status', status, *x, **self.env)
    def test_dry_run_never_calls(self):
        r = self.rel('--approval', self.approve()); self.assertIn('DRY-RUN', r.stdout); self.assertEqual(self.srv.calls, [])
    def test_execute_without_approval(self):
        r = self.rel('--execute'); self.assertEqual(r.returncode, 3, r.stdout); self.assertEqual(self.srv.calls, [])
    def test_example_rejected(self):
        r = self.rel('--execute', '--approval', S / 'assets/approval.example.json'); self.assertEqual(r.returncode, 3); self.assertEqual(self.srv.calls, [])
    def test_changed_aab_rejected(self):
        a = self.approve(); self.aab.write_bytes(b'other'); self.assertEqual(self.rel('--execute', '--approval', a).returncode, 3); self.assertEqual(self.srv.calls, [])
    def test_expired_and_wrong_track(self):
        self.assertEqual(self.rel('--execute', '--approval', self.approve(expires_at=now(-1))).returncode, 3); self.assertEqual(self.rel('--execute', '--approval', self.approve(), track='production').returncode, 3); self.assertEqual(self.srv.calls, [])
    def test_release_idempotent(self):
        a = self.approve(); r = self.rel('--execute', '--approval', a); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertEqual(self.srv.commits, 1); self.assertEqual(self.srv.live['tracks']['internal'][0]['versionCodes'], ['1'])
        r = self.rel('--execute', '--approval', a); self.assertIn('повтор не нужен', r.stdout); self.assertEqual(self.srv.commits, 1); self.assertEqual(len(self.srv.live['bundles']), 1); self.assertTrue((self.t / 'g/reports/publish-log.jsonl').exists())
    def test_staged_rollout_halt(self):
        a = self.approve(track='production', status='inProgress', user_fraction=.1); r = self.rel('--execute', '--approval', a, '--fraction', '0.1', track='production', status='inProgress'); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        b = ('--package', 'com.t.game', '--slug', 'g', '--track', 'production', '--version-code', 1)
        r = sh('publish_play.py', 'rollout', *b, '--fraction', .5, '--execute', '--approval', self.approve(action='rollout', track='production', version_code=1, user_fraction=.5), **self.env); self.assertEqual(r.returncode, 0, r.stdout + r.stderr); self.assertEqual(self.srv.live['tracks']['production'][0]['userFraction'], .5)
        r = sh('publish_play.py', 'halt', *b, '--execute', '--approval', self.approve(action='halt', track='production', version_code=1), **self.env); self.assertEqual(r.returncode, 0, r.stdout); self.assertEqual(self.srv.live['tracks']['production'][0]['status'], 'halted')
    def test_error_drops_edit_and_redacts(self):
        self.srv.fail = True; r = self.rel('--execute', '--approval', self.approve()); self.assertEqual(r.returncode, 1); self.assertEqual(self.srv.commits, 0); self.assertIn(('DELETE', 'edits/e1'), self.srv.calls); self.assertNotIn('x@y.com', r.stdout + r.stderr + (self.t / 'g/reports/publish-log.jsonl').read_text())
    def test_no_key_blocked(self):
        r = sh('publish_play.py', 'status', '--package', 'com.t.game', GOOGLE_PLAY_SA_JSON='', PLAY_API_BASE='https://androidpublisher.googleapis.com'); self.assertEqual(r.returncode, 2); self.assertIn('BLOCKED', r.stdout)
    def test_key_in_git_blocked(self):
        g = self.t / 'repo'; (g / '.git').mkdir(parents=True); (g / 'k.json').write_text('{}'); r = sh('publish_play.py', 'status', '--package', 'com.t.game', GOOGLE_PLAY_SA_JSON=str(g / 'k.json'), PLAY_API_BASE='https://androidpublisher.googleapis.com'); self.assertEqual(r.returncode, 2); self.assertIn('Git', r.stdout)


class Jwt(unittest.TestCase):
    def test_openssl_pipe_sign(self):
        """Ключ через /dev/fd, подпись проверяется открытым ключом."""
        t = Path(tempfile.mkdtemp()); subprocess.run(['openssl', 'genrsa', '-out', str(t / 'k.pem'), '2048'], capture_output=True, check=True); rd, wr = os.pipe(); os.write(wr, (t / 'k.pem').read_bytes()); os.close(wr)
        s = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', f'/dev/fd/{rd}'], input=b'msg', capture_output=True, pass_fds=(rd,)); os.close(rd); self.assertEqual(s.returncode, 0, s.stderr); (t / 's').write_bytes(s.stdout); (t / 'm').write_bytes(b'msg'); subprocess.run(['openssl', 'rsa', '-in', str(t / 'k.pem'), '-pubout', '-out', str(t / 'p')], capture_output=True, check=True)
        self.assertIn('OK', subprocess.run(['openssl', 'dgst', '-sha256', '-verify', str(t / 'p'), '-signature', str(t / 's'), str(t / 'm')], capture_output=True, text=True).stdout); shutil.rmtree(t)


def pb(n, v): # мини-кодировщик protobuf
    def vi(x):
        o = b''
        while True:
            o += bytes([x & 127 | (128 if x > 127 else 0)]); x >>= 7
            if not x: return o
    if isinstance(v, int): return vi(n << 3) + vi(v)
    v = v.encode() if isinstance(v, str) else v; return vi(n << 3 | 2) + vi(len(v)) + v
def attr(k, v): return pb(4, pb(2, k) + pb(3, str(v)))
def el(name, at, kids=b''): return pb(3, name) + b''.join(attr(k, v) for k, v in at.items()) + kids
def child(e): return pb(5, pb(1, e))
def elf(align): h = bytearray(64 + 56); h[:6] = b'\x7fELF\x02\x01'; struct.pack_into('<Q', h, 32, 64); struct.pack_into('<HH', h, 54, 56, 1); struct.pack_into('<I', h, 64, 1); struct.pack_into('<Q', h, 64 + 48, align); return bytes(h)


class Aab(unittest.TestCase):
    def mk(self, target=36, align=16384, extra=(), perms=(), abi='arm64-v8a'):
        self.f = Path(tempfile.mkdtemp()) / 'x.aab'; m = el('manifest', {'package': 'com.t.game', 'versionCode': 5, 'versionName': '1.0'}, child(el('uses-sdk', {'minSdkVersion': 24, 'targetSdkVersion': target})) + child(el('application', {'debuggable': 'false'})) + b''.join(child(el('uses-permission', {'name': p})) for p in perms))
        with zipfile.ZipFile(self.f, 'w') as z:
            z.writestr('base/manifest/AndroidManifest.xml', pb(1, m)); z.writestr(f'base/lib/{abi}/a.so', elf(align))
            for n in extra: z.writestr(n, 'x')
        return self.f
    def tearDown(self): shutil.rmtree(self.f.parent)
    def chk(self, *a, **k): r = sh('validate_android.py', '--aab', self.mk(**k), *a); return r
    def test_good(self): r = self.chk(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_unsigned_release_fails(self): r = self.chk('--release'); self.assertEqual(r.returncode, 1); self.assertIn('✗ пакет подписан', r.stdout)
    def test_old_target(self): r = self.chk(target=35); self.assertIn('✗ AAB: targetSdk', r.stdout)
    def test_4k(self): self.assertIn('✗ AAB: 16 KB', self.chk(align=4096).stdout)
    def test_32bit(self): self.assertIn('✗ AAB: есть arm64', self.chk(abi='armeabi-v7a').stdout)
    def test_secret(self): self.assertIn('✗ AAB: нет ключей', self.chk(extra=['base/assets/up.jks']).stdout)
    def test_perm(self): self.assertIn('✗ AAB: нет опасных', self.chk(perms=['android.permission.CAMERA']).stdout)
    def test_version(self): self.assertIn('✗ AAB: versionCode > 5', self.chk('--last-version-code', '5').stdout)


class Listing(unittest.TestCase):
    def setUp(self):
        from PIL import Image, ImageDraw
        self.t = Path(tempfile.mkdtemp()); d = self.t / 'screenshots/default'; d.mkdir(parents=True)
        def im(sz, mode='RGB', c=0): i = Image.new(mode, sz, (30 + c, 90, 200) if mode == 'RGB' else (30, 90, 200, 255)); ImageDraw.Draw(i).ellipse((10, 10, sz[0] // 2 + c, sz[1] // 2), fill='white'); return i
        im((512, 512), 'RGBA').save(self.t / 'icon_512.png'); im((1024, 500)).save(self.t / 'feature_1024x500.png')
        for n in range(3): im((1920, 1080), c=n * 9).save(d / f'phone_{n}.png')
        self.j = {'default_locale': 'en-US', 'facts': {'multiplayer': False, 'offline': True, 'ads': False}, 'sources': {f'phone_{n}.png': 'take' for n in range(3)}, 'locales': {'en-US': {'titles': ['Idea Island: Survive', 'Write It, Live It', 'Island of Wild Ideas'], 'title': 'Idea Island: Survive', 'short': 'Type a word and survive what appears.', 'full': 'Type any word and it happens on the island. ' * 1 + 'Run, jump and outlast each disaster as ideas pile up. ' * 2}}}
    def tearDown(self): shutil.rmtree(self.t)
    def chk(self, **kw): self.j['locales']['en-US'].update(kw); (self.t / 'listing.json').write_text(json.dumps(self.j)); return sh('validate_listing.py', '--dir', self.t)
    def test_good(self): r = self.chk(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
    def test_bad_words(self): self.assertIn('без рекламных слов', self.chk(title='Best Idea Island', titles=['Best Idea Island', 'b x', 'c y']).stdout)
    def test_brand(self): self.assertIn('чужих брендов', self.chk(full='like Roblox ' * 4).stdout)
    def test_multiplayer(self): self.assertIn('мультиплеер', self.chk(full='Real players online multiplayer').stdout)
    def test_long(self): self.assertIn('краткое ≤80', self.chk(short='x' * 81).stdout)
    def test_cta(self): self.assertIn('без призыва', self.chk(short='Play now and win').stdout)
    def test_similar(self): self.assertIn('варианты различаются', self.chk(titles=['Idea Island: Survive', 'Idea Island: Survived', 'c y']).stdout)
    def test_no_source(self): self.j['sources'] = {}; self.assertIn('указан источник', self.chk().stdout)
    def test_alpha(self):
        from PIL import Image
        Image.new('RGBA', (1024, 500)).save(self.t / 'feature_1024x500.png'); self.assertIn('feature без альфы', self.chk().stdout)


class Plan(unittest.TestCase):
    def setUp(self): self.t = Path(tempfile.mkdtemp()); self.p = json.loads((S / 'assets/campaign_plan.example.json').read_text())
    def tearDown(self): shutil.rmtree(self.t)
    def go(self, *a): (self.t / 'p.json').write_text(json.dumps(self.p)); return sh('plan_campaigns.py', '--plan', self.t / 'p.json', '--out', self.t / 'o', *a)
    def test_needs_approval(self): r = self.go(); self.assertEqual(r.returncode, 3, r.stdout); self.assertTrue((self.t / 'o/budget-approval-request.json').exists())
    def test_no_budget(self): self.p['budget'] = {}; self.assertEqual(self.go().returncode, 2)
    def test_overspend(self): self.p['cells'][0]['budget'] = 900; self.assertEqual(self.go().returncode, 1)
    def test_prereg_playable(self): self.p['phase'] = 'preregistration'; r = self.go(); self.assertEqual(r.returncode, 1); self.assertIn('playable', r.stdout)
    def test_no_source(self): self.p['cells'][0]['cpi']['source'] = ''; self.assertEqual(self.go().returncode, 1)
    def test_approved(self):
        self.go(); q = json.loads((self.t / 'o/budget-approval-request.json').read_text()); q.update(approved_by='Alex', approved_at=now(-1), expires_at=now(9), statement='да'); (self.t / 'a.json').write_text(json.dumps(q)); self.assertEqual(self.go('--approval', self.t / 'a.json').returncode, 0)
        self.p['budget']['daily_cap'] = 81; self.assertEqual(self.go('--approval', self.t / 'a.json').returncode, 3)


class Evaluate(unittest.TestCase):
    def ev(self, csv, plan=None):
        t = Path(tempfile.mkdtemp()); (t / 'c.csv').write_text(csv); (t / 'p.json').write_text(json.dumps(plan or {'economics': {'max_cpi': .5, 'min_installs': 50, 'min_spend': 20, 'cpi_high': .6}, 'budget': {'total': 100, 'currency': 'USD'}})); r = sh('evaluate_campaigns.py', '--csv', t / 'c.csv', '--plan', t / 'p.json', '--out', t / 'o'); m = (t / 'o/campaign-evaluation.md'); self.md = m.read_text() if m.exists() else ''; shutil.rmtree(t); return r
    def test_decisions(self):
        r = self.ev('network,country,impressions,clicks,spend,installs\na,BR,10000,200,60,300\nb,US,9000,90,90,60\nc,PH,100,3,2,4\nd,IN,5000,10,5,0\n'); o = r.stdout
        self.assertRegex(o, r'a / BR.*SCALE'); self.assertRegex(o, r'b / US.*STOP'); self.assertRegex(o, r'c / PH.*INSUFFICIENT'); self.assertRegex(o, r'd / IN.*STOP'); self.assertIn('выше согласованного', self.md)
    def test_google_export(self):
        r = self.ev('Campaign report\n"Nov 1 - Nov 5"\nCampaign,Country,Impr.,Clicks,Cost,Installs\nX,Brazil,"10,000",100,"1,234.50",90\nTotal: account,,"10,000",100,"1,234.50",90\n'); self.assertIn('1234.50', r.stdout); self.assertEqual(r.stdout.count('1234.50'), 2)
    def test_ltv_blocked(self): self.ev('spend,installs\n50,100\n'); self.assertIn('BLOCKED', self.md)
    def test_ltv(self): self.ev('spend,installs,d1_cohort,d1_retained,d3_cohort,d3_retained,d7_cohort,d7_retained,revenue_total,dau_days\n50,400,400,120,400,60,400,36,20,1000\n'); self.assertIn('Модельный LTV30', self.md)
    def test_stats(self):
        self.assertAlmostEqual(stats.wilson(50, 100)[0], .4038, 3); lo, hi = stats.poisson(10); self.assertTrue(4.5 < lo < 5 and 18 < hi < 19); self.assertEqual(stats.n_prop(.3, .05), 323); a, b = stats.power_fit([(1, .3), (3, .3 * 3 ** -.5), (7, .3 * 7 ** -.5)]); self.assertAlmostEqual(b, -.5, 5)


class Misc(unittest.TestCase):
    def test_audit_and_release_blocked(self):
        t = Path(tempfile.mkdtemp()); (t / 'g/dist').mkdir(parents=True); (t / 'g/index.html').write_text('x'); (t / 'g/dist/index.html').write_text('<script src="https://cdn.foo-host.net/a.js">'); (t / 'g/.env').write_text('S=topsecretvalue'); e = {'PUBLISH_OUTPUT': str(t / 'o')}
        r = sh('audit_project.py', '--project', t / 'g', '--slug', 'g', **e); self.assertIn('capacitor', r.stdout, r.stderr); md = (t / 'o/g/reports/project-audit.md').read_text(); self.assertIn('cdn.foo-host.net', md); self.assertIn('.env', md); self.assertNotIn('topsecretvalue', md)
        sh('prepare_release.py', 'init', '--project', t / 'g', '--slug', 'g', '--package', 'com.t.game', **e); r = sh('prepare_release.py', 'collect', '--slug', 'g', **e); self.assertEqual(r.returncode, 0, r.stderr); r = sh('validate_release.py', '--slug', 'g', **e); self.assertNotEqual(r.returncode, 0); self.assertIn('approval.json', r.stdout); self.assertIn('Play Console', r.stdout); shutil.rmtree(t)
    def test_scaffold_dry(self):
        t = Path(tempfile.mkdtemp()); (t / 'dist').mkdir(); (t / 'dist/index.html').write_text('x'); r = sh('scaffold_android.py', '--project', t, '--app-id', 'com.t.game', '--name', 'T'); self.assertIn('План', r.stdout); self.assertFalse((t / 'node_modules').exists()); shutil.rmtree(t)


if __name__ == '__main__': unittest.main()
