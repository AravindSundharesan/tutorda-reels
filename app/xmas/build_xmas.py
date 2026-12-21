"""TutorDA LMS Christmas + New Year promo (Aro, 21 Dec 2026: "generate promotion reel for Christmas and new year").
Hook (/ig-reel, Deadline formula, scored 94.8): "Don't wait for January first. JEE Main won't." JEE Main 2027 session 1
starts 20 Jan 2027 (NTA notice of 24 Oct 2026), twenty days into the new year. Snowfall, a 2026 -> 2027 flip,
a Dec 25 / Jan 1 / Jan 20 timeline, a gift box that opens on "unwrap" and lifts the phone out, three feature tiles
(AI Solver, Quick Quiz, Dayzi) with the matching real app screens, the free offer as gift tags, QR + comment LINK,
follow card with season's greetings. No invented discount: the offer is the app's standing one.
Usage: python3 build_xmas.py [draft] | python3 build_xmas.py preview t1 t2 ... [big]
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
NAME = "TutorDA_App_Christmas_NewYear_promo"


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!':").lower() == word.lower()]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# ---------- timeline (all from the spoken words) ----------
S_TL, S_GIFT, S_FEAT, S_OFF = (C[k] - 0.08 for k in (1, 2, 3, 4))
QR_T, FOL_T = C[5] - 0.08, C[6] - 0.08
FBT = C[6] + 0.05
STRIKE_T = tw(0, "wait") - 0.05
LATE_T = tw(0, "jee") - 0.05
FLIP0, FLIP1 = tw(1, "january") - 0.05, tw(1, "twentieth") + 0.1
DAYS_T = tw(1, "twenty") - 0.05
ALL_T = tw(1, "all") - 0.1
OPEN_T = tw(2, "head") - 0.1
SHAKE_T = C[2] + 0.15
FEAT_T = [tw(3, "ai") - 0.1, tw(3, "quick") - 0.1, tw(3, "dayzi") - 0.1]
FREE1, FREE2 = tw(4, "free", 0) - 0.08, tw(4, "free", 1) - 0.08
WEEK_T = tw(4, "first") - 0.05
CMT_T = tw(5, "comment") - 0.1

HD = [  # start, end, kicker, line 1, line 2
    (S_TL, S_GIFT, "JEE MAIN 2027 &middot; SESSION 1", "It starts", "20 Jan."),
    (S_GIFT, S_FEAT, "THIS CHRISTMAS", "Unwrap a", "head start."),
    (S_FEAT, S_OFF, "TUTORDA&rsquo;S NEW APP", "What&rsquo;s", "inside."),
    (S_OFF, QR_T, "THE OFFER", "Start for", "free."),
]
DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM"), (r"comment link", "comment LINK"), (r"January twentieth", "20 January"), (r"Twenty days", "20 days")]
clips = json.load(open(os.path.join(KIT, "topics", "xmas_promo", "clips.json")))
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
BOKEH = [(random.uniform(-100, 1000), random.uniform(300, 1700), random.uniform(120, 300), random.choice(["255,200,61", "229,72,77", "45,212,191", "232,100,27"]), random.uniform(0, 6.28)) for _ in range(12)]
bokeh_html = "".join(f'<i class="bk" data-x="{x:.0f}" data-y="{y:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;background:radial-gradient(circle,rgba({c},.22),rgba({c},0) 70%)"></i>' for x, y, s, c, p in BOKEH)
spark_html = "".join(f'<u class="sk" style="--a:{a}deg;--d:{d}px;background:{c}"></u>' for a, d, c in [(i * 15 + random.uniform(-5, 5), random.uniform(260, 460), random.choice(["#FFC83D", "#FFE08A", "#fff", "#E5484D"])) for i in range(24)])
snow_html = "".join(f'<i class="fl" data-x="{x:.0f}" data-y="{y:.0f}" data-v="{v:.0f}" data-p="{p:.2f}" style="width:{s:.0f}px;height:{s:.0f}px;opacity:{0.35 + s / 32:.2f}"></i>' for x, y, s, v, p in SNOW)
heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick"><span>{kk}</span></div><div class="l"><span>{a}</span></div><div class="l y"><span>{b}</span></div></div>'
    for (a0, e0, kk, a, b) in HD)
TILES = [("AI Solver", "every step, any doubt", "#6366F1", "#8B5CF6", '<path d="M4 6h16M4 12h10M4 18h7"/><circle cx="18" cy="16" r="3"/><path d="M20.2 18.2 22 20"/>'),
         ("Quick Quiz", "10-second questions", "#F59E0B", "#E8641B", '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l2.5 2.5M9 2h6"/>'),
         ("Dayzi", "plans your study day", "#10B981", "#0D9488", '<rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4M8 15h3"/>')]
tiles_html = "".join(f'<div class="tile" data-k="{k}" style="top:{700 + 200 * k}px"><div class="gi" style="background:linear-gradient(145deg,{c1},{c2})"><svg viewBox="0 0 24 24">{ic}</svg></div><div><b>{t_}</b><span>{s_}</span></div></div>'
                     for k, (t_, s_, c1, c2, ic) in enumerate(TILES))

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:#060818;color:#fff;position:relative}}
.spot{{position:absolute;border-radius:50%;pointer-events:none}}
.wm{{position:absolute;left:70px;top:226px;font-weight:800;font-size:46px;z-index:30}} .wm b{{color:#8DAAFF}} .wm i{{font-style:normal;color:#E8641B}}
#snow{{position:absolute;inset:0;z-index:35;pointer-events:none}} .fl{{position:absolute;left:0;top:0;border-radius:50%;background:radial-gradient(circle,#fff 30%,rgba(255,255,255,0) 72%)}}
#lights{{position:absolute;left:0;top:150px;width:1080px;height:80px;z-index:2}}
#lights i{{position:absolute;top:0;width:18px;height:26px;border-radius:50% 50% 45% 45%;}}
/* hook */
#kick0,.hd .kick span{{display:inline-block;font-weight:800;font-size:26px;letter-spacing:4px;color:#FFC83D;white-space:nowrap;background:rgba(255,200,61,.12);border:2px solid rgba(255,200,61,.6);border-radius:26px;padding:6px 18px}}
#kick0{{position:absolute;left:70px;top:296px;z-index:21}}
#lk0{{position:absolute;left:70px;top:360px;width:800px;z-index:20}}
#lk0 .m{{overflow:hidden}} #lk0 .m span{{display:block;font-weight:800;white-space:nowrap}}
#lk0 .a span{{font-size:104px;letter-spacing:-4px;line-height:1.08}} #lk0 .b span{{font-size:200px;letter-spacing:-9px;line-height:.98;color:#FFC83D}}
#bokeh{{position:absolute;inset:0;z-index:1}} .bk{{position:absolute;left:0;top:0;border-radius:50%}}
#note{{position:absolute;left:170px;top:730px;width:600px;height:420px;z-index:18;background:#FFF8E7;border-radius:14px;padding:46px 44px;color:#1B1D33;box-shadow:0 40px 80px rgba(0,0,0,.6);transform:rotate(-3deg)}}
#note .tp{{position:absolute;top:-22px;width:150px;height:44px;background:rgba(255,236,170,.85);box-shadow:0 2px 6px rgba(0,0,0,.15)}}
#note .lb{{font-weight:800;font-size:28px;letter-spacing:4px;color:#E5484D}}
#note .t1{{font-weight:800;font-size:76px;letter-spacing:-2px;line-height:1.1;margin-top:18px}}
#note .t2{{position:relative;display:inline-block;font-weight:700;font-size:66px;letter-spacing:-1px;line-height:1.1;color:#3A3D5C;margin-top:6px}}
#note .t2 i{{position:absolute;left:-10px;right:-10px;top:52%;height:12px;border-radius:6px;background:#E5484D;transform-origin:left center;transform:scaleX(0) rotate(-3deg)}}
#late{{position:absolute;left:250px;top:1040px;z-index:19;font-weight:800;font-size:96px;letter-spacing:4px;color:#E5484D;border:10px solid #E5484D;border-radius:24px;padding:0 30px;opacity:0;background:rgba(255,248,231,.85)}}
#tear{{position:absolute;left:300px;top:740px;width:420px;height:470px;z-index:18;opacity:0;perspective:900px}}
#tear .pg,#fly{{position:absolute;left:0;top:0;width:420px;height:450px;border-radius:30px;background:#fff;color:#121326;text-align:center;overflow:hidden;box-shadow:0 30px 70px rgba(0,0,0,.55)}}
#tear .stk{{position:absolute;left:10px;right:10px;top:16px;height:450px;border-radius:30px;background:#E8E3D6}}
.pg .m,#fly .m{{background:#3B4BA8;color:#fff;font-weight:800;font-size:44px;letter-spacing:6px;padding:16px 0}}
.pg .d,#fly .d{{font-weight:800;font-size:230px;line-height:1.1;letter-spacing:-10px;font-variant-numeric:tabular-nums}}
.pg .s{{font-weight:800;font-size:30px;letter-spacing:3px;color:#8A8FB0}}
#fly{{transform-origin:50% 0;z-index:3}}
#days{{position:absolute;left:250px;top:1260px;width:420px;text-align:center;z-index:20;font-weight:800;font-size:40px;color:#FFC83D;border:3px solid rgba(255,200,61,.7);background:rgba(255,200,61,.12);border-radius:20px;padding:8px 0;opacity:0}}
#allb{{position:absolute;left:150px;top:1250px;width:620px;text-align:center;z-index:20;font-weight:800;font-size:54px;color:#121326;background:#FFC83D;border-radius:22px;padding:10px 0;opacity:0;box-shadow:0 20px 50px rgba(255,200,61,.35)}}
.sk{{position:absolute;left:540px;top:1060px;width:16px;height:16px;margin:-8px;border-radius:50%;z-index:17;opacity:0}}
/* headings for later scenes */
.hd{{position:absolute;left:70px;top:296px;width:800px;z-index:20}}
.hd .kick{{overflow:hidden;height:58px}}
.hd .l{{overflow:hidden;height:122px}} .hd .l span{{display:block;font-weight:800;font-size:112px;line-height:1.06;letter-spacing:-5px;white-space:nowrap}}
.hd .y span{{color:#FFC83D}}
/* gift */
#gift{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:12;opacity:0}}
#rays{{position:absolute;left:240px;top:620px;width:600px;height:600px;border-radius:50%;background:repeating-conic-gradient(rgba(255,200,61,.28) 0 8deg,rgba(255,200,61,0) 8deg 22deg);-webkit-mask-image:radial-gradient(circle,#000 25%,transparent 70%);opacity:0}}
#box{{position:absolute;left:300px;top:1060px;width:480px;height:380px;border-radius:24px;background:linear-gradient(160deg,#E5484D,#B91C3C);box-shadow:0 40px 90px rgba(0,0,0,.6);z-index:15}}
#box:before{{content:"";position:absolute;left:210px;top:0;width:60px;height:100%;background:linear-gradient(90deg,#E0A800,#FFD966,#E0A800)}}
#box:after{{content:"";position:absolute;left:0;right:0;top:150px;height:56px;background:linear-gradient(#E0A800,#FFD966,#E0A800);opacity:1}}
#lid{{position:absolute;left:276px;top:960px;width:528px;height:120px;border-radius:24px;background:linear-gradient(160deg,#F05A5F,#C81E3A);box-shadow:0 20px 40px rgba(0,0,0,.45);z-index:16}}
#lid:before{{content:"";position:absolute;left:234px;top:0;width:60px;height:100%;background:linear-gradient(90deg,#E0A800,#FFD966,#E0A800)}}
#bow{{position:absolute;left:174px;top:-86px;width:180px;height:100px}}
#bow i{{position:absolute;top:10px;width:96px;height:80px;border:18px solid #FFC83D;border-radius:50% 50% 50% 50%}} #bow i:first-child{{left:-6px;transform:rotate(-18deg)}} #bow i:last-child{{right:-6px;transform:rotate(18deg)}}
#gtag{{position:absolute;left:120px;top:1120px;z-index:17;background:#fff;color:#121326;font-weight:800;font-size:30px;padding:10px 20px 10px 34px;border-radius:12px;transform:rotate(-12deg);box-shadow:0 14px 30px rgba(0,0,0,.4)}}
#gtag:before{{content:"";position:absolute;left:12px;top:50%;width:12px;height:12px;margin-top:-6px;border-radius:50%;background:#060818}}
/* phone */
#phone{{position:absolute;left:340px;top:1300px;width:{PW}px;height:{PH}px;border-radius:60px;background:#0B0C14;padding:11px;z-index:13;box-shadow:0 70px 140px rgba(0,0,0,.85),0 0 0 3px rgba(255,255,255,.10),0 0 120px rgba(255,200,61,.25);opacity:0}}
#scr{{position:relative;width:100%;height:100%;border-radius:49px;overflow:hidden;background:#000}}
#scr .isl{{position:absolute;left:50%;top:12px;width:104px;height:30px;margin-left:-52px;border-radius:16px;background:#000;z-index:5}}
.ly{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top;opacity:0}}
/* feature tiles */
.tile{{position:absolute;left:462px;width:390px;height:170px;z-index:17;display:flex;align-items:center;gap:16px;padding:0 18px;border-radius:30px;background:linear-gradient(160deg,#20245A,#131531);border:3px solid rgba(255,200,61,.55);box-shadow:0 30px 60px rgba(0,0,0,.55);opacity:0}}
.gi{{width:72px;height:72px;border-radius:22px;flex:none;display:flex;align-items:center;justify-content:center}}
.gi svg{{width:44px;height:44px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round}}
.tile b{{display:block;font-weight:800;font-size:40px;line-height:1.1;white-space:nowrap}} .tile span{{display:block;font-weight:600;font-size:23px;color:#C9CBE0;white-space:nowrap;margin-top:4px}}
/* offer */
.fr2{{position:absolute;left:110px;width:740px;height:176px;z-index:12;display:flex;align-items:center;gap:24px;padding:0 28px;border-radius:34px;background:linear-gradient(160deg,#1F2352,#131531);border:3px solid rgba(45,212,191,.45);box-shadow:0 30px 70px rgba(0,0,0,.55);opacity:0}}
.fr2 .gi{{width:104px;height:104px}} .fr2 .gt b{{display:block;font-weight:800;font-size:48px;white-space:nowrap}} .fr2 .gt p{{font-weight:600;font-size:28px;color:#C9CBE0;white-space:nowrap}}
.fr2 .pill{{margin-left:auto;font-weight:800;font-size:46px;color:#04211E;background:#2DD4BF;border-radius:22px;padding:8px 22px;letter-spacing:2px;box-shadow:0 0 40px rgba(45,212,191,.45)}}
#lcrop{{position:absolute;left:110px;top:1100px;z-index:11;opacity:0}}
.cin{{border-radius:26px;overflow:hidden;box-shadow:0 40px 80px rgba(0,0,0,.6),0 0 0 3px rgba(141,170,255,.35)}}
#sub{{z-index:60;position:absolute;left:461px;top:1590px;transform:translate(-50%,-50%);max-width:800px;background:#fff;color:#121326;font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:22px;text-align:center;white-space:nowrap;display:none;box-shadow:0 12px 30px rgba(0,0,0,.4)}}
#flash{{position:absolute;inset:0;z-index:50;background:#fff;opacity:0;pointer-events:none}}
.end{{position:absolute;inset:0;background:#04050C;opacity:0;z-index:40}}
.end .h{{position:absolute;left:70px;width:782px;text-align:center;font-weight:800}}
.qr{{position:absolute;left:291px;top:930px;width:340px;height:340px;background:#fff;border-radius:28px;padding:18px;box-shadow:0 0 0 10px rgba(255,200,61,.25)}}
.qr img{{width:100%;height:100%;display:block;image-rendering:pixelated}}
.srch{{position:absolute;left:111px;width:700px;top:760px;height:110px;border-radius:55px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 40px;font-weight:700;font-size:46px;color:#121326}}
.fbtn{{position:absolute;left:206px;width:510px;top:830px;height:120px;border-radius:60px;background:#FFC83D;color:#121326;font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:16px}}
.mph{{position:absolute;width:220px;height:470px;border-radius:30px;background:#090A14;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.6);opacity:0}}
.mph img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px;display:block}}
.tapr{{position:absolute;left:461px;top:890px;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid #FFC83D;background:rgba(255,200,61,.35);opacity:0;z-index:45}}
</style></head><body>
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(79,70,229,.5),rgba(79,70,229,0))"></div>
<div id="bokeh">{bokeh_html}</div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(229,72,77,.22),rgba(229,72,77,0))"></div>
<div id="lights"><i data-k="0" style="left:40px;top:20px"></i><i data-k="1" style="left:110px;top:34px"></i><i data-k="2" style="left:180px;top:37px"></i><i data-k="3" style="left:250px;top:27px"></i><i data-k="4" style="left:320px;top:13px"></i><i data-k="5" style="left:390px;top:3px"></i><i data-k="6" style="left:460px;top:7px"></i><i data-k="7" style="left:530px;top:20px"></i><i data-k="8" style="left:600px;top:34px"></i><i data-k="9" style="left:670px;top:37px"></i><i data-k="10" style="left:740px;top:27px"></i><i data-k="11" style="left:810px;top:12px"></i><i data-k="12" style="left:880px;top:3px"></i><i data-k="13" style="left:950px;top:7px"></i><i data-k="14" style="left:1020px;top:20px"></i></div>
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="kick0">JEE MAIN 2027 &middot; SESSION 1</div>
<div id="lk0"><div class="m a"><span>Don&rsquo;t wait for</span></div><div class="m b"><span>Jan 1.</span></div></div>
<div id="note"><i class="tp" style="left:70px;transform:rotate(-6deg)"></i><i class="tp" style="right:70px;transform:rotate(5deg)"></i>
 <div class="lb">MY NEW YEAR RESOLUTION</div><div class="t1">Start JEE prep</div><div class="t2">from 1 January<i id="strk"></i></div></div>
<div id="late">TOO LATE</div>
<div id="tear"><div class="stk"></div><div class="pg"><div class="m" id="tm">JANUARY</div><div class="d" id="tn">1</div><div class="s" id="ts">DAY 1 OF 2027</div></div><div id="fly"><div class="m">JANUARY</div><div class="d" id="fn">1</div></div></div>
<div id="allb">That&rsquo;s all you get.</div>
<div id="days">20 days into 2027</div>
{heads_html}
<div id="gift"><div id="rays"></div>{spark_html}<div id="box"></div><div id="lid"><div id="bow"><i></i><i></i></div></div><div id="gtag">To: JEE 2027</div></div>
<div id="phone"><div id="scr"><img class="ly" data-b="0" src="{shot('shot02.png')}"><img class="ly" data-b="1" src="{shot('shot01.png')}"><img class="ly" data-b="2" src="{shot('shot03.png')}"><img class="ly" data-b="3" src="{shot('shot05.png')}"><div class="isl"></div></div></div>
{tiles_html}
<div class="fr2" id="fr1" style="top:680px"><div class="gi" style="background:linear-gradient(145deg,#2DD4BF,#0D9488)"><svg viewBox="0 0 24 24"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/></svg></div><div class="gt"><b>Every lesson</b><p>in every course</p></div><div class="pill">FREE</div></div>
<div class="fr2" id="fr2" style="top:880px"><div class="gi" style="background:linear-gradient(145deg,#E5484D,#B91C3C)"><svg viewBox="0 0 24 24"><rect x="3" y="8" width="18" height="13" rx="2"/><path d="M3 12h18M12 8v13M12 8c-2-4-6-4-6-1.5S10 8 12 8zM12 8c2-4 6-4 6-1.5S14 8 12 8z"/></svg></div><div class="gt"><b>First week</b><p>of the subscription</p></div><div class="pill">FREE</div></div>
<div id="lcrop">{crop('shot02.png', 40, 799, 1000, 475, 740)}</div>
<div class="end" id="qrsc">
 <div class="spot" style="left:150px;top:700px;width:780px;height:780px;background:radial-gradient(closest-side,rgba(79,70,229,.5),rgba(79,70,229,0))"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:371px;top:330px;width:180px;height:180px;border-radius:42px;box-shadow:0 18px 44px rgba(0,0,0,.6)">
 <div class="h" style="top:560px;font-size:70px;letter-spacing:-1.5px">Get it on <span style="color:#FFC83D">Google Play</span></div>
 <div class="srch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span id="qtype"></span><span id="qcar" style="display:inline-block;width:4px;height:52px;background:#E8641B;margin-left:2px"></span></div>
 <div class="qr" id="qbox"><img src="{shot('qr_play.png')}"></div>
 <div class="h" style="top:1300px;font-size:38px;font-weight:600;color:#C9CBE0">Scan to download · Android</div>
 <div id="clink" style="position:absolute;left:96px;top:1372px;width:730px;height:80px;white-space:nowrap;border-radius:40px;background:#E8641B;color:#fff;display:flex;align-items:center;justify-content:center;gap:12px;font-weight:800;font-size:36px;box-shadow:0 14px 34px rgba(232,100,27,.45);opacity:0">Comment <b style="background:#fff;color:#E8641B;padding:2px 14px;border-radius:12px;margin:0 2px">LINK</b> &amp; we&rsquo;ll DM it to you</div>
</div>
<div class="end" id="fol">
 <div class="spot" style="left:-60px;top:160px;width:900px;height:900px;background:radial-gradient(closest-side,rgba(79,70,229,.55),rgba(79,70,229,0))"></div>
 <div class="spot" style="left:440px;top:980px;width:760px;height:760px;background:radial-gradient(closest-side,rgba(232,100,27,.35),rgba(232,100,27,0))"></div>
 <img class="fa" data-i="0.05" src="{shot('icon1.png')}" style="position:absolute;left:376px;top:255px;width:170px;height:170px;border-radius:40px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h fa" data-i="0.15" style="top:470px;font-size:132px;letter-spacing:-3px;line-height:1"><span style="color:#8DAAFF">Tutor</span><span style="color:#E8641B">DA</span></div>
 <div class="fa" data-i="0.3" style="position:absolute;left:311px;top:640px;width:300px;height:70px;border:3px solid rgba(255,255,255,.35);border-radius:35px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:38px;color:#fff">@tutorda_</div>
 <div class="h fa" data-i="0.4" style="top:740px;font-size:38px;font-weight:600;color:#C9CBE0">Merry Christmas &middot; Happy New Year 2027</div>
 <div class="fbtn" id="fbtn"><span id="fl1" style="display:flex;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</span><span id="fl2" style="display:none;align-items:center;gap:14px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Following</span></div>
 <div class="tapr" id="ftap"></div>
 <div class="mph fr" data-i="0.35" data-r="-9" style="left:96px;top:1030px"><img src="{shot('shot05.png')}"></div>
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1030px"><img src="{shot('shot08.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:990px;z-index:3"><img src="{shot('shot03.png')}"></div>
</div>
<div id="flash"></div>
<div id="snow">{snow_html}</div>
<div id="sub"></div>
<script>
const PH_={PH}, SUBS={json.dumps(SUBS)}, S_TL={S_TL}, S_GIFT={S_GIFT}, S_FEAT={S_FEAT}, S_OFF={S_OFF}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={FBT}, STRIKE_T={STRIKE_T}, LATE_T={LATE_T}, FLIP0={FLIP0}, FLIP1={FLIP1}, ALL_T={ALL_T}, SHAKE_T={SHAKE_T},
  DAYS_T={DAYS_T}, OPEN_T={OPEN_T}, FEAT_T={json.dumps(FEAT_T)}, FREE1={FREE1}, FREE2={FREE2}, WEEK_T={WEEK_T}, CMT_T={CMT_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.6,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
const $=id=>document.getElementById(id);
const LC=['#E5484D','#FFC83D','#2DD4BF','#8DAAFF'];
function render(t){{
  $('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  $('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  let fl=0; for(const k of [LATE_T, FLIP1, OPEN_T, S_FEAT, S_OFF]) if(t>=k) fl=Math.max(fl,(k===OPEN_T?0.75:0.3)*(1-cl((t-k)/0.22)));
  $('flash').style.opacity=fl;
  // snow + string lights
  document.querySelectorAll('.fl').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, v=+e.dataset.v, p=+e.dataset.p;
    const yy=((y+v*t)%2000)-40, xx=x+28*Math.sin(t*0.8+p); e.style.transform=`translate(${{xx}}px,${{yy}}px)`; }});
  document.querySelectorAll('#lights i').forEach(e=>{{ const k=+e.dataset.k, on=(Math.floor(t*3)+k)%4; e.style.background=LC[on]; e.style.boxShadow=`0 0 22px ${{LC[on]}}`; e.style.opacity = t<FOL_T?1:0; }});
  document.querySelectorAll('.bk').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, p=+e.dataset.p; e.style.transform=`translate(${{x+40*Math.sin(t*0.35+p)}}px,${{y+30*Math.cos(t*0.3+p)}}px)`; e.style.opacity = t<FOL_T?1:0; }});
  // ---- hook: the resolution note gets crossed out ----
  const hk = t<S_TL+0.3, ho = 1-cl((t-S_TL)/0.25);
  ['kick0','lk0'].forEach(id=>{{ $(id).style.display=hk?'block':'none'; $(id).style.opacity=ho; }});
  const b=$('lk0').querySelector('.b span'); b.style.transform = `scale(${{1+0.03*Math.max(0,Math.sin(t*5))}})`; b.style.transformOrigin='left 60%';
  const nt=$('note'), np=cl((t-S_TL)/0.4); nt.style.display = t<S_TL+0.5?'block':'none';
  nt.style.transform=`translate(${{-700*io(np)}}px,${{40*Math.sin(t*1.2)*0 }}px) rotate(${{-3-14*io(np)}}deg) scale(${{1+0.015*Math.sin(t*2)}})`;
  $('strk').style.transform=`scaleX(${{ease(cl((t-STRIKE_T)/0.45))}}) rotate(-3deg)`;
  const lp=cl((t-LATE_T)/0.3), lt=$('late'); lt.style.opacity = t<S_TL+0.4 ? cl(lp*3)*(1-cl((t-S_TL)/0.15)) : 0; lt.style.transform=`rotate(-12deg) scale(${{2.4-1.4*ease(lp)}})`;
  // ---- tear-off calendar: 1 Jan -> 20 Jan ----
  const tv = t>=S_TL && t<S_GIFT+0.3; const te=$('tear'); te.style.opacity = tv ? cl((t-S_TL-0.1)/0.2)*(1-cl((t-S_GIFT+0.05)/0.25)) : 0;
  const tin=ease(cl((t-S_TL-0.1)/0.4)); te.style.transform=`translateY(${{(1-tin)*260}}px) scale(${{0.7+0.3*backo(cl((t-S_TL-0.1)/0.4))}}) rotate(${{(1-tin)*6}}deg)`;
  const fq=cl((t-FLIP0)/(FLIP1-FLIP0)), qn=t<FLIP0?1:Math.min(20,1+Math.floor(19*(fq<0.5?2*fq*fq:1-Math.pow(-2*fq+2,2)/2)+1e-6));
  $('tn').textContent=qn; $('ts').textContent = qn>=20 ? 'JEE MAIN STARTS' : `DAY ${{qn}} OF 2027`;
  const hit = qn>=20; $('tm').style.background = hit ? '#E5484D' : '#3B4BA8'; $('tn').style.color = hit ? '#E5484D' : '#121326'; $('ts').style.color = hit ? '#E5484D' : '#8A8FB0';
  // the page that just tore off flies away
  const fpN = qn-1, segLen=(FLIP1-FLIP0)/19; const since = t - (FLIP0 + 0);
  const fr = (t>=FLIP0 && qn>1) ? cl(((t-FLIP0) % Math.max(segLen*0.9,0.06))/Math.max(segLen*0.9,0.06)) : 1;
  $('fn').textContent = Math.max(1,fpN); const fl2=$('fly'); fl2.style.opacity = (t>=FLIP0 && t<FLIP1+0.25 && qn>1) ? 1-fr : 0;
  fl2.style.transform=`translate(${{260*fr}}px,${{-380*fr}}px) rotate(${{35*fr}}deg)`;
  te.style.transform += hit ? ` translateX(${{10*Math.sin((t-FLIP1)*55)*(1-cl((t-FLIP1)/0.4))}}px)` : '';
  const dy=$('days'), dp=cl((t-DAYS_T)/0.3); dy.style.opacity = (t>=DAYS_T && t<ALL_T+0.1) ? cl(dp*3)*(1-cl((t-ALL_T)/0.15)) : 0; dy.style.transform=`translateY(${{(1-backo(dp))*40}}px)`;
  const ab=$('allb'), ap=cl((t-ALL_T)/0.3); ab.style.opacity = (t>=ALL_T && t<S_GIFT+0.2) ? cl(ap*3)*(1-cl((t-S_GIFT)/0.2)) : 0; ab.style.transform=`scale(${{1.8-0.8*ease(ap)}}) rotate(${{-2*(1-ap)}}deg)`;
  // ---- headings ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- gift: box lands, lid flies on "unwrap", phone rises ----
  const gv = t>=S_GIFT && t<S_FEAT+0.5; const g=$('gift'); g.style.opacity = gv ? cl((t-S_GIFT)/0.2)*(1-cl((t-S_FEAT)/0.3)) : 0;
  const land=cl((t-S_GIFT)/0.45), shk=(t>=SHAKE_T && t<OPEN_T) ? 7*Math.sin(t*48)*cl((t-SHAKE_T)/0.3) : 0; $('box').style.transform=`translate(${{shk}}px,${{(1-backo(land))*-500 + (t>=S_FEAT? 700*io(cl((t-S_FEAT)/0.5)) : 0)}}px) rotate(${{shk*0.4}}deg)`;
  const op=cl((t-OPEN_T)/0.6), lid=$('lid');
  lid.style.transform=`translate(${{shk + 260*ease(op)}}px,${{(1-backo(land))*-500 - 820*ease(op)}}px) rotate(${{40*ease(op)}}deg)`; lid.style.opacity = 1-cl((op-0.6)/0.4);
  $('gtag').style.transform=`rotate(${{-12+3*Math.sin(t*3)}}deg) translateY(${{(1-backo(land))*-500 + (t>=S_FEAT? 700*io(cl((t-S_FEAT)/0.5)) : 0)}}px)`;
  $('rays').style.opacity = t>=OPEN_T ? cl((t-OPEN_T)/0.3)*(1-cl((t-S_FEAT)/0.4)) : 0; $('rays').style.transform=`rotate(${{t*25}}deg) scale(${{0.8+0.4*ease(op)}})`;
  document.querySelectorAll('.sk').forEach(e=>{{ const a=parseFloat(e.style.getPropertyValue('--a'))*Math.PI/180, d=parseFloat(e.style.getPropertyValue('--d')), q=cl((t-OPEN_T)/0.8);
    e.style.opacity = (t>=OPEN_T && q<1) ? 1-q*q : 0; e.style.transform=`translate(${{Math.cos(a)*d*ease(q)}}px,${{Math.sin(a)*d*ease(q) - 120*q + 260*q*q}}px) scale(${{1-0.5*q}})`; }});
  // phone: rises out of the box, then slides left for the features
  const ph=$('phone'), rise=io(cl((t-OPEN_T-0.15)/0.7)), mv=io(cl((t-S_FEAT)/0.5));
  ph.style.opacity = (t>=OPEN_T+0.1 && t<S_OFF+0.3) ? 1-cl((t-S_OFF)/0.25) : 0;
  const py = 1300 - 700*rise, px = 340 - 230*mv, pyy = py + (580-600)*mv;
  ph.style.transform=`translate(${{px-340}}px,${{pyy-1300}}px) rotate(${{(1-rise)*-6 + mv*-3 + 1.5*Math.sin(t*0.8)*mv}}deg)`;
  ph.style.zIndex = rise<0.9 ? 13 : 16;
  const clipB = (t<S_FEAT) ? Math.max(0, pyy + PH_ - 1078) : 0; ph.style.clipPath = clipB>0 ? `inset(0 0 ${{clipB}}px 0 round 60px)` : 'none';
  let sb=0; for(let k=0;k<3;k++) if(t>=FEAT_T[k]) sb=k+1;
  document.querySelectorAll('.ly').forEach(e=>{{ e.style.opacity = (+e.dataset.b===sb)?1:0; }});
  // feature tiles
  document.querySelectorAll('.tile').forEach(e=>{{ const k=+e.dataset.k, p=cl((t-FEAT_T[k])/0.45), on=t>=S_FEAT&&t<S_OFF;
    e.style.opacity = on ? cl(p*3)*(1-cl((t-S_OFF+0.15)/0.15)) : 0; e.style.transform=`translateX(${{(1-backo(p))*160}}px)`;
    e.style.borderColor = (sb===k+1) ? '#FFC83D' : 'rgba(255,200,61,.35)'; e.style.boxShadow = (sb===k+1) ? '0 30px 60px rgba(0,0,0,.55),0 0 40px rgba(255,200,61,.35)' : '0 30px 60px rgba(0,0,0,.55)'; }});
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
  fb.style.background = on ? '#0D9488' : '#FFC83D'; fb.style.color = on ? '#fff' : '#121326';
  const ft=$('ftap'), ftp=(t-FBT-0.6)/0.6; ft.style.opacity=(ftp<0||ftp>1)?0:1-ftp; ft.style.transform=`scale(${{0.6+1.6*ease(cl(ftp))}})`;
  document.querySelectorAll('#fol .fa').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.4)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  document.querySelectorAll('#fol .fr').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.5)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*260}}px) rotate(${{el.dataset.r}}deg)`; }});
  const sbx=$('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sbx.style.display='block'; sbx.textContent=s[2]; }} else sbx.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_xmas.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "xmas"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["wipe", STRIKE_T], ["stamp", LATE_T], ["wipe", S_TL]] + [["tick", FLIP0 + k * (FLIP1 - FLIP0) / 19] for k in range(0, 19, 2)] + [["hit", FLIP1], ["stamp", ALL_T]]
          + [["wipe", S_GIFT], ["tick", SHAKE_T], ["tick", SHAKE_T + 0.3], ["hit", OPEN_T], ["chime", OPEN_T + 0.25], ["wipe", S_FEAT]] + [["stamp", f] for f in FEAT_T]
          + [["wipe", S_OFF], ["stamp", FREE1], ["wipe", WEEK_T], ["stamp", FREE2], ["wipe", QR_T], ["stamp", CMT_T], ["wordmark", FOL_T], ["chime", FBT + 0.75]])
    json.dump(ev, open(os.path.join(KIT, "out", "xmas_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_xmas as A; A.make_audio('../out/xmas/mix.wav')\" > /dev/null"], check=True)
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
