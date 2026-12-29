#!/usr/bin/env python3
"""Builds every id listed in autopilot/jobs/*.json: {"ids": ["provence-5-phrases", …]}. One failure never blocks the others; technical failures are retried."""
import json, glob, os, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); Q = {v['id']: v for v in json.load(open(HERE + '/queue.json'))['videos']}
S = {}
newest = sorted(glob.glob(HERE + '/jobs/*.json'))[-1:]
for i in [i for f in newest for i in json.load(open(f))['ids']]:
    out = f'{ROOT}/build/{i}'; r = Q[i]['reel']; os.makedirs(out, exist_ok=True); why = ''
    for n in range(3):
        p = subprocess.run([sys.executable, HERE + '/episode.py', f'{ROOT}/reel-template/specs/{r}.json', out], capture_output=True, text=True); why = (p.stdout + p.stderr)[-1500:]
        if p.returncode == 0 or 'REFUSED' in why: break
        time.sleep(20 * 3 ** n)
    res = {}
    if p.returncode == 0:
        for plat in ('youtube', 'tiktok'):
            g = subprocess.run([sys.executable, HERE + '/gate.py', f'{out}/{r}.report.json', i, plat, f'{out}/{r}-{plat}.mp4'], capture_output=True, text=True); res[plat] = json.loads(g.stdout) if g.stdout.startswith('{') else {'result': 'ERROR', 'reasons': [g.stderr[-600:]]}
        if all(x['result'] == 'PASS' for x in res.values()): open(out + '/PASS', 'w').write('ok')
    S[i] = res or {'result': 'REFUSED' if 'REFUSED' in why else 'ERROR', 'why': why[-600:]}; print(i, json.dumps(S[i], ensure_ascii=False), flush=True)
json.dump(S, open(f'{ROOT}/build/summary.json', 'w'), ensure_ascii=False, indent=1)
