#!/usr/bin/env python3
"""Approved Reel spec -> narrated video, one version per platform, with subtitles and texts. No manual editing.
  python3 autopilot/episode.py reel-template/specs/2026-12-26-1400.json OUTDIR [--platforms youtube tiktok instagram]
On screen: the French sentence being spoken (large) with English · Greek below = subtitles in the approved IFYS design.
Files: {id}-{platform}.mp4, {id}.fr.srt, {id}.en.srt, {id}.report.json (sources, licences, voice check, checksums)."""
import sys, os, re, json, subprocess, argparse, hashlib, copy, glob
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import voice, endcard
CFG = voice.CFG; PAD = .75; LEAD = .55

def music_for(cat, recent=()):
    """Licensed track that suits the category, avoiding the last ones used."""
    T = json.load(open(HERE + '/music.json'))['tracks']; lic = open(ROOT + '/assets/music/LICENSES.md').read()
    T = [t for t in T if t['file'] in lic and os.path.exists(f"{ROOT}/assets/music/{t['file']}")]
    if not T: raise SystemExit('REFUSED: no music with a verified licence')
    return sorted(T, key=lambda t: (cat not in t['fits'], t['file'] in recent))[0]

def category(p):
    s = json.load(open(p)).get('series', ''); slot = os.path.basename(p)[11:15]
    if 'MARCHÉ' in s and slot == '1400': return 'marche'
    return {'0600': 'lieux', '1400': 'activites', '1800': 'saveurs'}.get(slot, 'lieux')

def polish(src, cover, dst):
    """The approved cover opens the video (0.4 s, thumbnail included) and no black frame remains: a black frame takes the picture before it."""
    import cv2, numpy as np
    cap = cv2.VideoCapture(src); c = cv2.imread(cover)
    if c is None: raise SystemExit(f'REFUSED: approved cover missing {cover}')
    k = max(1080 / c.shape[1], 1920 / c.shape[0]); c = cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_AREA); y, x = (c.shape[0] - 1920) // 2, (c.shape[1] - 1080) // 2; c = c[y:y+1920, x:x+1080]
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', dst], stdin=subprocess.PIPE)
    for _ in range(12): pr.stdin.write(c.tobytes())
    good = c; fixed = 0
    while True:
        ok, a = cap.read()
        if not ok: break
        if (a[300:1700:8, ::8].max(axis=2) > 20).mean() < .02: a = good; fixed += 1
        else: good = a
        pr.stdin.write(a.tobytes())
    pr.stdin.close()
    if pr.wait(): raise RuntimeError('ffmpeg')
    return fixed

def srt(rows, path):
    f = lambda t: f'{int(t//3600):02d}:{int(t%3600//60):02d}:{int(t%60):02d},{int(t%1*1000):03d}'
    open(path, 'w').write('\n'.join(f'{i}\n{f(a)} --> {f(b)}\n{x}\n' for i, (a, b, x) in enumerate(rows, 1)))

def build(spec_path, out, platforms):
    os.makedirs(out, exist_ok=True); src = json.load(open(spec_path)); eid = os.path.basename(spec_path)[:-5]
    if src.get('mode') != 'story': raise SystemExit('REFUSED: only story Reels (since 23/12) can be narrated')
    s = copy.deepcopy(src); lines = []; bad = []
    SP = json.load(open(HERE + '/spoken.json'))
    def speak(text, override=None):
        override = override or SP.get(text)
        r = voice.say(override or text)
        if not r['ok']: bad.append(dict(text=text, heard=r['heard'], match=r['match'], numbers=r['numbers_missed'], reliable=r.get('reliable', True)))
        return r
    hook = speak(src['hook'].get('say_fr') or f"{src['hook']['l1']} {src['hook']['l2']}"); s['hook']['dur'] = round(max(3.0, hook['seconds'] + PAD + .3), 2)
    sc = []
    for x in s['scenes']:
        r = speak(x['text'], x.pop('say_fr', None)); x['dur'] = round(max(3.4, r['seconds'] + LEAD + PAD), 2); sc.append(r)
    # 40–60 s rule: short scripts breathe (the photo stays longer), long ones are refused rather than rushed
    card = sum(c.get('dur', 2.8) for c in s.get('cards', [])); gap = 40.4 - (s['hook']['dur'] + sum(x['dur'] for x in s['scenes']) + card + 6)
    if gap > 0:
        for x in s['scenes']: x['dur'] = round(x['dur'] + min(2.6, gap / len(s['scenes'])), 2)
    if gap < -20: raise SystemExit(f'REFUSED: {40.4 - gap:.0f} s, longer than 60 s')
    end = speak(src['end'].get('say_fr') or src['end']['title'])
    if any(x['reliable'] for x in bad): raise SystemExit('REFUSED (VOICE CLARITY FAILED): ' + json.dumps(bad, ensure_ascii=False))
    # a sentence whose transcription stayed unreliable does not stop the build: the gate marks the video NEEDS REVIEW, and a person can listen to it
    if end['seconds'] > 5: raise SystemExit('REFUSED: closing question too long')
    tr = music_for(category(spec_path)); s['music'] = None
    for c in s.get('cards', []):
        q = c['img']; c['img'] = q if os.path.isabs(q) else next((p for p in (f'{ROOT}/reel-template/{q}', f'{ROOT}/{q}') if os.path.exists(p)), q)
        if not os.path.exists(c['img']): raise SystemExit(f'REFUSED: map image missing {q}')
    nb = lambda x: re.sub(r' (?=[?!:;»])', '\u00a0', x).replace('« ', '«\u00a0')   # « ? » never alone on a line
    for x in s['scenes']: x['text'] = nb(x['text'])
    s['end']['title'] = nb(s['end']['title'])
    # exact timeline of reel.py
    t = 0; clips = [(0.25, hook)]; fr = [(0.25, .25 + hook['seconds'], hook['spoken'])]; en = [(0.25, .25 + hook['seconds'], src['hook']['sub'].split(' · ')[0])]
    t += s['hook']['dur'] + sum(c.get('dur', 2.8) for c in s.get('cards', []) if c.get('after') == 'hook')
    for i, (x, r) in enumerate(zip(s['scenes'], sc), 1):
        a = t + LEAD - .25; clips.append((a, r)); fr.append((a, a + r['seconds'], x['text'])); en.append((a, a + r['seconds'], x['sub'].split(' · ')[0])); t += x['dur']
        t += sum(c.get('dur', 2.8) for c in s.get('cards', []) if c.get('after') == f'scene{i}')
    clips.append((t + .4, end)); fr.append((t + .4, t + .4 + end['seconds'], src['end']['title'])); en.append((t + .4, t + .4 + end['seconds'], src['end']['sub'].split(' · ')[0])); T = round(t + 6.0, 2)
    tmp = f'{out}/{eid}.narrated.json'; json.dump(s, open(tmp, 'w'), ensure_ascii=False, indent=1)
    silent = f'{out}/{eid}.silent.mp4'
    subprocess.run([sys.executable, f'{ROOT}/reel-template/reel.py', tmp, silent], check=True)
    pol = f'{out}/{eid}.polished.mp4'; held = polish(silent, f'{ROOT}/covers/{eid}.jpg', pol); silent = pol; T = round(T + .4, 2)
    clips = [(a + .4, r) for a, r in clips]; fr = [(a + .4, b + .4, x) for a, b, x in fr]; en = [(a + .4, b + .4, x) for a, b, x in en]
    cmd = ['ffmpeg', '-v', 'error', '-y', '-stream_loop', '-1', '-i', f"{ROOT}/assets/music/{tr['file']}"]
    for _, r in clips: cmd += ['-i', r['path']]
    fl = [f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(a*1000)}|{int(a*1000)}[v{i}]" for i, (a, _) in enumerate(clips, 1)]
    fl.append(''.join(f'[v{i}]' for i in range(1, len(clips) + 1)) + f'amix=inputs={len(clips)}:normalize=0,apad,atrim=0:{T},loudnorm=I=-16:TP=-2:LRA=9,aresample=48000,asplit=2[vo][key]')
    fl.append(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=2:{T+2},asetpts=PTS-STARTPTS,volume=0.30,afade=t=in:d=1,afade=t=out:st={T-1.5}:d=1.5[m]')
    fl.append('[m][key]sidechaincompress=threshold=0.03:ratio=8:attack=40:release=500[md];[vo][md]amix=inputs=2:normalize=0,alimiter=limit=0.89[a]')
    subprocess.run(cmd + ['-filter_complex', ';'.join(fl), '-map', '[a]', '-ar', '48000', '-c:a', 'aac', '-b:a', '160k', '-t', str(T), f'{out}/{eid}.m4a'], check=True)
    master = f'{out}/{eid}-instagram.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', silent, '-i', f'{out}/{eid}.m4a', '-map', '0:v', '-map', '1:a', '-c', 'copy', '-t', str(T), '-movflags', '+faststart', master], check=True)
    files = {}
    for p in platforms:
        f = f'{out}/{eid}-{p}.mp4'
        if p in ('youtube', 'tiktok'): endcard.adapt(master, f, p)
        files[p] = dict(file=os.path.basename(f), sha256=hashlib.sha256(open(f, 'rb').read()).hexdigest())
    srt(fr, f'{out}/{eid}.fr.srt'); srt(en, f'{out}/{eid}.en.srt')
    imgs = sorted({x['img'] for x in [src['hook'], src['end']] + src['scenes']})
    rep = dict(id=eid, spec=os.path.relpath(spec_path, ROOT), seconds=T, files=files, images=imgs, music={k: tr[k] for k in ('file', 'title', 'licence', 'url')},
               voice=dict(provider=hook['provider'], sentences=[dict(text=r['spoken'], heard=r['heard'], match=r['match'], ok=r['ok'], reliable=r.get('reliable', True)) for r in [hook, *sc, end]]))
    json.dump(rep, open(f'{out}/{eid}.report.json', 'w'), ensure_ascii=False, indent=1)
    if 'instagram' not in platforms: os.remove(master)
    print('BUILT', eid, T, 's', list(files)); return rep
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('spec'); a.add_argument('out'); a.add_argument('--platforms', nargs='+', default=['youtube', 'tiktok']); o = a.parse_args()
    build(os.path.abspath(o.spec), os.path.abspath(o.out), o.platforms)
