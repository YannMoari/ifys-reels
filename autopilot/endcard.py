#!/usr/bin/env python3
"""Replaces the Instagram box on the last screen (« Carnet … @ifys_nicosia ») with a follow / subscribe box. Nothing else changes.
  python3 autopilot/endcard.py in.mp4 out.mp4 youtube|tiktok"""
import sys, os, subprocess, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
FD = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'reel-template/fonts/')
TXT = {'youtube': ('Abonne-toi pour la suite !', 'Subscribe to discover France with us · Εγγράψου και ανακάλυψε τη Γαλλία'),
       'tiktok': ('Suis-nous pour la suite !', 'Follow us to discover France · Ακολούθησέ μας και ανακάλυψε τη Γαλλία')}
def wrap(d, t, f, w):
    L = []; c = ''
    for x in t.split():
        n = (c + ' ' + x).strip()
        if d.textlength(n, font=f) <= w: c = n
        else: L.append(c); c = x
    return L + [c]
def adapt(src, dst, plat):
    cap = cv2.VideoCapture(src); N = int(cap.get(7)); fps = cap.get(5); last = None
    if (int(cap.get(3)), int(cap.get(4))) != (1080, 1920): raise SystemExit('REFUSED: not 1080x1920')
    cap.set(1, max(0, N - int(fps * 1))); ok, last = cap.read()
    m = (last.min(axis=2) > 232).astype('uint8'); n, l, st, c = cv2.connectedComponentsWithStats(m, connectivity=4)
    x, y, w, h, area = [int(q) for q in st[1 + st[1:, 4].argmax()]]
    if not (650 < w < 900 and 180 < h < 480): raise SystemExit(f'REFUSED: end box not found ({x},{y},{w},{h})')
    cap.set(1, N - int(fps * 6)); k = N - int(fps * 6); b = []
    while True:
        ok, a = cap.read()
        if not ok: break
        b.append((k, float(a[y + 10:y + 18, x + 60:x + w - 60].mean()))); k += 1
    lo = min(q[1] for q in b); on = next(q[0] for i, q in enumerate(b) if q[1] > lo + 25 and all(r[1] > lo + 10 for r in b[i:-20]))
    X0, Y0, X1, Y1 = 64, y - 6, 914, y + h + 130
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((X0, Y0, X1, Y1), 34, fill=(247, 247, 250, 255))
    f1 = ImageFont.truetype(FD + 'InterDisplay-ExtraBold.otf', 50); f2 = ImageFont.truetype(FD + 'Inter-Medium.otf', 32); f3 = ImageFont.truetype(FD + 'Inter-SemiBold.otf', 31)
    W = X1 - X0 - 76; R = [(t, f1, (21, 25, 43), 62) for t in wrap(d, TXT[plat][0], f1, W)] + [(t, f2, (70, 76, 98), 43) for t in wrap(d, TXT[plat][1], f2, W)] + [('IFYS · Discover France', f3, (205, 45, 50), 42)]
    yy = Y0 + (Y1 - Y0 - sum(r[3] for r in R) - 28) // 2; pv = None
    for t, f, col, lh in R:
        if pv is not None and pv is not f: yy += 14
        d.text((X0 + 38, yy), t, font=f, fill=col); yy += lh; pv = f
    ov = np.array(im)[Y0 - 2:Y1 + 3]; al = ov[:, :, 3:4].astype('float32') / 255; rgb = ov[:, :, :3][:, :, ::-1].astype('float32')
    pr = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', str(fps), '-i', '-', '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', dst], stdin=subprocess.PIPE)
    cap = cv2.VideoCapture(src); k = 0
    while True:
        ok, a = cap.read()
        if not ok: break
        if k >= on - 9:
            t = min(1, (k - on + 10) / 6); z = a[Y0 - 2:Y1 + 3].astype('float32'); q = z * (1 - al * t) + rgb * al * t
            if k > on + 15: blk = a[Y0 - 2:Y1 + 3].max(axis=(1, 2)) < 14; q[blk] = z[blk]
            a[Y0 - 2:Y1 + 3] = q.astype('uint8')
        pr.stdin.write(a.tobytes()); k += 1
    pr.stdin.close()
    if pr.wait(): raise SystemExit('ffmpeg failed')
if __name__ == '__main__': adapt(*sys.argv[1:4])
