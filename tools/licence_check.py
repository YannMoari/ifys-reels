#!/usr/bin/env python3
"""Proof of licence for each CC0 / public-domain image (approved by the owner on 29/12/2026). Free and official source only: the Wikimedia Commons API.
  python3 tools/licence_check.py            -> checks every Wikimedia image of data/image-sources.json that has no proof yet
  python3 tools/licence_check.py --date D   -> only the images of day D
Writes, per image, « evidence »: file page, licence, licence link, author, attribution, date, sha1. A refusal is written too, with its reason.
acceptable(entry) is used by autopilot/gate.py: no complete proof = refused. CC BY / BY-SA stay refused (public credit needed: RULES § 3)."""
import json, os, re, sys, time, datetime as dt, urllib.request, urllib.parse
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); P = ROOT + '/data/image-sources.json'
UA = 'IFYS-licence-check/1.0 (https://github.com/YannMoari/ifys-reels; ifysnicosia@gmail.com)'
FREE = re.compile(r'^(cc0|cc-zero|cc-zero-1\.0|pd|pd-.+|public domain)$', re.I); PAID = re.compile(r'plus\.unsplash\.com|premium[_-]photo|shutterstock|istock|gettyimages|adobestock|alamy|depositphotos|dreamstime|123rf', re.I)
DOUBT = re.compile(r'deletion requests|missing (permission|source|evidence)|no (permission|license|source)|license review needed|copyright violation|disputed', re.I)
NEED = ('page', 'licence', 'author', 'checked', 'sha1')
text = lambda h: re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', h or '')).strip()
def name(url):
    """File title from an upload.wikimedia.org or Special:FilePath address."""
    u = urllib.parse.unquote(url.split('?')[0]); m = re.search(r'Special:FilePath/(.+)$|/wikipedia/commons/thumb/\w/\w\w/([^/]+)/|/wikipedia/commons/\w/\w\w/([^/]+)$|/wiki/File:(.+)$', u)
    return next(g for g in m.groups() if g).replace('_', ' ') if m else None
def judge(page):
    """(evidence, reason): reason is empty only when the file page itself states CC0 or public domain, without doubt or payment."""
    if 'missing' in page or not page.get('imageinfo'): return None, 'file page not found'
    i = page['imageinfo'][0]; m = {k: str(v.get('value', '')) for k, v in i.get('extmetadata', {}).items()}; cats = [c['title'] for c in page.get('categories', [])]
    ev = dict(page=i.get('descriptionurl'), licence=text(m.get('LicenseShortName')), licence_code=m.get('License', ''), licence_url=m.get('LicenseUrl', ''), author=text(m.get('Artist')) or text(m.get('Credit')), attribution_required=m.get('AttributionRequired', '').lower() == 'true', restrictions=m.get('Restrictions', ''), sha1=i.get('sha1'), checked=dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds'))
    if not ev['licence']: return ev, 'licence not stated on the file page'
    if not (FREE.match(ev['licence_code']) or FREE.match(ev['licence'])): return ev, f"licence is « {ev['licence']} », not CC0 or public domain"
    if ev['attribution_required']: return ev, 'public credit required'
    if m.get('NonFree', '').lower() == 'true': return ev, 'non-free file'
    d = [c for c in cats if DOUBT.search(c)]
    if d: return ev, 'licence in doubt: ' + d[0]
    if any(not ev.get(k) for k in NEED): return ev, 'incomplete proof: ' + ', '.join(k for k in NEED if not ev.get(k))
    return ev, ''
def acceptable(url, entry):
    """Reason for refusing an image, or '' (used by the gate)."""
    if PAID.search(url) or PAID.search(entry.get('url', '')): return 'paid or subscription image'
    lic = entry.get('licence', '')
    if lic.startswith(('Unsplash License', 'Pexels License', 'Pixabay Content License')): return ''
    if not re.match(r'(CC0|Domaine public|Public domain)\b', lic, re.I): return f'photo licence not accepted: {lic or "unknown"}'
    ev = entry.get('evidence') or {}
    if entry.get('licence_refused'): return 'photo licence refused: ' + entry['licence_refused']
    if any(not ev.get(k) for k in NEED): return 'CC0 / public domain not proven (run tools/licence_check.py)'
    if not str(ev['page']).startswith('https://commons.wikimedia.org/wiki/File:') or name(ev['page']) != name(url): return 'the proof is for another file'
    if ev.get('attribution_required') or not (FREE.match(ev.get('licence_code', '')) or FREE.match(ev['licence'])): return f"proof does not show CC0 or public domain ({ev['licence']})"
    return ''
def ask(titles):
    q = dict(action='query', format='json', maxlag='5', prop='imageinfo|categories', cllimit='500', iiprop='url|sha1|extmetadata', titles='|'.join('File:' + t for t in titles))
    for n in range(4):
        try:
            d = json.load(urllib.request.urlopen(urllib.request.Request('https://commons.wikimedia.org/w/api.php?' + urllib.parse.urlencode(q), headers={'User-Agent': UA}), timeout=40))
            if 'query' in d: norm = {x['to']: x['from'] for x in d['query'].get('normalized', [])}; return {norm.get(p['title'], p['title'])[5:]: p for p in d['query']['pages'].values()}
        except Exception as x: print('try', n + 1, x)
        if n < 3: time.sleep((30, 90, 240)[n])
    return None
if __name__ == '__main__':
    day = sys.argv[sys.argv.index('--date') + 1] if '--date' in sys.argv else None; J = json.load(open(P)); I = J['images']
    todo = {k: name(k) for k, v in I.items() if 'wikimedia.org' in k and not v.get('evidence') and (not day or v.get('date') == day)}
    if not todo: print('nothing to check'); sys.exit(0)
    t = sorted({n for n in todo.values() if n}); R = {}
    for a in range(0, len(t), 20):
        r = ask(t[a:a+20])
        if r is None: print('NOT VERIFIED: Wikimedia did not answer. Nothing is accepted without proof.'); sys.exit(2)
        R.update(r)
    bad = 0
    for k, n in todo.items():
        ev, why = judge(R.get(n, {'missing': 1})); e = I[k]
        if ev: e['evidence'] = ev; e['page'] = ev['page']
        e.pop('licence_refused', None)
        if why: e['licence_refused'] = why; bad += 1
        else: e['licence'] = 'CC0' if re.search('cc0|zero', ev['licence_code'] + ev['licence'], re.I) else 'Public domain'
        print('REFUSED' if why else 'VERIFIED', n, '|', why or f"{ev['licence']} | {ev['author'][:60]} | {ev['page']}")
    json.dump(J, open(P, 'w'), ensure_ascii=False, indent=1); sys.exit(1 if bad else 0)
