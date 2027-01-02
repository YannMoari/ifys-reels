#!/usr/bin/env python3
"""Proves the voice clarity rule of 02/01/2027, without any model or video: python3 autopilot/clarity_selftest.py"""
import os, sys, json, subprocess, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import clarity as C, gate
ok = True
def T(name, cond):
    global ok; ok &= bool(cond); print('OK  ' if cond else 'FAIL', name)
S = ["Un marché dans une église ?", "Au cœur du Périgord noir, Sarlat, ville d'art et d'histoire.", "Le mercredi et le samedi matin, le marché envahit la vieille ville.", "Les étals se serrent entre les maisons de pierre.",
     "Au début des années 2000, Jean Nouvel transforme l'église Sainte-Marie.", "Elle devient un marché couvert, avec des portes de 15 mètres.", "On y va ?"]
# The real transcription of 02/01/2027 that refused a clear video (0.74)
REAL = ["Le mercredi et le samedi matin, le marché envahit la vieille ville.", "Les étales se sertent entre les maisons de pierre.", "Au début des années 2000, Jean-Nouvelle transforme l'Église Sainte-Marie.", "Elle devient un maire.",
        "Le maire est un maire.", "Le maire est un maire.", "L'Église Sainte-Marie.", "Elle devient un marché couvert avec des portes de 15 mètres.", "On y va."]
GARBLED = ["un marcher dent sune est grise", "haut peur du perigourdin sale art vile dar et distoire", "le mer credit les amis demain le marteau en vahi la pluie et vile", "les tales ce serre entrer les saisous de bière",
           "aux debu des ane deux mille jan nouvelle trans form legume sinte marie", "elle de vient un marchait ou verre avec des porcs de quinze maitres", "on y va"]
SKIP = S[:3] + S[6:]; PROD = dict(outcome=C.PASSED, score=.98)
def run(stage, *heard, prod=None):
    n = []
    def f(i, h):
        def attempt():
            n.append(i)
            if isinstance(h, Exception): raise h
            return str(i), h
        return attempt
    r = C.validate(S, [f(i, h) for i, h in enumerate(heard)], stage, prod); r['calls'] = len(n); return r
a = C.assess(S, REAL); T('real case: score 0.74, transcription unreliable', round(a['score'], 2) == .74 and not a['reliable'])
T('real case: missing opening is named', 'opening missing' in ' '.join(a['problems'])); T('real case: invented text is named', 'Le maire est un maire' in ' '.join(a['problems']))
g = C.assess(S, GARBLED); T('a garbled voice, fully transcribed, is a reliable low score', g['reliable'] and g['score'] < .8)
T('skipped speech in the middle is unreliable', not C.assess(S, SKIP)['reliable']); T('empty transcription is unreliable', not C.assess(S, [])['reliable'])
T('one invented sentence is unreliable, even with a high score', (lambda x: x['score'] >= .8 and not x['reliable'])(C.assess(S, S + ["Sous-titres réalisés par la communauté d'Amara.org"])))
r = run('final', S, S, S, prod=PROD); T('clear voice: VALIDATION PASSED, nothing else run', r['outcome'] == C.PASSED and not r['findings'] and r['calls'] == 1)
r = run('final', REAL, S, S, prod=PROD); T('0.98 then 0.74: additional verification, then passed', r['outcome'] == C.PASSED and r['findings'] == [C.UNRELIABLE, C.INCONSISTENT] and r['calls'] == 2)
T('both results are in the record', r['production_score'] == .98 and round(r['first_score'], 2) == .74 and len(r['attempts']) == 2)
r = run('final', REAL, REAL, REAL, prod=PROD); T('never reliable: NEEDS MANUAL REVIEW, neither refused nor passed', r['outcome'] == C.REVIEW and C.UNRELIABLE in r['findings'] and r['calls'] == 3)
r = run('final', S + ["Sous-titres réalisés par la communauté d'Amara.org"], [], [], prod=PROD); T('an unreliable transcription with a good score does not let a video through', r['outcome'] == C.REVIEW)
r = run('final', REAL, RuntimeError('no network'), RuntimeError('no network'), prod=PROD); T('verification impossible: NEEDS MANUAL REVIEW', r['outcome'] == C.REVIEW)
r = run('final', GARBLED, GARBLED, GARBLED, prod=PROD); T('reliable but opposite to production: VALIDATION INCONSISTENT, review', r['outcome'] == C.REVIEW and C.INCONSISTENT in r['findings'])
r = run('final', GARBLED, S, S, prod=PROD); T('one reliable low score among good ones: review, never passed', r['outcome'] == C.REVIEW and C.INCONSISTENT in r['findings'])
r = run('final', REAL, GARBLED, GARBLED, prod=dict(PROD, score=.80)); T('low scores confirmed, close to production: VOICE CLARITY FAILED', r['outcome'] == C.FAILED)
r = run('final', GARBLED, S, S, prod=dict(PROD, score=round(g['score'] + .05, 2))); T('reliable low score that agrees with production: VOICE CLARITY FAILED', r['outcome'] == C.FAILED and r['calls'] == 1)
for name, p in (('missing', None), ('not passed', dict(outcome=C.REVIEW, score=.98))): T(f'production result {name}: never passed', run('final', S, S, S, prod=p)['outcome'] == C.REVIEW)
r = run('final', S, S, S, prod=dict(outcome=C.REVIEW, score=None, findings=[C.UNRELIABLE])); T('production in doubt: review even if the final check is good, and open to approval', r['outcome'] == C.REVIEW and C.approvable(r) and r['calls'] == 3)
r = run('final', GARBLED, GARBLED, S, prod=dict(outcome=C.REVIEW, score=None, findings=[C.UNRELIABLE])); T('production in doubt, results disagree: review', r['outcome'] == C.REVIEW and C.approvable(r))
r = run('final', GARBLED, GARBLED, GARBLED, prod=dict(outcome=C.REVIEW, score=None, findings=[C.UNRELIABLE])); T('production in doubt, then clearly bad: VOICE CLARITY FAILED, not open to approval', r['outcome'] == C.FAILED and not C.approvable(r))
T('missing production check alone: not open to approval', not C.approvable(run('final', S, S, S)) and not C.approvable(run('final', REAL, REAL, REAL)))
row = lambda **k: dict(dict(text='x', match=.9, ok=True, reliable=True), **k); P = lambda: run('production', S, S, S)
v, bad = C.sentences(P(), [row(), row(ok=False, match=.5, reliable=False)], .85); T('sentence with an unreliable transcription: review, not refused', v['outcome'] == C.REVIEW and not bad and C.approvable(v))
v, bad = C.sentences(P(), [row(ok=False, match=.95)], .85); T('sentence really unclear or wrong number: refused', bad == ['x']); T('older report without these fields: same limit as before', C.sentences(P(), [dict(text='x', match=.84)], .85)[1] == ['x'])
T('production, clear voice: passed', run('production', S, S, S)['outcome'] == C.PASSED); T('production, unclear voice: failed at once', (lambda r: r['outcome'] == C.FAILED and r['calls'] == 1)(run('production', GARBLED, S, S)))
T('production, unreliable first: two reliable results needed', run('production', REAL, S, S)['calls'] == 3 and run('production', REAL, S, S)['outcome'] == C.PASSED and run('production', REAL, S, REAL)['outcome'] == C.REVIEW)
T('production, unreliable then unclear twice: failed', run('production', REAL, GARBLED, GARBLED)['outcome'] == C.FAILED)
# publication safety
D = tempfile.mkdtemp(); gate.VLOG = D + '/v.json'; gate.LOG = D + '/l.json'; f = D + '/a.mp4'; open(f, 'w').write('x'); h = gate.sha(f)
import approve, shutil
gate.ALOG = D + '/a.json'; real = json.load(open(HERE + '/queue.json'))['videos']; gate.HERE = D
json.dump({'videos': [dict(id='x'), dict(id='other')] + [v for v in real if v['id'] == 'sarlat-marche-eglise']}, open(D + '/queue.json', 'w'))
src = open(HERE + '/ledger.py').read().replace('P = gate.LOG', f'gate.LOG = {gate.LOG!r}; gate.VLOG = {gate.VLOG!r}; gate.ALOG = {gate.ALOG!r}; gate.HERE = {D!r}; P = gate.LOG').replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {HERE!r}'); open(D + '/ledger.py', 'w').write(src)
start = lambda i='x', v=f, p='tiktok': subprocess.run([sys.executable, D + '/ledger.py', 'start', i, p, v], capture_output=True, text=True).returncode
def appr(*a):
    import io, contextlib
    try:
        with contextlib.redirect_stdout(io.StringIO()): approve.main(list(a)); return True
    except SystemExit: return False
V = lambda o, *fs: {'voice': dict(outcome=o, findings=list(fs), reason='test', production_recorded=True, production_score=.98, first_score=.74)}; code = h[:8]
ok_words = ('--quote', f'I listened, the voice is clear {code}', '--source', 'Sheet, column M', '--on', '2027-01-02')
def rec(i, p, v=f, w=ok_words): return appr('record', i, p, v, *w)
T('no final validation: sending and approving are stopped', start() != 0 and not rec('x', 'tiktok'))
gate.record('x', 'tiktok', h, 'REFUSED', ['VOICE CLARITY FAILED'], V(C.FAILED)); T('confirmed voice failure: approval impossible, sending stopped', not rec('x', 'tiktok') and start() != 0)
gate.record('x', 'tiktok', h, 'REFUSED', ['photo without a source'], V(C.REVIEW, C.UNRELIABLE)); T('another refusal (photo, licence…): approval impossible', not rec('x', 'tiktok'))
gate.record('x', 'tiktok', h, 'NEEDS REVIEW', [], V(C.REVIEW)); T('review without a transcription doubt: approval impossible', not rec('x', 'tiktok'))
gate.record('x', 'tiktok', h, 'NEEDS REVIEW', [], V(C.REVIEW, C.UNRELIABLE)); T('NEEDS REVIEW: blocked until approved', start() != 0)
for words in ('', f'VOICE OK', f'the voice is not clear {code}', f"la voix n'est pas claire {code}", f'is the voice clear? {code}', f'{code}', 'the voice is clear 00000000'): T(f'not a confirmation: « {words} »', not rec('x', 'tiktok', w=('--quote', words) + ok_words[2:]))
T('approval without source or date is refused', not rec('x', 'tiktok', w=ok_words[:2]) and not gate.approvals())
T('the proposed sentence is accepted', approve.confirms(approve.sentence(h), h) and approve.confirms(f"J'ai écouté, la voix est claire, version {code}", h))
T('clear written confirmation is recorded', rec('x', 'tiktok')); A = gate.approvals()[-1]
T('record: her words, version and reason', A['quote'] == ok_words[1] and A['sha256'] == h and A['exception']['findings'] == [C.UNRELIABLE] and A['exception']['final_score'] == .74 and A['source'] and A['approved_on'] == '2027-01-02')
gate.record('x', 'youtube', h, 'NEEDS REVIEW', [], V(C.REVIEW, C.INCONSISTENT)); T('approval for one platform does not cover another', gate.authorised('x', h, 'youtube')[0] is None); T('inconsistent validation can be approved too', rec('x', 'youtube') and gate.authorised('x', h, 'youtube')[0] == 'manual approval')
T('approval does not cover another video', gate.authorised('other', h, 'tiktok')[0] is None)
g2 = D + '/b.mp4'; shutil.copy(f, g2); open(g2, 'a').write('y'); h2 = gate.sha(g2); T('changed or rebuilt file: approval no longer valid', start(v=g2) != 0 and not rec('x', 'tiktok', g2))
gate.record('x', 'tiktok', h2, 'NEEDS REVIEW', [], V(C.REVIEW, C.UNRELIABLE)); T('new version: the old words do not approve it', start(v=g2) != 0 and not rec('x', 'tiktok', g2))
gate.record('x', 'tiktok', h, 'REFUSED', [], V(C.FAILED)); T('a later confirmed failure cancels the approval', gate.authorised('x', h, 'tiktok')[0] is None); gate.record('x', 'tiktok', h, 'NEEDS REVIEW', [], V(C.REVIEW, C.UNRELIABLE))
appr('revoke', 'x', 'tiktok', f, *ok_words); T('Stephanie can withdraw an approval', gate.authorised('x', h, 'tiktok')[0] is None); rec('x', 'tiktok')
gate.record('sarlat-marche-eglise', 'tiktok', h, 'NEEDS REVIEW', [], V(C.REVIEW, C.UNRELIABLE)); T('Sarlat of 02/01 stays refused: approval impossible', not rec('sarlat-marche-eglise', 'tiktok') and gate.authorised('sarlat-marche-eglise', h, 'tiktok')[0] is None)
T('approved version: sending is allowed', start() == 0); T('the log says it was a manual approval', json.load(open(gate.LOG))['items'][-1]['authorised_by'] == 'manual approval')
g3 = D + '/c.mp4'; open(g3, 'w').write('z'); gate.record('other', 'tiktok', gate.sha(g3), 'PASS', [], V(C.PASSED)); T('automatic pass still works without approval', start('other', g3) == 0)
gate.record('other', 'tiktok', gate.sha(g3), 'REFUSED', [], V(C.FAILED)); T('a later refusal wins over a pass', gate.authorised('other', gate.sha(g3), 'tiktok')[0] is None)
T('limits were not lowered', C.L['min_score'] >= .80 and gate.CFG['limits']['min_asr_match'] >= .85)
print('ALL PASSED' if ok else 'FAILURES'); sys.exit(not ok)
