#!/usr/bin/env python3
"""Proves that the gate refuses what it must refuse and that retries never publish twice. python3 autopilot/selftest.py REPORT VIDEO"""
import sys, os, json, copy, tempfile, subprocess, shutil
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import gate
rep, vid = sys.argv[1:3]; R = json.load(open(rep)); D = tempfile.mkdtemp(); gate.LOG = D + '/log.json'; gate.VLOG = D + '/v.json'; ok = True
R['voice_validation'] = {'tiktok': dict(outcome='VALIDATION PASSED', score=.98, findings=[], sha256=gate.sha(vid))}   # written by build_jobs.py
def T(name, cond):
    global ok; ok &= bool(cond); print('OK  ' if cond else 'FAIL', name)
def run(r, v=vid):
    p = D + '/r.json'; json.dump(r, open(p, 'w')); return ' | '.join(gate.video(p, 'provence-5-phrases', 'tiktok', v)[0])
T('a clean video passes', run(R) == '')
r = copy.deepcopy(R); del r['voice_validation']; p = D + '/r.json'; json.dump(r, open(p, 'w')); e, i = gate.video(p, 'provence-5-phrases', 'tiktok', vid); T('no recorded production check: NEEDS MANUAL REVIEW', not e and 'NEEDS MANUAL REVIEW' in i['review'][0])
T('voice clarity rule (clarity_selftest.py)', subprocess.run([sys.executable, HERE + '/clarity_selftest.py'], capture_output=True).returncode == 0)
r = copy.deepcopy(R); r['images'].append('https://example.com/nice.jpg'); T('photo without a source is refused', 'photo without a source' in run(r))
r = copy.deepcopy(R); r['music']['file'] = 'hit.mp3'; T('music without a licence is refused', 'music licence' in run(r))
r = copy.deepcopy(R); r['voice']['sentences'][0]['match'] = .5; T('unclear sentence is refused', 'not spoken clearly' in run(r))
shutil.copy(f"{gate.ROOT}/{R['spec']}", D + '/2099-01-01-0600.json'); r = copy.deepcopy(R); r['spec'] = os.path.relpath(D + '/2099-01-01-0600.json', gate.ROOT); r['id'] = '2099-01-01-0600'; T('unpublished, unapproved Reel is refused', 'not approved content' in run(r))
v = D + '/c.mp4'; shutil.copy(vid, v); open(v, 'ab').write(b'x'); T('changed file is refused', 'file changed' in run(R, v))
T('bank name in text is refused', gate.text_rules(dict(text='photo Unsplash', title=''), 'tiktok')); T('exam ad on TikTok is refused', gate.text_rules(dict(text='DELF courses', title=''), 'tiktok'))
src = open(HERE + '/ledger.py').read().replace('P = gate.LOG', f"gate.LOG = {gate.LOG!r}; gate.authorised = lambda i, h, p: ('test', ''); P = gate.LOG").replace("HERE = os.path.dirname(os.path.abspath(__file__))", f"HERE = {HERE!r}"); lp = D + '/ledger.py'; open(lp, 'w').write(src)
def L(*a): return subprocess.run([sys.executable, lp, *a], capture_output=True, text=True).returncode
T('first send allowed', L('start', 'x', 'tiktok', vid) == 0); T('second send while sending is stopped', L('start', 'x', 'tiktok', vid) != 0)
L('fail', 'x', 'tiktok', 'unknown', 'timeout'); T('after a timeout, no blind retry', L('start', 'x', 'tiktok', vid) != 0)
L('resolve', 'x', 'tiktok', 'absent'); T('retry allowed once the platform shows nothing', L('start', 'x', 'tiktok', vid) == 0)
L('fail', 'x', 'tiktok', 'technical', '503'); T('third attempt allowed', L('start', 'x', 'tiktok', vid) == 0); L('fail', 'x', 'tiktok', 'technical', '503'); T('fourth attempt stopped', L('start', 'x', 'tiktok', vid) != 0)
L('start', 'y', 'youtube', vid); T('success needs an id or a link', L('ok', 'y', 'youtube') != 0); L('ok', 'y', 'youtube', '--url', 'https://e'); T('published item is never sent again', L('start', 'y', 'youtube', vid) != 0)
T('same file under another name is stopped', L('start', 'z', 'youtube', vid) != 0)
T('voice: units and hours are read out', __import__('voice').spoken('À 1 913 m, de 10 h à 16 h 30') == 'À 1913 mètres, de 10 heures à 16 heures 30.')
print('ALL PASSED' if ok else 'FAILURES'); sys.exit(not ok)
