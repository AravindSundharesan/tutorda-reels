"""TutorDA LMS Christmas promo, version B (Aro, 21 Dec 2026: "different hook, different body").
Hook (/ig-reel, scored 81.4): "Santa can't help you crack JEE Main. TutorDA can." A handwritten Dear Santa letter
asking for 300/300 gets stamped RETURN TO SENDER, re-addressed to TutorDA and stamped ACCEPTED. Body: a six-door
JEE advent calendar, each door opening on one live product (AI Solver, Quick Quiz, games, Dayzi, languages, JEE
scorecard). Same Christmas look, free offer, QR + comment LINK and follow card as version A. No prices, no invented numbers.
Usage: python3 build_xmas2.py [draft] | python3 build_xmas2.py preview t1 t2 ... [big]
"""
import os, sys, json, subprocess, re
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, "..", ".."))
PLAY = os.path.join(KIT, "app", "play")
FONTS = os.path.join(KIT, "app", "carousel", "fonts")
TM = json.load(open(os.path.join(HERE, "timing.json")))
C, DUR, W = TM["C"], TM["DUR"], TM["W"]
DRAFT = "draft" in sys.argv
FPS = 15 if DRAFT else 30
SCR = "/home/claude/work/app/"
NAME = "TutorDA_App_Christmas_promo_B_advent"


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!':").lower() == word.lower()]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# ---------- timeline (all from the spoken words) ----------
S_ADV, S_OFF = C[1] - 0.08, C[3] - 0.08
QR_T, FOL_T = C[4] - 0.08, C[5] - 0.08
FBT = C[5] + 0.05
CANT_T = tw(0, "can't") - 0.05
TDA_T = tw(0, "tutorda") - 0.05
CAN_T = tw(0, "can") - 0.05
DOOR_T = [tw(2, w) - 0.12 for w in ("one", "two", "three", "four", "five", "six")]
FREE1, FREE2 = tw(3, "free", 0) - 0.08, tw(3, "free", 1) - 0.08
WEEK_T = tw(3, "first") - 0.05
CMT_T = tw(4, "comment") - 0.1

HD = [  # start, end, kicker, line 1, line 2
    (S_ADV, S_OFF, "TUTORDA&rsquo;S NEW APP", "Your advent", "calendar."),
    (S_OFF, QR_T, "THE OFFER", "Start for", "free."),
]
DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM"), (r"comment link", "comment LINK")]
clips = json.load(open(os.path.join(KIT, "topics", "xmas2_promo", "clips.json")))
SUBS = []
for i in range(len(W)):
    segs = [s.strip() for s in clips[i][2].split("|")]
    n = [len(s.split()) for s in segs]
    assert sum(n) == len(W[i]), (i, sum(n), len(W[i]))
    k = 0; starts = []
    for c in n:
        starts.append(W[i][k][1] - 0.05); k += c
    end_clip = C[i + 1] - 0.05
    for j, s in enumerate(segs):
        e = starts[j + 1] if j + 1 < len(segs) else min(end_clip, W[i][-1][1] + 0.9)
        for a, b in DISPLAY:
            s = re.sub(a, b, s)
        SUBS.append([round(starts[j], 3), round(e, 3), s])

PW = 400
PH = round((PW - 20) * 2400 / 1080) + 20


def crop(img, x, y, w, h, cw):
    sc = cw / w
    return (f'<div class="cin" style="width:{cw}px;height:{h * sc:.0f}px"><div style="width:{1080 * sc:.0f}px;height:{2400 * sc:.0f}px;'
            f'background:url({shot(img)}) no-repeat;background-size:100% 100%;transform:translate({-x * sc:.0f}px,{-y * sc:.0f}px)"></div></div>')


import random
random.seed(7)
SNOW = [(random.uniform(0, 1080), random.uniform(0, 1920), random.uniform(5, 16), random.uniform(60, 170), random.uniform(0, 6.28)) for _ in range(70)]
BOKEH = [(random.uniform(-100, 1000), random.uniform(300, 1700), random.uniform(120, 300), random.choice(["255,200,61", "229,72,77", "255,236,200", "52,168,83", "255,170,60"]), random.uniform(0, 6.28)) for _ in range(12)]
bokeh_html = "".join(f'<i class="bk" data-x="{x:.0f}" data-y="{y:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;background:radial-gradient(circle,rgba({c},.22),rgba({c},0) 70%)"></i>' for x, y, s, c, p in BOKEH)
spark_html = "".join(f'<u class="sk" style="--a:{a}deg;--d:{d}px;background:{c}"></u>' for a, d, c in [(i * 15 + random.uniform(-5, 5), random.uniform(260, 460), random.choice(["#FFC83D", "#FFE08A", "#fff", "#E5484D"])) for i in range(24)])
snow_html = "".join(f'<i class="fl" data-x="{x:.0f}" data-y="{y:.0f}" data-v="{v:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;opacity:{0.35 + s / 32:.2f}"></i>' for x, y, s, v, p in SNOW)
import math
def holly(sz, rot=0):
    return (f'<svg class="holly" width="{sz}" height="{sz}" viewBox="0 0 100 100" style="transform:rotate({rot}deg)">'
            '<path d="M50 52 C40 40 22 38 6 44 C12 46 12 52 8 56 C16 56 18 62 16 68 C24 64 30 68 32 74 C36 66 44 62 50 52Z" fill="#1F7A3E" stroke="#0E4A24" stroke-width="2"/>'
            '<path d="M50 52 C58 38 74 30 92 30 C86 34 88 40 92 44 C84 46 84 52 86 58 C78 56 72 60 72 66 C66 60 58 60 50 52Z" fill="#2A8C4A" stroke="#0E4A24" stroke-width="2"/>'
            '<path d="M50 52 L14 52 M50 52 L84 40" stroke="#0E4A24" stroke-width="2" opacity=".6"/>'
            '<circle cx="46" cy="56" r="9" fill="#D7263D"/><circle cx="58" cy="60" r="9" fill="#E5484D"/><circle cx="50" cy="66" r="9" fill="#B91C3C"/>'
            '<circle cx="43" cy="53" r="3" fill="#fff" opacity=".7"/><circle cx="55" cy="57" r="3" fill="#fff" opacity=".7"/></svg>')

# pine garland: three scallops hanging between anchors
ANCH = [(-220, 66), (180, 66), (580, 66), (980, 66), (1380, 66)]
def gpt(u):  # u in [0,4)
    i = min(int(u), 3); f = u - i; (x0, y0), (x1, y1) = ANCH[i], ANCH[i + 1]
    return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f + 70 * math.sin(math.pi * f)
gl = []
GREENS = ["#0B3D22", "#12502D", "#1B6B3B", "#0E4527", "#237A45"]
for _ in range(1500):
    u = random.uniform(0.35, 3.65); x, y = gpt(u); a = random.uniform(0, 6.283); r = random.uniform(0, 30) * random.choice([1, -1])
    x += r * 0.3 * math.cos(a); y += r * math.sin(a) * 0.9; L = random.uniform(14, 28); b = random.uniform(-1.2, 1.2) + (math.pi / 2 if random.random() < .5 else 0)
    gl.append(f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x + L * math.cos(b):.0f}" y2="{y + L * math.sin(b):.0f}" stroke="{random.choice(GREENS)}"/>')
bead = "M" + " L".join(f"{gpt(u)[0]:.0f},{gpt(u)[1] + 18 + 10 * math.sin(math.pi * (u % 1)):.0f}" for u in [k / 40 for k in range(14, 147)])
lights_pts = [gpt(0.45 + k * 0.155) for k in range(21)]
lights_html2 = "".join(f'<i data-k="{k}" style="left:{x - 8:.0f}px;top:{y - 8 + random.uniform(-14, 14):.0f}px"></i>' for k, (x, y) in enumerate(lights_pts))
BAUB = [(380, 32, 46, "#E5484D", "#8E0F22", 0.0), (565, 12, 30, "#FFD966", "#B07A00", 1.3), (780, 30, 44, "#2FA864", "#0B4A27", 2.1), (965, 12, 30, "#FFD966", "#B07A00", 0.7)]
baub_html = "".join(f'<div class="bb" data-p="{p_}" style="left:{x - r}px;top:{gpt((x + 220) / 400)[1] + 8:.0f}px;width:{2 * r}px"><i class="st" style="height:{L}px"></i><i class="cap"></i>'
                    f'<i class="ball" style="width:{2 * r}px;height:{2 * r}px;background:radial-gradient(circle at 34% 30%,#fff 0 6%,{c1} 22%,{c2} 100%)"></i></div>' for x, L, r, c1, c2, p_ in BAUB)
garland_html = (f'<svg id="garl" width="1080" height="260" viewBox="0 0 1080 260"><g stroke-width="3.2" stroke-linecap="round">{"".join(gl)}</g>'
                f'<path d="{bead}" fill="none" stroke="#FFC83D" stroke-width="6" stroke-linecap="round" stroke-dasharray="0 15"/></svg>{baub_html}')
# snowdrift + little pine trees at the bottom
def tree(x, base, h, op=1):
    w = h * 0.62; tiers = "".join(f'<polygon points="{x},{base - h + k * h * .22:.0f} {x - w * (0.32 + k * .2) / 1:.0f},{base - h + k * h * .22 + h * .42:.0f} {x + w * (0.32 + k * .2):.0f},{base - h + k * h * .22 + h * .42:.0f}" fill="{["#0E4A2A", "#0C4125", "#0A3820"][k]}"/>' for k in range(3))
    lts = "".join(f'<circle class="tl" data-k="{random.randint(0, 9)}" cx="{x + random.uniform(-w * .35, w * .35) * (0.4 + j / 9):.0f}" cy="{base - h + h * (0.2 + j / 11):.0f}" r="5"/>' for j in range(8))
    return f'<g opacity="{op}">{tiers}<polygon points="{x},{base - h - 22} {x - 9},{base - h - 4} {x + 9},{base - h - 4}" fill="#FFC83D"/>{lts}</g>'
glints = "".join(f'<circle class="gls" data-p="{random.uniform(0, 6.28):.2f}" cx="{random.uniform(20, 1060):.0f}" cy="{random.uniform(1810, 1900):.0f}" r="{random.uniform(2, 4):.1f}" fill="#fff"/>' for _ in range(26))
drift_html = (f'<svg id="drift" width="1080" height="420" viewBox="0 1500 1080 420"><defs><linearGradient id="sg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FFFFFF"/><stop offset="1" stop-color="#C9D8EA"/></linearGradient></defs>'
              f'{tree(95, 1800, 250)}{tree(205, 1810, 170, .9)}{tree(985, 1800, 240)}{tree(880, 1812, 160, .9)}'
              '<path d="M0 1790 C140 1752 250 1800 380 1784 C520 1766 620 1748 760 1776 C880 1798 980 1760 1080 1772 L1080 1920 L0 1920Z" fill="#DDE7F3" opacity=".7"/>'
              f'<path d="M0 1822 C160 1796 300 1838 470 1818 C620 1800 760 1792 900 1816 C980 1830 1040 1812 1080 1808 L1080 1920 L0 1920Z" fill="url(#sg)"/>{glints}</svg>')
CRYS = '<svg viewBox="0 0 40 40" width="100%" height="100%"><g stroke="#fff" stroke-width="2.4" stroke-linecap="round" fill="none">' + "".join(
    f'<g transform="rotate({k * 60} 20 20)"><path d="M20 20V3M20 9l-5-5M20 9l5-5M20 15l-4-3M20 15l4-3"/></g>' for k in range(6)) + '</g></svg>'
CRY = [(random.uniform(0, 1080), random.uniform(0, 1920), random.uniform(26, 44), random.uniform(50, 110), random.uniform(0, 6.28)) for _ in range(14)]
crys_html = "".join(f'<i class="fl cr" data-x="{x:.0f}" data-y="{y:.0f}" data-v="{v:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;opacity:.75">{CRYS}</i>' for x, y, s, v, p in CRY)
HOL = holly(40)
heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick{' ks' if kk.startswith('This') else ''}">{('<span class="scr">' + kk + '</span>') if kk.startswith('This') else ('<span>' + HOL + kk + '</span>')}</div><div class="l"><span>{a}</span></div><div class="l y"><span>{b}</span></div></div>'
    for (a0, e0, kk, a, b) in HD)
DZ = '<path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8z"/><path d="M18 15l.9 2.1L21 18l-2.1.9L18 21l-.9-2.1L15 18l2.1-.9z"/>'
CW, CH, GX, GY = 222, 333, 18, 18
DOOR_CLS = ["g", "r", "g", "r", "g", "y"]
doors_html = "".join(
    f'<div class="cell" data-k="{k}" style="left:{24 + (k % 3) * (CW + GX)}px;top:{100 + (k // 3) * (CH + GY)}px">'
    f'<div class="in"></div><div class="dr {c}"><span class="dn">{k + 1}</span><i class="rb"></i></div></div>' for k, c in enumerate(DOOR_CLS))
CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
def rows(items):
    return "".join(f'<div class="r2" data-j="{j}"><i>{CHECK}</i><span>{x}</span></div>' for j, x in enumerate(items))
SCORE_SCR = ('<div class="bsc"><div class="hdr">JEE MAIN COURSE<b>Your scorecard</b></div>'
             '<div class="k">MARKS</div><div class="bar"><i></i></div><div class="k">LAGGING IN</div><span class="chip" style="background:#FDE2E4;color:#B91C3C">Integration</span>'
             '<div class="k">FIX NEXT</div><span class="chip" style="background:#DDF3E4;color:#15603A">10 PYQs a day</span><div class="sm">Sample &middot; after every mock test</div></div>')
DAYZI_SCR = f'<div class="dzs"><svg viewBox="0 0 24 24">{DZ}</svg><em>Dayzi</em><small>YOUR AI MENTOR</small></div>'
BUB = "".join(f'<i class="bub" data-n="{n}" data-x="{x}" data-p="{p_}">{n}</i>' for n, x, p_ in [(2, 30, 0.0), (7, 150, 0.35), (3, 250, 0.7), (11, 80, 1.05), (5, 200, 1.4), (13, 120, 1.75)])
LANGS = [("Learn", "ENGLISH", "P"), ("கற்போம்", "TAMIL", "NTA"), ("सीखें", "HINDI", "NDE"), ("నేర్చుకోండి", "TELUGU", "NTE")]
LANG_W = "".join(f'<div class="lw" data-j="{j}"><b style="font-family:{f}">{w}</b><small>{n}</small></div>' for j, (w, n, f) in enumerate(LANGS))
REV = [  # door word, title, sub, screen html, widget html
    ("ONE", "AI Solver", "Every step,<br>any doubt.", f'<img class="pan" src="{shot("shot01.png")}">', f'<div class="wg w-rows">{rows(["Ask any doubt", "See every step", "Learn the method"])}</div>'),
    ("TWO", "Quick Quiz", "For your<br>study breaks.", f'<img class="pan" src="{shot("shot07.png")}">',
     '<div class="wg w-ring"><svg viewBox="0 0 200 200"><circle cx="100" cy="100" r="84" class="trk"/><circle cx="100" cy="100" r="84" class="prg" pathLength="100"/></svg><b class="cnt">10</b><small>SECONDS A QUESTION</small></div>'),
    ("THREE", "Games", "Daily Challenge<br>&amp; Prime Pop.", f'<img class="pan" src="{shot("shot08.png")}">', f'<div class="wg w-bub">{BUB}<small>TAP THE PRIMES</small></div>'),
    ("FOUR", "Dayzi", "Your AI mentor<br>picks what&rsquo;s next.", DAYZI_SCR,
     '<div class="wg w-path"><svg viewBox="0 0 340 360" class="pl"><path d="M60 60 C 60 140, 60 140, 60 180 S 60 260, 60 300" pathLength="100"/></svg>'
     '<div class="nd" data-j="0" style="top:42px"><i></i><span>Today&rsquo;s lesson</span></div><div class="nd" data-j="1" style="top:162px"><i></i><span>Quick revision</span></div><div class="nd" data-j="2" style="top:282px"><i></i><span>Next up</span></div></div>'),
    ("FIVE", "Languages", "Tamil, Hindi<br>&amp; more.", f'<img class="pan" src="{shot("shot11.png")}">', f'<div class="wg w-lang">{LANG_W}</div>'),
    ("SIX", "Scorecard", "After every<br>JEE mock test.", SCORE_SCR, f'<div class="wg w-rows">{rows(["Your marks", "Where you&rsquo;re lagging", "What to fix next"])}</div>'),
]
rev_html = "".join(
    f'<div class="rv" data-k="{k}"><div class="spl"></div><div class="ph"><div class="scr">{scr}<div class="isl"></div><div class="sheen"></div></div></div>'
    f'<div class="col"><div class="ci dl">DOOR {dw}</div><div class="ci tt">{tt}</div><div class="ci hr"></div><div class="ci sb">{sb}</div></div>{wg}</div>'
    for k, (dw, tt, sb, scr, wg) in enumerate(REV))
prog_html = '<div id="prog">' + "".join(f'<i data-k="{k}">{k + 1}</i>' for k in range(6)) + '</div>'

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:CV;src:url(file://{HERE}/fonts/Caveat.woff2);font-weight:700}}
@font-face{{font-family:IS;src:url(file://{HERE}/fonts/InstrumentSerif-Italic.ttf)}}
@font-face{{font-family:NTA;src:url(file://{HERE}/fonts/Noto-tamil.woff2)}}
@font-face{{font-family:NDE;src:url(file://{HERE}/fonts/Noto-devanagari.woff2)}}
@font-face{{font-family:NTE;src:url(file://{HERE}/fonts/Noto-telugu.woff2)}}
@font-face{{font-family:GV;src:url(file://{HERE}/fonts/GreatVibes.woff2)}}
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:radial-gradient(ellipse 110% 75% at 50% 46%,#0F3B29 0%,#07190F 55%,#020806 100%);color:#fff;position:relative}}
.spot{{position:absolute;border-radius:50%;pointer-events:none}}
.wm{{position:absolute;left:70px;top:226px;font-weight:800;font-size:46px;z-index:30}} .wm b{{color:#8DAAFF}} .wm i{{font-style:normal;color:#E8641B}}
#snow{{position:absolute;inset:0;z-index:35;pointer-events:none}} .fl{{position:absolute;left:0;top:0;border-radius:50%;background:radial-gradient(circle,#fff 30%,rgba(255,255,255,0) 72%)}}
#garlw{{position:absolute;left:0;top:0;width:1080px;height:300px;z-index:41;pointer-events:none}} #garl{{position:absolute;left:0;top:0;filter:drop-shadow(0 10px 14px rgba(0,0,0,.55))}}
#lights{{position:absolute;left:0;top:0;width:1080px;height:260px}}
#lights i{{position:absolute;width:16px;height:16px;border-radius:50%}}
.bb{{position:absolute;transform-origin:50% 0;display:flex;flex-direction:column;align-items:center}} .bb .st{{width:2px;background:#E8C766}} .bb .cap{{width:14px;height:9px;border-radius:3px 3px 1px 1px;background:linear-gradient(90deg,#9C7A1E,#FFE08A,#9C7A1E)}} .bb .ball{{border-radius:50%;box-shadow:0 10px 20px rgba(0,0,0,.5)}}
#drift{{position:absolute;left:0;top:1500px;z-index:41;pointer-events:none}} .tl{{fill:#FFD27A}}
.holly{{display:inline-block;vertical-align:middle}} .cr{{background:none!important;border-radius:0!important}}
/* hook */
#kick0,.hd .kick span{{display:inline-block;font-weight:800;font-size:26px;letter-spacing:4px;color:#FFE7A3;white-space:nowrap;background:linear-gradient(180deg,#A8182F,#760E21);border:2px solid #E0B44A;border-radius:26px;padding:3px 18px 3px 6px;box-shadow:0 6px 16px rgba(0,0,0,.35)}}
.hd .kick span.scr{{font-family:GV;font-weight:400;font-size:80px;letter-spacing:0;line-height:84px;color:#FFD56B;background:none;border:0;box-shadow:none;padding:0 4px;text-shadow:0 0 24px rgba(255,200,61,.45)}}
#kick0{{position:absolute;left:70px;top:296px;z-index:21}}
#lk0{{position:absolute;left:70px;top:360px;width:800px;z-index:20}}
#lk0 .m{{overflow:hidden}} #lk0 .m span{{display:block;font-weight:800;white-space:nowrap}}
#lk0 .a span{{font-size:104px;letter-spacing:-4px;line-height:1.08}} #lk0 .b span{{font-size:200px;letter-spacing:-9px;line-height:.98;color:#FFC83D}}
#bokeh{{position:absolute;inset:0;z-index:1}} .bk{{position:absolute;left:0;top:0;border-radius:50%}}
#lk0 .b span{{font-size:104px;letter-spacing:-4px;line-height:1.08;color:#FFC83D}}
/* letter to Santa */
#letter{{position:absolute;left:96px;top:650px;width:740px;height:560px;z-index:18;border-radius:12px;color:#1E3A8A;font-family:CV;font-weight:700;font-size:64px;line-height:74px;padding:64px 24px 0 100px;white-space:nowrap;
  background:linear-gradient(90deg,transparent 74px,rgba(229,72,77,.55) 74px 77px,transparent 77px),repeating-linear-gradient(180deg,#FFFDF4 0 72px,#C9D9F2 72px 74px);background-position:0 0,0 70px;background-color:#FFFDF4;box-shadow:0 40px 80px rgba(0,0,0,.6)}}
#letter .tp{{position:absolute;top:-22px;left:60px;width:150px;height:44px;background:rgba(255,236,170,.85);transform:rotate(-6deg)}} #letter .hl{{position:absolute;right:-44px;top:-58px}}
#letter .sig{{font-size:48px;text-align:right;padding-right:20px;color:#3A4F8F}}
#sname{{position:relative;display:inline-block}} #sname i{{position:absolute;left:-6px;right:-6px;top:52%;height:7px;border-radius:4px;background:#E5484D;transform-origin:left;transform:scaleX(0)}}
#tda{{position:absolute;left:96px;top:-50px;font-size:54px;color:#15803D;transform:rotate(-6deg);white-space:nowrap;clip-path:inset(0 100% 0 0)}}
#t300{{position:relative;display:inline-block;color:#B91C3C}} #t300 svg{{position:absolute;left:-26px;top:-12px;width:calc(100% + 52px);height:calc(100% + 24px);overflow:visible}}
.stp{{position:absolute;z-index:19;font-weight:800;font-size:52px;letter-spacing:3px;border:8px solid;border-radius:18px;padding:2px 22px;opacity:0;white-space:nowrap;background:rgba(255,253,244,.8)}}
#rts{{left:330px;top:1080px;color:#D7263D;border-color:#D7263D}} #acc{{left:420px;top:1080px;color:#15803D;border-color:#15803D}}
/* advent board (premium) */
.gold{{background:linear-gradient(180deg,#FFF3C8 0%,#F1CE6E 42%,#B8862B 78%,#E9C46A 100%);-webkit-background-clip:text;background-clip:text;color:transparent}}
#board{{position:absolute;left:80px;top:620px;width:762px;height:820px;z-index:15;border-radius:28px;background:radial-gradient(ellipse 90% 60% at 50% 0%,#5E0E1F,#2A050D 75%);
  box-shadow:0 0 0 2px #C9A24A,0 0 0 9px #1C0308,0 0 0 11px #E9C46A,0 60px 120px rgba(0,0,0,.75);opacity:0;transform-origin:135px 266px}}
#board .ttl{{position:absolute;left:0;right:0;top:20px;text-align:center}}
#board .ttl em{{font-family:IS;font-style:italic;font-size:50px;line-height:1}} #board .ttl small{{display:block;font-weight:800;font-size:15px;letter-spacing:7px;color:#C9A24A;margin-top:2px}}
.cell{{position:absolute;width:{CW}px;height:{CH}px;perspective:1100px}}
.cell .in{{position:absolute;inset:0;border-radius:16px;background:radial-gradient(circle at 50% 50%,#FFF1C1 0%,#F1B94A 30%,#7A3A08 75%,#2A1203 100%);box-shadow:inset 0 0 30px rgba(0,0,0,.6)}}
.dr{{position:absolute;inset:0;border-radius:16px;transform-origin:0 50%;display:flex;align-items:center;justify-content:center;box-shadow:0 14px 30px rgba(0,0,0,.55),inset 0 1px 0 rgba(255,255,255,.12)}}
.dr:before{{content:"";position:absolute;inset:12px;border-radius:10px;border:1.5px solid rgba(233,196,106,.65)}}
.dr.g{{background:radial-gradient(ellipse at 30% 20%,#1E6B47,#0A2E1E 70%)}} .dr.r{{background:radial-gradient(ellipse at 30% 20%,#8E1A2E,#3E0710 70%)}}
.dr.y{{background:linear-gradient(135deg,#A87B22 0%,#F5D77A 28%,#C99A35 50%,#F9E7A6 72%,#A87B22 100%)}} .dr.y:before{{border-color:rgba(74,8,20,.45)}}
.dr .dn{{font-family:IS;font-style:italic;font-size:190px;line-height:1;padding-right:12px;background:linear-gradient(180deg,#FFF3C8 0%,#F1CE6E 42%,#B8862B 80%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 6px 10px rgba(0,0,0,.45))}}
.dr.y .dn{{background:linear-gradient(180deg,#6E0C1E,#3E0710);-webkit-background-clip:text;background-clip:text;filter:none}}
.dr .rb{{position:absolute;right:22px;top:50%;width:10px;height:10px;margin-top:-5px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#FFF3C8,#B8862B);box-shadow:0 2px 4px rgba(0,0,0,.5)}}
/* product reveals */
.rv{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:16;opacity:0;perspective:1500px;display:none}}
.rv .spl{{position:absolute;left:-160px;top:420px;width:900px;height:1250px;background:radial-gradient(ellipse at 50% 50%,rgba(255,214,140,.30),rgba(255,214,140,0) 62%)}}
.rv .ph{{position:absolute;left:96px;top:640px;width:380px;height:822px;border-radius:60px;padding:9px;background:linear-gradient(145deg,#8A8D95 0%,#2A2C32 22%,#0D0E12 55%,#5A5D66 100%);
  box-shadow:0 70px 140px rgba(0,0,0,.8),inset 0 0 0 1px rgba(255,255,255,.18),0 0 160px rgba(233,196,106,.20)}}
.rv .scr{{position:relative;width:100%;height:100%;border-radius:51px;overflow:hidden;background:#000}}
.rv .scr .pan{{position:absolute;left:0;top:0;width:100%;height:auto}}
.rv .isl{{position:absolute;left:50%;top:13px;width:100px;height:30px;margin-left:-50px;border-radius:16px;background:#000;z-index:3}}
.rv .sheen{{position:absolute;inset:-20%;background:linear-gradient(115deg,transparent 40%,rgba(255,255,255,.20) 50%,transparent 60%);z-index:4}}
.rv .col{{position:absolute;left:516px;top:668px;width:340px}}
.rv .dl{{font-weight:800;font-size:19px;letter-spacing:7px;color:#E9C46A}}
.rv .tt{{font-weight:800;font-size:54px;letter-spacing:-2px;line-height:1.08;margin-top:14px;white-space:nowrap}}
.rv .hr{{width:64px;height:2px;margin:24px 0 22px;background:linear-gradient(90deg,#E9C46A,rgba(233,196,106,0))}}
.rv .sb{{font-weight:600;font-size:29px;line-height:1.32;color:#EADFC4}}
.wg{{position:absolute;left:516px;top:940px;width:336px;height:390px;border-radius:28px;background:linear-gradient(160deg,rgba(255,255,255,.08),rgba(255,255,255,.02));box-shadow:inset 0 0 0 1px rgba(233,196,106,.45),0 30px 60px rgba(0,0,0,.35);overflow:hidden}}
.w-rows{{padding:34px 26px}} .r2{{display:flex;align-items:center;gap:16px;height:106px;opacity:0}}
.r2 i{{width:52px;height:52px;flex:none;border-radius:50%;background:linear-gradient(145deg,#F5D77A,#B8862B);display:flex;align-items:center;justify-content:center;box-shadow:0 6px 16px rgba(0,0,0,.35)}}
.r2 i svg{{width:30px;height:30px;fill:none;stroke:#3E0710;stroke-width:3;stroke-linecap:round;stroke-linejoin:round}} .r2 span{{font-weight:700;font-size:25px;line-height:1.2;white-space:normal}}
.w-ring svg{{position:absolute;left:58px;top:36px;width:220px;height:220px;transform:rotate(-90deg)}} .w-ring circle{{fill:none;stroke-width:9}} .w-ring .trk{{stroke:rgba(255,255,255,.10)}}
.w-ring .prg{{stroke:#E9C46A;stroke-linecap:round;stroke-dasharray:100;stroke-dashoffset:0}}
.w-ring .cnt{{position:absolute;left:0;right:0;top:78px;text-align:center;font-family:IS;font-style:italic;font-weight:400;font-size:120px;line-height:1;color:#F5D77A}}
.wg small{{position:absolute;left:0;right:0;bottom:34px;text-align:center;font-weight:800;font-size:17px;letter-spacing:5px;color:#C9A24A}}
.bub{{position:absolute;left:0;top:0;width:78px;height:78px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-family:IS;font-style:italic;font-size:44px;color:#FFF3C8;
  background:radial-gradient(circle at 32% 28%,rgba(255,255,255,.45),rgba(233,196,106,.18) 40%,rgba(233,196,106,.06) 70%);box-shadow:inset 0 0 0 1.5px rgba(233,196,106,.7),0 10px 24px rgba(0,0,0,.3)}}
.w-path .pl{{position:absolute;left:0;top:0;width:340px;height:360px}} .w-path .pl path{{fill:none;stroke:#E9C46A;stroke-width:3;stroke-dasharray:100;stroke-dashoffset:100}}
.nd{{position:absolute;left:38px;display:flex;align-items:center;gap:20px;opacity:0}} .nd i{{width:44px;height:44px;border-radius:50%;background:radial-gradient(circle at 35% 35%,#FFF3C8,#C99A35);box-shadow:0 0 0 6px rgba(233,196,106,.18),0 0 26px rgba(233,196,106,.5)}}
.nd span{{font-weight:700;font-size:28px;white-space:nowrap}}
.lw{{position:absolute;left:0;right:0;top:96px;text-align:center;opacity:0}} .lw b{{display:block;font-weight:700;font-size:70px;line-height:1.3;color:#F5D77A;white-space:nowrap}} .lw small{{position:static;display:block;margin-top:18px}}
.w-lang:after{{content:"";position:absolute;left:40px;right:40px;bottom:96px;height:1px;background:linear-gradient(90deg,rgba(233,196,106,0),rgba(233,196,106,.6),rgba(233,196,106,0))}}
.dzs{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 38%,#17785A,#06261B 72%);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.dzs svg{{width:170px;height:170px;fill:none;stroke:#F1CE6E;stroke-width:1.2;stroke-linejoin:round;filter:drop-shadow(0 0 22px rgba(241,206,110,.6))}}
.dzs em{{font-family:GV;font-style:normal;font-size:118px;line-height:1.1;color:#F5D77A}} .dzs small{{font-weight:800;font-size:17px;letter-spacing:6px;color:#CDE8DC}}
.bsc{{position:absolute;inset:0;background:#FFFDF5;color:#121326;padding:0 0 0;font-family:P}}
.bsc .hdr{{position:relative;background:#15603A;color:#fff;padding:70px 28px 22px;font-weight:800;font-size:20px;letter-spacing:4px}} .bsc .hdr b{{display:block;font-size:44px;letter-spacing:-1px;margin-top:4px}}
.bsc .hdr:after{{content:"";position:absolute;left:0;right:0;bottom:-10px;height:10px;background:repeating-linear-gradient(-45deg,#fff 0 10px,#D7263D 10px 20px)}}
.bsc .k{{font-weight:800;font-size:19px;letter-spacing:3px;color:#6B6F8E;margin:38px 28px 0}} .bsc .bar{{height:22px;border-radius:11px;background:#ECE6D6;margin:12px 28px 0;overflow:hidden}}
.bsc .bar i{{display:block;height:100%;width:0;border-radius:11px;background:linear-gradient(90deg,#FFC83D,#E8A400)}} .bsc .chip{{display:inline-block;margin:12px 28px 0;font-weight:800;font-size:32px;padding:6px 18px;border-radius:14px}}
.bsc .sm{{position:absolute;left:28px;bottom:40px;font-weight:600;font-size:18px;color:#8A8FB0}}
#prog{{position:absolute;left:516px;top:1376px;width:336px;display:flex;justify-content:space-between;z-index:17;opacity:0}}
#prog i{{width:46px;height:52px;border-radius:12px;display:flex;align-items:center;justify-content:center;font-family:IS;font-style:italic;font-size:36px;color:rgba(233,196,106,.7);box-shadow:inset 0 0 0 1.5px rgba(233,196,106,.45)}}
/* headings for later scenes */
.hd{{position:absolute;left:70px;top:296px;width:800px;z-index:20}}
.hd .kick{{overflow:hidden;height:64px}} .hd .kick.ks{{height:84px;margin-top:-2px}}
.hd .l{{overflow:hidden;height:122px}} .hd .l span{{display:block;font-weight:800;font-size:112px;line-height:1.06;letter-spacing:-5px;white-space:nowrap}}
.hd .y span{{color:#FFC83D}}
/* offer */
.fr2{{position:absolute;left:110px;width:740px;height:176px;z-index:12;display:flex;align-items:center;gap:24px;padding:0 28px;border-radius:34px;background:linear-gradient(160deg,#A01C33,#66101F);border:3px solid rgba(224,180,74,.85);box-shadow:0 30px 70px rgba(0,0,0,.55);opacity:0}}
.fr2 .gi{{width:104px;height:104px}} .fr2 .gt b{{display:block;font-weight:800;font-size:48px;white-space:nowrap}} #fr1{{background:linear-gradient(160deg,#16653F,#0A3022)!important}}
.fr2 .gt p{{font-weight:600;font-size:28px;color:#F3DCDC;white-space:nowrap}}
.fr2 .pill{{margin-left:auto;font-weight:800;font-size:46px;color:#3A0A12;background:linear-gradient(180deg,#FFE08A,#FFC83D);border-radius:22px;padding:8px 22px;letter-spacing:2px;box-shadow:0 0 40px rgba(255,200,61,.5)}}
#lcrop{{position:absolute;left:110px;top:1100px;z-index:11;opacity:0}}
.cin{{border-radius:26px;overflow:hidden;box-shadow:0 40px 80px rgba(0,0,0,.6),0 0 0 3px rgba(141,170,255,.35)}}
#sub{{z-index:60;position:absolute;left:461px;top:1590px;transform:translate(-50%,-50%);max-width:800px;background:#fff;color:#121326;font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:22px;text-align:center;white-space:nowrap;display:none;box-shadow:0 12px 30px rgba(0,0,0,.4)}}
#flash{{position:absolute;inset:0;z-index:50;background:#fff;opacity:0;pointer-events:none}}
.end{{position:absolute;inset:0;background:radial-gradient(ellipse 110% 75% at 50% 45%,#0F3B29 0%,#06170E 60%,#020806 100%);opacity:0;z-index:40}}
.end .h{{position:absolute;left:70px;width:782px;text-align:center;font-weight:800}}
.qr{{position:absolute;left:291px;top:930px;width:340px;height:340px;background:#fff;border-radius:28px;padding:18px;box-shadow:0 0 0 10px rgba(255,200,61,.25)}}
.qr img{{width:100%;height:100%;display:block;image-rendering:pixelated}}
.srch{{position:absolute;left:111px;width:700px;top:760px;height:110px;border-radius:55px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 40px;font-weight:700;font-size:46px;color:#121326}}
.fbtn{{position:absolute;left:206px;width:510px;top:860px;height:120px;border-radius:60px;background:#FFC83D;color:#121326;font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:16px}}
.mph{{position:absolute;width:220px;height:470px;border-radius:30px;background:#090A14;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.6);opacity:0}}
.mph img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px;display:block}}
.mc{{position:absolute;left:70px;width:782px;text-align:center;font-family:GV;font-size:112px;line-height:1;color:#FFD56B;text-shadow:0 0 34px rgba(255,200,61,.5)}}
.tapr{{position:absolute;left:461px;top:920px;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid #FFC83D;background:rgba(255,200,61,.35);opacity:0;z-index:45}}
</style></head><body>
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(255,184,77,.20),rgba(255,184,77,0))"></div>
<div id="bokeh">{bokeh_html}</div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(229,72,77,.22),rgba(229,72,77,0))"></div>
<div id="garlw"><div id="lights">{lights_html2}</div>{garland_html}</div>
{drift_html}
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="kick0">{HOL}A LETTER TO SANTA</div>
<div id="lk0"><div class="m a"><span>Santa can&rsquo;t.</span></div><div class="m b"><span>TutorDA can.</span></div></div>
<div id="letter"><i class="tp"></i><span class="hl">{holly(140, 15)}</span>
 <div style="position:relative">Dear <span id="sname">Santa<i></i></span>,<b id="tda">TutorDA</b></div>
 <div>All I want this Christmas</div>
 <div>is <span id="t300">300/300<svg viewBox="0 0 100 40" preserveAspectRatio="none"><ellipse cx="50" cy="20" rx="48" ry="18" fill="none" stroke="#E5484D" stroke-width="2.4" vector-effect="non-scaling-stroke" pathLength="100" stroke-dasharray="100" stroke-dashoffset="100" id="ring" style="stroke-width:6px"/></svg></span> in JEE Main.</div>
 <div>Please!</div>
 <div class="sig">&ndash; a JEE aspirant</div></div>
<div class="stp" id="rts">RETURN TO SENDER</div>
<div class="stp" id="acc">ACCEPTED &#10003;</div>
{heads_html}
<div id="board"><div class="ttl"><em class="gold">The JEE Advent</em><small>TUTORDA &middot; 2027</small></div>{doors_html}</div>
{rev_html}
{prog_html}
<div class="fr2" id="fr1" style="top:680px"><div class="gi" style="background:linear-gradient(145deg,#2DD4BF,#0D9488)"><svg viewBox="0 0 24 24"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/></svg></div><div class="gt"><b>Every lesson</b><p>in every course</p></div><div class="pill">FREE</div></div>
<div class="fr2" id="fr2" style="top:880px"><div class="gi" style="background:linear-gradient(145deg,#E5484D,#B91C3C)"><svg viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="13" rx="2"/><path d="M3 12h18M12 8v13M12 8c-2-4-6-4-6-1.5S10 8 12 8zM12 8c2-4 6-4 6-1.5S14 8 12 8z"/></svg></div><div class="gt"><b>First week</b><p>of the subscription</p></div><div class="pill">FREE</div></div>
<div id="lcrop">{crop('shot02.png', 40, 799, 1000, 475, 740)}</div>
<div class="end" id="qrsc">
 <div class="spot" style="left:150px;top:700px;width:780px;height:780px;background:radial-gradient(closest-side,rgba(255,184,77,.22),rgba(255,184,77,0))"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:371px;top:330px;width:180px;height:180px;border-radius:42px;box-shadow:0 18px 44px rgba(0,0,0,.6)">
 <div class="h" style="top:560px;font-size:70px;letter-spacing:-1.5px">Get it on <span style="color:#FFC83D">Google Play</span></div>
 <div class="srch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span id="qtype"></span><span id="qcar" style="display:inline-block;width:4px;height:52px;background:#E8641B;margin-left:2px"></span></div>
 <div class="qr" id="qbox"><img src="{shot('qr_play.png')}"></div>
 <div class="h" style="top:1300px;font-size:38px;font-weight:600;color:#C9CBE0">Scan to download · Android</div>
 <div id="clink" style="position:absolute;left:96px;top:1372px;width:730px;height:80px;white-space:nowrap;border-radius:40px;background:#E8641B;color:#fff;display:flex;align-items:center;justify-content:center;gap:12px;font-weight:800;font-size:36px;box-shadow:0 14px 34px rgba(232,100,27,.45);opacity:0">Comment <b style="background:#fff;color:#E8641B;padding:2px 14px;border-radius:12px;margin:0 2px">LINK</b> &amp; we&rsquo;ll DM it to you</div>
</div>
<div class="end" id="fol">
 <div class="spot" style="left:-60px;top:160px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(255,184,77,.22),rgba(255,184,77,0))"></div>
 <div class="spot" style="left:440px;top:980px;width:760px;height:760px;background:radial-gradient(closest-side,rgba(215,38,61,.3),rgba(215,38,61,0))"></div>
 <img class="fa" data-i="0.05" src="{shot('icon1.png')}" style="position:absolute;left:386px;top:300px;width:150px;height:150px;border-radius:40px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h fa" data-i="0.15" style="top:470px;font-size:116px;letter-spacing:-3px;line-height:1"><span style="color:#8DAAFF">Tutor</span><span style="color:#E8641B">DA</span></div>
 <div class="fa" data-i="0.3" style="position:absolute;left:311px;top:610px;width:300px;height:64px;border:3px solid rgba(255,255,255,.35);border-radius:35px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:38px;color:#fff">@tutorda_</div>
 <div class="mc fa" data-i="0.4" style="top:690px">Merry Christmas</div>
 <div class="h fa" data-i="0.5" style="top:800px;font-size:34px;font-weight:600;color:#E9DDBF;letter-spacing:1px">&amp; a Happy New Year 2027</div>
 <div class="fbtn" id="fbtn" style="top:870px"><span id="fl1" style="display:flex;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</span><span id="fl2" style="display:none;align-items:center;gap:14px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Following</span></div>
 <div class="tapr" id="ftap"></div>
 <div class="mph fr" data-i="0.35" data-r="-9" style="left:96px;top:1080px"><img src="{shot('shot05.png')}"></div>
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1080px"><img src="{shot('shot08.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:1040px;z-index:3"><img src="{shot('shot03.png')}"></div>
</div>
<div id="flash"></div>
<div id="snow">{snow_html}{crys_html}</div>
<div id="sub"></div>
<script>
const SUBS={json.dumps(SUBS)}, S_ADV={S_ADV}, S_OFF={S_OFF}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={FBT}, CANT_T={CANT_T}, TDA_T={TDA_T}, CAN_T={CAN_T},
  DOOR_T={json.dumps(DOOR_T)}, FREE1={FREE1}, FREE2={FREE2}, WEEK_T={WEEK_T}, CMT_T={CMT_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.6,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
const $=id=>document.getElementById(id);
const LC=['#FFD27A','#FF5A5F','#FFF3D1','#FFB13D'];
function render(t){{
  $('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  $('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  let fl=0; for(const k of [CANT_T, S_ADV, S_OFF]) if(t>=k) fl=Math.max(fl,0.3*(1-cl((t-k)/0.22)));
  $('flash').style.opacity=fl;
  // snow + string lights
  document.querySelectorAll('.fl').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, v=+e.dataset.v, p=+e.dataset.p;
    const yy=((y+v*t)%2000)-40, xx=x+28*Math.sin(t*0.8+p); e.style.transform=`translate(${{xx}}px,${{yy}}px)` + (e.classList.contains('cr') ? ` rotate(${{t*40+p*57}}deg)` : ''); }});
  document.querySelectorAll('#lights i').forEach(e=>{{ const k=+e.dataset.k, on=(Math.floor(t*3)+k)%4; e.style.background=LC[on]; e.style.boxShadow=`0 0 18px 4px ${{LC[on]}}`; }});
  document.querySelectorAll('.bb').forEach(e=>{{ e.style.transform=`rotate(${{5*Math.sin(t*1.7+(+e.dataset.p))}}deg)`; }});
  document.querySelectorAll('.tl').forEach(e=>{{ const on=(Math.floor(t*2.5)+(+e.dataset.k))%3; e.style.fill=['#FFD27A','#FF5A5F','#FFF3D1'][on]; }});
  document.querySelectorAll('.gls').forEach(e=>{{ e.style.opacity=0.15+0.85*Math.max(0,Math.sin(t*2.2+(+e.dataset.p))); }});
  document.querySelectorAll('.bk').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, p=+e.dataset.p; e.style.transform=`translate(${{x+40*Math.sin(t*0.35+p)}}px,${{y+30*Math.cos(t*0.3+p)}}px)`; e.style.opacity = t<FOL_T?1:0; }});
  // ---- hook: letter to Santa ----
  const hk = t<S_ADV+0.3, ho = 1-cl((t-S_ADV)/0.25);
  ['kick0','lk0'].forEach(id=>{{ $(id).style.display=hk?'block':'none'; $(id).style.opacity=ho; }});
  const lb=$('lk0').querySelector('.b span'), lbp=ease(cl((t-TDA_T)/0.35)); lb.style.transform=`translateY(${{(1-lbp)*110}}%)`;
  const lt=$('letter'), xp=cl((t-S_ADV)/0.45); lt.style.display = t<S_ADV+0.5 ? 'block' : 'none';
  lt.style.transform=`translate(${{-760*io(xp)}}px,${{-6*Math.sin(t*1.3)}}px) rotate(${{-3-16*io(xp)+0.6*Math.sin(t*1.1)}}deg)`;
  $('ring').style.strokeDashoffset = 100-100*ease(cl((t-0.25)/0.7));
  $('sname').querySelector('i').style.transform=`scaleX(${{ease(cl((t-TDA_T)/0.3))}})`;
  $('tda').style.clipPath=`inset(0 ${{100-100*ease(cl((t-TDA_T-0.1)/0.45))}}% 0 0)`;
  const rp=cl((t-CANT_T)/0.28), rs=$('rts'); rs.style.opacity = t<S_ADV ? cl(rp*3)*(1-cl((t-TDA_T)/0.2)) : 0; rs.style.transform=`rotate(-13deg) scale(${{2.3-1.3*ease(rp)}})`;
  const ap=cl((t-CAN_T)/0.28), ac=$('acc'); ac.style.opacity = t<S_ADV+0.3 ? cl(ap*3)*(1-cl((t-S_ADV)/0.2)) : 0; ac.style.transform=`rotate(-9deg) scale(${{2.3-1.3*ease(ap)}})`;
  // ---- advent board: doors rattle, door 1 opens, camera dives in ----
  const D0=DOOR_T[0], bd=$('board'), bp=cl((t-S_ADV-0.1)/0.6), dive=io(cl((t-D0-0.12)/0.5));
  bd.style.display = t<D0+0.7 ? 'block' : 'none';
  bd.style.opacity = (t>=S_ADV) ? cl(bp*4)*(1-dive) : 0;
  bd.style.transform=`translateY(${{(1-backo(bp))*-1100}}px) scale(${{1+1.9*dive}})`;
  document.querySelectorAll('.cell').forEach(c=>{{ const k=+c.dataset.k, dr=c.querySelector('.dr');
    const wave = (t>D0-1.3 && t<D0) ? 3.2*Math.sin((t-(D0-1.3)-k*0.09)*38)*Math.max(0,Math.sin(Math.PI*cl((t-(D0-1.3)-k*0.09)/0.45))) : 0;
    const op = k===0 ? cl((t-D0)/0.45) : 0;
    dr.style.transform=`rotate(${{wave}}deg) rotateY(${{-112*io(op)}}deg)`; dr.style.filter=`brightness(${{1-0.5*op}})`; }});
  // ---- product reveals: one premium card per door ----
  let act=-1; DOOR_T.forEach((d,k)=>{{ if(t>=d) act=k; }});
  document.querySelectorAll('.rv').forEach(r=>{{ const k=+r.dataset.k, tin=DOOR_T[k]+(k===0?0.22:0), tout=k<5?DOOR_T[k+1]:S_OFF;
    const vis = t>=tin && t<tout+0.5; r.style.display=vis?'block':'none'; if(!vis) return;
    const pin=io(cl((t-tin)/0.55)), pout=io(cl((t-tout+0.02)/0.45)), k0=(k===0);
    r.style.opacity = cl(pin*2)*(1-pout);
    const ph=r.querySelector('.ph');
    ph.style.transform = k0 ? `scale(${{0.55+0.45*pin}}) translateY(${{(1-pin)*120 - 0}}px) translateX(${{-pout*620}}px) rotateY(${{pout*26}}deg)`
                            : `translateX(${{(1-pin)*560 - pout*620}}px) rotateY(${{(1-pin)*-30 + pout*26}}deg) scale(${{0.94+0.06*pin}})`;
    r.querySelector('.spl').style.opacity = 0.6+0.4*Math.sin(t*1.4);
    const pan=r.querySelector('.pan'); if(pan) pan.style.transform=`translateY(${{-Math.max(0,t-tin)*16}}px)`;
    r.querySelector('.sheen').style.transform=`translateX(${{-120+240*ease(cl((t-tin-0.3)/0.8))}}%)`;
    r.querySelectorAll('.ci').forEach((c,j)=>{{ const q=ease(cl((t-tin-0.15-j*0.07)/0.45)); c.style.opacity=q; c.style.transform=`translateY(${{(1-q)*36}}px)`; }});
    const wg=r.querySelector('.wg'), wq=ease(cl((t-tin-0.35)/0.45)); wg.style.opacity=wq; wg.style.transform=`translateY(${{(1-wq)*50}}px)`;
    r.querySelectorAll('.r2').forEach(e=>{{ const q=ease(cl((t-tin-0.5-(+e.dataset.j)*0.28)/0.35)); e.style.opacity=q; e.style.transform=`translateX(${{(1-q)*-30}}px)`; }});
    const cnt=r.querySelector('.cnt'); if(cnt){{ const span=Math.max(0.8,tout-tin-0.7), f=cl((t-tin-0.4)/span); cnt.textContent=Math.max(0,10-Math.floor(f*10)); r.querySelector('.prg').style.strokeDashoffset=100*f; }}
    r.querySelectorAll('.bub').forEach(e=>{{ const p=+e.dataset.p, x=+e.dataset.x, tt2=t-tin, y=300-((tt2*120+p*110)%330); const pop=((Math.floor((tt2*120+p*110)/330))%2===1) && (+e.dataset.n<12);
      e.style.transform=`translate(${{x+14*Math.sin(t*2+p*3)}}px,${{y}}px) scale(${{0.9+0.1*Math.sin(t*3+p)}})`; e.style.opacity = Math.min(1, y/60, (330-y)/40); }});
    const pl=r.querySelector('.pl path'); if(pl) pl.style.strokeDashoffset = 100-100*ease(cl((t-tin-0.5)/1.2));
    r.querySelectorAll('.nd').forEach(e=>{{ const q=ease(cl((t-tin-0.5-(+e.dataset.j)*0.4)/0.35)); e.style.opacity=q; e.style.transform=`scale(${{0.8+0.2*backo(q)}})`; }});
    const lws=r.querySelectorAll('.lw'); if(lws.length){{ const span=(tout-tin-0.5)/4; lws.forEach(e=>{{ const j=+e.dataset.j, a=tin+0.45+j*span, q=cl((t-a)/0.25), o=(j<3)?cl((t-a-span+0.1)/0.2):0; e.style.opacity=q*(1-o); e.style.transform=`translateY(${{(1-ease(q))*30 - o*30}}px)`; }}); }}
    const bar=r.querySelector('.bsc .bar i'); if(bar) bar.style.width=(72*ease(cl((t-tin-0.5)/0.9)))+'%';
  }});
  const pg=$('prog'), pgv=t>=D0+0.3 && t<S_OFF+0.2; pg.style.opacity = pgv ? ease(cl((t-D0-0.3)/0.4))*(1-cl((t-S_OFF)/0.2)) : 0;
  pg.querySelectorAll('i').forEach(e=>{{ const k=+e.dataset.k, done=t>=DOOR_T[k], cur=(k===act);
    e.style.background = done ? 'linear-gradient(135deg,#A87B22,#F5D77A 45%,#C99A35)' : 'transparent'; e.style.color = done ? '#3E0710' : 'rgba(233,196,106,.7)';
    e.style.boxShadow = cur ? '0 0 0 2px #FFF3C8,0 0 24px rgba(245,215,122,.7)' : (done ? 'none' : 'inset 0 0 0 1.5px rgba(233,196,106,.45)');
    e.style.transform = `scale(${{cur ? 1+0.12*ease(cl((t-DOOR_T[k])/0.3)) : 1}})`; }});
  // ---- headings ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- offer ----
  [['fr1',S_OFF+0.1,FREE1],['fr2',WEEK_T,FREE2]].forEach(([id,tin,tst])=>{{ const el=$(id), p=cl((t-tin)/0.45), on=t>=S_OFF&&t<QR_T;
    el.style.opacity = on ? cl(p*3) : 0; el.style.transform=`translateX(${{(1-backo(p))*-200}}px)`;
    const pl=el.querySelector('.pill'), q=cl((t-tst)/0.3); pl.style.opacity=cl(q*3); pl.style.transform=`scale(${{2.2-1.2*ease(q)}}) rotate(${{-8*(1-q)}}deg)`; }});
  const lc=$('lcrop'), lp2=cl((t-S_OFF-0.3)/0.5); lc.style.opacity = (t>=S_OFF&&t<QR_T) ? lp2 : 0; lc.style.transform=`translateY(${{(1-ease(lp2))*80}}px)`;
  // ---- QR + follow ----
  const qt=$('qtype'), qa=QR_T+0.3, qs='TutorDA LMS'; qt.textContent=qs.slice(0,Math.round(cl((t-qa)/0.9)*qs.length));
  $('qcar').style.opacity=(Math.floor(t*2.5)%2===0||(t>qa&&t<qa+0.9))?1:0;
  $('qbox').style.boxShadow=`0 0 0 ${{10+8*Math.abs(Math.sin(t*3))}}px rgba(255,200,61,.3)`;
  $('qbox').style.transform=`scale(${{0.85+0.15*ease(cl((t-QR_T-0.6)/0.4))}})`;
  $('qrsc').style.opacity = t>=FOL_T ? 0 : ease(cl((t-QR_T)/0.3));
  const c1=$('clink'), cpp=cl((t-CMT_T)/0.4); c1.style.opacity=cpp; c1.style.transform=`translateY(${{(1-ease(cpp))*40 + 8*Math.abs(Math.sin((t-QR_T)*4))*(cpp>=1?1:0)}}px) scale(${{0.8+0.2*backo(cpp)}})`;
  $('fol').style.opacity = ease(cl((t-FOL_T)/0.3));
  const fb=$('fbtn'), fp=cl((t-FOL_T-0.45)/0.4); fb.style.opacity=cl(fp*3); fb.style.transform=`scale(${{0.6+0.4*backo(fp)}})`;
  const on=t>=FBT+0.75; $('fl1').style.display=on?'none':'flex'; $('fl2').style.display=on?'flex':'none';
  fb.style.background = on ? '#15803D' : '#FFC83D'; fb.style.color = on ? '#fff' : '#121326';
  const ft=$('ftap'), ftp=(t-FBT-0.6)/0.6; ft.style.opacity=(ftp<0||ftp>1)?0:1-ftp; ft.style.transform=`scale(${{0.6+1.6*ease(cl(ftp))}})`;
  document.querySelectorAll('#fol .fa').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.4)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  document.querySelectorAll('#fol .fr').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.5)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*260}}px) rotate(${{el.dataset.r}}deg)`; }});
  const sbx=$('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sbx.style.display='block'; sbx.textContent=s[2]; }} else sbx.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_xmas2.html"); open(f, "w", encoding="utf-8").write(HTML)
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto("file://" + f); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    return b, pg, f


def preview(ts):
    from PIL import Image, ImageDraw
    ims = []
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for t in ts:
            pg.evaluate(f"render({t})"); pg.screenshot(path=SCR + "ck.png")
            if "big" in sys.argv: Image.open(SCR + "ck.png").convert("RGB").save(SCR + f"big_{t}.png")
            im = Image.open(SCR + "ck.png").convert("RGB").resize((270, 480)); ImageDraw.Draw(im).text((6, 6), f"{t}s", fill="red"); ims.append(im)
        b.close(); os.remove(f)
    cols = 8; sh = Image.new("RGB", (cols * 275, ((len(ims) + cols - 1) // cols) * 485), "white")
    for k, im in enumerate(ims): sh.paste(im, ((k % cols) * 275, (k // cols) * 485))
    sh.save(SCR + "cine_sheet.png")


def main():
    out = os.path.join(KIT, "out", "xmas2"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["stamp", CANT_T], ["wipe", TDA_T], ["stamp", CAN_T], ["wipe", S_ADV], ["hit", S_ADV + 0.45]] + [["tick", d - 0.2] for d in DOOR_T] + [["chime", d + 0.12] for d in DOOR_T]
          + [["wipe", S_OFF], ["stamp", FREE1], ["wipe", WEEK_T], ["stamp", FREE2], ["wipe", QR_T], ["stamp", CMT_T], ["wordmark", FOL_T], ["chime", FBT + 0.75]])
    json.dump(ev, open(os.path.join(KIT, "out", "xmas2_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_xmas2 as A; A.make_audio('../out/xmas2/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", NAME + ("_draft" if DRAFT else "") + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fr, "f%05d.jpg"),
                    "-i", os.path.join(out, "mix.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "23", "-maxrate", "3600k",
                    "-bufsize", "7200k", "-pix_fmt", "yuv420p", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac",
                    "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", dst], check=True)
    print(dst, n, "frames")


if __name__ == "__main__":
    if "preview" in sys.argv:
        preview([float(x) for x in sys.argv[sys.argv.index("preview") + 1:] if x != "big"])
    else:
        main()
