#!/usr/bin/env python3
"""Keep every reference video/screenshot Alex sends: copy it into the project, make a storyboard, log it.

usage: media_intake.py FILE [FILE...] DEST [--note "что это"] [--force]
  DEST = <project>/references            (project media)
         <GameFactory>/DesignLibrary/inbox/<game>   (Alex's recordings of other games)
         <GameFactory>/RobloxLibrary/media         (general references with no project)
Result in DEST:
  videos/<date>_<name>.<ext> or screens/<date>_<name>.<ext>  — a copy (APFS clone: no extra disk space; the
      copy survives if the original in Downloads/Telegram is deleted). Originals are never moved or deleted.
  storyboard/<name>/first2min.jpg  — first 2 min, a frame every 3 s, with timecodes (entry, first minute)
  storyboard/<name>/sheet.jpg      — whole video, ≤ 48 frames evenly spread, with timecodes
  storyboard/<name>/f_<mmss>.jpg   — the single frames (640 px) for close looks
  MEDIA.md                         — one line per file: date, file, source, length, sha, note, storyboard
The same file (same sha) is not copied twice. Re-watch a moment later: ffmpeg -ss <sec> -i videos/<file> ...
"""
import datetime as dt, hashlib, os, re, shutil, subprocess, sys

VIDEO = {'.mp4', '.mov', '.webm', '.mkv', '.m4v', '.avi'}
IMAGE = {'.png', '.jpg', '.jpeg', '.webp', '.gif', '.heic'}


def sha(p):
    h = hashlib.sha1()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()[:10]


def slug(name):
    s = re.sub(r'[^\w\-]+', '-', os.path.splitext(name)[0], flags=re.U).strip('-').lower()
    return s[:60] or 'media'


def clone(src, dst):
    if sys.platform == 'darwin' and subprocess.run(['cp', '-c', src, dst], capture_output=True).returncode == 0: return
    shutil.copy2(src, dst)


def duration(p):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return None


def frames(video, out, times):
    os.makedirs(out, exist_ok=True); got = []
    for t in times:
        f = os.path.join(out, f'f_{int(t)//60:02d}{int(t)%60:02d}.jpg')
        if not os.path.exists(f):
            subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-ss', f'{t:.2f}', '-i', video, '-frames:v', '1', '-vf', 'scale=640:-2', '-q:v', '4', f])
        if os.path.exists(f): got.append((t, f))
    return got


def sheet(items, out, cols=6, tw=320):
    try: from PIL import Image, ImageDraw
    except ImportError: print('  (Pillow missing: single frames only)'); return
    if not items: return
    th = int(tw * 9 / 16); rows = (len(items) + cols - 1) // cols
    cs = Image.new('RGB', (cols * tw, rows * th)); d = ImageDraw.Draw(cs)
    for i, (t, f) in enumerate(items):
        x, y = (i % cols) * tw, (i // cols) * th
        cs.paste(Image.open(f).convert('RGB').resize((tw, th)), (x, y))
        d.rectangle([x, y, x + 46, y + 14], fill=(0, 0, 0)); d.text((x + 3, y + 2), f'{int(t)//60}:{int(t)%60:02d}', fill=(255, 255, 0))
    cs.save(out, quality=82)


def main():
    a = sys.argv[1:]
    if len(a) < 2 or a[0].startswith('-'): print(__doc__); return
    note = a[a.index('--note') + 1] if '--note' in a else ''
    force = '--force' in a
    a = [x for i, x in enumerate(a) if x not in ('--note', '--force') and (i == 0 or a[i - 1] != '--note')]
    *files, dest = a
    os.makedirs(dest, exist_ok=True); log = os.path.join(dest, 'MEDIA.md')
    if not os.path.exists(log):
        open(log, 'w').write('# Медиа-референсы\n\nКопии всего, что Alex прислал (оригиналы не трогаем). Скрипт: `GameFactory/tools/media_intake.py`.\n\n'
                             '| Дата | Файл | Откуда | Длина | sha | Что это | Раскадровка |\n|---|---|---|---|---|---|---|\n')
    known = open(log).read()
    for src in files:
        if not os.path.isfile(src): print(f'! нет файла: {src}'); continue
        ext = os.path.splitext(src)[1].lower(); kind = 'videos' if ext in VIDEO else 'screens' if ext in IMAGE else None
        if not kind: print(f'! не видео и не картинка: {src}'); continue
        h = sha(src)
        if h in known and not force: print(f'= уже есть ({h}): {os.path.basename(src)}'); continue
        day = dt.date.today().isoformat(); name = f'{day}_{slug(os.path.basename(src))}'
        os.makedirs(os.path.join(dest, kind), exist_ok=True)
        dst = os.path.join(dest, kind, name + ext); clone(src, dst)
        length, board = '—', '—'
        if kind == 'videos':
            dur = duration(dst)
            if dur:
                length = f'{int(dur)//60}:{int(dur)%60:02d}'
                sb = os.path.join(dest, 'storyboard', name)
                first = frames(dst, sb, [t for t in range(0, int(min(dur, 120)), 3)])
                n = min(48, max(6, int(dur // 5)))
                whole = frames(dst, sb, [dur * (i + 0.5) / n for i in range(n)])
                sheet(first, os.path.join(sb, 'first2min.jpg')); sheet(whole, os.path.join(sb, 'sheet.jpg'))
                board = os.path.relpath(sb, dest) + '/'
            else:
                length = 'битый?'; print(f'! ffprobe не читает {src} (недокачан?) — скопирован, раскадровки нет')
        rel = os.path.relpath(dst, dest)
        with open(log, 'a') as f:
            f.write(f'| {day} | `{rel}` | `{src}` | {length} | {h} | {note or "—"} | `{board}` |\n')
        known += h
        print(f'+ {rel}  ({length})  раскадровка: {board}')


main()
