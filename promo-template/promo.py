#!/usr/bin/env python3
"""IFYS – « Le Carnet s'ouvre » : the end-of-day Carnet promo Reel (validated by Stephanie, 17/12/2026).

Usage:  python3 promo-template/promo.py spec.json OUT.mp4
Builds a 1080x1920, 30 fps, ~16 s Reel from the day's hero photo and the day's REAL Carnet cards
(4:5 carousel JPEGs). Nothing is redesigned: IFYS pill, Inter type, navy/red/gold, the Carnet's
cream cards, polaroid frame and map card. See README.md for the spec fields.
"""
import json, math, os, subprocess, sys, tempfile, urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
FONTS = os.path.join(REPO, "reel-template", "fonts")
SERIF = os.path.join(REPO, "map-template", "fonts", "Playfair.ttf")
NAVY, RED, DRED, GOLD = (21, 25, 43), (224, 70, 58), (192, 57, 43), (242, 193, 78)
CREAM, INK, GREY = (245, 239, 227), (21, 25, 43), (91, 107, 128)


def font(name, size):
    path = SERIF if name == "serif" else os.path.join(FONTS, name)
    f = ImageFont.truetype(path, size)
    if name == "serif":
        try:
            f.set_variation_by_name("Black")
        except Exception:
            pass
    return f


BLACK = lambda s: font("InterDisplay-Black.otf", s)
XB = lambda s: font("InterDisplay-ExtraBold.otf", s)
SEMI = lambda s: font("Inter-SemiBold.otf", s)
MED = lambda s: font("Inter-Medium.otf", s)


def load(src, base):
    if src.startswith("http"):
        tmp = tempfile.NamedTemporaryFile(suffix=".jpg", delete=False).name
        req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=60) as r, open(tmp, "wb") as f:
            f.write(r.read())
        src = tmp
    elif not os.path.isabs(src):
        src = os.path.join(base, src)
    return Image.open(src).convert("RGB")


def cover(im, w, h, fy=0.5):
    s = max(w / im.width, h / im.height)
    im = im.resize((max(w, round(im.width * s)), max(h, round(im.height * s))), Image.LANCZOS)
    x = (im.width - w) // 2
    y = int((im.height - h) * fy)
    return im.crop((x, y, x + w, y + h))


def ease(t):
    t = min(1, max(0, t))
    return 1 - (1 - t) ** 3


def inout(t):
    t = min(1, max(0, t))
    return t * t * (3 - 2 * t)


def text_layer(lines, width, align="left"):
    """lines = [(text, font, color, gap_after)] -> RGBA image, wrapped to width."""
    d = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
    rows = []
    for txt, f, col, gap in lines:
        words, cur = txt.split(" "), ""
        wrapped = []
        for w_ in words:
            test = (cur + " " + w_).strip()
            if d.textlength(test, font=f) <= width or not cur:
                cur = test
            else:
                wrapped.append(cur)
                cur = w_
        wrapped.append(cur)
        for i, wl in enumerate(wrapped):
            asc, desc = f.getmetrics()
            rows.append((wl, f, col, asc + desc, gap if i == len(wrapped) - 1 else 4))
    hgt = sum(r[3] + r[4] for r in rows)
    img = Image.new("RGBA", (width, hgt + 10), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    y = 0
    for wl, f, col, lh, gap in rows:
        tw = dd.textlength(wl, font=f)
        x = (width - tw) / 2 if align == "center" else 0
        dd.text((x, y), wl, font=f, fill=col)
        y += lh + gap
    return img


def shadowed(layer, radius=18, alpha=150):
    a = layer.split()[3].filter(ImageFilter.GaussianBlur(radius))
    sh = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    sh.putalpha(a.point(lambda v: v * alpha // 255))
    pad = Image.new("RGBA", layer.size, (0, 0, 0, 0))
    pad.alpha_composite(sh, (0, 6))
    pad.alpha_composite(layer)
    return pad


def pill(text, sub=None):
    f1, f2 = BLACK(40), XB(32)
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w1 = d.textlength("IFYS", font=f1) + 44
    w2 = d.textlength(text, font=f2) + 76
    img = Image.new("RGBA", (int(w1 + w2), 76), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle((0, 0, w1 + w2, 75), radius=38, fill=(255, 255, 255, 240))
    dd.rounded_rectangle((0, 0, w1 + 30, 75), radius=38, fill=NAVY)
    dd.rectangle((w1, 0, w1 + 30, 75), fill=(255, 255, 255, 240))
    dd.text((22, 14), "IFY", font=f1, fill="white")
    dd.text((22 + d.textlength("IFY", font=f1), 14), "S", font=f1, fill=RED)
    dd.ellipse((w1 + 14, 26, w1 + 38, 50), fill=RED)
    dd.text((w1 + 50, 18), text, font=f2, fill=NAVY)
    return img


def chip(text, bg, fg, active=True):
    f = XB(34)
    d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    w = int(d.textlength(text, font=f) + 56)
    img = Image.new("RGBA", (w, 70), (0, 0, 0, 0))
    dd = ImageDraw.Draw(img)
    dd.rounded_rectangle((0, 0, w - 1, 69), radius=35, fill=bg if active else (255, 255, 255, 46))
    dd.text((28, 14), text, font=f, fill=fg if active else (255, 255, 255, 150))
    return img


def card_shadow(card, rot):
    pad = 60
    base = Image.new("RGBA", (card.width + 2 * pad, card.height + 2 * pad), (0, 0, 0, 0))
    sh = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).rounded_rectangle((pad + 6, pad + 18, pad + card.width + 6, pad + card.height + 18), 8, fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(22))
    base.alpha_composite(sh)
    base.paste(card.convert("RGBA"), (pad, pad))
    return base.rotate(rot, resample=Image.BICUBIC, expand=True)


def paste_center(frame, img, cx, cy, alpha=1.0):
    if alpha <= 0:
        return
    if alpha < 1:
        img = img.copy()
        img.putalpha(img.split()[3].point(lambda v: int(v * alpha)))
    frame.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2)))


def main(spec_path, out):
    spec = json.load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    hero = load(spec["hero"], base)
    focus = spec.get("hero_focus_y", 0.45)
    cards = spec["cards"]
    lieux = [load(p, base) for p in cards["lieux"]][:2]
    activ = [load(p, base) for p in cards["activites"]][:2]
    saveu = [load(p, base) for p in cards["saveurs"]][:2]
    conseil = load(cards["conseils"], base)
    carte = load(cards["carte"], base)
    grid = load(cards.get("grid_cover", cards["lieux"][0]), base)

    # --- static layers
    hero_big = cover(hero, int(W * 1.12), int(H * 1.12), focus)
    grad = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(grad)
    for y in range(H):
        t = y / H
        a = 0.35 * max(0, 1 - t / 0.22) + 0.9 * max(0, (t - 0.5) / 0.5) ** 1.2
        gd.line((0, y, W, y), fill=(10, 10, 20, int(255 * min(0.92, a))))
    pill_l = pill(spec["loc"])
    def fit(txt, size, width=940):
        d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        while size > 60 and d.textlength(txt, font=BLACK(size)) > width:
            size -= 4
        return BLACK(size)
    t1 = shadowed(text_layer([(spec["title_l1"], fit(spec["title_l1"], 150), "white", 6), (spec["title_l2"], fit(spec["title_l2"], 112), GOLD, 0)], 940))
    t1_sub = text_layer([(spec.get("title_sub", "Votre carnet de voyage · Your travel guide · Ο ταξιδιωτικός σου οδηγός"), SEMI(38), (232, 228, 220), 0)], 940)

    pol_w, pol_h = 760, 860
    pol_photo = cover(hero, pol_w - 36, pol_h - 36, focus)
    cream_hdr = text_layer([("CARNET DE VOYAGE", XB(34), DRED, 0)], 600)
    _lab = spec.get("carnet_label", spec["loc"].split("·")[-1].strip())
    cream_right_w = int(ImageDraw.Draw(Image.new("RGB", (1, 1))).textlength(_lab, font=XB(34))) + 4
    _cr = text_layer([(_lab, XB(34), GREY, 0)], cream_right_w)

    def cream_right_img(a):
        im = _cr.copy()
        im.putalpha(im.split()[3].point(lambda v: int(v * a)))
        return im
    t2 = text_layer([("Votre carnet de voyage", font("serif", 96), INK, 18),
                     ("« le carnet » / luh kar-NAY /", font("serif", 54), DRED, 14),
                     ("your travel notebook · το ταξιδιωτικό σημειωματάριο", MED(36), GREY, 0)], 920)

    cat_defs = [("LIEUX", lieux, RED, (255, 255, 255)), ("ACTIVITÉS", activ, (255, 255, 255), NAVY), (spec.get("cat3_label", "SAVEURS"), saveu, GOLD, NAVY)]
    flips = []
    for ci, (_, imgs, _, _) in enumerate(cat_defs):
        for im in imgs:
            c = cover(im, 760, 950, 0.0) if abs(im.width / im.height - 0.8) > 0.02 else im.resize((760, 950), Image.LANCZOS)
            flips.append((ci, c))
    rots = [-4, 3, -2, 4, -3, 2]
    flip_layers = [card_shadow(c, rots[i % 6]) for i, (_, c) in enumerate(flips)]
    flip_title = shadowed(text_layer([("Tout pour préparer votre escapade !", BLACK(80), "white", 12),
                                      ("Everything for your getaway · Ό,τι χρειάζεσαι για την απόδρασή σου", SEMI(34), (207, 201, 191), 0)], 940))

    cons = cover(conseil, W, H, 0.0) if conseil.width / conseil.height < 0.7 else None
    cons_card = None if cons else card_shadow(conseil.resize((900, int(900 * conseil.height / conseil.width)), Image.LANCZOS), -1)
    cons_box = Image.new("RGBA", (960, 250), (0, 0, 0, 0))
    ImageDraw.Draw(cons_box).rounded_rectangle((0, 0, 959, 249), 36, fill=NAVY + (245,))
    cons_box.alpha_composite(text_layer([("CONSEILS PRATIQUES", XB(40), GOLD, 12),
                                         (spec.get("cons_fr", "Adresses · accès · prix · horaires · balade en 1 jour"), SEMI(36), "white", 8),
                                         (spec.get("cons_en", "Addresses, access, prices · Διευθύνσεις, πρόσβαση, τιμές"), MED(30), (207, 201, 191), 0)], 880), (40, 36))

    map_full = cover(carte, W, H, 0.3) if carte.width / carte.height < 0.7 else None
    map_card = None if map_full else card_shadow(carte.resize((940, int(940 * carte.height / carte.width)), Image.LANCZOS), 0)

    end_title = text_layer([("Tout pour préparer", BLACK(92), "white", 0), ("votre escapade !", BLACK(92), GOLD, 16),
                            ("Everything to plan your getaway", SEMI(36), (207, 201, 191), 4),
                            ("Ό,τι χρειάζεσαι για την απόδρασή σου", SEMI(36), (207, 201, 191), 0)], 940)
    tile = 300
    grid_tiles = Image.new("RGBA", (tile * 3 + 16, int(tile * 1.25)), (0, 0, 0, 0))
    sides = [hero, grid, (saveu or activ or lieux)[0]]
    for i in range(3):
        x = i * (tile + 8)
        im = cover(sides[i], tile, int(tile * 1.25), 0.0 if i else focus)
        if i != 1:
            im = Image.blend(im, Image.new("RGB", im.size, NAVY), 0.55)
        grid_tiles.paste(im, (x, 0))
    _ct = text_layer([("Le Carnet complet → sur notre profil", BLACK(52), "white", 14),
                                    ("The full Carnet is on our profile", MED(32), (255, 227, 223), 4),
                                    ("Δες ολόκληρο το Carnet στο προφίλ μας", MED(32), (255, 227, 223), 14),
                                    ("@ifys_nicosia · IFYS", XB(32), "white", 0)], 880)
    cta = Image.new("RGBA", (960, _ct.height + 60), (0, 0, 0, 0))
    ImageDraw.Draw(cta).rounded_rectangle((0, 0, 959, cta.height - 1), 40, fill=DRED)
    cta.alpha_composite(_ct, (44, 34))

    # --- timeline (seconds)
    T1, T2, T3, T4, T5, T6 = 2.2, 4.0, 9.4, 11.4, 13.2, 16.4
    n = int(T6 * FPS)
    tmp = tempfile.mkdtemp()
    silent = not spec.get("music")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if silent:
        cmd += ["-f", "lavfi", "-t", str(T6), "-i", "anullsrc=r=44100:cl=stereo"]
    else:
        cmd += ["-i", os.path.join(base, spec["music"]) if not os.path.isabs(spec["music"]) else spec["music"]]
    cmd += ["-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart"]
    if not silent:
        cmd += ["-af", f"afade=t=in:d=0.5,afade=t=out:st={T6 - 1.2}:d=1.2"]
    cmd += [out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    sheet = []
    for fi in range(n):
        t = fi / FPS
        fr = Image.new("RGBA", (W, H), NAVY + (255,))
        if t < T2:
            # hero: Ken Burns, then shrinks into the polaroid on the cream page
            k = 1.0 + 0.06 * (t / T2)
            hb = hero_big.resize((int(W * k), int(H * k)))
            hb = hb.crop(((hb.width - W) // 2, (hb.height - H) // 2, (hb.width - W) // 2 + W, (hb.height - H) // 2 + H))
            m = inout((t - T1) / (T2 - T1 - 0.3)) if t > T1 else 0.0
            if m > 0:
                fr = Image.new("RGBA", (W, H), CREAM + (255,))
                paste_center(fr, cream_hdr, 72 + cream_hdr.width / 2, 170, m)
                fr.alpha_composite(cream_right_img(m), (W - 72 - cream_right_w, 150))
                ImageDraw.Draw(fr).line((72, 220, W - 72, 220), fill=(217, 207, 189), width=3)
                pw = int(W + (pol_w - W) * m)
                ph = int(H + (pol_h - H) * m)
                frame_img = Image.new("RGBA", (pw, ph), (255, 255, 255, 255))
                inner = cover(hero, max(1, pw - int(36 * m)), max(1, ph - int(36 * m)), focus)
                frame_img.paste(inner, (int(18 * m), int(18 * m)))
                rot = -3 * m
                fi_r = card_shadow(frame_img.convert("RGB"), rot) if m > 0.05 else frame_img
                cy = H / 2 + (300 + pol_h / 2 - H / 2) * m
                paste_center(fr, fi_r, W / 2, cy)
                paste_center(fr, t2, W / 2, 300 + pol_h + 80 + t2.height / 2 + 40 * (1 - ease((t - T1 - 0.6) / 0.6)), ease((t - T1 - 0.6) / 0.5))
            else:
                fr.paste(hb, (0, 0))
                fr.alpha_composite(grad)
                a = ease(t / 0.5)
                paste_center(fr, pill_l, 60 + pill_l.width / 2, 170, a)
                rise = 60 * (1 - ease((t - 0.2) / 0.7))
                paste_center(fr, t1, 70 + t1.width / 2, H - 470 + rise, ease((t - 0.2) / 0.6))
                paste_center(fr, t1_sub, 70 + t1_sub.width / 2, H - 250, ease((t - 0.8) / 0.6))
        elif t < T3:
            # flip through the real cards, category chips light up
            fr = Image.new("RGBA", (W, H), NAVY + (255,))
            seg = (T3 - T2) / max(1, len(flips))
            idx = min(len(flips) - 1, int((t - T2) / seg))
            local = (t - T2 - idx * seg) / seg
            for j in range(max(0, idx - 2), idx + 1):
                lay = flip_layers[j]
                if j == idx:
                    x = W / 2 + (W * 0.9) * (1 - ease(local / 0.45))
                    paste_center(fr, lay, x, 900)
                else:
                    paste_center(fr, lay, W / 2 - 14 * (idx - j), 900 - 10 * (idx - j))
            paste_center(fr, flip_title, 70 + flip_title.width / 2, 250, ease((t - T2) / 0.5))
            cur_cat = flips[idx][0]
            x = 70
            for ci, (label, _, bg, fg) in enumerate(cat_defs):
                c = chip(label, bg, fg, ci == cur_cat)
                fr.alpha_composite(c, (x, H - 300))
                x += c.width + 18
            c = chip("CONSEILS", GOLD, NAVY, False)
            fr.alpha_composite(c, (x, H - 300))
        elif t < T4:
            lt = (t - T3) / (T4 - T3)
            if cons is not None:
                k = 1 + 0.05 * lt
                im = cons.resize((int(W * k), int(H * k)))
                fr.paste(im.crop(((im.width - W) // 2, 0, (im.width - W) // 2 + W, H)), (0, 0))
            else:
                fr = Image.new("RGBA", (W, H), CREAM + (255,))
                paste_center(fr, cons_card, W / 2, 820 - 30 * lt)
            paste_center(fr, cons_box, W / 2, H - 290 + 80 * (1 - ease(lt / 0.3)), ease(lt / 0.25))
        elif t < T5:
            lt = (t - T4) / (T5 - T4)
            if map_full is not None:
                k = 1.0 + 0.08 * inout(lt)
                im = map_full.resize((int(W * k), int(H * k)))
                fr.paste(im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)), (0, 0))
            else:
                fr = Image.new("RGBA", (W, H), CREAM + (255,))
                paste_center(fr, map_card, W / 2, H / 2)
            if lt < 0.15:
                fr = Image.blend(Image.new("RGBA", (W, H), (255, 255, 255, 255)), fr, ease(lt / 0.15))
        else:
            lt = t - T5
            fr = Image.new("RGBA", (W, H), NAVY + (255,))
            paste_center(fr, end_title, 70 + end_title.width / 2, 330 + 40 * (1 - ease(lt / 0.5)), ease(lt / 0.5))
            g = grid_tiles
            gx, gy = (W - g.width) // 2, 640
            paste_center(fr, g, W / 2, gy + g.height / 2, ease((lt - 0.3) / 0.5))
            glow = 0.5 + 0.5 * math.sin(lt * 5)
            if lt > 0.5:
                ImageDraw.Draw(fr).rectangle((gx + tile + 8 - 6, gy - 6, gx + 2 * tile + 8 + 6, gy + int(tile * 1.25) + 6),
                                             outline=GOLD + (int(150 + 105 * glow),), width=8)
            paste_center(fr, cta, W / 2, H - 470 + 60 * (1 - ease((lt - 0.7) / 0.5)), ease((lt - 0.7) / 0.5))
            if t > T6 - 0.35:
                fr = Image.blend(fr, Image.new("RGBA", (W, H), NAVY + (255,)), (t - (T6 - 0.35)) / 0.35)
        rgb = fr.convert("RGB")
        p.stdin.write(rgb.tobytes())
        if fi in (int(1.4 * FPS), int(3.6 * FPS), int(6.5 * FPS), int(10.5 * FPS), int(12.5 * FPS), int(15.4 * FPS)):
            sheet.append(rgb.resize((270, 480)))
    p.stdin.close()
    if p.wait() != 0:
        sys.exit("ffmpeg failed")
    cs = Image.new("RGB", (270 * len(sheet) + 10 * (len(sheet) - 1), 480), "white")
    for i, s in enumerate(sheet):
        cs.paste(s, (i * 280, 0))
    sp = os.path.splitext(out)[0] + "-contact.jpg"
    cs.save(sp, quality=85)
    print("OK", out, f"{T6:.1f}s", "contact sheet:", sp)


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
