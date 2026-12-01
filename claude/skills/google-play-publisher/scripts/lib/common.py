"""Общие функции google-play-publisher: пути, отчёт, sha256, время."""
import datetime as dt, hashlib, json, os, re, shutil, subprocess, sys
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
TODAY = dt.date.today().isoformat()


def gamefactory() -> Path:
    if os.environ.get('GAMEFACTORY'): return Path(os.environ['GAMEFACTORY'])
    md = Path.home() / '.claude/CLAUDE.md'
    m = re.search(r'^- GameFactory[^`]*`(.*?)`', md.read_text('utf-8'), re.M) if md.exists() else None
    return Path(m.group(1)) if m else Path.cwd()


def out_dir(slug) -> Path:
    """publish-output/<slug> рядом с играми (или PUBLISH_OUTPUT)."""
    return Path(os.environ.get('PUBLISH_OUTPUT') or gamefactory().parents[1] / 'publish-output') / slug


def slugify(s): return re.sub(r'[^a-z0-9]+', '-', s.lower()).strip('-')


def sha256(p):
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()


def run(cmd, **kw): return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)
def jread(p, default=None):
    p = Path(p); return json.loads(p.read_text('utf-8')) if p.exists() else default


def jwrite(p, d):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True); t = Path(str(p) + '.tmp'); t.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', 'utf-8'); t.replace(p)


def redact(s):
    """Логи без почты, токенов и ключей."""
    s = re.sub(r'[\w.+-]+@[\w-]+\.[\w.]+', '<email>', str(s)); s = re.sub(r'(?i)(bearer\s+|token["=:\s]+|password["=:\s]+)[^\s",}]+', r'\1<hidden>', s)
    return re.sub(r'-----BEGIN[\s\S]*?-----END[^-]*-----', '<key>', s)


def sdk_tool(name):
    """Инструмент Android build-tools: самый новый."""
    root = Path(os.environ.get('ANDROID_HOME') or os.environ.get('ANDROID_SDK_ROOT') or Path.home() / 'Library/Android/sdk')
    c = sorted((root / 'build-tools').glob(f'*/{name}')) if (root / 'build-tools').exists() else []
    return str(c[-1]) if c else shutil.which(name)


class Report:
    """ok / fail / warn / blocked / approval. Коды: 0 READY, 1 FAIL, 2 BLOCKED, 3 APPROVAL_REQUIRED."""
    MARK = {'ok': '✓', 'fail': '✗', 'warn': '!', 'blocked': '⏳', 'approval': '🔑'}

    def __init__(self, title): self.title, self.rows = title, []
    def add(self, ok, rule, detail='', level=None):
        self.rows.append({'status': level or ('ok' if ok else 'fail'), 'rule': rule, 'detail': str(detail)}); return bool(ok)
    def warn(self, r, d=''): self.add(True, r, d, 'warn')
    def blocked(self, r, d=''): self.add(False, r, d, 'blocked')
    def approval(self, r, d=''): self.add(False, r, d, 'approval')
    def count(self, s): return sum(r['status'] == s for r in self.rows)
    @property
    def code(self): return 1 if self.count('fail') else 2 if self.count('blocked') else 3 if self.count('approval') else 0
    @property
    def verdict(self): return {0: 'READY', 1: 'FAIL', 2: 'BLOCKED', 3: 'APPROVAL_REQUIRED'}[self.code]

    def print(self, verbose=False):
        print(f'{self.title}: {self.verdict} · ' + ' '.join(f'{m}{self.count(k)}' for k, m in self.MARK.items()))
        for r in self.rows:
            if verbose or r['status'] != 'ok': print(f' {self.MARK[r["status"]]} {r["rule"]}' + (f' — {r["detail"]}' if r['detail'] else ''))

    def save(self, p): jwrite(p, {'title': self.title, 'verdict': self.verdict, 'date': TODAY, 'rows': self.rows})
