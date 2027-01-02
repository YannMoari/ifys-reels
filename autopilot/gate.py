#!/usr/bin/env python3
"""BLOCKING gate. Only exit 0 (PASS) may be published. Exit 1 = REFUSED. Exit 2 = NEEDS REVIEW: voice clarity could not be established (clarity.py),
a person listens; nothing is published without a manual approval of exactly this file (approve.py). Any other exit = ERROR, not published either. The reasons go into the report email.
  python3 autopilot/gate.py REPORT.json QUEUE_ID PLATFORM VIDEO     (final check; adds both results to data/validation-log.json)
  … --stage production                                              (during the build)
  python3 autopilot/gate.py --authorised QUEUE_ID PLATFORM VIDEO    (passed, or approved by hand: approve.py)
  python3 autopilot/gate.py --pin QUEUE_ID IMAGE                    (Pinterest)"""
import sys, os, re, json, hashlib, subprocess, difflib
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE); sys.path.insert(0, ROOT + '/tools')
import licence_check, clarity
CFG = json.load(open(HERE + '/config.json')); LOG = ROOT + '/data/distribution-log.json'; VLOG = ROOT + '/data/validation-log.json'; ALOG = ROOT + '/data/manual-approvals.json'
BANKS = re.compile(r'unsplash|pexels|pixabay|wikimedia|shutterstock|istock|getty|freepik|📷', re.I)
BAD = ('partagez', 'share this', 'eleni', 'institut français', 'tag a friend')
OKLIC = ('Unsplash License', 'Pexels License', 'Pixabay Content License')
sha = lambda f: hashlib.sha256(open(f, 'rb').read()).hexdigest()
def log(): return json.load(open(LOG))['items'] if os.path.exists(LOG) else []
def vlog(): return json.load(open(VLOG))['items'] if os.path.exists(VLOG) else []
def record(qid, plat, h, res, e, info):
    """Both results of the voice clarity rule, kept for every final check. Lines are added, never changed."""
    import datetime as dt; v = info.get('voice') or {}
    x = dict(id=qid, platform=plat, at=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'), sha256=h, result=res, reasons=e + info.get('review', []), production=info.get('production'), final=v)
    json.dump({'_doc': 'IFYS validation log: production and final voice clarity of every video checked before publication. Never delete a line.', 'items': vlog() + [x]}, open(VLOG + '.tmp', 'w'), ensure_ascii=False, indent=1); os.replace(VLOG + '.tmp', VLOG)
def validated(h, plat):
    """The last final check of exactly this file on this platform is a PASS."""
    x = [i for i in vlog() if i['sha256'] == h and i['platform'] == plat]; return bool(x) and x[-1]['result'] == 'PASS'
def approvals(): return json.load(open(ALOG))['items'] if os.path.exists(ALOG) else []
def authorised(qid, h, plat):
    """The only two ways to be published -> (how or None, why). Exactly this file: another sha256 has no validation and no approval."""
    q = next((x for x in json.load(open(HERE + '/queue.json'))['videos'] if x['id'] == qid), {})
    if q.get('hold'): return None, 'on hold: ' + q['hold']
    if validated(h, plat): return 'automatic validation', 'final validation passed'
    v = [i for i in vlog() if i['sha256'] == h and i['platform'] == plat]; a = [i for i in approvals() if i['sha256'] == h and i['platform'] == plat and i['id'] == qid]
    if not v: return None, 'no passed final validation recorded for this file'
    if v[-1]['result'] != 'NEEDS REVIEW' or not clarity.approvable(v[-1]['final']): return None, f"last final validation: {v[-1]['result']}, manual approval not possible"
    if not a or a[-1]['status'] != 'approved': return None, 'waiting for Stephanie to listen and confirm in writing'
    return 'manual approval', f"approved by {a[-1]['by']} on {a[-1]['approved_on']}"
def dup(qid, plat, h=None):
    """Same item or same file already sent (or possibly sent) to this platform."""
    for x in log():
        if x['platform'] == plat and x['status'] in ('published', 'scheduled', 'sending', 'unknown') and (x['id'] == qid or (h and x.get('sha256') == h)): return f"already {x['status']} on {plat} ({x.get('url') or x.get('post_id') or x['at']})"
def text_rules(q, plat):
    e = []; t = q['text']; tags = re.findall(r'#\w+', t)
    if BANKS.search(t): e.append('image bank named in the public text')
    e += [f'forbidden wording « {b} »' for b in BAD if b in t.lower()]
    if len(tags) > 5: e.append(f'{len(tags)} hashtags (max 5)')
    if plat == 'youtube' and not (0 < len(q['title']) <= 100 and len(t) <= 5000): e.append('YouTube title or description length')
    if plat == 'tiktok' and len(t) > 2200: e.append('TikTok caption too long')
    if plat == 'tiktok' and re.search(r'DELF|DALF|IGCSE|https?://', t): e.append('sales message or link in a TikTok caption')
    if plat == 'pinterest' and not (len(q['title']) <= 100 and len(t) <= 500 and q['link'].startswith('https://ifys.nanocorp.app/')): e.append('Pin title, description or link')
    return e
def video(rep_p, qid, plat, vid, stage='final'):
    e = []; r = json.load(open(rep_p)); q = next(x for x in json.load(open(HERE + '/queue.json'))['videos'] if x['id'] == qid); s = json.load(open(f"{ROOT}/{r['spec']}")); q = dict(id=qid, hold=q.get('hold'), **q[plat])
    if q['hold']: e.append('on hold: ' + q['hold'])
    J = json.load(open(ROOT + '/data/image-sources.json'))['images']; dep = json.load(open(ROOT + '/data/image-sources.json'))
    day = os.path.basename(r['spec'])[:10]
    if r['id'] != next(x for x in json.load(open(HERE + '/queue.json'))['videos'] if x['id'] == qid)['reel']: e.append('report belongs to another Reel')
    pub = [x for x in json.load(open(ROOT + '/data/publications.json'))['items'] if x['date'] == day and x['slot'][:5].replace(':', '') == r['id'][11:15] and x['status'] == 'published' and x['platform'] == 'instagram']
    if not pub: e.append('the Reel is not recorded as published on Instagram: not approved content')
    for u in r['images']:
        k = re.sub(r'\?.*', '', u); hit = J.get(k)
        if not hit: e.append(f'photo without a source record: {k}')
        elif licence_check.acceptable(u, hit): e.append(f'{licence_check.acceptable(u, hit)}: {k}')   # CC0 / public domain only with a complete proof
    lic = open(ROOT + '/assets/music/LICENSES.md').read()
    if r['music']['file'] not in lic: e.append('music licence not verified')
    if r['music']['title'] not in q['text'] or 'Kevin MacLeod' not in q['text'] or r['music']['licence'] not in q['text']: e.append(f"music credit missing or wrong (needs {r['music']['title']}, {r['music']['licence']})")
    if r['files'].get(plat, {}).get('sha256') != sha(vid): e.append('file changed since it was checked')
    p = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,codec_name,width,height:format=duration,size', '-of', 'json', vid]))
    v = next(x for x in p['streams'] if x['codec_type'] == 'video'); d = float(p['format']['duration'])
    if (v['width'], v['height'], v['codec_name']) != (1080, 1920, 'h264') or not any(x['codec_type'] == 'audio' for x in p['streams']): e.append('wrong video format or no sound')
    if not 39 <= d <= 61: e.append(f'{d:.0f} s (rule: 40–60 s)')
    import voice
    h = sha(vid); pr = r.get('voice_validation', {}).get(plat) if stage == 'final' else None; pr = pr if (pr or {}).get('sha256') == h else None
    V = clarity.validate([x['text'] for x in r['voice']['sentences']], voice.attempts(vid), stage, pr); rv = []
    V, unclear = clarity.sentences(V, r['voice']['sentences'], CFG['limits']['min_asr_match']); e += ['a sentence is not spoken clearly: ' + x for x in unclear]
    label = ' + '.join([V['outcome'], *V['findings']]) + f": {V['reason']}" + (f" (production {pr.get('score')}, final {V['first_score']})" if pr else '')
    if V['outcome'] == clarity.FAILED: e.append(label)
    elif V['outcome'] != clarity.PASSED: rv.append(label)
    st = subprocess.run(['ffmpeg', '-i', vid, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    I = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', st)[-1]); pk = float(re.findall(r'Peak:\s+(-?[\d.]+) dBFS', st)[-1])
    if not -20 <= I <= -13 or pk > -0.3: e.append(f'sound level {I} LUFS, peak {pk}')
    bl = subprocess.run(['ffmpeg', '-i', vid, '-vf', 'crop=1080:1400:0:300,blackdetect=d=0.06:pix_th=0.06:pic_th=0.98', '-an', '-f', 'null', '-'], capture_output=True, text=True).stderr
    if 'black_start' in bl: e.append('black moment at ' + ', '.join(re.findall(r'black_start:([\d.]+)', bl)) + ' s')
    e += text_rules(q, plat); x = dup(qid, plat, h); e += [x] if x else []
    return e, dict(loudness=I, peak=pk, clear=V['score'], seconds=round(d, 1), voice=V, production=pr and {k: pr[k] for k in ('outcome', 'score', 'findings') if k in pr}, review=rv)
def pin(qid, f):
    from PIL import Image
    q = next(x for x in json.load(open(HERE + '/queue.json'))['pins'] if x['id'] == qid); e = text_rules(q, 'pinterest'); im = Image.open(f)
    if im.size != (1000, 1500): e.append(f'Pin size {im.size}')
    if sha(f) != q['sha256']: e.append('image changed since it was checked')
    if not q.get('photo') or not q.get('licence', '').startswith(OKLIC): e.append('photo licence missing')
    import datetime as dt; m = dt.date.today().isoformat()[:7]
    if sum(x['platform'] == 'pinterest' and x['at'][:7] == m for x in log()) >= CFG['limits']['pins_per_month']: e.append('monthly limit of the free Metricool plan reached')
    x = dup(qid, 'pinterest', sha(f)); e += [x] if x else []; return e, {}
if __name__ == '__main__':
    if sys.argv[1] == '--authorised':     # --authorised QUEUE_ID PLATFORM VIDEO: last look before sending or preparing
        how, why = authorised(sys.argv[2], sha(sys.argv[4]), sys.argv[3]); print(json.dumps(dict(authorised=bool(how), by=how, why=why, version=sha(sys.argv[4])[:8]), ensure_ascii=False)); sys.exit(not how)
    P = sys.argv[1] == '--pin'; stage = sys.argv[sys.argv.index('--stage') + 1] if '--stage' in sys.argv else 'final'
    e, info = pin(*sys.argv[2:4]) if P else video(*sys.argv[1:5], stage=stage)
    res = 'REFUSED' if e else 'NEEDS REVIEW' if info.get('review') else 'PASS'
    if not P and stage == 'final': record(sys.argv[2], sys.argv[3], sha(sys.argv[4]), res, e, info)
    print(json.dumps(dict(result=res, reasons=e + info.get('review', []), measures=info), ensure_ascii=False, indent=1)); sys.exit({'PASS': 0, 'REFUSED': 1, 'NEEDS REVIEW': 2}[res])
