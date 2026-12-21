#!/usr/bin/env python3
"""IFYS Reel template v2 – OpenMontage / HyperFrames render path (validated by Stephanie 16/12/2026).

Usage:  python3 reel.py spec.json OUT.mp4
Needs:  Node >= 22 (npx), ffmpeg, Pillow, curl. HyperFrames is fetched by `npx -y hyperframes`
        (the engine of OpenMontage, https://github.com/calesthio/OpenMontage).
Story mode (21/12, « le voyage d'abord », see tools/tests/story.json): "mode":"story", hook{img,l1,l2,sub,dur?},
  scenes[{img,text (one short FR sentence),sub ("EN · GR"),place?,expr?{fr,say,en,gr} (1–3 per Reel),dur?,zone?}],
  cards (map: "after":"hook"|"sceneN"), end{...}. No quiz, no N°.
Legacy list spec (see example-2026-12-17-1400.json):
  location, series, music (local file, optional), hook{img,l1,l2,sub}, quiz{img,q,sub,options[3],answer},
  items[{img,fr,en,gr,fact}] (3–8; the FIRST item is the quiz answer), end{img,title,sub,chip,small}
  img = local path or https URL (Unsplash/Pexels/Wikimedia, free licence). Portrait or landscape both work.
Steps: builds a HyperFrames project, lints, takes a contact sheet (look at it!), renders 1080x1920 30 fps,
       mixes the music (fade in/out), compresses under 7.5 MB.
"""
import json, os, sys, shutil, subprocess, html, hashlib
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
spec = json.load(open(sys.argv[1])); OUT = os.path.abspath(sys.argv[2])
W = os.path.join(os.path.dirname(OUT) or ".", "hf_" + os.path.splitext(os.path.basename(OUT))[0].replace(" ", "_"))
shutil.rmtree(W, ignore_errors=True); os.makedirs(W + "/assets"); shutil.copytree(HERE + "/fonts", W + "/fonts")
for f in ("gsap.min.js", "grain.png"): shutil.copy(f"{HERE}/{f}", W)
e = html.escape

def img(src, name):
    p = f"{W}/assets/{name}.jpg"
    if src.startswith("http"):
        raw = p + ".raw"
        subprocess.run(["curl", "-sL", "-m", "60", "-A", "IFYSReels/2.0 (ifysnicosia@gmail.com)", "-o", raw, src], check=True)
    else:
        raw = src
    im = Image.open(raw).convert("RGB"); s = 2200 / max(im.size)
    if s < 1: im = im.resize((int(im.width * s), int(im.height * s)))
    im.save(p, quality=88)
    return f"assets/{name}.jpg"

from PIL import ImageFilter, ImageStat
def calm_zone(path):
    """'top' or 'low': which text band of the 9:16 frame has the least detail (sky, water, ground)."""
    im = Image.open(path).convert("L"); k = max(1200 / im.width, 2040 / im.height)
    im = im.resize((int(im.width * k), int(im.height * k)))
    l, t0 = (im.width - 1200) // 2 + 60, (im.height - 2040) // 2 + 60
    im = im.crop((l, t0, l + 1080, t0 + 1920)).resize((270, 480)).filter(ImageFilter.FIND_EDGES)
    top = ImageStat.Stat(im.crop((0, 78, 270, 200))).mean[0]; low = ImageStat.Stat(im.crop((0, 285, 270, 390))).mean[0]
    return "top" if top < low * 0.8 else "low"

S = []; t = 0.0
def add(kind, dur, **d):
    global t; S.append(dict(kind=kind, start=round(t, 2), dur=dur, **d)); t += dur
CARDS = spec.get("cards", [])   # map cards: [{"img": png, "after": "hook"|"answer", "dur": 2.8}]
STORY = spec.get("mode") == "story"   # 21/12: « le voyage d'abord » – one short sentence per scene, no quiz, no N°
add("hook", 4.5 if not STORY else spec["hook"].get("dur", 3.8), **{k: v for k, v in spec["hook"].items() if k != "dur"})
for c in CARDS:
    if c.get("after") == "hook": add("card", c.get("dur", 2.8), img=c["img"])
if STORY:
    for i, sc in enumerate(spec["scenes"]):
        add("story", sc.get("dur", 4.4), n=i + 1, **{k: v for k, v in sc.items() if k != "dur"})
        for c in CARDS:
            if c.get("after") == f"scene{i+1}": add("card", c.get("dur", 2.8), img=c["img"])
if not STORY: add("quiz", 4.2, **spec["quiz"])
for i, it in enumerate([] if STORY else spec["items"]):
    add("item", 4.8 if i == 0 else 4.4, n=i + 1, reveal=(i == 0), **it)
    if i == 0:
        for c in CARDS:
            if c.get("after") == "answer": add("card", c.get("dur", 2.8), img=c["img"])
add("end", 6.0, **spec["end"]); T = round(t, 2); OV = 0.6
ENTR = [("opacity:0,scale:1.25", "opacity:1,scale:1"), ("opacity:0,x:140", "opacity:1,x:0"),
        ("opacity:0,y:160", "opacity:1,y:0"), ("opacity:0,scale:.86", "opacity:1,scale:1")]

FX = ["zoom", "whipL", "leak", "flash", "whipR", "focus", "burn"]
def transition(i, old, new, T):
    k = FX[(i - 1) % len(FX)]; D = OV
    if k == "zoom":
        return [f'tl.to("{old}",{{scale:2.2,opacity:0,filter:"blur(10px)",duration:{D},ease:"power3.in"}},{T});',
                f'tl.fromTo("{new}",{{scale:.55,opacity:0,filter:"blur(10px)"}},{{scale:1,opacity:1,filter:"blur(0px)",duration:{D*.75},ease:"power3.out"}},{T+D*.25});']
    if k in ("whipL", "whipR"):
        sg = -1 if k == "whipL" else 1
        return [f'tl.to("{old}",{{x:{sg*900},skewX:{-sg*10},filter:"blur(22px)",opacity:.2,duration:{D*.6},ease:"power3.in"}},{T});',
                f'tl.fromTo("{new}",{{x:{-sg*900},skewX:{sg*10},filter:"blur(22px)",opacity:0}},{{x:0,skewX:0,filter:"blur(0px)",opacity:1,duration:{D*.7},ease:"expo.out"}},{T+D*.3});']
    if k == "leak":
        return [f'tl.fromTo("#leak-warm",{{opacity:0}},{{opacity:.55,duration:{D*.5},ease:"power1.in"}},{T});',
                f'tl.fromTo("#leak-1",{{opacity:0,x:-500}},{{opacity:.95,x:200,duration:{D*.8},ease:"sine.inOut"}},{T});',
                f'tl.fromTo("#leak-2",{{opacity:0,x:400}},{{opacity:.85,x:-150,duration:{D*.9},ease:"sine.inOut"}},{T+.05});',
                f'tl.fromTo("{new}",{{opacity:0,scale:1.08}},{{opacity:1,scale:1,duration:{D*.5},ease:"power2.out"}},{T+D*.45});',
                f'tl.to("{old}",{{opacity:0,duration:{D*.4}}},{T+D*.45});',
                f'tl.to(["#leak-warm","#leak-1","#leak-2"],{{opacity:0,duration:.45,ease:"power2.out"}},{T+D*.8});']
    if k == "flash":
        return [f'tl.to("{old}",{{filter:"brightness(2.6)",scale:1.06,duration:{D*.55},ease:"power2.in"}},{T});',
                f'tl.fromTo("#flash",{{opacity:0}},{{opacity:1,duration:{D*.25},ease:"power2.in"}},{T+D*.35});',
                f'tl.set("{old}",{{opacity:0}},{T+D*.6});',
                f'tl.fromTo("{new}",{{opacity:0}},{{opacity:1,duration:.01}},{T+D*.6});',
                f'tl.to("#flash",{{opacity:0,duration:.4,ease:"power2.out"}},{T+D*.6});']
    if k == "focus":
        return [f'tl.to("{old}",{{filter:"blur(28px)",scale:1.08,opacity:0,duration:{D},ease:"power1.in"}},{T});',
                f'tl.fromTo("{new}",{{filter:"blur(28px)",scale:.94,opacity:0}},{{filter:"blur(0px)",scale:1,opacity:1,duration:{D*.9},ease:"power2.out"}},{T+D*.3});']
    return [f'tl.fromTo("#burn-a",{{opacity:0,x:600}},{{opacity:1,x:-200,duration:{D*.6},ease:"power1.in"}},{T});',
            f'tl.fromTo("#burn-b",{{opacity:0,x:700}},{{opacity:.9,x:-400,duration:{D*.7},ease:"power1.in"}},{T+.05});',
            f'tl.set("{old}",{{opacity:0}},{T+D*.55});',
            f'tl.fromTo("{new}",{{opacity:0}},{{opacity:1,duration:{D*.3}}},{T+D*.5});',
            f'tl.to(["#burn-a","#burn-b"],{{opacity:0,duration:.45,ease:"power2.out"}},{T+D*.7});']

GL = {"m": "masculin · ♂", "f": "féminin · ♀", "p": "pluriel", "n": ""}
def split_art(fr, g=None):
    import re
    m = re.match(r"^(les|des|une|un|le|la)\s+(.*)$|^(l['’])(.*)$", fr, re.I)
    if not m: return "", fr, (g or "n")
    a = m.group(1) or m.group(3); rest = m.group(2) if m.group(1) else m.group(4); k = a.lower().replace("’", "'")
    gg = g or {"le": "m", "un": "m", "la": "f", "une": "f", "les": "p", "des": "p"}.get(k, "n")
    return a, rest, gg

def letters(txt, cls, idp):
    # 21/12: each word stays whole (nowrap group) – a line may break only BETWEEN words, never inside one
    out, k = [], 0
    for wi, word in enumerate(txt.split(" ")):
        if wi: out.append(f'<span class="ch {cls}" id="{idp}-{k}">&nbsp;</span>'); k += 1
        chars = "".join(f'<span class="ch {cls}" id="{idp}-{k + j}">{e(c)}</span>' for j, c in enumerate(word)); k += len(word)
        out.append(f'<span style="display:inline-flex;flex-wrap:nowrap">{chars}</span>')
    return "".join(out)

H = []; J = []
for i, s in enumerate(S):
    sid = f"sc{i}"; st = max(0, s["start"] - (OV if i else 0)); du = s["dur"] + (OV if i else 0)
    src = img(s["img"], sid)
    inner = f'<div class="bg{" card" if s["kind"] == "card" else ""}" id="{sid}-bg" style="background-image:url({src})"></div>' + ("" if s["kind"] == "card" else '<div class="shade"></div>')
    b = st + (OV if i else 0) + 0.05
    if s["kind"] == "card": pass
    elif s["kind"] in ("hook", "end"): inner += '<div class="dim"></div>'
    if s["kind"] == "card":
        pass
    elif s["kind"] == "hook":
        inner += f'''<div class="txt top-txt"><div class="chip" id="{sid}-chip">{e(spec["series"])}</div>
<div class="line" id="{sid}-l1">{letters(s["l1"], "big", sid + "a")}</div><div class="line" id="{sid}-l2">{letters(s["l2"], "big", sid + "b")}</div>
<div class="sub" id="{sid}-sub">{e(s["sub"])}</div></div>'''
        J += [f'tl.from("#{sid}-chip",{{y:30,opacity:0,duration:.5,ease:"power3.out"}},{b+.1});',
              f'tl.from("#{sid}-l1 .ch",{{yPercent:120,opacity:0,rotation:8,duration:.5,stagger:.035,ease:"back.out(1.8)"}},{b+.3});',
              f'tl.from("#{sid}-l2 .ch",{{yPercent:120,opacity:0,rotation:8,duration:.5,stagger:.035,ease:"back.out(1.8)"}},{b+.6});',
              f'tl.from("#{sid}-sub",{{opacity:0,y:20,duration:.5}},{b+1.2});',
              f'tl.to("#{sid}-l2",{{scale:1.06,duration:.25,yoyo:true,repeat:1,ease:"power1.inOut"}},{b+2.6});']
    elif s["kind"] == "quiz":
        inner = inner.replace('class="bg"', 'class="bg blur"')
        opts = "".join(f'<div class="opt" id="{sid}-o{k}"><b>{L}</b>{e(o)}</div>' for k, (L, o) in enumerate(zip("ABC", s["options"])))
        inner += f'''<div class="txt mid-txt"><div class="mask"><div class="q" id="{sid}-q">{e(s["q"])}</div></div>
<div class="sub" id="{sid}-sub">{e(s["sub"])}</div><div class="opts">{opts}</div>
<div class="sub strong" id="{sid}-cta">Réponds en commentaire : A, B ou C ?</div></div>'''
        J += [f'tl.from("#{sid}-q",{{yPercent:110,duration:.6,ease:"power4.out"}},{b});', f'tl.from("#{sid}-sub",{{opacity:0,duration:.4}},{b+.4});']
        J += [f'tl.from("#{sid}-o{k}",{{x:-90,opacity:0,duration:.45,ease:"back.out(1.6)"}},{b+.7+k*.18});' for k in range(3)]
        J += [f'tl.from("#{sid}-cta",{{opacity:0,y:20,duration:.4}},{b+1.5});']
    elif s["kind"] == "story":
        zone = s.get("zone") or calm_zone(f"{W}/{src}")
        inner = inner.replace('<div class="shade"></div>', f'<div class="shade {zone}" id="{sid}-sh"></div>')
        place = s.get("place") or ""
        ex = s.get("expr")   # the 1–3 key French expressions of the Reel: {fr, say, en, gr}
        exh = (f'<div class="expr" id="{sid}-ex"><b>{e(ex["fr"])}</b>' + (f' <i>/ {e(ex["say"])} /</i>' if ex.get("say") else "")
               + f'<span>{e(ex["en"])} · {e(ex["gr"])}</span></div>') if ex else ""
        inner += f'''<div class="txt {zone}-txt story-txt" id="{sid}-box">{f'<div class="head"><div class="where" id="{sid}-pl">📍 {e(place)}</div></div>' if place else ""}
<div class="story" id="{sid}-t">{letters(s["text"], "sw", sid + "t")}</div>
{f'<div class="meta" id="{sid}-meta"><span>{e(s["sub"])}</span></div>' if s.get("sub") else ""}{exh}</div>'''
        b += 0.6
        if place: J += [f'tl.from("#{sid}-pl",{{x:-40,opacity:0,duration:.45,ease:"power3.out"}},{b});']
        J += [f'tl.from("#{sid}-t .ch",{{yPercent:100,opacity:0,duration:.35,stagger:.012,ease:"power3.out"}},{b+.15});']
        if s.get("sub"): J += [f'tl.from("#{sid}-meta",{{opacity:0,y:14,duration:.45}},{b+.9});']
        if ex: J += [f'tl.from("#{sid}-ex",{{scale:.7,opacity:0,duration:.5,ease:"back.out(2)"}},{b+1.2});']
        if not s.get("keep"):
            J += [f'tl.to("#{sid}-box",{{opacity:0,y:{-30 if zone == "top" else 30},duration:.5,ease:"power2.inOut"}},{st + du - .95});',
                  f'tl.to("#{sid}-sh",{{opacity:.3,duration:.5}},{st + du - .95});']
    elif s["kind"] == "item":
        rv = f'<div class="stamp" id="{sid}-stamp">RÉPONSE {e(spec["quiz"]["answer"])} ✓</div>' if s["reveal"] else ""
        art, noun, g = split_art(s["fr"], s.get("g"))
        zone = s.get("zone") or calm_zone(f"{W}/{src}")
        inner = inner.replace('<div class="shade"></div>', f'<div class="shade {zone}" id="{sid}-sh"></div>')
        place = s.get("place") or ""
        meta = (f'<span class="say2">/ {e(s["say"])} /</span>' if s.get("say") else "") + f'<span>{e(s["en"])}  ·  {e(s["gr"])}</span>'
        who = s.get("who")
        whoh = f'<div class="who {"k" if who == "enfants" else "a"}" id="{sid}-who">{"POUR LES ENFANTS" if who == "enfants" else "POUR LES GRANDS"}</div>' if who else ""
        inner += f'''<div class="txt {zone}-txt" id="{sid}-box">{rv}{whoh}<div class="head"><div class="num" id="{sid}-num">N°{s["n"]}</div>{f'<div class="where" id="{sid}-pl">📍 {e(place)}</div>' if place else ""}</div>
<div class="line wordline{" long" if len(noun) >= 10 else ""}" id="{sid}-w">{f'<span class="art {g}{" ap" if art.endswith(("'", "’")) else ""}" id="{sid}-art">{e(art)}</span>' if art else ""}{letters(noun, "word", sid + "w")}</div>
<div class="meta" id="{sid}-meta">{meta}</div></div>'''
        if s["reveal"]:
            J.append(f'tl.from("#{sid}-stamp",{{scale:2.2,opacity:0,rotation:-12,duration:.45,ease:"back.out(2)"}},{b});')
            J.append(f'tl.fromTo("#{sid}-bg",{{y:0}},{{y:14,duration:.05,yoyo:true,repeat:5,ease:"none"}},{b+.35});'); b += .3
        else:
            b += 1.0   # let the photo breathe first
        J += [f'tl.from("#{sid}-num",{{scale:0,duration:.4,ease:"back.out(2.2)"}},{b});']
        if who: J += [f'tl.from("#{sid}-who",{{x:-60,opacity:0,duration:.4,ease:"power3.out"}},{b-.15});']
        if place: J += [f'tl.from("#{sid}-pl",{{x:-40,opacity:0,duration:.45,ease:"power3.out"}},{b+.1});']
        if art: J += [f'tl.from("#{sid}-art",{{y:-50,opacity:0,duration:.4,ease:"back.out(2)"}},{b+.25});']
        J += [f'tl.from("#{sid}-w .ch",{{yPercent:110,opacity:0,duration:.4,stagger:.03,ease:"back.out(1.7)"}},{b+.35});',
              f'tl.from("#{sid}-meta",{{opacity:0,y:16,duration:.45}},{b+.85});',
              # after reading time, fold the text away so the photo shows almost bare
              f'tl.to("#{sid}-meta",{{opacity:0,height:0,duration:.5,ease:"power2.inOut"}},{st + du - 1.25});',
              f'tl.to("#{sid}-box",{{scale:.72,transformOrigin:"{"left top" if zone == "top" else "left bottom"}",opacity:.92,duration:.5,ease:"power2.inOut"}},{st + du - 1.25});',
              f'tl.to("#{sid}-sh",{{opacity:.35,duration:.5}},{st + du - 1.25});']
    else:
        inner += f'''<div class="txt mid-txt"><div class="line" id="{sid}-w">{letters(s["title"], "big gold", sid + "e")}</div>
<div class="sub" id="{sid}-sub">{e(s["sub"])}</div><div class="chip" id="{sid}-chip">{e(s["chip"])}</div>
<div class="carnet" id="{sid}-carnet"><div class="c1">Pour aller plus loin… découvrez notre Carnet !</div><div class="c2">Want more? Discover our Carnet! · Θέλεις κι άλλο; Δες το Carnet μας!</div><div class="c3">📖 {e(s.get("carnet", "Carnet dans notre fil"))} · @ifys_nicosia</div></div>
<div class="sub small" id="{sid}-ifys">{e(s["small"])}</div></div>'''
        J += [f'tl.from("#{sid}-w .ch",{{yPercent:120,opacity:0,rotation:-8,duration:.55,stagger:.04,ease:"back.out(1.8)"}},{b+.1});',
              f'tl.from("#{sid}-sub",{{opacity:0,duration:.4}},{b+.7});',
              f'tl.from("#{sid}-chip",{{scale:.6,opacity:0,duration:.45,ease:"back.out(2)"}},{b+1.0});',
              f'tl.from("#{sid}-carnet",{{y:60,opacity:0,duration:.6,ease:"back.out(1.6)"}},{b+1.4});',
              f'tl.to("#{sid}-carnet",{{scale:1.04,duration:.3,yoyo:true,repeat:3,ease:"sine.inOut"}},{b+2.3});',
              f'tl.from("#{sid}-ifys",{{opacity:0,duration:.4}},{b+2.0});']
    H.append(f'<section id="{sid}" class="clip scene" data-start="{st}" data-duration="{du}" data-track-index="{1 + i % 2}">{inner}</section>')
    if i: J += transition(i, f"#sc{i-1}", f"#{sid}", st)
    if s["kind"] == "card":
        J.insert(0, f'tl.fromTo("#{sid}-bg",{{scale:1}},{{scale:1.035,duration:{du},ease:"none"}},{st});')
        J += [f'tl.to(".logo,.pin,.bar",{{opacity:0,duration:.3}},{st + .1});', f'tl.to(".logo,.pin,.bar",{{opacity:1,duration:.3}},{st + du - .1});']
    else:
        J.insert(0, f'tl.fromTo("#{sid}-bg",{{scale:1.04,x:{-24 if i%2 else 24}}},{{scale:1.17,x:{24 if i%2 else -24},duration:{du},ease:"none"}},{st});')
items = [s for s in S if s["kind"] in ("item", "story")]
segs = "".join(f'<div class="seg"><div class="fill" id="seg{s["n"]}"></div></div>' for s in items)
J += [f'tl.fromTo("#seg{s["n"]}",{{scaleX:0}},{{scaleX:1,duration:{s["dur"]},ease:"none"}},{s["start"]});' for s in items]
steps = int(T * 12)
J += [f'tl.fromTo("#lb-top",{{yPercent:0}},{{yPercent:-100,duration:.9,ease:"power3.inOut"}},0.15);',
      f'tl.fromTo("#lb-bot",{{yPercent:0}},{{yPercent:100,duration:.9,ease:"power3.inOut"}},0.15);',
      f'tl.to("#lb-top",{{yPercent:-62,duration:.8,ease:"power3.inOut"}},{T-1.0});',
      f'tl.to("#lb-bot",{{yPercent:62,duration:.8,ease:"power3.inOut"}},{T-1.0});',
      f'tl.from(".logo,.pin,.bar",{{opacity:0,duration:.4}},0.6);',
      f'tl.to("#grain",{{x:-40,y:-60,duration:{1/12:.4f},ease:"steps(1)",yoyo:true,repeat:{steps - 1}}},0);']
CSS = open(HERE + "/style.css").read()
page = f'''<!doctype html><html lang="fr"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920"><title>IFYS Reel</title>
<script src="gsap.min.js"></script><style>{CSS}</style></head><body>
<div id="root" data-composition-id="main" data-width="1080" data-height="1920" data-duration="{T}" data-fps="30">
{"".join(H)}
<div id="hud" class="clip" data-start="0" data-duration="{T}" data-track-index="5"><div class="vig"></div><div class="grainbox"><div id="grain"></div></div><div id="leak-warm"></div><div id="leak-1" class="leak"></div><div id="leak-2" class="leak l2"></div><div id="burn-a" class="burn"></div><div id="burn-b" class="burn b2"></div><div id="flash"></div><div id="lb-top" class="lb"></div><div id="lb-bot" class="lb bot"></div><div class="logo">IFY<i>S</i></div><div class="pin">📍 {e(spec["location"])}</div><div class="bar">{segs}</div></div>
</div>
<script>window.__timelines=window.__timelines||{{}};const tl=gsap.timeline({{paused:true}});
{chr(10).join(J)}
window.__timelines["main"]=tl;</script></body></html>'''
open(W + "/index.html", "w").write(page)
run = lambda *a: subprocess.run(["npx", "-y", "hyperframes", *a], cwd=W, check=True)
run("lint")
mids = ",".join(str(round(s["start"] + s["dur"] * 0.6, 2)) for s in S)
run("snapshot", "--at", mids, "--no-end", "-o", W + "/snap")
print("CONTACT SHEET (look at it):", W + "/snap/contact-sheet.jpg")
run("render", "-o", W + "/raw.mp4", "-w", "2")
music = spec.get("music")
for crf in (22, 24, 26, 28, 30):
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", W + "/raw.mp4"]
    if music and os.path.exists(music):
        cmd += ["-stream_loop", "-1", "-i", music, "-filter_complex",
                f"[1:a]atrim=2:{T+2},asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st={T-1.5}:d=1.5[a]", "-map", "0:v", "-map", "[a]", "-c:a", "aac", "-b:a", "128k"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", str(crf), "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-t", str(T), OUT]
    subprocess.run(cmd, check=True)
    if os.path.getsize(OUT) < 7.5e6: break
print("REEL:", OUT, round(os.path.getsize(OUT) / 1e6, 1), "MB", T, "s")
