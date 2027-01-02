#!/usr/bin/env python3
"""Publishing log with safe retries (data/distribution-log.json).
  ledger.py start ID PLATFORM FILE        -> writes « sending » BEFORE the call; refuses if already sent or possibly sent
  ledger.py ok ID PLATFORM --post ID --url URL [--scheduled]
  ledger.py fail ID PLATFORM KIND TEXT    KIND: technical (retry allowed, max 3) | refused (never retried) | unknown (timeout: look on the platform first)
  ledger.py resolve ID PLATFORM found|absent [--post ID --url URL]   after an « unknown », once the platform itself has been read"""
import sys, os, json, argparse, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); import gate
P = gate.LOG; MAX = gate.CFG['max_attempts']; now = lambda: dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def save(L): json.dump({'_doc': 'IFYS distribution log: one entry per item and platform. Never delete a line.', 'items': L}, open(P + '.tmp', 'w'), ensure_ascii=False, indent=1); os.replace(P + '.tmp', P)
a = argparse.ArgumentParser(); a.add_argument('cmd'); a.add_argument('id'); a.add_argument('platform'); a.add_argument('rest', nargs='*'); a.add_argument('--post'); a.add_argument('--url'); a.add_argument('--scheduled', action='store_true'); o = a.parse_args()
L = gate.log(); x = next((i for i in L if (i['id'], i['platform']) == (o.id, o.platform)), None)
if o.cmd == 'start':
    d = gate.dup(o.id, o.platform, gate.sha(o.rest[0]))
    if d: sys.exit('STOP: ' + d)
    how, why = gate.authorised(o.id, gate.sha(o.rest[0]), o.platform) if o.platform in ('youtube', 'tiktok') else ('pin check', '')
    if not how: sys.exit('STOP: ' + why)
    if x and x['status'] == 'refused': sys.exit('STOP: refused earlier, needs a correction')
    if x and x['attempts'] >= MAX: sys.exit(f'STOP: {MAX} attempts used')
    if not x: x = dict(id=o.id, platform=o.platform, attempts=0, history=[]); L.append(x)
    x.update(status='sending', at=now(), sha256=gate.sha(o.rest[0])); x['authorised_by'] = how; x['attempts'] += 1
elif not x: sys.exit('STOP: no such entry')
elif o.cmd == 'ok':
    if not (o.post or o.url): sys.exit('STOP: a publication needs the id or link the platform returned')
    x.update(status='scheduled' if o.scheduled else 'published', at=now(), post_id=o.post, url=o.url)
elif o.cmd == 'fail':
    k = o.rest[0]; assert k in ('technical', 'refused', 'unknown'); x.update(status={'technical': 'failed'}.get(k, k), at=now(), error=' '.join(o.rest[1:])[:300])
elif o.cmd == 'resolve':
    x.update(status='published' if o.rest[0] == 'found' else 'failed', at=now(), post_id=o.post, url=o.url)
else: sys.exit('unknown command')
x['history'].append([now(), x['status']]); save(L); print(json.dumps({k: v for k, v in x.items() if k != 'history'}, ensure_ascii=False))
