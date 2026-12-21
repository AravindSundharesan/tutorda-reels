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
ICO = {"ai": '<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="18" cy="16" r="3"/><path d="M20.2 18.2 22 20"/>',
       "dz": '<path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8z"/><path d="M18 15l.9 2.1L21 18l-2.1.9L18 21l-.9-2.1L15 18l2.1-.9z"/>'}
DOORS = [("AI Solver", "every doubt", f'<img src="{shot("shot01.png")}" style="object-position:50% 22%">', "g"),
         ("Quick Quiz", "for your breaks", f'<img src="{shot("shot03.png")}" style="object-position:50% 26%">', "r"),
         ("Games", "Prime Pop &amp; more", f'<img src="{shot("shot05.png")}" style="object-position:50% 24%">', "g"),
         ("Dayzi", "your AI mentor", f'<div class="art"><svg viewBox="0 0 24 24">{ICO["dz"]}</svg><em>Dayzi</em></div>', "r"),
         ("Languages", "Tamil, Hindi &amp; more", f'<img src="{shot("shot11.png")}" style="object-position:50% 30%">', "g"),
         ("Scorecard", "every JEE mock", '<div class="msc"><div class="k">MARKS</div><div class="bar"><i></i></div><div class="k">LAGGING IN</div><span class="chip">Integration</span><div class="sm">Sample</div></div>', "y")]
CW, CH, GX, GY = 222, 333, 18, 18
def burst(k):
    return "".join(f'<u class="bz" style="--a:{a:.0f}deg;--d:{d:.0f}px;background:{c}"></u>' for a, d, c in
                   [(j * 30 + random.uniform(-8, 8), random.uniform(120, 200), random.choice(["#FFC83D", "#FFE08A", "#fff", "#E5484D"])) for j in range(12)])
doors_html = "".join(
    f'<div class="cell" data-k="{k}" style="left:{24 + (k % 3) * (CW + GX)}px;top:{100 + (k // 3) * (CH + GY)}px">'
    f'<div class="in"><div class="pic">{pic}</div><div class="lab"><b>{t_}</b><span>{s_}</span></div></div>{burst(k)}'
    f'<div class="dr {cls}"><span class="dn">{k + 1}</span>{holly(54, -15) if k % 2 == 0 else ""}<i class="rb"></i></div></div>'
    for k, (t_, s_, pic, cls) in enumerate(DOORS))

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:CV;src:url(file://{HERE}/fonts/Caveat.woff2);font-weight:700}}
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
/* advent board */
#board{{position:absolute;left:80px;top:620px;width:762px;height:820px;z-index:15;border-radius:30px;border:6px solid #E0B44A;background:linear-gradient(160deg,#8E1428,#4A0814);box-shadow:0 50px 100px rgba(0,0,0,.65),inset 0 0 60px rgba(0,0,0,.35);opacity:0}}
#board .ttl{{position:absolute;left:0;right:0;top:24px;text-align:center;font-weight:800;font-size:26px;letter-spacing:5px;color:#FFD56B}}
#board .ttl .holly{{margin:0 10px}}
.cell{{position:absolute;width:{CW}px;height:{CH}px;perspective:1100px}}
.cell .in{{position:absolute;inset:0;border-radius:18px;overflow:hidden;background:#0B1C14;box-shadow:inset 0 0 0 3px rgba(224,180,74,.6)}}
.cell .pic{{position:absolute;left:0;top:0;width:100%;height:228px;overflow:hidden;background:#000}} .cell .pic img{{width:100%;height:100%;object-fit:cover;display:block}}
.cell .lab{{position:absolute;left:0;right:0;top:228px;bottom:0;padding:12px 14px 0;background:linear-gradient(180deg,#145A3B,#0A2C1E)}}
.cell .lab b{{display:block;font-weight:800;font-size:30px;line-height:1.15;white-space:nowrap}} .cell .lab span{{display:block;font-weight:600;font-size:18px;color:#D3E8DA;white-space:nowrap;margin-top:4px}}
.art{{width:100%;height:100%;background:radial-gradient(circle at 50% 40%,#34D399,#0D9488 70%);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.art svg{{width:110px;height:110px;fill:none;stroke:#fff;stroke-width:1.8;stroke-linejoin:round}} .art em{{font-family:GV;font-style:normal;font-size:56px;color:#fff;margin-top:-6px}}
.msc{{width:100%;height:100%;background:#FFFDF5;padding:24px 18px;color:#121326}} .msc .k{{font-weight:800;font-size:15px;letter-spacing:2px;color:#6B6F8E;margin-top:6px}}
.msc .bar{{height:16px;border-radius:8px;background:#ECE6D6;margin:8px 0 14px;overflow:hidden}} .msc .bar i{{display:block;height:100%;width:0;border-radius:8px;background:linear-gradient(90deg,#FFC83D,#E8A400)}}
.msc .chip{{display:inline-block;margin-top:6px;font-weight:800;font-size:22px;padding:3px 12px;border-radius:10px;background:#FDE2E4;color:#B91C3C}} .msc .sm{{font-weight:600;font-size:14px;color:#8A8FB0;margin-top:22px}}
.dr{{position:absolute;inset:0;border-radius:18px;transform-origin:0 50%;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(0,0,0,.45),inset 0 0 0 3px rgba(255,213,107,.7)}}
.dr.g{{background:linear-gradient(160deg,#1A7347,#0B3A25)}} .dr.r{{background:linear-gradient(160deg,#C2213D,#7A0F22)}} .dr.y{{background:linear-gradient(160deg,#FFD966,#E0A100)}}
.dr .dn{{font-weight:800;font-size:150px;letter-spacing:-6px;color:#FFD56B;text-shadow:0 6px 18px rgba(0,0,0,.45)}} .dr.y .dn{{color:#7A0F22;text-shadow:none}}
.dr .holly{{position:absolute;left:10px;top:10px}}
.dr .rb{{position:absolute;right:16px;top:50%;width:14px;height:44px;margin-top:-22px;border-radius:7px;background:linear-gradient(90deg,#9C7A1E,#FFE08A,#9C7A1E)}}
.bz{{position:absolute;left:50%;top:40%;width:14px;height:14px;margin:-7px;border-radius:50%;opacity:0;z-index:4}}
.sk{{position:absolute;left:540px;top:1060px;width:16px;height:16px;margin:-8px;border-radius:50%;z-index:17;opacity:0}}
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
<div id="board"><div class="ttl">{holly(40)}TUTORDA ADVENT &middot; JEE 2027{holly(40)}</div>{doors_html}</div>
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
  // ---- advent board ----
  const bd=$('board'), bp=cl((t-S_ADV-0.1)/0.6); bd.style.opacity = (t>=S_ADV && t<S_OFF+0.3) ? cl(bp*4)*(1-cl((t-S_OFF)/0.25)) : 0;
  bd.style.transform=`translateY(${{(1-backo(bp))*-1100 + (t>=S_OFF ? 300*io(cl((t-S_OFF)/0.3)) : 0)}}px)`;
  let act=-1; DOOR_T.forEach((d,k)=>{{ if(t>=d) act=k; }});
  document.querySelectorAll('.cell').forEach(c=>{{ const k=+c.dataset.k, d=DOOR_T[k], op=cl((t-d)/0.55);
    const knock = (t>=d-0.25 && t<d) ? 4*Math.sin((t-d)*70) : 0;
    const dr=c.querySelector('.dr'); dr.style.transform=`translateX(${{knock}}px) rotateY(${{-108*io(op)}}deg)`; dr.style.filter=`brightness(${{1-0.45*op}})`; dr.style.opacity = 1-cl((op-0.45)/0.55);
    const on = k===act && t<S_OFF; c.style.zIndex = on ? 5 : 1;
    c.style.transform=`scale(${{on ? 1+0.16*ease(cl((t-d-0.25)/0.4)) : 1}})`;
    c.querySelector('.in').style.boxShadow = on ? 'inset 0 0 0 4px #FFC83D, 0 0 50px rgba(255,200,61,.55)' : 'inset 0 0 0 3px rgba(224,180,74,.6)';
    c.querySelectorAll('.bz').forEach(e=>{{ const a=parseFloat(e.style.getPropertyValue('--a'))*Math.PI/180, dd=parseFloat(e.style.getPropertyValue('--d')), q=cl((t-d-0.15)/0.7);
      e.style.opacity = (t>=d+0.15 && q<1) ? 1-q*q : 0; e.style.transform=`translate(${{Math.cos(a)*dd*ease(q)}}px,${{Math.sin(a)*dd*ease(q)+80*q*q}}px) scale(${{1-0.5*q}})`; }});
    const bar=c.querySelector('.bar i'); if(bar) bar.style.width=(72*ease(cl((t-d-0.4)/0.8)))+'%'; }});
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
