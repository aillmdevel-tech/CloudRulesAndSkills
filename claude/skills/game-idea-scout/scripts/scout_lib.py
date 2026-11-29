"""Shared helpers: snapshot naming and fair comparison.
Online swings by hour and by weekday, so growth is only counted between snapshots taken at the same time of day (±2 h)."""
import datetime as dt, glob, json, os, statistics, time, urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (Macintosh) AppleWebKit/537.36 Chrome/130 Safari/537.36', 'Accept-Language': 'en'}


def get(u, as_json=True, tries=4):
    for i in range(tries):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read()
            return json.loads(b) if as_json else b.decode('utf8', 'replace')
        except Exception as e:
            err = e; time.sleep((20 if '429' in str(e) else 1.5) * (i + 1))
    raise RuntimeError(f'{u[:90]}: {err}')


def save(out, data):
    """Every run gets its own file, so a manual snapshot never overwrites the 10:00 one."""
    os.makedirs(out, exist_ok=True); now = dt.datetime.now()
    p = os.path.join(out, now.strftime('%Y-%m-%dT%H%M') + '.json')
    json.dump(dict(date=now.date().isoformat(), taken=now.isoformat(timespec='minutes'), **data), open(p, 'w'), ensure_ascii=False, indent=0)
    return p


def load(out):
    """[(taken, data)] oldest first; files without `taken` use the file time (same day as the name) or 10:00."""
    r = []
    for p in glob.glob(os.path.join(out, '20*.json')):
        d = json.load(open(p))
        if d.get('taken'): t = dt.datetime.fromisoformat(d['taken'])
        else:
            t = dt.datetime.fromtimestamp(os.path.getmtime(p))
            if t.date().isoformat() != d['date']: t = dt.datetime.fromisoformat(d['date'] + 'T10:00')
        r.append((t, d))
    return sorted(r, key=lambda x: x[0])


def same_hour(a, b):
    m = abs((a.hour * 60 + a.minute) - (b.hour * 60 + b.minute)); return min(m, 1440 - m) <= 120


def pair(snaps, days=1):
    """(old, new) with the same hour: newest possible `new`, `old` closest to `days` before it (never < 20 h). None = nothing fair."""
    for i in range(len(snaps) - 1, 0, -1):
        tn = snaps[i][0]
        c = [s for s in snaps[:i] if same_hour(s[0], tn) and (tn - s[0]).total_seconds() >= 20 * 3600]
        if c: return min(c, key=lambda s: abs((tn - s[0]).total_seconds() / 86400 - days)), snaps[i]
    return None


def drift(old, new):
    """Median change of the same games: the market's own swing (weekend, holiday)."""
    r = [new[k] / old[k] for k in new if old.get(k) and old[k] >= 300 and new[k] is not None]
    return statistics.median(r) if len(r) >= 10 else 1.0


def label(p):
    (a, _), (b, _) = p; we = lambda t: 'вых' if t.weekday() >= 5 else 'будни'
    return f"{a:%d.%m %H:%M} ({we(a)}) → {b:%d.%m %H:%M} ({we(b)})"
