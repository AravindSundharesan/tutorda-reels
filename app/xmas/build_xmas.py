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
FLIP_T = tw(0, "first") - 0.05
MAIN_T = tw(0, "jee") - 0.05
TL = [C[1] + 0.05, C[1] + 0.35, tw(1, "twentieth") - 0.05]
DAYS_T = tw(1, "twenty") - 0.05
OPEN_T = tw(2, "unwrap") - 0.05
FEAT_T = [tw(3, "ai") - 0.1, tw(3, "quick") - 0.1, tw(3, "dayzi") - 0.1]
FREE1, FREE2 = tw(4, "free", 0) - 0.08, tw(4, "free", 1) - 0.08
WEEK_T = tw(4, "first") - 0.05
CMT_T = tw(5, "comment") - 0.1

HD = [  # start, end, kicker, line 1, line 2
    (S_TL, S_GIFT, "JEE MAIN 2027 &middot; SESSION 1", "Just 20 days", "into 2027."),
    (S_GIFT, S_FEAT, "THIS CHRISTMAS", "Unwrap a", "head start."),
    (S_FEAT, S_OFF, "TUTORDA&rsquo;S NEW APP", "Start", "today."),
    (S_OFF, QR_T, "THE OFFER", "Start for", "free."),
]
DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM"), (r"comment link", "comment LINK"), (r"twenty days", "20 days"), (r"the twentieth", "the 20th")]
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
#clock{{position:absolute;left:96px;top:760px;width:756px;display:flex;justify-content:center;gap:22px;z-index:19}}
.dg{{position:relative;width:150px;height:200px;perspective:600px}}
.dg .f{{position:absolute;inset:0;border-radius:22px;background:linear-gradient(#1D2150 50%,#161A42 50%);display:flex;align-items:center;justify-content:center;font-weight:800;font-size:150px;color:#fff;box-shadow:0 20px 40px rgba(0,0,0,.5),inset 0 0 0 2px rgba(255,255,255,.08)}}
.dg .f:after{{content:"";position:absolute;left:0;right:0;top:50%;height:3px;background:#060818}}
.dg .n{{color:#FFC83D}}
#cal{{position:absolute;left:300px;top:1010px;width:340px;height:330px;border-radius:36px;background:#fff;color:#121326;text-align:center;overflow:hidden;z-index:22;box-shadow:0 40px 80px rgba(0,0,0,.6);opacity:0}}
#cal .m{{background:#E5484D;color:#fff;font-weight:800;font-size:44px;letter-spacing:6px;padding:14px 0}}
#cal .d{{font-weight:800;font-size:150px;line-height:1.05;letter-spacing:-6px}} #cal .s{{font-weight:800;font-size:32px;letter-spacing:3px;color:#E5484D}}
/* timeline */
#tl{{position:absolute;left:96px;top:820px;width:756px;height:520px;z-index:18;opacity:0}}
#tl .bar{{position:absolute;left:40px;right:40px;top:200px;height:12px;border-radius:6px;background:rgba(255,255,255,.12)}}
#tl .bar i{{position:absolute;left:0;top:0;bottom:0;border-radius:6px;background:linear-gradient(90deg,#2DD4BF,#FFC83D 60%,#E5484D)}}
.nd{{position:absolute;top:150px;width:220px;margin-left:-110px;text-align:center;opacity:0}}
.nd .dot{{width:60px;height:60px;border-radius:50%;margin:20px auto 0;border:6px solid #060818;box-shadow:0 0 0 4px currentColor}}
.nd b{{display:block;font-weight:800;font-size:46px;margin-top:22px}} .nd span{{display:block;font-weight:700;font-size:28px;color:#C9CBE0;margin-top:2px}}
#brk{{position:absolute;top:330px;height:120px;border:5px solid #FFC83D;border-top:none;border-radius:0 0 24px 24px;opacity:0}}
#brk b{{position:absolute;left:50%;top:70px;transform:translateX(-50%);background:#FFC83D;color:#121326;font-weight:800;font-size:46px;padding:6px 24px;border-radius:18px;white-space:nowrap}}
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
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(229,72,77,.22),rgba(229,72,77,0))"></div>
<div id="lights"><i data-k="0" style="left:40px;top:20px"></i><i data-k="1" style="left:110px;top:34px"></i><i data-k="2" style="left:180px;top:37px"></i><i data-k="3" style="left:250px;top:27px"></i><i data-k="4" style="left:320px;top:13px"></i><i data-k="5" style="left:390px;top:3px"></i><i data-k="6" style="left:460px;top:7px"></i><i data-k="7" style="left:530px;top:20px"></i><i data-k="8" style="left:600px;top:34px"></i><i data-k="9" style="left:670px;top:37px"></i><i data-k="10" style="left:740px;top:27px"></i><i data-k="11" style="left:810px;top:12px"></i><i data-k="12" style="left:880px;top:3px"></i><i data-k="13" style="left:950px;top:7px"></i><i data-k="14" style="left:1020px;top:20px"></i></div>
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="kick0">JEE MAIN 2027 &middot; SESSION 1</div>
<div id="lk0"><div class="m a"><span>Don&rsquo;t wait for</span></div><div class="m b"><span>Jan 1.</span></div></div>
<div id="clock"><div class="dg"><div class="f">2</div></div><div class="dg"><div class="f">0</div></div><div class="dg"><div class="f">2</div></div><div class="dg" id="dlast"><div class="f" id="d6">6</div><div class="f n" id="d7">7</div></div></div>
<div id="cal"><div class="m">JAN</div><div class="d">20</div><div class="s">JEE MAIN STARTS</div></div>
<div id="tl"><div class="bar"><i id="tlf"></i></div>
 <div class="nd" style="left:70px;color:#2DD4BF"><div class="dot" style="background:#2DD4BF"></div><b>25 Dec</b><span>Christmas</span></div>
 <div class="nd" style="left:300px;color:#FFC83D"><div class="dot" style="background:#FFC83D"></div><b>1 Jan</b><span>New Year</span></div>
 <div class="nd" style="left:676px;color:#E5484D"><div class="dot" style="background:#E5484D"></div><b>20 Jan</b><span>JEE Main</span></div>
 <div id="brk" style="left:300px;width:376px"><b>20 days</b></div></div>
{heads_html}
<div id="gift"><div id="rays"></div><div id="box"></div><div id="lid"><div id="bow"><i></i><i></i></div></div><div id="gtag">To: JEE 2027</div></div>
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
const SUBS={json.dumps(SUBS)}, S_TL={S_TL}, S_GIFT={S_GIFT}, S_FEAT={S_FEAT}, S_OFF={S_OFF}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={FBT}, FLIP_T={FLIP_T}, MAIN_T={MAIN_T},
  TL={json.dumps(TL)}, DAYS_T={DAYS_T}, OPEN_T={OPEN_T}, FEAT_T={json.dumps(FEAT_T)}, FREE1={FREE1}, FREE2={FREE2}, WEEK_T={WEEK_T}, CMT_T={CMT_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.6,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
const $=id=>document.getElementById(id);
const LC=['#E5484D','#FFC83D','#2DD4BF','#8DAAFF'];
function render(t){{
  $('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  $('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  let fl=0; for(const k of [FLIP_T, MAIN_T, OPEN_T, S_FEAT, S_OFF]) if(t>=k) fl=Math.max(fl,(k===OPEN_T?0.75:0.3)*(1-cl((t-k)/0.22)));
  $('flash').style.opacity=fl;
  // snow + string lights
  document.querySelectorAll('.fl').forEach(e=>{{ const x=+e.dataset.x, y=+e.dataset.y, v=+e.dataset.v, p=+e.dataset.p;
    const yy=((y+v*t)%2000)-40, xx=x+28*Math.sin(t*0.8+p); e.style.transform=`translate(${{xx}}px,${{yy}}px)`; }});
  document.querySelectorAll('#lights i').forEach(e=>{{ const k=+e.dataset.k, on=(Math.floor(t*3)+k)%4; e.style.background=LC[on]; e.style.boxShadow=`0 0 22px ${{LC[on]}}`; e.style.opacity = t<FOL_T?1:0; }});
  // ---- hook ----
  const hk = t<S_TL+0.3, ho = 1-cl((t-S_TL)/0.25);
  ['kick0','lk0','clock'].forEach(id=>{{ $(id).style.display=hk?'block':'none'; $(id).style.opacity=ho; }}); $('clock').style.display=hk?'flex':'none';
  $('lk0').querySelectorAll('.m span').forEach((sp,j)=>{{ const p=j===0?1:1; sp.style.transform=`translateY(${{-105*io(cl((t-S_TL+0.1)/0.25))}}%)`; }});
  const b=$('lk0').querySelector('.b span'); b.style.transform += ` scale(${{1+0.03*Math.max(0,Math.sin(t*5))}})`; b.style.transformOrigin='left 60%';
  const flp=cl((t-FLIP_T)/0.45), d6=$('d6'), d7=$('d7');
  d6.style.transform=`rotateX(${{-90*io(cl(flp*2))}}deg)`; d6.style.opacity = flp<0.5?1:0; d6.style.transformOrigin='50% 50%';
  d7.style.transform=`rotateX(${{90-90*io(cl(flp*2-1))}}deg)`; d7.style.opacity = flp>=0.5?1:0;
  $('dlast').style.transform=`scale(${{1+0.12*(1-ease(cl((t-FLIP_T-0.45)/0.35)))*(t>=FLIP_T+0.45?1:0)}})`;
  const cp=cl((t-MAIN_T)/0.4), ca=$('cal'); ca.style.opacity = t<S_TL+0.3 ? cl(cp*3)*ho : 0;
  ca.style.transform=`scale(${{2.1-1.1*ease(cp)}}) rotate(${{12-18*ease(cp)}}deg)`;
  // ---- timeline: 25 Dec, 1 Jan, 20 Jan ----
  const tlv = t>=S_TL && t<S_GIFT+0.2; $('tl').style.opacity = tlv ? cl((t-S_TL)/0.25)*(1-cl((t-S_GIFT+0.1)/0.25)) : 0;
  document.querySelectorAll('.nd').forEach((e,k)=>{{ const p=cl((t-TL[k])/0.4); e.style.opacity=cl(p*3); e.style.transform=`translateY(${{(1-backo(p))*60}}px)`; }});
  $('tlf').style.width = `${{100*io(cl((t-TL[0])/(TL[2]-TL[0]+0.3)))}}%`;
  const bp=cl((t-DAYS_T)/0.35), bk=$('brk'); bk.style.opacity=cl(bp*3); bk.querySelector('b').style.transform=`translateX(-50%) scale(${{2-1*ease(bp)}})`;
  // ---- headings ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- gift: box lands, lid flies on "unwrap", phone rises ----
  const gv = t>=S_GIFT && t<S_FEAT+0.5; const g=$('gift'); g.style.opacity = gv ? cl((t-S_GIFT)/0.2) : 0;
  const land=cl((t-S_GIFT)/0.45); $('box').style.transform=`translateY(${{(1-backo(land))*-500 + (t>=S_FEAT? 700*io(cl((t-S_FEAT)/0.5)) : 0)}}px)`;
  const op=cl((t-OPEN_T)/0.6), lid=$('lid');
  lid.style.transform=`translate(${{(1-backo(land))*0 + 260*ease(op)}}px,${{(1-backo(land))*-500 - 820*ease(op)}}px) rotate(${{40*ease(op)}}deg)`; lid.style.opacity = 1-cl((op-0.6)/0.4);
  $('gtag').style.transform=`rotate(${{-12+3*Math.sin(t*3)}}deg) translateY(${{(1-backo(land))*-500 + (t>=S_FEAT? 700*io(cl((t-S_FEAT)/0.5)) : 0)}}px)`;
  $('rays').style.opacity = t>=OPEN_T ? cl((t-OPEN_T)/0.3)*(1-cl((t-S_FEAT)/0.4)) : 0; $('rays').style.transform=`rotate(${{t*25}}deg) scale(${{0.8+0.4*ease(op)}})`;
  // phone: rises out of the box, then slides left for the features
  const ph=$('phone'), rise=io(cl((t-OPEN_T-0.15)/0.7)), mv=io(cl((t-S_FEAT)/0.5));
  ph.style.opacity = (t>=OPEN_T+0.1 && t<S_OFF+0.3) ? 1-cl((t-S_OFF)/0.25) : 0;
  const py = 1300 - 700*rise, px = 340 - 230*mv, pyy = py + (580-600)*mv;
  ph.style.transform=`translate(${{px-340}}px,${{pyy-1300}}px) rotate(${{(1-rise)*-6 + mv*-3 + 1.5*Math.sin(t*0.8)*mv}}deg)`;
  ph.style.zIndex = rise<0.5 ? 13 : 16;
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
    ev = ([["stamp", MAIN_T], ["hit", FLIP_T], ["tick", TL[0]], ["tick", TL[1]], ["stamp", TL[2]], ["stamp", DAYS_T]]
          + [["wipe", S_GIFT], ["hit", OPEN_T], ["chime", OPEN_T + 0.25], ["wipe", S_FEAT]] + [["stamp", f] for f in FEAT_T]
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
