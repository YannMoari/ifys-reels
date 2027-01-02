#!/usr/bin/env python3
"""Manual approval exception (Stephanie, 02/01/2027). Only for a video marked NEEDS REVIEW because of an unreliable transcription or results that disagree.
  python3 autopilot/approve.py request ID PLATFORM VIDEO                      -> the sentence Stephanie can copy once she has listened
  python3 autopilot/approve.py record  ID PLATFORM VIDEO --quote "HER WORDS" --source "where and when she wrote it" --on YYYY-MM-DD
  python3 autopilot/approve.py revoke  ID PLATFORM VIDEO --quote "HER WORDS" --source "…" --on YYYY-MM-DD
VIDEO is the file she listened to. The approval is tied to its sha256 and platform: a changed or rebuilt file has another one and needs a new validation.
Her words are copied as written. Nobody else may write them, and no score, silence or earlier message stands for them."""
import os, sys, re, json, argparse, datetime as dt
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import gate, clarity
YES = re.compile(r"\b(voice|voix)\b[^.\n]{0,40}?\b(ok|clear|claire)\b", re.I); NO = re.compile(r"\b(not|no|non|pas|unclear|never|jamais|peu|isn|n'est|if|si|unless|sauf)\b|n't|n’t|\?", re.I)

def sentence(h): return f'VOICE OK {h[:8]}'
def confirms(quote, h): return h[:8] in quote.lower() and bool(YES.search(quote)) and not NO.search(quote)

def refusal(qid, h, plat):
    """Why this file cannot be approved by hand, or None."""
    q = next((x for x in json.load(open(gate.HERE + '/queue.json'))['videos'] if x['id'] == qid), None)
    if not q: return 'unknown video'
    if q.get('hold'): return 'on hold: ' + q['hold']
    v = [i for i in gate.vlog() if i['sha256'] == h and i['platform'] == plat and i['id'] == qid]
    if not v: return 'this exact file has no final validation: run gate.py first'
    if v[-1]['result'] == 'PASS': return 'already passed: no approval needed'
    if v[-1]['result'] != 'NEEDS REVIEW': return f"{v[-1]['result']}: a confirmed failure cannot be overridden ({'; '.join(v[-1]['reasons'])})"
    if not clarity.approvable(v[-1]['final']): return 'not a doubt about the transcription: ' + '; '.join(v[-1]['reasons'])

def add(status, qid, plat, h, quote, source, on, file):
    v = [i for i in gate.vlog() if i['sha256'] == h and i['platform'] == plat][-1]; f = v['final']
    x = dict(id=qid, platform=plat, status=status, sha256=h, version=h[:8], file=os.path.basename(file), by='Stephanie', approved_on=on, quote=quote, source=source,
             exception=dict(result=f['outcome'], findings=f['findings'], reason=f['reason'], production_score=f.get('production_score'), final_score=f.get('first_score'), validated_at=v['at']),
             recorded_at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'))
    json.dump({'_doc': 'IFYS manual approvals: the written approval, the exact video version and the reason for the exception. Lines are added, never changed.', 'items': gate.approvals() + [x]}, open(gate.ALOG + '.tmp', 'w'), ensure_ascii=False, indent=1); os.replace(gate.ALOG + '.tmp', gate.ALOG); return x

def main(argv):
    a = argparse.ArgumentParser(); a.add_argument('cmd', choices=('request', 'record', 'revoke')); a.add_argument('id'); a.add_argument('platform', choices=('youtube', 'tiktok', 'instagram', 'facebook')); a.add_argument('video')
    a.add_argument('--quote', default=''); a.add_argument('--source', default=''); a.add_argument('--on', default=''); o = a.parse_args(argv); h = gate.sha(o.video)
    if o.cmd != 'revoke':
        why = refusal(o.id, h, o.platform)
        if why: sys.exit('STOP: ' + why)
    if o.cmd == 'request': print(sentence(h)); return
    if not (o.quote.strip() and o.source.strip() and re.fullmatch(r'\d{4}-\d\d-\d\d', o.on)): sys.exit('STOP: her words, where she wrote them and the date are needed')
    if o.cmd == 'record' and not confirms(o.quote, h): sys.exit(f'STOP: not a clear confirmation of this version. Expected, for example: {sentence(h)}')
    if o.cmd == 'revoke' and not [i for i in gate.approvals() if i['sha256'] == h and i['platform'] == o.platform]: sys.exit('STOP: nothing to revoke')
    print(json.dumps(add('approved' if o.cmd == 'record' else 'revoked', o.id, o.platform, h, o.quote, o.source, o.on, o.video), ensure_ascii=False, indent=1))
if __name__ == '__main__': main(sys.argv[1:])
