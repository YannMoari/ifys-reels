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
T('production, clear voice: passed', run('production', S, S, S)['outcome'] == C.PASSED); T('production, unclear voice: failed at once', (lambda r: r['outcome'] == C.FAILED and r['calls'] == 1)(run('production', GARBLED, S, S)))
T('production, unreliable first: two reliable results needed', run('production', REAL, S, S)['calls'] == 3 and run('production', REAL, S, S)['outcome'] == C.PASSED and run('production', REAL, S, REAL)['outcome'] == C.REVIEW)
T('production, unreliable then unclear twice: failed', run('production', REAL, GARBLED, GARBLED)['outcome'] == C.FAILED)
# publication safety
D = tempfile.mkdtemp(); gate.VLOG = D + '/v.json'; gate.LOG = D + '/l.json'; f = D + '/a.mp4'; open(f, 'w').write('x'); h = gate.sha(f)
src = open(HERE + '/ledger.py').read().replace('P = gate.LOG', f'gate.LOG = {gate.LOG!r}; gate.VLOG = {gate.VLOG!r}; P = gate.LOG').replace('HERE = os.path.dirname(os.path.abspath(__file__))', f'HERE = {HERE!r}'); open(D + '/ledger.py', 'w').write(src)
start = lambda: subprocess.run([sys.executable, D + '/ledger.py', 'start', 'x', 'tiktok', f], capture_output=True, text=True).returncode
T('no final validation: sending is stopped', start() != 0)
for res in ('NEEDS REVIEW', 'REFUSED'): gate.record('x', 'tiktok', h, res, [], {}); T(f'{res}: sending is stopped', start() != 0)
gate.record('x', 'youtube', h, 'PASS', [], {}); T('a pass on another platform does not count', start() != 0)
gate.record('x', 'tiktok', h, 'PASS', [], {}); T('a later refusal wins over a pass', (gate.record('x', 'tiktok', h, 'REFUSED', [], {}), start())[1] != 0)
gate.record('x', 'tiktok', h, 'PASS', [], {}); T('final validation passed: sending is allowed', start() == 0); T('every check is kept in the log', len(gate.vlog()) == 6)
T('limits were not lowered', C.L['min_score'] >= .80 and gate.CFG['limits']['min_asr_match'] >= .85)
print('ALL PASSED' if ok else 'FAILURES'); sys.exit(not ok)
