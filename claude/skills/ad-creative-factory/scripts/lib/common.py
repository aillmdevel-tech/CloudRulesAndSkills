"""Общие функции ad-creative-factory: пути, jsonl, ffprobe, вывод отчётов."""
import json, os, re, shutil, subprocess, sys, hashlib, datetime as dt
from pathlib import Path

SKILL = Path(__file__).resolve().parents[2]
TODAY = dt.date.today().isoformat()


def gamefactory() -> Path:
    """Папка GameFactory: из ~/.claude/CLAUDE.md или переменной GAMEFACTORY."""
    if os.environ.get('GAMEFACTORY'):
        return Path(os.environ['GAMEFACTORY'])
    md = Path.home() / '.claude/CLAUDE.md'
    if md.exists():
        m = re.search(r'^- GameFactory[^`]*`(.*?)`', md.read_text('utf-8'), re.M)
        if m:
            return Path(m.group(1))
    return Path.cwd()


def intel_dir() -> Path:
    """Общая база рекламных исследований (одна на все игры)."""
    d = Path(os.environ.get('MARKETING_INTEL') or gamefactory() / 'marketing-intel')
    for s in ('studies', 'evidence/sheets'):
        (d / s).mkdir(parents=True, exist_ok=True)
    return d


def out_dir(slug: str) -> Path:
    """publish-output/<slug> рядом с играми (или PUBLISH_OUTPUT)."""
    return Path(os.environ.get('PUBLISH_OUTPUT') or gamefactory().parents[1] / 'publish-output') / slug


def read_jsonl(p: Path) -> list:
    if not Path(p).exists():
        return []
    return [json.loads(l) for l in Path(p).read_text('utf-8').splitlines() if l.strip()]


def write_jsonl(p: Path, rows: list):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(str(p) + '.tmp')
    tmp.write_text(''.join(json.dumps(r, ensure_ascii=False) + '\n' for r in rows), 'utf-8')
    tmp.replace(p)


def sha256(p) -> str:
    h = hashlib.sha256()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def run(cmd, **kw):
    return subprocess.run([str(c) for c in cmd], capture_output=True, text=True, **kw)


def need(tool):
    p = shutil.which(tool)
    if not p:
        sys.exit(f'BLOCKED: не найден {tool}')
    return p


def probe(path) -> dict:
    """Сводка ffprobe: w,h,fps,dur,mb,kbps,vcodec,acodec,pix."""
    r = run(['ffprobe', '-v', 'error', '-print_format', 'json', '-show_format', '-show_streams', path], timeout=60)
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:300])
    d = json.loads(r.stdout)
    v = next((s for s in d['streams'] if s['codec_type'] == 'video'), {})
    a = next((s for s in d['streams'] if s['codec_type'] == 'audio'), {})
    n, _, k = (v.get('avg_frame_rate') or '0/1').partition('/')
    f = d['format']
    return {'w': v.get('width', 0), 'h': v.get('height', 0), 'fps': round(float(n) / float(k or 1), 2) if float(k or 1) else 0,
            'dur': float(f.get('duration') or 0), 'mb': int(f.get('size') or 0) / 1e6, 'kbps': int(f.get('bit_rate') or 0) // 1000,
            'vcodec': v.get('codec_name', ''), 'acodec': a.get('codec_name', ''), 'pix': v.get('pix_fmt', ''),
            'format': f.get('format_name', '')}


def ratio(w, h) -> str:
    if not w or not h:
        return 'n/a'
    best = min([('16:9', 16 / 9), ('9:16', 9 / 16), ('1:1', 1), ('4:5', .8), ('4:3', 4 / 3), ('3:4', .75), ('2:3', 2 / 3)], key=lambda x: abs(x[1] - w / h))
    return best[0] if abs(best[1] - w / h) < .02 else f'{w}:{h}'


class Report:
    """Копит результаты проверок: ok / fail / warn / blocked. Код возврата 0, 1 (fail), 2 (blocked)."""

    def __init__(self, title):
        self.title, self.rows = title, []

    def add(self, ok, rule, detail='', level=None):
        self.rows.append({'status': level or ('ok' if ok else 'fail'), 'rule': rule, 'detail': str(detail)})
        return ok

    def warn(self, rule, detail=''): self.add(True, rule, detail, 'warn')
    def blocked(self, rule, detail=''): self.add(True, rule, detail, 'blocked')
    def count(self, s): return sum(r['status'] == s for r in self.rows)

    @property
    def code(self):
        return 1 if self.count('fail') else 2 if self.count('blocked') else 0

    @property
    def verdict(self):
        return {0: 'PASS', 1: 'FAIL', 2: 'BLOCKED'}[self.code]

    def print(self, quiet_ok=True):
        mark = {'ok': '✓', 'fail': '✗', 'warn': '!', 'blocked': '⏳'}
        print(f'{self.title}: {self.verdict} · ✓{self.count("ok")} ✗{self.count("fail")} !{self.count("warn")} ⏳{self.count("blocked")}')
        for r in self.rows:
            if r['status'] != 'ok' or not quiet_ok:
                print(f' {mark[r["status"]]} {r["rule"]}' + (f' — {r["detail"]}' if r['detail'] else ''))

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(json.dumps({'title': self.title, 'verdict': self.verdict, 'date': TODAY, 'rows': self.rows}, ensure_ascii=False, indent=1), 'utf-8')
