"""Turn a playtest trace into a replayable newbie script (first_minute.actions.json format, superset).
  trace2actions.py <run dir with trace.jsonl> [--out <project>/tools/playtest.actions.json] [--secs 120]
Times are game seconds of the run (turn mode excludes the agent's thinking), so the script replays at a human pace."""
import argparse, json, os

ap = argparse.ArgumentParser()
ap.add_argument('run'); ap.add_argument('--out'); ap.add_argument('--secs', type=float, default=0)
a = ap.parse_args()
recs = [json.loads(l) for l in open(os.path.join(a.run, 'trace.jsonl'))]
acts = []
for r in recs:
    if a.secs and r['t'] > a.secs: break
    c, t = r['cmd'], round(r['t'], 2)
    if c == 'click': x = {'t': t, 'do': 'click', 'x': r['x'], 'y': r['y']}; r.get('double') and x.update(double=True)
    elif c == 'press': x = {'t': t, 'do': 'press', 'x': r['x'], 'y': r['y'], 'ms': r['ms']}
    elif c == 'drag': x = {'t': t, 'do': 'drag', 'x': r['x'], 'y': r['y'], 'x2': r['x2'], 'y2': r['y2'], 'ms': r['ms']}
    elif c == 'key': x = {'t': t, 'do': 'hold', 'key': r['key'], 'ms': r['ms']}
    elif c == 'move': x = {'t': t, 'do': 'move', 'x': r['x'], 'y': r['y']}
    elif c == 'wheel': x = {'t': t, 'do': 'wheel', 'dy': r['dy']}
    elif c == 'type': x = {'t': t, 'do': 'type', 'text': r['text']}
    elif c == 'quit': break
    else: continue   # look / wait: the gap is in the next action's t
    acts.append(x)
summ = json.load(open(os.path.join(a.run, 'summary.json'))) if os.path.exists(os.path.join(a.run, 'summary.json')) else {}
out = a.out or os.path.join(a.run, 'actions.json')
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
with open(out, 'w') as f:
    f.write('[' + ',\n '.join(json.dumps(x, ensure_ascii=False) for x in acts) + ']\n')
print(f'{len(acts)} actions, last at {acts[-1]["t"] if acts else 0} s → {out}')
flags = ' --mobile' if summ.get('mobile') else ''
print(f'replay: replay.py --project <game> --actions {out}{flags}')
