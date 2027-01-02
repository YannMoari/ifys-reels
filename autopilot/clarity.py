#!/usr/bin/env python3
"""Voice clarity validation – mandatory rule (Stephanie, 02/01/2027). Two stages: production (GitHub Actions) and final (before publication).
A score counts only when its transcription is reliable. An unreliable transcription never refuses a video and never lets one through.

outcome  : VALIDATION PASSED | VOICE CLARITY FAILED | NEEDS MANUAL REVIEW      (only the first one may be published)
findings : what was met on the way: TRANSCRIPTION UNRELIABLE, VALIDATION INCONSISTENT (kept in the record even when the video passes)

The transcriptions are made by voice.py; everything in this file is plain logic, tested by clarity_selftest.py without any model."""
import difflib, os, json
PASSED, FAILED, REVIEW = 'VALIDATION PASSED', 'VOICE CLARITY FAILED', 'NEEDS MANUAL REVIEW'
UNRELIABLE, INCONSISTENT = 'TRANSCRIPTION UNRELIABLE', 'VALIDATION INCONSISTENT'
HERE = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(HERE + '/config.json'))['limits']['voice_clarity']

def _letters(t):
    import voice
    return ''.join(voice._norm(t))

def _covered(a, b):
    """Letters of a and of b that belong to a common run of 3 letters or more."""
    ca, cb = [False] * len(a), [False] * len(b)
    for x, y, n in difflib.SequenceMatcher(None, a, b, autojunk=False).get_matching_blocks():
        if n >= 3: ca[x:x+n] = [True] * n; cb[y:y+n] = [True] * n
    return ca, cb

def _parts(texts, cov):
    i = 0
    for t in texts:
        n = len(_letters(t)); yield t, n, (sum(cov[i:i+n]) / n if n else 1.0); i += n

def assess(script, segments, method=''):
    """One transcription against the script (list of sentences) -> score and reliability, with the reasons."""
    heard = ' '.join(x.strip() for x in segments); a, b = ''.join(map(_letters, script)), _letters(heard); why = []
    score = difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(); ca, cb = _covered(a, b)
    S = list(_parts(script, ca)); miss = [t for i, (t, n, c) in enumerate(S) if c < L['sentence_present'] and (i < L['opening_sentences'] or n >= L['short_sentence'])]
    opening = [t for t in miss if t in script[:L['opening_sentences']]]
    if not b: why.append('nothing was transcribed')
    elif opening: why.append('opening missing: ' + ' / '.join(opening))
    if b and [t for t in miss if t not in opening]: why.append('speech skipped: ' + ' / '.join(t for t in miss if t not in opening))
    inv = [t.strip() for t, n, c in _parts(segments, cb) if n >= L['short_sentence'] and c < L['segment_known']]
    if inv: why.append('text that is not in the script: ' + ' / '.join(inv))
    return dict(method=method, score=round(score, 3), reliable=not why, problems=why, heard=heard)

def validate(script, attempts, stage, production=None, minimum=None):
    """attempts: list of functions, each returning (method, [segment texts]). The first is the usual check; the others run only when it is not enough.
    production: the recorded production result (final stage only)."""
    assert stage in ('production', 'final'); m = minimum or L['min_score']; A = []; F = []
    def note(x):
        if x not in F: F.append(x)
    def out(outcome, reason): return dict(stage=stage, outcome=outcome, score=next((x['score'] for x in reversed(A) if x['reliable']), None), first_score=A[0]['score'] if A else None, minimum=m, findings=F, reason=reason, production_recorded=stage == 'production' or bool(production), production_score=(production or {}).get('score'), attempts=A)
    def listen(f):
        try: A.append(assess(script, f()[1], f.__name__))
        except Exception as e: A.append(dict(method=f.__name__, score=None, reliable=False, problems=[f'attempt not possible: {type(e).__name__} {e}'[:200]], heard=''))
        if not A[-1]['reliable']: note(UNRELIABLE)
        return A[-1]
    ps = (production or {}).get('score'); far = lambda s: ps is not None and abs(s - ps) > L['max_gap']
    x = listen(attempts[0])
    held = None
    if stage == 'final' and ((production or {}).get('outcome') != PASSED or ps is None):
        held = 'the production check is not recorded for this file' if not production else 'the production check did not settle it'
        for n in (production or {}).get('findings') or []: note(n)
    if far(x['score'] if x['score'] is not None else 0): note(INCONSISTENT)   # compared even when the transcription is unreliable: 0.98 against 0.74 must be looked into
    if x['reliable'] and INCONSISTENT not in F and not held: return out(PASSED, 'clear') if x['score'] >= m else out(FAILED, f"score {x['score']:.2f}, minimum {m:.2f}")
    # Additional verification. To pass: two reliable results that agree (the production one may be one of them) and no reliable one against.
    for f in attempts[1:]:
        listen(f)
        if held: continue   # every check is made, so that a real failure cannot be taken for a doubt
        R = [r['score'] for r in A if r['reliable']]; E = R + ([ps] if stage == 'final' else [])
        if A[-1]['reliable'] and min(E) >= m and sum(abs(e - R[-1]) <= L['max_gap'] for e in E) >= 2: return out(PASSED, 'clear: confirmed by additional verification')
        if stage == 'production' and len(R) >= 2 and max(R) < m: return out(FAILED, f'score {max(R):.2f}, minimum {m:.2f}, confirmed by additional verification')
        if stage == 'final' and len(R) >= 2 and max(R) < m and not any(far(s) for s in R): return out(FAILED, f'score {max(R):.2f}, minimum {m:.2f}, confirmed by additional verification')
    R = [r['score'] for r in A if r['reliable']]
    if held and len(R) >= 2 and max(R) < m: return out(FAILED, f'score {max(R):.2f}, minimum {m:.2f}, confirmed by additional verification')
    if R and (min(R) < m or max(R + ([ps] if ps is not None else [])) - min(R) > L['max_gap']): note(INCONSISTENT)
    return out(REVIEW, held if held else 'no reliable transcription could be obtained' if not R else 'the checks do not agree' if INCONSISTENT in F else 'only one reliable transcription: not enough to decide')

def sentences(v, rows, minimum):
    """Adds the sentence checks of the narration to a result -> (result, sentences that really failed). A sentence whose transcription stayed unreliable asks for a review."""
    bad = [x for x in rows if not x.get('ok', x['match'] >= minimum)]; lost = [x for x in bad if not x.get('reliable', True)]
    if lost and v['outcome'] != FAILED:
        v.update(outcome=REVIEW, reason='sentence not verified: ' + ' / '.join(x['text'] for x in lost)); v['findings'] += [UNRELIABLE] * (UNRELIABLE not in v['findings'])
    return v, [x['text'] for x in bad if x not in lost]

def approvable(v):
    """Manual approval is open only for a doubt (unreliable transcription or results that disagree), never for a confirmed failure or a missing check."""
    return v.get('outcome') == REVIEW and v.get('production_recorded', False) and bool({UNRELIABLE, INCONSISTENT} & set(v.get('findings') or []))
