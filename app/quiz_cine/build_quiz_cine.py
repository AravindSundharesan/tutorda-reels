"""TutorDA LMS "10-second challenge" promo (Aro, 13 Dec 2026: "one more reel but try with different variation").
A play-along game-show reel instead of the fear-first opening: the real Quick Quiz question from the app
(CP Rs 1333, +40%, -8%, profit %? options 28.9 / 28.8 / 29 / 28.7) on frame 0 with a real 10-second ring timer,
"Three. Two. One.", the reveal (B, 28.8%), the trick 40 - 8 - 40x8/100, "1333? You never needed it", then the app's
Game tab (Quick Quiz, Daily Challenge, Brain Teaser, Prime Pop, Number Blaster), free offer, QR, comment LINK, follow.
Maths checked in research/verify_shortcuts.py. No price, no invented numbers.
Usage: python3 build_quiz_cine.py [draft] | python3 build_quiz_cine.py preview t1 t2 ... [big]
"""
import os, sys, json, subprocess, re
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
KIT = os.path.abspath(os.path.join(HERE, "..", ".."))
PLAY = os.path.join(KIT, "app", "play")
FONTS = os.path.join(KIT, "app", "carousel", "fonts")
TM = json.load(open(os.path.join(HERE, "timing.json")))
C, DUR, W, OFF = TM["C"], TM["DUR"], TM["W"], TM["OFF"]
DRAFT = "draft" in sys.argv
FPS = 15 if DRAFT else 30
SCR = "/tmp/claude-0/-home-claude/e6c84629-6587-5520-9af9-68613b079764/scratchpad/app/"


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!':").lower() == word.lower()]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# clips: 0 ten seconds go, 1 the question, 2 three two one, 3 it's B, 4 the trick, 5 never needed 1333,
#        6 from Quick Quiz (app), 7 daily challenge / games, 8 free, 9 search + comment link, 10 follow
GO = tw(0, "go")                      # the 10-second ring starts on "Go"
T0 = GO + 10.0                        # time's up
REV = tw(3, "it's") - 0.04            # reveal
T4 = C[4] - 0.08
NUMS = [("n1", tw(1, "thirteen") - 0.05), ("n2", tw(1, "forty") - 0.05), ("n3", tw(1, "eight") - 0.05), ("n4", tw(1, "profit") - 0.05)]
TRK = [tw(4, "forty", 0) - 0.05, tw(4, "minus", 0) - 0.05, tw(4, "minus", 1) - 0.05, tw(4, "hundred") + 0.25]
STRIKE_T = tw(5, "thirteen") - 0.05
NEED_T = tw(5, "needed") - 0.05
STOP = C[6] - 0.08                    # the hook sucks into the phone
A = [STOP] + [C[k] - 0.08 for k in range(7, 9)]   # app beats 0..2
QR_T, FOL_T = C[9] - 0.08, C[10] - 0.08
BA = A + [QR_T]
P1, P2 = REV, T4

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (0, REV, "10-SECOND CHALLENGE", "Beat the", "clock.", "y"),
    (REV, T4, "ANSWER", "It&rsquo;s B.", "28.8%", "g"),
    (T4, STOP, "THE TRICK", "Don&rsquo;t just", "subtract.", "y"),
    (STOP, A[1], "QUICK QUIZ", "Straight from", "the app.", "y"),
    (A[1], A[2], "GAME TAB", "Play maths", "every day.", "y"),
    (A[2], QR_T, "FREE TO START", "First week", "free.", "y"),
]
CMT_T = tw(9, "comment") - 0.1

SCREEN = ["shot03.png", "shot05.png", "shot08.png"]
# pop-out cards: whole UI cards cut on their own edges. (beat, screenshot, crop x, y, w, h, card width, left, top, depth, delay or None)
POPS = [(0, "shot03.png", 44, 395, 992, 540, 600, 240, 40, 220, round(tw(6, "question") - 0.1 - A[0], 3)),   # the same question in Quick Quiz
        (0, "shot05.png", 40, 492, 1000, 250, 600, 230, 470, 170, round(tw(6, "quick") - 0.1 - A[0], 3)),     # Quick Quiz card
        (1, "shot05.png", 40, 767, 1000, 250, 600, 230, -10, 160, round(tw(7, "daily") - 0.12 - A[1], 3)),
        (1, "shot05.png", 40, 1318, 1000, 250, 600, 230, 170, 180, round(tw(7, "brain") - 0.12 - A[1], 3)),
        (1, "shot05.png", 476, 1742, 404, 368, 280, 560, 370, 200, round(tw(7, "games") - 0.12 - A[1], 3)),
        (1, "shot05.png", 42, 1742, 408, 368, 280, 250, 370, 220, round(tw(7, "prime") - 0.12 - A[1], 3))]
TAGS = [  # (beat, text, page left, page top, word it lands on)
    (0, "Same question, in the app", 150, 1420, ("6", "app")),
    (1, "Maths games", 520, 1440, ("7", "games")),
    (2, "Every lesson free", 420, 1300, ("8", "free")),
]
TAGS = [(b, txt, l, t, round(tw(int(c), w) - 0.1 - A[b], 3)) for b, txt, l, t, (c, w) in TAGS]
BADGE_T = tw(8, "week") - 0.1

DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM"), (r"thirteen thirty-three", "1333"), (r"\bforty percent", "40%"), (r"\beight percent", "8%"), (r"\bten seconds", "10 seconds"),
           (r"Twenty-eight point eight", "28.8"), (r"forty times eight by a hundred", "40 × 8 by 100"), (r"\bforty, minus eight", "40, minus 8")]
clips = json.load(open(os.path.join(KIT, "topics", "quiz_cine", "clips.json")))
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

PW = 400                                   # phone outer width
PH = round((PW - 20) * 2400 / 1080) + 20


def crop(img, x, y, w, h, cw):
    sc = cw / w
    return (f'<div class="cin" style="width:{cw}px;height:{h * sc:.0f}px"><div style="width:{1080 * sc:.0f}px;height:{2400 * sc:.0f}px;'
            f'background:url({shot(img)}) no-repeat;background-size:100% 100%;transform:translate({-x * sc:.0f}px,{-y * sc:.0f}px)"></div></div>')


heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick {c}"><span>{kk}</span></div><div class="l"><span>{a}</span></div><div class="l {c}"><span>{b}</span></div></div>'
    for (a0, e0, kk, a, b, c) in HD)
screens_html = "".join(f'<img class="ly" data-b="{k}" src="{shot(s)}">' for k, s in enumerate(SCREEN))
nd = dict(NUMS)
qc_html = ('<div id="hook"><div id="qc"><div class="hh"><span>&#9889; Quick Quiz · Moderate</span><b>Q 1</b></div>'
           f'<div class="qt">CP = Rs <span class="nm" id="n1" data-t="{nd["n1"]}">1333</span>. Marked up by <span class="nm" data-t="{nd["n2"]}">40%</span>, '
           f'then a discount of <span class="nm" data-t="{nd["n3"]}">8%</span> is given. Find <span class="nm" data-t="{nd["n4"]}">profit%</span>.</div>'
           f'<div id="need" data-t="{NEED_T}">Never needed it</div></div>'
           '<div id="opts">' + "".join(f'<div class="op" data-k="{k}"><b>{l}</b><span>{v}</span><i>{"&#10003;" if l == "B" else ""}</i></div>'
                                       for k, (l, v) in enumerate([("A", "28.9"), ("B", "28.8"), ("C", "29"), ("D", "28.7")])) + '</div>'
           '<div id="trk"><div class="r1"><span data-k="0">40</span><span data-k="1">&nbsp;&minus;&nbsp;8</span><span data-k="2">&nbsp;&minus;&nbsp;(40&times;8)/100</span></div>'
           '<div class="r2" data-k="3">=&nbsp;32&nbsp;&minus;&nbsp;3.2&nbsp;=&nbsp;<b>28.8%</b></div></div>'
           '<div id="ring"><svg width="190" height="190" viewBox="0 0 190 190"><circle cx="95" cy="95" r="80" fill="#0B0C1A" stroke="rgba(255,255,255,.12)" stroke-width="14"/>'
           '<circle id="rarc" cx="95" cy="95" r="80" fill="none" stroke="#FFC83D" stroke-width="14" stroke-linecap="round" transform="rotate(-90 95 95)" stroke-dasharray="502.65" stroke-dashoffset="0"/></svg>'
           '<div id="rnum">10</div><div id="rlab">SEC</div></div>'
           '<div id="tup">TIME&rsquo;S UP</div></div>')
tm_html = ""
pops_html = "".join(
    f'<div class="pop" data-b="{b}" data-z="{z}" data-k="{k}" data-dl="{-1 if dl is None else dl}" style="left:{l}px;top:{t}px">{crop(img, x, y, w, h, cw)}</div>'
    for k, (b, img, x, y, w, h, cw, l, t, z, dl) in enumerate(POPS))
tags_html = "".join(f'<div class="tag" data-b="{b}" data-d="{d}" style="left:{l}px;top:{t}px">{txt}</div>' for b, txt, l, t, d in TAGS)

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:#04050C;color:#fff;position:relative}}
.spot{{position:absolute;border-radius:50%;pointer-events:none}}
.wm{{position:absolute;left:70px;top:226px;font-weight:800;font-size:46px;z-index:5}} .wm b{{color:#8DAAFF}} .wm i{{font-style:normal;color:#E8641B}}
.hd{{position:absolute;left:70px;top:300px;width:800px;z-index:5}}
.hd .kick{{overflow:hidden;height:40px}} .hd .kick span{{display:block;font-weight:700;font-size:28px;letter-spacing:6px;color:#FFC83D}}
.hd .l{{overflow:hidden;height:112px}} .hd .l span{{display:block;font-weight:800;font-size:104px;line-height:1.06;letter-spacing:-4px;white-space:nowrap}}
.hd .y span{{color:#FFC83D}} .hd .g span{{color:#2DD4BF}} .hd .kick.g span{{color:#2DD4BF}} .hd .r span{{color:#FF6B5B}} .hd .kick.y span{{color:#FFC83D}} .hd .kick.r span{{color:#FF8A7E}}
#hook{{position:absolute;inset:0;z-index:4}}
#qc{{position:absolute;left:96px;top:600px;width:756px;background:#F6F1E7;color:#1B1D33;border-radius:28px;padding:24px 36px 30px;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#qc .hh{{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:28px;color:#6B6577;letter-spacing:.5px;padding-bottom:14px;border-bottom:3px solid #E3DACB}}
#qc .hh b{{font-weight:800;color:#1B1D33;font-size:28px}}
#qc .qt{{font-weight:600;font-size:48px;line-height:1.45;margin-top:16px}}
#qc .nm{{position:relative;display:inline-block;padding:0 6px;border-radius:10px;font-weight:800}}
#n1:after{{content:"";position:absolute;left:-4px;right:-4px;top:52%;height:7px;border-radius:4px;background:#E5484D;transform:scaleX(var(--s,0)) rotate(-6deg);transform-origin:left center}}
#need{{position:absolute;right:26px;top:-34px;padding:8px 20px;border:5px solid #E5484D;border-radius:14px;color:#E5484D;background:#F6F1E7;font-weight:800;font-size:36px;letter-spacing:1px;opacity:0;white-space:nowrap}}
#opts{{position:absolute;left:96px;top:990px;width:756px;display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.op{{height:118px;border-radius:24px;background:#151833;border:3px solid rgba(141,170,255,.35);display:flex;align-items:center;gap:22px;padding:0 26px;font-weight:800;font-size:58px;color:#fff;position:relative}}
.op b{{width:70px;height:70px;border-radius:50%;background:#2A2F6B;color:#C9D3FF;font-size:36px;display:flex;align-items:center;justify-content:center}}
.op span{{font-variant-numeric:tabular-nums}} .op i{{margin-left:auto;font-style:normal;font-size:56px;color:#fff;opacity:0}}
#trk{{position:absolute;left:96px;top:1262px;width:756px;padding:18px 30px;border-radius:24px;background:#0F1230;border:3px solid rgba(255,200,61,.8);font-weight:800;color:#fff;opacity:0;box-shadow:0 30px 70px rgba(0,0,0,.6)}}
#trk .r1{{font-size:58px;white-space:nowrap;line-height:1.15}} #trk .r1 span{{opacity:0}} #trk sup{{font-size:40px}} #trk sub{{font-size:40px}}
#trk .r2{{font-size:52px;color:#C9CBE0;opacity:0;white-space:nowrap;margin-top:4px}} #trk .r2 b{{color:#2DD4BF}}
#ring{{position:absolute;left:662px;top:300px;width:190px;height:190px}}
#rnum{{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:84px;color:#fff;padding-bottom:18px;font-variant-numeric:tabular-nums}}
#rlab{{position:absolute;left:0;right:0;top:122px;text-align:center;font-weight:700;font-size:22px;letter-spacing:4px;color:#C9CBE0}}
#tup{{position:absolute;left:96px;width:756px;top:1268px;text-align:center;font-weight:800;font-size:116px;letter-spacing:2px;color:#FF5B4F;opacity:0;text-shadow:0 10px 40px rgba(0,0,0,.8);z-index:8}}
#panic{{position:absolute;inset:0;z-index:1;background:radial-gradient(ellipse 80% 55% at 50% 72%,rgba(229,72,77,.42),rgba(229,72,77,0) 70%),radial-gradient(ellipse 120% 80% at 50% 50%,rgba(0,0,0,0) 55%,rgba(120,10,20,.45))}}
#flash{{position:absolute;inset:0;z-index:50;background:#fff;opacity:0;pointer-events:none}}
.scene{{position:absolute;left:0;top:590px;width:1080px;height:1000px;perspective:1700px;z-index:3;opacity:0}}
#rig{{position:absolute;inset:0;transform-style:preserve-3d}}
#phone{{position:absolute;left:150px;top:30px;width:{PW}px;height:{PH}px;border-radius:54px;background:#090A14;padding:10px;box-shadow:0 60px 120px rgba(0,0,0,.85),0 0 0 2px rgba(255,255,255,.08);transform-style:preserve-3d}}
#scr{{position:relative;width:100%;height:100%;border-radius:44px;overflow:hidden;background:#000}}
.ly{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top;opacity:0}}
.pop{{position:absolute;opacity:0}}
.cin{{border-radius:20px;overflow:hidden;box-shadow:0 40px 80px rgba(0,0,0,.75),0 0 0 3px rgba(255,200,61,.95)}}
.tag{{position:absolute;z-index:6;font-weight:800;font-size:40px;background:#FFC83D;color:#121326;padding:12px 24px;border-radius:16px;white-space:nowrap;opacity:0;box-shadow:0 18px 40px rgba(0,0,0,.45)}}
.badge{{position:absolute;left:470px;top:180px;width:360px;height:360px;border-radius:50%;background:#FFC83D;color:#121326;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:86px;line-height:.95;box-shadow:0 40px 90px rgba(0,0,0,.6),0 0 0 10px rgba(255,200,61,.25);opacity:0}}
.badge small{{font-size:34px;letter-spacing:3px;font-weight:700}}
#sub{{z-index:60;position:absolute;left:461px;top:1548px;transform:translate(-50%,-50%);max-width:800px;background:#fff;color:#121326;font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:22px;text-align:center;white-space:nowrap;display:none;box-shadow:0 12px 30px rgba(0,0,0,.4)}}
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
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(79,70,229,.55),rgba(79,70,229,0))"></div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(255,200,61,.20),rgba(255,200,61,0))"></div>
<div id="panic"></div>
<div class="wm"><b>Tutor</b><i>DA</i></div>
{heads_html}
{qc_html}
<div class="scene" id="scene"><div id="rig">
 <div id="phone"><div id="scr">{screens_html}</div></div>
 {pops_html}
 <div class="badge" id="badge"><small>FIRST</small>1 WEEK<small>FREE</small></div>
</div></div>
{tags_html}
<div class="end" id="qrsc">
 <div class="spot" style="left:150px;top:700px;width:780px;height:780px;background:radial-gradient(closest-side,rgba(79,70,229,.5),rgba(79,70,229,0))"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:371px;top:330px;width:180px;height:180px;border-radius:42px;box-shadow:0 18px 44px rgba(0,0,0,.6)">
 <div class="h" style="top:560px;font-size:70px;letter-spacing:-1.5px">Get it on <span style="color:#FFC83D">Google Play</span></div>
 <div class="srch" id="qsrch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span id="qtype"></span><span id="qcar" style="display:inline-block;width:4px;height:52px;background:#E8641B;margin-left:2px"></span></div>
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
 <div class="h fa" data-i="0.4" style="top:740px;font-size:38px;font-weight:600;color:#C9CBE0">Maths tricks · App updates</div>
 <div class="fbtn" id="fbtn"><span id="fl1" style="display:flex;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</span><span id="fl2" style="display:none;align-items:center;gap:14px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Following</span></div>
 <div class="tapr" id="ftap"></div>
 <div class="mph fr" data-i="0.35" data-r="-9" style="left:96px;top:1030px"><img src="{shot('shot05.png')}"></div>
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1030px"><img src="{shot('shot08.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:990px;z-index:3"><img src="{shot('shot03.png')}"></div>
</div>
<div id="flash"></div>
<div id="sub"></div>
<script>
const BA={json.dumps(BA)}, SUBS={json.dumps(SUBS)}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={C[10] + 0.05}, STOP={STOP}, BADGE_T={BADGE_T}, CMT_T={CMT_T}, GO={GO}, T0={T0}, REV={REV}, T4={T4}, TRK={json.dumps(TRK)}, STRIKE_T={STRIKE_T}, NEED_T={NEED_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.5,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
function beat(t){{ let b=-1; for(let k=0;k<BA.length-1;k++) if(t>=BA[k]) b=k; return b; }}
function render(t){{
  const b=beat(t), since=b<0?0:t-BA[b], A0=BA[0];
  // ambience: indigo game-show spotlights all along; a red pulse in the last 3 seconds of the clock
  const left=GO+10-t, hot=(t>T0-3&&t<REV+0.4)?1:0; document.getElementById('panic').style.opacity=hot*(0.55+0.45*Math.abs(Math.sin(t*Math.PI)));
  const so=t<STOP?0.75:1;
  document.getElementById('sp1').style.opacity=so; document.getElementById('sp2').style.opacity=so;
  document.getElementById('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  document.getElementById('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  document.getElementById('flash').style.opacity = t>=STOP ? 0.65*(1-cl((t-STOP)/0.2)) : (t>=REV ? 0.35*(1-cl((t-REV)/0.18)) : 0);
  // headlines: lines rise out of a mask, the old one rises away
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3 && t<QR_T; el.style.display=vis?'block':'none'; if(!vis) return;
    const shake = (t>T0-3 && t<T0) ? 3*Math.sin(t*37) : 0; el.style.transform=`translateX(${{shake}}px)`;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=s===0?1:ease(cl((t-s-j*0.07)/(s===STOP?0.25:0.45))), pout=ease(cl((t-(e-0.18)-j*0.04)/0.3));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // the hook: question card, options, the 10-second ring, reveal, the trick, "never needed it"; "That question..." sucks it into the phone
  const suck=io(cl((t-STOP-0.1)/0.55)), hk=document.getElementById('hook');
  hk.style.opacity=1-suck; hk.style.display=suck>=1?'none':'block';
  hk.style.transform=`translate(${{(540-480)*suck}}px,${{(1000-900)*suck}}px) scale(${{1-0.85*suck}})`; hk.style.transformOrigin='480px 900px';
  document.querySelectorAll('#qc .nm').forEach(e=>{{ const q=cl((t-(+e.dataset.t))/0.25); const on=q>0&&t<REV;
    e.style.background = on?`rgba(255,200,61,${{0.55*q}})`:'transparent'; e.style.transform=`scale(${{1+0.12*(on?1-ease(q):0)}})`; }});
  const n1=document.getElementById('n1'), sk=ease(cl((t-STRIKE_T)/0.3)); n1.style.setProperty('--s',sk); n1.style.color= sk>0?'#E5484D':'';
  const nd=document.getElementById('need'), np=cl((t-NEED_T)/0.22); nd.style.opacity=np; nd.style.transform=`rotate(-6deg) scale(${{1+1.1*(1-ease(np))}})`;
  // ring: real seconds from "Go"
  const rp=cl((t-GO)/10), sec=t<GO?10:Math.max(0,Math.ceil(10-(t-GO)-1e-6));
  document.getElementById('rarc').setAttribute('stroke-dashoffset',(502.65*rp).toFixed(1));
  const red=sec<=3, rv0=t>=REV; document.getElementById('rarc').setAttribute('stroke',rv0?'#2DD4BF':(red?'#E5484D':'#FFC83D')); if(rv0) document.getElementById('rarc').setAttribute('stroke-dashoffset','0'); document.getElementById('rlab').style.opacity=rv0?0:1; document.getElementById('rnum').style.paddingBottom=rv0?'0':'18px';
  const rn=document.getElementById('rnum'); rn.textContent=t>=REV?'B':sec; rn.style.color=t>=REV?'#2DD4BF':(red?'#FF6B5B':'#fff');
  const fr=(t-GO)%1, pulse=(t>GO&&t<T0)?(1+0.08*(1-ease(cl(fr/0.3)))*(red?2:1)):1;
  document.getElementById('ring').style.transform=`scale(${{pulse}})`;
  const tu=document.getElementById('tup'), tpp=cl((t-T0)/0.2); tu.style.opacity=(t>=T0&&t<REV)?tpp:0; tu.style.transform=`scale(${{1.4-0.4*ease(tpp)}}) rotate(-4deg)`;
  // options: a slow "thinking" glow sweeps across while the clock runs; reveal = B green with a tick (the one spring), the rest dim
  document.querySelectorAll('.op').forEach(e=>{{ const k=+e.dataset.k, rv=cl((t-REV)/0.4);
    if(t<REV){{ const sw = (t>GO+0.3&&t<T0) ? Math.max(0,1-Math.abs(((t-GO)*0.9)%4-k)) : 0;
      e.style.borderColor=`rgba(${{sw>0?'255,200,61':'141,170,255'}},${{0.35+0.6*sw}})`; e.style.background='#151833'; e.style.opacity=1; e.style.transform='scale(1)';
      e.querySelector('i').style.opacity=0; }}
    else if(k===1){{ e.style.background='#0D9488'; e.style.borderColor='#2DD4BF'; e.style.transform=`scale(${{0.9+0.1*backo(rv)}})`; e.style.opacity=1;
      e.querySelector('i').style.opacity=rv; e.querySelector('b').style.background='#fff'; e.querySelector('b').style.color='#0D9488'; }}
    else {{ e.style.opacity=1-0.65*rv; e.style.transform='scale(1)'; e.style.background='#151833'; e.style.borderColor='rgba(141,170,255,.2)'; }} }});
  // the trick card
  const tk=document.getElementById('trk'), tq=cl((t-TRK[0]+0.1)/0.3); tk.style.opacity=tq; tk.style.transform=`translateY(${{(1-ease(tq))*40}}px)`;
  tk.querySelectorAll('.r1 span,.r2').forEach(e=>{{ const k=+e.dataset.k, q=ease(cl((t-TRK[k])/0.3)); e.style.opacity=q; e.style.display='inline-block'; e.style.transform=`translateY(${{(1-q)*20}}px)`; }});
  tk.querySelector('.r2').style.display='block';
  // the app: phone flies in on "Meet", then a whip turn on every beat, face front for the free beat
  document.getElementById('scene').style.opacity = b<0 ? 0 : ease(cl(since/0.25)+(b>0?1:0));
  const fly = b===0 ? 1-ease(cl(since/0.75)) : 0, whip = b>0 ? 30*(1-ease(cl(since/0.5))) : 0;
  let ry = -22 + 5*Math.sin(t*0.45) + whip + 75*fly, rx = 8 + 2*Math.sin(t*0.35);
  if(b===2){{ const f=io(cl(since/0.8)); ry = ry*(1-f) + (-6)*f; }}
  document.getElementById('rig').style.transform=`translateZ(${{-40*(1-ease(cl(since/0.7)))*(b>0?1:0) - 500*fly}}px) rotateY(${{ry}}deg) rotateX(${{rx}}deg)`;
  document.querySelectorAll('.ly').forEach(el=>{{ const k=+el.dataset.b; el.style.opacity = k===b ? (b===0?1:ease(cl(since/0.25))) : (k===b-1 && since<0.25 ? 1 : 0); el.style.zIndex = k===b?2:1; }});
  document.querySelectorAll('.pop').forEach(el=>{{ const k=+el.dataset.b, z=+el.dataset.z, j=+el.dataset.k;
    if(k!==b){{ el.style.opacity=0; return; }}
    const dl=+el.dataset.dl, d = dl>=0 ? dl : (k===0?0.35:0.08) + 0.14*(j%3), p = backo(cl((since-d)/0.45)), out=cl((t-(BA[k+1]-0.25))/0.25);
    el.style.opacity = Math.min(cl((since-d)/0.15),1-out);
    el.style.transform=`translateZ(${{z*p + 14*Math.sin(t*1.3+j)}}px)`; }});
  const bd=document.getElementById('badge'), bp=cl((t-BADGE_T)/0.5);
  bd.style.opacity = b===2 && t<QR_T ? cl(bp*3) : 0; bd.style.transform=`translateZ(${{260*backo(bp)}}px) rotate(${{-10+8*Math.sin(t)}}deg)`;
  document.querySelectorAll('.tag').forEach(el=>{{ const k=+el.dataset.b, d=+el.dataset.d;
    if(k!==b || t>=QR_T){{ el.style.opacity=0; return; }} const p=ease(cl((since-d)/0.4)), out=cl((t-(BA[k+1]-0.2))/0.2);
    el.style.opacity=Math.min(p,1-out); el.style.transform=`translateX(${{(1-p)*160}}px) rotate(-3deg)`; }});
  const qt=document.getElementById('qtype'), qa=QR_T+0.3, qs='TutorDA LMS'; qt.textContent=qs.slice(0,Math.round(cl((t-qa)/0.9)*qs.length));
  document.getElementById('qcar').style.opacity=(Math.floor(t*2.5)%2===0||(t>qa&&t<qa+0.9))?1:0;
  document.getElementById('qbox').style.boxShadow=`0 0 0 ${{10+8*Math.abs(Math.sin(t*3))}}px rgba(255,200,61,.3)`;
  document.getElementById('qbox').style.transform=`scale(${{0.85+0.15*ease(cl((t-QR_T-0.6)/0.4))}})`;
  document.getElementById('qrsc').style.opacity = t>=FOL_T ? 0 : ease(cl((t-QR_T)/0.3));
  const cl1=document.getElementById('clink'), cp=cl((t-CMT_T)/0.4); cl1.style.opacity=cp; cl1.style.transform=`translateY(${{(1-ease(cp))*40 + 8*Math.abs(Math.sin((t-QR_T)*4))*(cp>=1?1:0)}}px) scale(${{0.8+0.2*backo(cp)}})`;
  document.getElementById('fol').style.opacity = ease(cl((t-FOL_T)/0.3));
  const fb=document.getElementById('fbtn'), fp=cl((t-FOL_T-0.45)/0.4); fb.style.opacity=cl(fp*3); fb.style.transform=`scale(${{0.6+0.4*backo(fp)}})`;
  const on=t>=FBT+0.75; document.getElementById('fl1').style.display=on?'none':'flex'; document.getElementById('fl2').style.display=on?'flex':'none';
  fb.style.background = on ? '#0D9488' : '#FFC83D'; fb.style.color = on ? '#fff' : '#121326';
  const ft=document.getElementById('ftap'), tp=(t-FBT-0.6)/0.6; ft.style.opacity=(tp<0||tp>1)?0:1-tp; ft.style.transform=`scale(${{0.6+1.6*ease(cl(tp))}})`;
  document.querySelectorAll('#fol .fa').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.4)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  document.querySelectorAll('#fol .fr').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.5)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*260}}px) rotate(${{el.dataset.r}}deg)`; }});
  const sb=document.getElementById('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sb.style.display='block'; sb.textContent=s[2]; }} else sb.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_quizcine.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "quiz_cine"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["tick", GO + k] for k in range(0, 7)] + [["tickhi", GO + k] for k in range(7, 10)] + [["buzz", T0], ["hit", REV], ["chime", REV + 0.12]]
          + [["stamp", TRK[0]], ["tick", TRK[1]], ["tick", TRK[2]], ["chime", TRK[3]], ["stamp", STRIKE_T], ["stamp", NEED_T], ["stamp", CMT_T]]
          + [["hit", STOP], ["wipe", STOP + 0.3]] + [["wipe", A[k]] for k in range(1, 3)]
          + [["tick", A[p_[0]] + p_[-1]] for p_ in POPS]
          + [["stamp", BADGE_T], ["wipe", QR_T], ["wordmark", FOL_T], ["chime", C[10] + 0.05]])
    json.dump(ev, open(os.path.join(KIT, "out", "quizcine_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_quizcine as A; A.make_audio('../out/quiz_cine/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_QuickQuiz_challenge_reel" + ("_draft" if DRAFT else "") + ".mp4")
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
