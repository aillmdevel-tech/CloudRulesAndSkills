"""Проверка согласия Alex: каждое действие — по точным параметрам и сроку."""
import datetime as dt

ACTIONS = {'release', 'rollout', 'halt', 'listing', 'campaign'}


def check_approval(ap, want: dict) -> list:
    """Список расхождений; пусто — разрешено. want: параметры действия, которые обязаны совпасть."""
    e = []
    for k in ('action', 'approved_by', 'approved_at', 'expires_at', 'statement'):
        if not ap.get(k): e.append(f'нет {k}')
    if ap.get('example'): e.append('это образец, а не согласие')
    if ap.get('action') not in ACTIONS: e.append('неизвестное действие')
    try:
        now = dt.datetime.now(dt.timezone.utc); p = lambda s: (lambda d: d if d.tzinfo else d.replace(tzinfo=dt.timezone.utc))(dt.datetime.fromisoformat(s.replace('Z', '+00:00')))
        if ap.get('expires_at') and p(ap['expires_at']) < now: e.append('срок истёк')
        if ap.get('approved_at') and p(ap['approved_at']) > now + dt.timedelta(minutes=5): e.append('дата согласия в будущем')
    except ValueError: e.append('формат даты')
    for k, v in want.items():
        if v is None: continue
        if ap.get(k) != v: e.append(f'{k}: согласовано {ap.get(k)!r}, запрошено {v!r}')
    return e
