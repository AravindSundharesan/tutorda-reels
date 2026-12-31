"""TutorDA ₹1 New Year promo (v2 hook 31 Dec: all classes + exams, /ig-reel 80.2 "Stop paying thousands for exam prep. One rupee, one month.") (Aro, 31 Dec 2026): website + app features.
Offer (Aro): full website access for 1 month at ₹1 with a promo code, till 1 Jan; comment PROMO and the team DMs the code.
The TutorDA app is completely free (Aro, 31 Dec). Website features shown (Aro's pick): mock tests + scorecard, doubt support,
courses (JEE Main, NEET, Class 10-12, CSIR-NET). Hook (/ig-reel 56.2): "A full month of JEE prep for one rupee. Only till January first."
No invented prices, discounts or numbers; app screens are real screenshots; the scorecard is labelled Sample.
Usage: python3 build_rupee.py [draft] | python3 build_rupee.py preview t1 t2 ... [big]
"""
import os, sys, json, subprocess, re, random
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, "..", ".."))
PLAY = os.path.join(KIT, "app", "play")
FONTS = os.path.join(KIT, "app", "carousel", "fonts")
XF = os.path.join(KIT, "app", "xmas2", "fonts")
TM = json.load(open(os.path.join(HERE, "timing.json")))
C, DUR, W = TM["C"], TM["DUR"], TM["W"]
DRAFT = "draft" in sys.argv
FPS = 15 if DRAFT else 30
SCR = "/home/claude/work/app/"
NAME = "TutorDA_Rupee1_NewYear_promo"
random.seed(11)


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!':").lower() == word.lower()]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# ---------- timeline (all from the spoken words) ----------
S_WEB, S_APP, S_CTA, FOL_T = C[1] - 0.08, C[2] - 0.08, C[3] - 0.08, C[4] - 0.08
FBT = C[4] + 0.05
ONLY_T = tw(0, "only") - 0.05
STRK_T = tw(0, "thousands") - 0.1
COIN_T = tw(0, "one", 0) - 0.1
MONTH_T = tw(0, "month", 0) - 0.12
_c0 = tw(0, "class")
EX_T = [round(_c0 - 0.05 + k * (tw(0, "net") - _c0) / 5, 3) for k in range(6)]
APPH_T = tw(0, "january") - 0.1
import math
RAYS = "".join(f'<line x1="{280 + 175 * math.cos(a / 16 * 6.283):.0f}" y1="{280 + 175 * math.sin(a / 16 * 6.283):.0f}" x2="{280 + (250 if a % 2 else 215) * math.cos(a / 16 * 6.283):.0f}" y2="{280 + (250 if a % 2 else 215) * math.sin(a / 16 * 6.283):.0f}"/>' for a in range(16))
EXS = "".join(f'<div class="ex" data-k="{k}">{x}</div>' for k, x in enumerate(["Class 10", "Class 11", "Class 12", "JEE Main", "NEET", "CSIR-NET"]))
MOCK_T, DOUBT_T, COURSE_T = tw(1, "mock") - 0.08, tw(1, "doubt") - 0.08, tw(1, "courses") - 0.08
CH_T = [tw(1, w) - 0.05 for w in ("jee", "neet", "class", "c")]
FREE_T = tw(2, "free") - 0.05
APP_T = [tw(2, "ai", 0) - 0.1, tw(2, "quick") - 0.1, tw(2, "games") - 0.1, tw(2, "dayzi") - 0.1]
CMT_T, PROMO_T, DM_T = tw(3, "comment") - 0.05, tw(3, "promo") - 0.05, tw(3, "dm") - 0.1
RUP_T, ENDS_T = tw(3, "one", 0) - 0.05, tw(3, "ends") - 0.05

HD = [  # start, end, kicker, line 1, line 2
    (S_WEB, S_APP, "ON THE TUTORDA WEBSITE", "Everything", "for &#8377;1."),
    (S_APP, S_CTA, "THE TUTORDA APP", "Completely", "free."),
    (S_CTA, FOL_T, "HOW TO GET THE CODE", "Comment", "PROMO."),
]
DISPLAY = [(r"\bC S I R NET\b", "CSIR-NET"), (r"\bClass ten to twelve\b", "Class 10 to 12"), (r"\bClass ten to\b", "Class 10 to"), (r"\bD M\b", "DM"),
           (r"\bone rupee\b", "₹1"), (r"\bOne rupee\b", "₹1"), (r"\bJanuary first\b", "1 January"), (r"\bone month\b", "1 month")]
clips = json.load(open(os.path.join(KIT, "topics", "promo_rupee", "clips.json")))
SUBS = []
for i in range(len(W)):
    segs = [s.strip() for s in clips[i][2].split("|")]
    n = [len(s.split()) for s in segs]
    assert sum(n) == len(W[i]), (i, sum(n), len(W[i]))
    k = 0; starts = []
    for c in n:
        starts.append(W[i][k][1] - 0.05); k += c
    end_clip = C[i + 1] - 0.05 if i + 1 < len(C) else DUR
    for j, s in enumerate(segs):
        e = starts[j + 1] if j + 1 < len(segs) else min(end_clip, W[i][-1][1] + 0.9)
        for a, b in DISPLAY:
            s = re.sub(a, b, s)
        SUBS.append([round(starts[j], 3), round(e, 3), s])

# ---------- decor ----------
BOKEH = [(random.uniform(-100, 1000), random.uniform(250, 1700), random.uniform(120, 300), random.choice(["241,206,110", "255,236,200", "141,170,255", "232,100,27"]), random.uniform(0, 6.28)) for _ in range(12)]
bokeh_html = "".join(f'<i class="bk" data-x="{x:.0f}" data-y="{y:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;background:radial-gradient(circle,rgba({c},.20),rgba({c},0) 70%)"></i>' for x, y, s, c, p in BOKEH)
SPK = [(random.uniform(40, 1040), random.uniform(260, 1500), random.uniform(3, 6), random.uniform(0, 6.28)) for _ in range(40)]
spk_html = "".join(f'<i class="sp" data-p="{p:.2f}" style="left:{x:.0f}px;top:{y:.0f}px;width:{s:.1f}px;height:{s:.1f}px"></i>' for x, y, s, p in SPK)
def burst(cx, cy, r, ph):
    lines = "".join(f'<line x1="{cx}" y1="{cy}" x2="{cx + r * __import__("math").cos(a / 12 * 6.283):.0f}" y2="{cy + r * __import__("math").sin(a / 12 * 6.283):.0f}"/>' for a in range(12))
    return f'<g class="fw" data-p="{ph}" style="transform-origin:{cx}px {cy}px">{lines}</g>'
fw_html = f'<svg id="fws" width="1080" height="1920" viewBox="0 0 1080 1920"><g stroke="#F1CE6E" stroke-width="3" stroke-linecap="round">{burst(990, 420, 70, 0.0)}{burst(985, 1230, 80, 1.1)}{burst(960, 1800, 70, 2.3)}{burst(120, 1800, 60, 3.0)}</g></svg>'

heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick"><span>{kk}</span></div>'
    f'<div class="l"><span>{l1}</span></div><div class="l y"><span>{l2}</span></div></div>' for a0, e0, kk, l1, l2 in HD)

CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
DZ = '<path d="M12 3l1.8 4.2L18 9l-4.2 1.8L12 15l-1.8-4.2L6 9l4.2-1.8z"/><path d="M18 15l.9 2.1L21 18l-2.1.9L18 21l-.9-2.1L15 18l2.1-.9z"/>'
ICO = {
    "ai": '<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="18" cy="16" r="3"/><path d="M20.2 18.2 22 20"/>',
    "quiz": '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9 2h6"/>',
    "game": '<rect x="2" y="7" width="20" height="11" rx="5"/><path d="M7 11v3M5.5 12.5h3M16 12h.01M18 14h.01"/>',
    "dz": DZ,
    "chat": '<path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/>',
    "plane": '<path d="M22 2 11 13"/><path d="M22 2 15 22l-4-9-9-4z"/>',
}
APPS = [("AI Solver", "every step, any doubt", "ai", '<img class="pan" src="{}">'.format(shot("shot01.png"))),
        ("Quick Quiz", "10-second questions", "quiz", '<img class="pan" src="{}">'.format(shot("shot07.png"))),
        ("Games", "Daily Challenge", "game", '<img class="pan" src="{}">'.format(shot("shot05.png"))),
        ("Dayzi", "your AI mentor", "dz", f'<div class="dzs"><svg viewBox="0 0 24 24">{DZ}</svg><em>Dayzi</em><small>YOUR AI MENTOR</small></div>')]
app_rows = "".join(f'<div class="ar" data-k="{k}" style="top:{660 + 150 * k}px"><i class="ai"><svg viewBox="0 0 24 24">{ICO[ic]}</svg></i><div><b>{t_}</b><span>{s_}</span></div></div>' for k, (t_, s_, ic, _) in enumerate(APPS))
app_scr = "".join(f'<div class="lyr" data-k="{k}">{scr}</div>' for k, (_, _, _, scr) in enumerate(APPS))
CHIPS = ["JEE Main", "NEET", "Class 10&ndash;12", "CSIR-NET"]
chips_html = "".join(f'<span class="chip" data-k="{k}">{c}</span>' for k, c in enumerate(CHIPS))

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:IS;src:url(file://{XF}/InstrumentSerif-Italic.ttf)}}
@font-face{{font-family:GV;src:url(file://{XF}/GreatVibes.woff2)}}
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:radial-gradient(ellipse 110% 75% at 50% 40%,#17224D 0%,#0A0F26 55%,#04060F 100%);color:#fff;position:relative}}
.spot{{position:absolute;border-radius:50%;pointer-events:none}}
#bokeh{{position:absolute;inset:0;z-index:1}} .bk{{position:absolute;left:0;top:0;border-radius:50%}}
.sp{{position:absolute;border-radius:50%;background:#FFE9A8;box-shadow:0 0 10px 2px rgba(255,214,120,.8);z-index:2}}
#fws{{position:absolute;left:0;top:0;z-index:2;pointer-events:none}}
.wm{{position:absolute;left:70px;top:226px;font-weight:800;font-size:46px;z-index:30}} .wm b{{color:#8DAAFF}} .wm i{{font-style:normal;color:#E8641B}}
#badge{{position:absolute;left:628px;top:232px;z-index:30;font-weight:800;font-size:24px;letter-spacing:2px;color:#2A1A00;background:linear-gradient(135deg,#B8862B,#F5D77A 45%,#C99A35);border-radius:22px;padding:8px 18px;white-space:nowrap;opacity:0;box-shadow:0 8px 20px rgba(0,0,0,.4)}}
.gold{{background:linear-gradient(100deg,#B8862B 0%,#FFF3C8 22%,#F1CE6E 40%,#B8862B 60%,#FFE9A8 80%,#C99A35 100%);background-size:220% 100%;-webkit-background-clip:text;background-clip:text;color:transparent}}
/* hook */
#kick0,.hd .kick span{{display:inline-block;font-weight:800;font-size:26px;letter-spacing:5px;color:#F5D77A;white-space:nowrap;border:2px solid rgba(233,196,106,.75);border-radius:26px;padding:5px 18px;background:rgba(233,196,106,.08)}}
#kick0{{position:absolute;left:70px;top:300px;z-index:21}}
#stp{{position:absolute;left:70px;top:362px;z-index:20}}
#stp .s1,#stp .s2{{font-weight:800;font-size:102px;line-height:1.04;letter-spacing:-4px;white-space:nowrap}}
#stp .s2{{position:relative;display:inline-block}} #stp .s2 i{{position:absolute;left:-8px;right:-8px;top:62%;height:13px;margin-top:-6px;border-radius:7px;background:#E5484D;box-shadow:0 0 18px rgba(229,72,77,.7);transform-origin:left center}}
#stp .s3{{font-weight:700;font-size:54px;color:#C9D0EA;letter-spacing:-1px;margin-top:6px;white-space:nowrap}}
#coinw{{position:absolute;left:70px;top:770px;width:300px;height:300px;perspective:1000px;z-index:21}}
#rays{{position:absolute;left:-130px;top:-130px;width:560px;height:560px;z-index:-1}}
#coin{{width:300px;height:300px;border-radius:50%;position:relative;
  background:radial-gradient(circle at 34% 28%,#FFF7D6 0%,#F5D77A 26%,#D4A23F 58%,#8E6118 100%);
  box-shadow:inset 0 0 0 9px #EBC86C,inset 0 0 0 13px #8E6118,inset 0 0 0 17px #F7DC8A,inset 0 -22px 44px rgba(90,55,10,.55),inset 0 16px 30px rgba(255,248,220,.45),0 34px 70px rgba(0,0,0,.65),0 0 90px rgba(245,215,122,.38)}}
#coin .fc{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-family:IS;font-size:196px;line-height:1;color:#7A4E0E;letter-spacing:-6px;padding-right:12px;text-shadow:0 3px 0 rgba(255,243,200,.9),0 -2px 0 rgba(70,40,5,.55)}}
#coin .sh{{position:absolute;inset:0;border-radius:50%;overflow:hidden}} #coin .sh i{{position:absolute;top:-20%;left:0;width:34%;height:140%;background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0));transform:rotate(20deg)}}
#mon{{position:absolute;left:410px;top:805px;z-index:20;opacity:0}}
#mon .eq{{font-weight:800;font-size:82px;line-height:1;letter-spacing:-3px;white-space:nowrap}} #mon .eq span{{color:#F5D77A}}
#mon .a{{font-weight:700;font-size:30px;color:#E6E9F7;margin-top:14px;white-space:nowrap}} #mon .b{{font-weight:700;font-size:24px;color:#F5D77A;letter-spacing:1px;margin-top:8px;white-space:nowrap}}
#exl{{position:absolute;left:70px;top:1125px;z-index:20;font-weight:800;font-size:24px;letter-spacing:5px;color:#F5D77A;white-space:nowrap;opacity:0}}
#exg{{position:absolute;left:70px;top:1170px;width:782px;z-index:20;display:grid;grid-template-columns:repeat(3,247px);gap:16px 20px}}
.ex{{height:80px;border-radius:22px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:32px;white-space:nowrap;background:rgba(255,255,255,.06);box-shadow:inset 0 0 0 2px rgba(233,196,106,.6);opacity:0}}
#hrow{{position:absolute;left:70px;top:1400px;z-index:20;display:flex;align-items:center;gap:22px}}
#hend{{font-weight:800;font-size:32px;letter-spacing:2px;border-radius:26px;padding:10px 26px;white-space:nowrap;background:linear-gradient(180deg,#E5484D,#B91C3C);box-shadow:0 10px 26px rgba(229,72,77,.45);opacity:0}}
#happ{{font-weight:700;font-size:30px;color:#D6DBF0;white-space:nowrap;opacity:0}} #happ b{{color:#F5D77A}}
/* headings */
.hd{{position:absolute;left:70px;top:296px;width:800px;z-index:20}}
.hd .kick{{overflow:hidden;height:64px}}
.hd .l{{overflow:hidden;height:122px}} .hd .l span{{display:block;font-weight:800;font-size:112px;line-height:1.06;letter-spacing:-5px;white-space:nowrap}}
.hd .y span{{color:#F5D77A}}
/* website window */
#web{{position:absolute;left:70px;top:640px;width:782px;height:800px;z-index:15;border-radius:30px;background:linear-gradient(160deg,rgba(255,255,255,.09),rgba(255,255,255,.03));box-shadow:inset 0 0 0 1.5px rgba(233,196,106,.55),0 50px 100px rgba(0,0,0,.55);opacity:0;overflow:hidden}}
#web .bar{{height:62px;display:flex;align-items:center;gap:10px;padding:0 24px;background:rgba(0,0,0,.25);border-bottom:1px solid rgba(233,196,106,.25)}}
#web .bar i{{width:14px;height:14px;border-radius:50%}}
#web .url{{margin-left:16px;flex:1;height:36px;border-radius:18px;background:rgba(255,255,255,.08);display:flex;align-items:center;padding:0 18px;font-weight:700;font-size:20px;color:#CBD3F0;letter-spacing:1px}}
.wc{{position:absolute;left:26px;width:730px;border-radius:24px;background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1px rgba(233,196,106,.35);opacity:0;display:flex;align-items:center;gap:26px;padding:22px 26px}}
.wc b{{display:block;font-weight:800;font-size:46px;line-height:1.1;white-space:nowrap}} .wc span.s{{display:block;font-weight:600;font-size:26px;color:#D6DBF0;margin-top:6px;white-space:nowrap}}
.wi{{width:96px;height:96px;flex:none;border-radius:24px;background:linear-gradient(145deg,#F5D77A,#B8862B);display:flex;align-items:center;justify-content:center}}
.wi svg{{width:56px;height:56px;fill:none;stroke:#2A1A00;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.msc{{width:230px;height:206px;flex:none;border-radius:18px;background:#FFFDF5;color:#121326;padding:16px 16px;box-shadow:0 14px 30px rgba(0,0,0,.35)}}
.msc .hh{{font-weight:800;font-size:15px;letter-spacing:2px;color:#15603A}} .msc .k{{font-weight:800;font-size:13px;letter-spacing:2px;color:#6B6F8E;margin-top:12px}}
.msc .br{{height:14px;border-radius:7px;background:#ECE6D6;margin-top:6px;overflow:hidden}} .msc .br i{{display:block;height:100%;width:0;border-radius:7px;background:linear-gradient(90deg,#FFC83D,#E8A400)}}
.msc .cp{{display:inline-block;margin-top:6px;font-weight:800;font-size:18px;padding:2px 10px;border-radius:8px;background:#FDE2E4;color:#B91C3C}} .msc .sm{{font-weight:600;font-size:12px;color:#8A8FB0;margin-top:10px}}
#chips{{display:flex;flex-wrap:wrap;gap:14px;margin-top:14px;width:560px}}
.chip{{font-weight:800;font-size:28px;padding:8px 20px;border-radius:20px;background:rgba(141,170,255,.14);box-shadow:inset 0 0 0 2px rgba(141,170,255,.55);white-space:nowrap;opacity:0}}
/* app */
#ph{{position:absolute;left:84px;top:640px;width:370px;height:800px;z-index:15;border-radius:58px;padding:9px;background:linear-gradient(145deg,#8A8D95 0%,#2A2C32 22%,#0D0E12 55%,#5A5D66 100%);box-shadow:0 70px 140px rgba(0,0,0,.8),inset 0 0 0 1px rgba(255,255,255,.18),0 0 160px rgba(141,170,255,.20);opacity:0}}
#ph .scr{{position:relative;width:100%;height:100%;border-radius:50px;overflow:hidden;background:#000}}
.lyr{{position:absolute;inset:0;opacity:0}} .lyr .pan{{position:absolute;left:0;top:0;width:100%;height:auto}}
#ph .isl{{position:absolute;left:50%;top:13px;width:100px;height:30px;margin-left:-50px;border-radius:16px;background:#000;z-index:3}}
.dzs{{position:absolute;inset:0;background:radial-gradient(ellipse at 50% 38%,#17785A,#06261B 72%);display:flex;flex-direction:column;align-items:center;justify-content:center}}
.dzs svg{{width:160px;height:160px;fill:none;stroke:#F1CE6E;stroke-width:1.2;stroke-linejoin:round}}
.dzs em{{font-family:GV;font-style:normal;font-size:110px;line-height:1.1;color:#F5D77A}} .dzs small{{font-weight:800;font-size:16px;letter-spacing:6px;color:#CDE8DC}}
.ar{{position:absolute;left:490px;width:362px;height:130px;z-index:16;border-radius:26px;display:flex;align-items:center;gap:18px;padding:0 20px;background:rgba(255,255,255,.05);box-shadow:inset 0 0 0 1px rgba(233,196,106,.35);opacity:0}}
.ar .ai{{width:72px;height:72px;flex:none;border-radius:20px;background:rgba(141,170,255,.18);display:flex;align-items:center;justify-content:center}}
.ar .ai svg{{width:42px;height:42px;fill:none;stroke:#DCE4FF;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.ar b{{display:block;font-weight:800;font-size:36px;line-height:1.1;white-space:nowrap}} .ar span{{display:block;font-weight:600;font-size:21px;color:#C9D0EA;white-space:nowrap}}
#free{{position:absolute;left:300px;top:1300px;z-index:18;font-weight:800;font-size:54px;letter-spacing:4px;color:#2A1A00;background:linear-gradient(135deg,#B8862B,#F5D77A 45%,#C99A35);border-radius:22px;padding:10px 30px;white-space:nowrap;opacity:0;box-shadow:0 18px 40px rgba(0,0,0,.5)}}
/* CTA */
#cbox{{position:absolute;left:70px;top:650px;width:782px;height:116px;z-index:15;border-radius:58px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 20px 0 18px;opacity:0;box-shadow:0 30px 60px rgba(0,0,0,.45)}}
#cbox .av{{width:76px;height:76px;border-radius:50%;background:linear-gradient(145deg,#8DAAFF,#3B4BA8);flex:none}}
#ctxt{{font-weight:800;font-size:52px;color:#121326;letter-spacing:2px;white-space:nowrap}} #ccar{{display:inline-block;width:4px;height:52px;background:#121326;vertical-align:middle;margin-left:4px}}
#cbox .post{{margin-left:auto;font-weight:800;font-size:34px;color:#3B82F6}}
#dm{{position:absolute;left:70px;top:820px;width:782px;z-index:15;border-radius:30px;padding:26px 30px;background:linear-gradient(160deg,rgba(255,255,255,.10),rgba(255,255,255,.03));box-shadow:inset 0 0 0 1.5px rgba(233,196,106,.55),0 30px 60px rgba(0,0,0,.4);opacity:0}}
#dm .top{{display:flex;align-items:center;gap:16px;font-weight:700;font-size:26px;color:#D6DBF0}}
#dm .top i{{width:58px;height:58px;border-radius:50%;background:linear-gradient(145deg,#F5D77A,#B8862B);display:flex;align-items:center;justify-content:center}}
#dm .top svg{{width:32px;height:32px;fill:none;stroke:#2A1A00;stroke-width:2.2;stroke-linecap:round;stroke-linejoin:round}}
#dm .bub{{margin-top:18px;display:inline-block;font-weight:800;font-size:40px;color:#121326;background:#fff;border-radius:30px 30px 30px 8px;padding:16px 28px;white-space:nowrap}}
#lock{{position:absolute;left:70px;top:1090px;width:782px;z-index:15;display:flex;align-items:center;gap:28px;opacity:0}}
#lock .big{{font-family:IS;font-style:italic;font-size:230px;line-height:1;letter-spacing:-6px}}
#lock b{{display:block;font-weight:800;font-size:64px;line-height:1.05;white-space:nowrap}} #lock span{{display:block;font-weight:700;font-size:30px;color:#D6DBF0;white-space:nowrap}}
#ends{{position:absolute;left:70px;top:1350px;z-index:15;font-weight:800;font-size:38px;letter-spacing:3px;color:#fff;background:linear-gradient(180deg,#E5484D,#B91C3C);border-radius:28px;padding:12px 30px;white-space:nowrap;opacity:0;box-shadow:0 14px 34px rgba(229,72,77,.45)}}
#sub{{z-index:60;position:absolute;left:461px;top:1590px;transform:translate(-50%,-50%);max-width:800px;background:#fff;color:#121326;font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:24px;text-align:center;box-shadow:0 12px 30px rgba(0,0,0,.35)}}
#flash{{position:absolute;inset:0;z-index:50;background:#fff;opacity:0;pointer-events:none}}
.end{{position:absolute;inset:0;background:radial-gradient(ellipse 110% 75% at 50% 40%,#17224D 0%,#0A0F26 60%,#04060F 100%);opacity:0;z-index:40}}
.end .h{{position:absolute;left:70px;width:782px;text-align:center;font-weight:800}}
.fbtn{{position:absolute;left:206px;width:510px;top:860px;height:120px;border-radius:60px;background:#FFC83D;color:#121326;font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:16px;opacity:0;z-index:4}}
.mph{{position:absolute;width:220px;height:470px;border-radius:30px;background:#090A14;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.6);opacity:0}}
.mph img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px;display:block}}
.mc{{position:absolute;left:70px;width:782px;text-align:center;font-family:GV;font-size:104px;line-height:1;color:#FFD56B;text-shadow:0 0 34px rgba(255,200,61,.5)}}
.tapr{{position:absolute;left:461px;top:930px;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid #FFC83D;background:rgba(255,200,61,.35);opacity:0;z-index:45}}
</style></head><body>
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(141,170,255,.20),rgba(141,170,255,0))"></div>
<div id="bokeh">{bokeh_html}</div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(241,206,110,.18),rgba(241,206,110,0))"></div>
{fw_html}
{spk_html}
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="badge">&#8377;1 &middot; TILL 1 JAN</div>
<div id="kick0">NEW YEAR OFFER</div>
<div id="stp"><div class="s1">Stop paying</div><div class="s2">thousands<i id="strk"></i></div><div class="s3">for exam prep.</div></div>
<div id="coinw"><svg id="rays" viewBox="0 0 560 560"><g stroke="#F5D77A" stroke-width="4" stroke-linecap="round">{RAYS}</g></svg><div id="coin"><div class="fc">&#8377;1</div><div class="sh"><i id="csh"></i></div></div></div>
<div id="mon"><div class="eq">= 1 <span>month</span></div><div class="a">full website access</div><div class="b">MOCK TESTS &middot; DOUBTS &middot; COURSES</div></div>
<div id="exl">FOR EVERY CLASS &amp; EXAM</div>
<div id="exg">{EXS}</div>
<div id="hrow"><span id="hend">ENDS 1 JAN</span><span id="happ">+ TutorDA app is <b>free</b></span></div>
{heads_html}
<div id="web"><div class="bar"><i style="background:#E5484D"></i><i style="background:#F5C451"></i><i style="background:#3FBF7F"></i><div class="url">TutorDA &middot; website</div></div>
 <div class="wc" id="w1" style="top:90px"><div class="msc"><div class="hh">YOUR SCORECARD</div><div class="k">MARKS</div><div class="br"><i id="mbar"></i></div><div class="k">LAGGING IN</div><span class="cp">Integration</span><div class="sm">Sample</div></div><div><b>Mock tests</b><span class="s">a scorecard after</span><span class="s" style="margin-top:0">every test</span></div></div>
 <div class="wc" id="w2" style="top:340px"><i class="wi"><svg viewBox="0 0 24 24">{ICO['chat']}</svg></i><div><b>Doubt support</b><span class="s">ask, and get unstuck</span></div></div>
 <div class="wc" id="w3" style="top:520px;align-items:flex-start"><div><b>Courses</b><div id="chips">{chips_html}</div></div></div>
</div>
<div id="ph"><div class="scr">{app_scr}<div class="isl"></div></div></div>
{app_rows}
<div id="free">100% FREE</div>
<div id="cbox"><i class="av"></i><span id="ctxt"></span><i id="ccar"></i><span class="post">Post</span></div>
<div id="dm"><div class="top"><i><svg viewBox="0 0 24 24">{ICO['plane']}</svg></i>TutorDA sent you a message</div><div class="bub">Here&rsquo;s your &#8377;1 code</div></div>
<div id="lock"><div class="big gold">&#8377;1</div><div><b>= 1 month</b><span>full website access</span></div></div>
<div id="ends">OFFER ENDS 1 JAN</div>
<div class="end" id="fol">
 <div class="spot" style="left:-60px;top:160px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(141,170,255,.22),rgba(141,170,255,0))"></div>
 <img class="fa" data-i="0.05" src="{shot('icon1.png')}" style="position:absolute;left:386px;top:300px;width:150px;height:150px;border-radius:40px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h fa" data-i="0.15" style="top:470px;font-size:116px;letter-spacing:-3px;line-height:1"><span style="color:#8DAAFF">Tutor</span><span style="color:#E8641B">DA</span></div>
 <div class="mc fa" data-i="0.3" style="top:620px">Happy New Year</div>
 <div class="h fa" data-i="0.4" style="top:740px;font-size:36px;font-weight:700;color:#F5D77A;letter-spacing:2px">COMMENT PROMO &middot; &#8377;1 TILL 1 JAN</div>
 <div class="fbtn" id="fbtn" style="top:830px"><span id="fl1" style="display:flex;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="2.6" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</span><span id="fl2" style="display:none;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Following</span></div>
 <div class="tapr" id="ftap"></div>
 <div class="mph fr" data-i="0.35" data-r="-9" style="left:96px;top:1060px"><img src="{shot('shot05.png')}"></div>
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1060px"><img src="{shot('shot08.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:1020px;z-index:3"><img src="{shot('shot03.png')}"></div>
</div>
<div id="flash"></div>
<div id="sub"></div>
<script>
const SUBS={json.dumps(SUBS)}, S_WEB={S_WEB}, S_APP={S_APP}, S_CTA={S_CTA}, FOL_T={FOL_T}, FBT={FBT}, ONLY_T={ONLY_T}, STRK_T={STRK_T}, COIN_T={COIN_T}, MONTH_T={MONTH_T}, EX_T={json.dumps(EX_T)}, APPH_T={APPH_T},
  MOCK_T={MOCK_T}, DOUBT_T={DOUBT_T}, COURSE_T={COURSE_T}, CH_T={json.dumps(CH_T)}, FREE_T={FREE_T}, APP_T={json.dumps(APP_T)},
  CMT_T={CMT_T}, PROMO_T={PROMO_T}, DM_T={DM_T}, RUP_T={RUP_T}, ENDS_T={ENDS_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.6,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
const $=id=>document.getElementById(id);
const pop=(el,t0,on,dur)=>{{ const p=cl((t-t0)/(dur||0.4)); el.style.opacity = on ? cl(p*3) : 0; return p; }};
let t=0;
function render(tt){{
  t=tt;
  $('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{420+40*Math.cos(t*0.4)}}px)`;
  $('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  let fl=0; for(const k of [S_WEB, S_APP, S_CTA]) if(t>=k) fl=Math.max(fl,0.25*(1-cl((t-k)/0.22)));
  $('flash').style.opacity=fl;
  document.querySelectorAll('.bk').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, p=+e.dataset.p; e.style.transform=`translate(${{x+40*Math.sin(t*0.35+p)}}px,${{y+30*Math.cos(t*0.3+p)}}px)`; e.style.opacity = t<FOL_T?1:0; }});
  document.querySelectorAll('.sp').forEach(e=>{{ e.style.opacity=0.15+0.85*Math.max(0,Math.sin(t*2.4+(+e.dataset.p))); }});
  document.querySelectorAll('.fw').forEach(e=>{{ const c=((t*0.55+(+e.dataset.p)/4)%1); e.style.opacity=(c<0.5? Math.sin(c/0.5*Math.PI):0)*0.55; e.style.transform=`scale(${{0.4+1.0*ease(cl(c/0.5))}})`; }});
  // ---- hook ----
  const ho = 1-cl((t-S_WEB)/0.25), hk=t<S_WEB+0.3;
  ['kick0','stp','coinw','mon','exl','exg','hrow'].forEach(id=>{{ $(id).style.display=hk?'':'none'; }});
  ['kick0','stp','exg','hrow'].forEach(id=>{{ $(id).style.opacity=ho; }});
  const sk=ease(cl((t-STRK_T)/0.3)); $('strk').style.transform=`scaleX(${{sk}}) rotate(-4deg)`;
  $('stp').querySelector('.s2').style.color=`rgba(255,255,255,${{1-0.45*sk}})`;
  const cf=io(cl((t-COIN_T)/0.75)), cpop=Math.sin(Math.PI*cf), cin=1;
  $('coin').style.transform=`rotateY(${{360*cf + 16*Math.sin(t*1.7)}}deg) rotateX(${{6*Math.sin(t*1.3)}}deg) scale(${{(0.85+0.15*cin)*(1+0.14*cpop)}})`;
  $('coinw').style.opacity = cl(cin*2)*ho; $('coinw').style.transform=`translateX(${{-80*io(cl((t-S_WEB)/0.3))}}px)`;
  $('csh').style.transform=`translateX(${{-120+420*(((t-0.4)*0.45)%1.6)}}%) rotate(20deg)`;
  const rp=cl((t-COIN_T-0.15)/0.9); $('rays').style.opacity=(rp>0&&rp<1? Math.sin(Math.PI*rp):0)*0.9; $('rays').style.transform=`scale(${{0.6+0.6*ease(rp)}}) rotate(${{t*8}}deg)`;
  const mq=ease(cl((t-MONTH_T)/0.4)); $('mon').style.opacity=mq*ho; $('mon').style.transform=`translateX(${{(1-mq)*-40}}px)`;
  $('exl').style.opacity=ease(cl((t-EX_T[0]+0.25)/0.3))*ho;
  document.querySelectorAll('.ex').forEach(e=>{{ const k=+e.dataset.k, p=cl((t-EX_T[k])/0.35), hot=t>=EX_T[k]&&t<EX_T[k]+0.45;
    e.style.opacity=cl(p*3); e.style.transform=`scale(${{0.6+0.4*backo(p)}})`;
    e.style.background = hot ? 'linear-gradient(135deg,#B8862B,#F5D77A 50%,#C99A35)' : 'rgba(255,255,255,.06)'; e.style.color = hot ? '#2A1A00' : '#fff'; }});
  const hp=cl((t-ONLY_T)/0.35), he=$('hend'); he.style.opacity=cl(hp*3); he.style.transform=`scale(${{(1.8-0.8*ease(hp))*(1+0.03*Math.sin(t*6))}})`;
  he.style.boxShadow=`0 10px 26px rgba(229,72,77,${{0.25+0.3*Math.abs(Math.sin(t*4))}})`;
  const aq=ease(cl((t-APPH_T)/0.4)); $('happ').style.opacity=aq; $('happ').style.transform=`translateX(${{(1-aq)*-20}}px)`;
  // persistent badge
  const bp=cl((t-S_WEB-0.2)/0.4); $('badge').style.opacity = (t>=S_WEB && t<FOL_T) ? bp : 0;
  // ---- website ----
  const wv=t>=S_WEB && t<S_APP+0.3, wo=1-cl((t-S_APP)/0.3), wp=ease(cl((t-S_WEB-0.1)/0.5));
  $('web').style.opacity = wv ? cl(wp*2)*wo : 0; $('web').style.transform=`translateY(${{(1-wp)*120 - (1-wo)*80}}px) scale(${{0.96+0.04*wp}})`;
  [['w1',MOCK_T],['w2',DOUBT_T],['w3',COURSE_T]].forEach(([id,t0])=>{{ const el=$(id), p=cl((t-t0)/0.4); el.style.opacity=cl(p*3); el.style.transform=`translateX(${{(1-backo(p))*-80}}px)`; }});
  $('mbar').style.width=(72*ease(cl((t-MOCK_T-0.3)/0.9)))+'%';
  document.querySelectorAll('.chip').forEach(e=>{{ const p=cl((t-CH_T[+e.dataset.k])/0.3); e.style.opacity=cl(p*3); e.style.transform=`scale(${{0.6+0.4*backo(p)}})`; }});
  // ---- app ----
  const av=t>=S_APP && t<S_CTA+0.3, ao=1-cl((t-S_CTA)/0.3), ap=ease(cl((t-S_APP-0.1)/0.55));
  $('ph').style.opacity = av ? cl(ap*2)*ao : 0; $('ph').style.transform=`translateY(${{(1-ap)*200}}px) rotate(${{-6*(1-ap)}}deg)`;
  let act=-1; APP_T.forEach((a,k)=>{{ if(t>=a) act=k; }});
  document.querySelectorAll('.lyr').forEach(e=>{{ const k=+e.dataset.k, tin=APP_T[k], tout=k<3?APP_T[k+1]:1e9; const show=(k===0 && t<APP_T[0]) || (t>=tin && t<tout+0.25);
    e.style.opacity = show ? (k===0 && t<APP_T[0] ? 1 : cl((t-tin)/0.25)) : 0; const pn=e.querySelector('.pan'); if(pn) pn.style.transform=`translateY(${{-Math.max(0,t-Math.max(tin,S_APP))*14}}px)`; }});
  document.querySelectorAll('.ar').forEach(e=>{{ const k=+e.dataset.k, p=cl((t-APP_T[k])/0.4), cur=(k===act);
    e.style.opacity = av ? cl(p*3)*ao : 0; e.style.transform=`translateX(${{(1-ease(p))*-60}}px) scale(${{cur?1.04:1}})`; e.style.transformOrigin='right center';
    e.style.boxShadow = cur ? 'inset 0 0 0 2.5px #F5D77A, 0 0 40px rgba(245,215,122,.35)' : 'inset 0 0 0 1px rgba(233,196,106,.35)'; }});
  const fr=$('free'), fp=cl((t-FREE_T)/0.3); fr.style.opacity = av ? cl(fp*3)*ao : 0; fr.style.transform=`rotate(-8deg) scale(${{2.2-1.2*ease(fp)}})`;
  // ---- CTA ----
  const cv=t>=S_CTA && t<FOL_T+0.3;
  const cb=$('cbox'), cp=pop(cb,S_CTA+0.1,cv,0.4); cb.style.transform=`translateY(${{(1-ease(cp))*60}}px)`;
  const word='PROMO', tp=cl((t-PROMO_T)/0.5); $('ctxt').textContent=word.slice(0,Math.round(tp*word.length));
  $('ccar').style.opacity=(Math.floor(t*2.5)%2===0||(t>PROMO_T&&t<PROMO_T+0.5))?1:0;
  const dm=$('dm'), dp=pop(dm,DM_T,cv,0.4); dm.style.transform=`translateY(${{(1-backo(dp))*80}}px)`;
  const lk=$('lock'), lp=pop(lk,RUP_T,cv,0.45); lk.style.transform=`scale(${{0.7+0.3*backo(lp)}})`; lk.style.transformOrigin='left center';
  lk.querySelector('.big').style.backgroundPosition=`${{100-((t*45)%220)}}% 0`;
  const en=$('ends'), ep=pop(en,ENDS_T,cv,0.3); en.style.transform=`scale(${{(1.8-0.8*ease(ep))*(1+0.03*Math.sin(t*6))}})`; en.style.transformOrigin='left center';
  // ---- headings ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- follow ----
  $('fol').style.opacity = ease(cl((t-FOL_T)/0.3));
  const fb=$('fbtn'), fbp=cl((t-FOL_T-0.45)/0.4); fb.style.opacity=cl(fbp*3); fb.style.transform=`scale(${{0.6+0.4*backo(fbp)}})`;
  const on=t>=FBT+0.75; $('fl1').style.display=on?'none':'flex'; $('fl2').style.display=on?'flex':'none';
  fb.style.background = on ? '#3B82F6' : '#FFC83D'; fb.style.color = on ? '#fff' : '#121326';
  const ft=$('ftap'), ftp=(t-FBT-0.6)/0.6; ft.style.opacity=(ftp<0||ftp>1)?0:1-ftp; ft.style.transform=`scale(${{0.6+1.6*ease(cl(ftp))}})`;
  document.querySelectorAll('#fol .fa').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.4)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  document.querySelectorAll('#fol .fr').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.5)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*260}}px) rotate(${{el.dataset.r}}deg)`; }});
  const sbx=$('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sbx.style.display='block'; sbx.textContent=s[2]; }} else sbx.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_rupee.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "rupee"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["wipe", STRK_T], ["hit", COIN_T], ["chime", COIN_T + 0.5]] + [["tick", e] for e in EX_T] + [["stamp", ONLY_T], ["wipe", S_WEB], ["stamp", MOCK_T], ["stamp", DOUBT_T], ["stamp", COURSE_T]] + [["tick", c] for c in CH_T]
          + [["wipe", S_APP], ["stamp", FREE_T]] + [["tick", a] for a in APP_T]
          + [["wipe", S_CTA], ["tick", PROMO_T], ["chime", DM_T], ["stamp", RUP_T], ["hit", ENDS_T], ["wordmark", FOL_T], ["chime", FBT + 0.75]])
    json.dump(ev, open(os.path.join(KIT, "out", "rupee_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_rupee as A; A.make_audio('../out/rupee/mix.wav')\" > /dev/null"], check=True)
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
