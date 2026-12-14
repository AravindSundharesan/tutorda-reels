"""TutorDA LMS Quick Quiz promo, v2 (Aro, 14 Dec 2026: "seems boring ... rescript the entire reel ... no hook in the
first 3 sec ... we focused on promotion, not an explanation reel").
Script from /ig-reel: hook "Five weeks to JEE Main, and you're still scrolling." (Deadline formula, scored 84),
"Fine. Keep scrolling. But scroll this." -> a fake reel feed snaps onto the real Quick Quiz screen; feature callouts
(1 question / 10 s / 3 lives); a sample run (score climbs, a life drops); Game tab with Prime Pop bubbles popping;
"Same thumb. Same scroll. Now it counts." kinetic type; free offer; QR + comment LINK; follow, loops on "scrolling".
JEE Main 2027 session 1 starts 20 Jan 2027 (NTA notice of 24 Oct 2026). Sample-run maths and primes checked in
research/verify_shortcuts.py.
Usage: python3 build_quiz_v2.py [draft] | python3 build_quiz_v2.py preview t1 t2 ... [big]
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
SCR = "/tmp/claude-0/-home-claude/e6c84629-6587-5520-9af9-68613b079764/scratchpad/app/"
NAME = "TutorDA_App_QuickQuiz_promo_v2"


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!':").lower() == word.lower()]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# ---------- timeline (all from the spoken words) ----------
S_QQ, S_RUN, S_GAME, S_SAME, S_FREE = (C[k] - 0.08 for k in (3, 4, 5, 6, 7))
QR_T, FOL_T = C[8] - 0.08, C[9] - 0.08
FBT = C[9] + 0.05
MAIN_T, STILL_T = tw(0, "main") - 0.05, tw(0, "still") - 0.05
FINE_T, KEEP_T = C[1] - 0.05, tw(1, "keep") - 0.05
SNAP = tw(2, "this") - 0.02                       # the feed stops on Quick Quiz
# feed snaps: a lazy scroll under the hook, a frantic one on "Keep scrolling", the last one lands on the app
snaps = []
t = 0.35
while t < FINE_T - 0.3: snaps.append(round(t, 3)); t += 0.72
t = KEEP_T
while t < SNAP - 0.45: snaps.append(round(t, 3)); t += 0.3
snaps.append(SNAP - 0.3)
NCARD = len(snaps) + 1
CALL = [tw(3, "question") - 0.1, tw(3, "ten") - 0.1, tw(3, "three") - 0.1]
RUN0 = tw(4, "go") + 0.35                          # the sample run starts after the question
RUNQ = [  # question, options, index tapped, index correct  (checked in research/verify_shortcuts.py)
    ("12 &times; 15 = ?", ["170", "180", "190", "175"], 1, 1),
    ("&radic;196 = ?", ["13", "14", "16", "12"], 1, 1),
    ("15% of 80 = ?", ["10", "12", "15", "8"], 2, 1),
    ("2<sup>10</sup> = ?", ["1000", "1024", "1048", "512"], 1, 1),
]
RUN_D = round((S_GAME - 0.25 - RUN0) / len(RUNQ), 3)
G_DAILY, G_BRAIN, G_PRIME = tw(5, "daily") - 0.12, tw(5, "brain") - 0.12, tw(5, "prime") - 0.12
SAME = [tw(6, "same", 0) - 0.05, tw(6, "same", 1) - 0.05, tw(6, "now") - 0.05]
FREE1, FREE2 = tw(7, "free", 0) - 0.08, tw(7, "free", 1) - 0.08
WEEK_T = tw(7, "first") - 0.05
CMT_T = tw(8, "comment") - 0.1
BUB = [(17, 1), (42, 0), (14, 0), (49, 0), (47, 1), (13, 1), (16, 0), (43, 1), (7, 1)]   # Prime Pop: primes pop
BUB_XY = [(640, 640), (760, 820), (590, 980), (760, 1130), (620, 1290), (120, 700), (170, 1040), (90, 1260), (720, 1400)]

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (S_QQ, S_RUN, "INSIDE TUTORDA&rsquo;S NEW APP", "Quick", "Quiz.", "y"),
    (S_RUN, S_GAME, "SAMPLE RUN", "How far can", "you go?", "y"),
    (S_GAME, S_SAME, "GAME TAB", "Out of lives?", "Keep playing.", "y"),
    (S_FREE, QR_T, "FREE TO START", "Every lesson", "free.", "y"),
]

DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM"), (r"\bten seconds", "10 seconds"), (r"\bthree lives", "3 lives"), (r"\bone maths", "1 maths"),
           (r"Five weeks", "5 weeks"), (r"comment link", "comment LINK")]
clips = json.load(open(os.path.join(KIT, "topics", "quiz_v2", "clips.json")))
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


# fake reel feed: abstract cards (no brands, no faces), the last one is the real Quick Quiz screen
HUES = [("#7C3AED", "#F472B6"), ("#0EA5E9", "#22D3EE"), ("#F97316", "#FACC15"), ("#10B981", "#A3E635"), ("#E11D48", "#FB7185"), ("#6366F1", "#38BDF8")]
RAIL = ('<div class="rail"><svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 5.3 3 1.7-1.8 3.2-3 5.3-3 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg>'
        '<svg viewBox="0 0 24 24"><path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.7-5A8.5 8.5 0 1 1 21 12z"/></svg>'
        '<svg viewBox="0 0 24 24"><path d="M22 3 2 10.5l8 3 3 8z"/></svg></div>')
feed = []
for i in range(NCARD - 1):
    a, b = HUES[i % len(HUES)]
    feed.append(f'<div class="fc" data-i="{i}" style="background:linear-gradient(160deg,{a},{b})"><div class="blob" style="left:{60 + 70 * (i % 3)}px;top:{140 + 90 * (i % 4)}px"></div>'
                f'<div class="blob b2" style="left:{220 - 40 * (i % 2)}px;top:{420 + 60 * (i % 3)}px"></div>{RAIL}<div class="cap"><i></i><i style="width:58%"></i></div><div class="pbar"><i style="width:{25 + 13 * i % 60}%"></i></div></div>')
feed.append(f'<div class="fc qq" data-i="{NCARD - 1}"><img src="{shot("shot03.png")}"></div>')
feed_html = "".join(feed)

heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick {c}"><span>{kk}</span></div><div class="l"><span>{a}</span></div><div class="l {c}"><span>{b}</span></div></div>'
    for (a0, e0, kk, a, b, c) in HD)

run_html = "".join(
    f'<div class="rq" data-k="{k}"><div class="rh"><span>&#9889; Quick Quiz</span><i class="rbar"><b></b></i></div><div class="rt">{q}</div><div class="ro">'
    + "".join(f'<div class="o" data-j="{j}" data-pick="{1 if j == pk else 0}" data-ok="{1 if j == ok else 0}"><em>{"ABCD"[j]}</em>{o}<s></s></div>' for j, o in enumerate(opts))
    + '</div></div>' for k, (q, opts, pk, ok) in enumerate(RUNQ))
bub_html = "".join(f'<div class="bub" data-k="{k}" data-p="{p}" style="left:{x}px;top:{y}px"><span>{n}</span><i></i></div>' for k, ((n, p), (x, y)) in enumerate(zip(BUB, BUB_XY)))

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:#04050C;color:#fff;position:relative}}
.spot{{position:absolute;border-radius:50%;pointer-events:none}}
.wm{{position:absolute;left:70px;top:226px;font-weight:800;font-size:46px;z-index:30}} .wm b{{color:#8DAAFF}} .wm i{{font-style:normal;color:#E8641B}}
#heat{{position:absolute;inset:0;z-index:1;background:radial-gradient(ellipse 90% 60% at 50% 40%,rgba(229,72,77,.38),rgba(229,72,77,0) 70%);opacity:0}}
/* hook */
#h0{{position:absolute;left:70px;top:290px;width:800px;z-index:20}}
#h0 .big{{font-weight:800;font-size:200px;line-height:.9;letter-spacing:-8px;color:#FFC83D;white-space:nowrap}}
#h0 .big small{{font-size:120px;letter-spacing:-4px}}
#h0 .sm{{font-weight:800;font-size:72px;letter-spacing:-1.5px;line-height:1.05;white-space:nowrap}}
#h0 .sm.r{{color:#FF6B5B}}
#cal{{position:absolute;left:660px;top:470px;width:180px;height:180px;border-radius:30px;background:#fff;color:#121326;z-index:21;box-shadow:0 30px 60px rgba(0,0,0,.6);overflow:hidden;text-align:center;opacity:0}}
#cal .m{{background:#E5484D;color:#fff;font-weight:800;font-size:34px;letter-spacing:4px;padding:10px 0}}
#cal .d{{font-weight:800;font-size:96px;line-height:1.05;letter-spacing:-4px}}
#h1{{position:absolute;left:70px;top:300px;width:800px;z-index:20;opacity:0}}
#h1 div{{font-weight:800;font-size:112px;letter-spacing:-5px;line-height:1;white-space:nowrap}}
#feedwin{{position:absolute;left:190px;top:700px;width:560px;height:860px;z-index:5;border-radius:40px;overflow:hidden;box-shadow:0 50px 110px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.08)}}
.fc{{position:absolute;left:0;top:0;width:560px;height:860px;border-radius:40px;overflow:hidden}}
.fc .blob{{position:absolute;width:300px;height:300px;border-radius:50%;background:rgba(255,255,255,.28);filter:blur(6px)}}
.fc .blob.b2{{width:220px;height:220px;background:rgba(0,0,0,.22)}}
.rail{{position:absolute;right:24px;bottom:150px;display:flex;flex-direction:column;gap:30px}}
.rail svg{{width:58px;height:58px;fill:rgba(255,255,255,.92)}}
.cap{{position:absolute;left:30px;bottom:70px;width:380px}} .cap i{{display:block;height:20px;border-radius:10px;background:rgba(255,255,255,.75);margin-top:12px;width:90%}}
.pbar{{position:absolute;left:0;right:0;bottom:0;height:8px;background:rgba(255,255,255,.25)}} .pbar i{{display:block;height:100%;background:#fff}}
.fc.qq{{background:#000}} .fc.qq img{{width:100%;height:100%;object-fit:cover;object-position:top}}
#thumb{{position:absolute;left:560px;top:1300px;width:110px;height:110px;z-index:22;opacity:0}}
#thumb i{{position:absolute;left:25px;top:25px;width:60px;height:60px;border-radius:50%;background:rgba(255,255,255,.9);box-shadow:0 0 0 12px rgba(255,255,255,.25)}}
#thumb b{{position:absolute;left:51px;top:-120px;width:8px;height:150px;border-radius:4px;background:linear-gradient(rgba(255,255,255,0),rgba(255,255,255,.8))}}
#stop{{position:absolute;left:190px;top:700px;width:560px;height:860px;border-radius:40px;z-index:6;box-shadow:0 0 0 0 rgba(255,200,61,.9);pointer-events:none}}
/* headings for later scenes */
.hd{{position:absolute;left:70px;top:300px;width:800px;z-index:20}}
.hd .kick{{overflow:hidden;height:40px}} .hd .kick span{{display:block;font-weight:700;font-size:28px;letter-spacing:5px;color:#FFC83D;white-space:nowrap}}
.hd .l{{overflow:hidden;height:112px}} .hd .l span{{display:block;font-weight:800;font-size:104px;line-height:1.06;letter-spacing:-4px;white-space:nowrap}}
.hd .y span{{color:#FFC83D}}
/* phone */
.scene{{position:absolute;left:0;top:560px;width:1080px;height:1000px;perspective:1700px;z-index:8;opacity:0}}
#rig{{position:absolute;inset:0;transform-style:preserve-3d}}
#phone{{position:absolute;left:110px;top:20px;width:{PW}px;height:{PH}px;border-radius:54px;background:#090A14;padding:10px;box-shadow:0 60px 120px rgba(0,0,0,.85),0 0 0 2px rgba(255,255,255,.08);transform-style:preserve-3d}}
#scr{{position:relative;width:100%;height:100%;border-radius:44px;overflow:hidden;background:#000}}
.ly{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top;opacity:0}}
.pop{{position:absolute;opacity:0}}
.cin{{border-radius:20px;overflow:hidden;box-shadow:0 40px 80px rgba(0,0,0,.75),0 0 0 3px rgba(255,200,61,.95)}}
/* callouts */
.co{{position:absolute;left:540px;z-index:12;display:flex;align-items:center;gap:16px;background:#FFC83D;color:#121326;font-weight:800;font-size:40px;padding:12px 22px;border-radius:20px;white-space:nowrap;opacity:0;box-shadow:0 20px 44px rgba(0,0,0,.5)}}
.co .ic{{font-size:46px}}
.co:before{{content:"";position:absolute;right:100%;top:50%;width:var(--lw,80px);height:5px;background:#FFC83D;border-radius:3px}}
.hearts{{color:#E5484D}}
/* sample run */
#run{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:9;opacity:0}}
#hud{{position:absolute;left:110px;top:560px;width:740px;display:flex;justify-content:space-between;align-items:center}}
#hud .hp{{font-size:64px;letter-spacing:6px;color:#E5484D}} #hud .hp i{{font-style:normal;transition:none}}
#hud .sc{{font-weight:800;font-size:56px;color:#fff}} #hud .sc b{{color:#FFC83D;font-size:84px;margin-left:12px;display:inline-block}}
#rwin{{position:absolute;left:110px;top:680px;width:740px;height:780px;overflow:hidden;border-radius:36px}}
.rq{{position:absolute;left:0;top:0;width:740px;height:760px;background:#F6F1E7;color:#1B1D33;border-radius:36px;padding:30px 36px}}
.rh{{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:30px;color:#6B6577}}
.rbar{{display:block;width:260px;height:14px;border-radius:7px;background:#E3DACB;overflow:hidden}} .rbar b{{display:block;height:100%;width:100%;background:#0D9488}}
.rt{{font-weight:800;font-size:96px;letter-spacing:-2px;margin:40px 0 36px;white-space:nowrap}} .rt sup{{font-size:56px}}
.ro{{display:grid;grid-template-columns:1fr 1fr;gap:22px}}
.o{{position:relative;height:150px;border-radius:26px;background:#fff;border:4px solid #E3DACB;display:flex;align-items:center;gap:20px;padding:0 26px;font-weight:800;font-size:64px}}
.o em{{font-style:normal;width:64px;height:64px;border-radius:50%;background:#ECE6F7;color:#4338CA;font-size:32px;display:flex;align-items:center;justify-content:center}}
.o s{{position:absolute;right:22px;top:50%;margin-top:-30px;width:60px;height:60px;border-radius:50%;text-decoration:none;opacity:0}}
#gameover{{position:absolute;left:110px;top:1480px;width:740px;text-align:center;font-weight:700;font-size:30px;letter-spacing:3px;color:#C9CBE0;opacity:0}}
/* prime pop bubbles */
.bub{{position:absolute;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;z-index:14;opacity:0;display:flex;align-items:center;justify-content:center;
  background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.9),rgba(141,170,255,.55) 45%,rgba(79,70,229,.75));box-shadow:0 18px 40px rgba(0,0,0,.45),inset 0 0 0 3px rgba(255,255,255,.5)}}
.bub span{{font-weight:800;font-size:58px;color:#fff;text-shadow:0 3px 10px rgba(30,20,90,.6)}}
.bub i{{position:absolute;inset:-10px;border-radius:50%;border:8px solid #FFC83D;opacity:0}}
/* same thumb */
#same{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:16;opacity:0}}
#same .ln{{position:absolute;left:70px;width:800px;font-weight:800;letter-spacing:-5px;white-space:nowrap;opacity:0}}
#same .l1,#same .l2{{font-size:120px;color:#fff}} #same .l3{{font-size:108px;color:#121326;background:#FFC83D;padding:6px 30px;border-radius:26px;left:60px}}
#sthumb{{position:absolute;left:440px;top:1240px;width:110px;height:110px}}
#sthumb i{{position:absolute;left:25px;top:25px;width:60px;height:60px;border-radius:50%;background:rgba(255,255,255,.9);box-shadow:0 0 0 12px rgba(255,255,255,.25)}}
#sthumb b{{position:absolute;left:51px;top:-120px;width:8px;height:150px;border-radius:4px;background:linear-gradient(rgba(255,200,61,0),rgba(255,200,61,.9))}}
/* free */
.stamp{{position:absolute;z-index:15;font-weight:800;font-size:96px;color:#2DD4BF;border:10px solid #2DD4BF;border-radius:26px;padding:2px 30px;letter-spacing:4px;opacity:0;background:rgba(4,5,12,.6)}}
.badge{{position:absolute;left:520px;top:860px;width:330px;height:330px;border-radius:50%;background:#FFC83D;color:#121326;display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:80px;line-height:.95;box-shadow:0 40px 90px rgba(0,0,0,.6),0 0 0 10px rgba(255,200,61,.25);opacity:0;z-index:15}}
.badge small{{font-size:32px;letter-spacing:3px;font-weight:700}}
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
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(79,70,229,.55),rgba(79,70,229,0))"></div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(255,200,61,.20),rgba(255,200,61,0))"></div>
<div id="heat"></div>
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="h0"><div class="big">5 <small>WEEKS</small></div><div class="sm">to JEE Main.</div><div class="sm r" id="stl">Still scrolling?</div></div>
<div id="cal"><div class="m">JAN</div><div class="d">20</div></div>
<div id="h1"><div id="h1a">Fine.</div><div id="h1b" style="color:#FFC83D">Keep scrolling.</div></div>
<div id="feedwin">{feed_html}</div>
<div id="stop"></div>
<div id="thumb"><b></b><i></i></div>
{heads_html}
<div class="scene" id="scene"><div id="rig">
 <div id="phone"><div id="scr"><img class="ly" data-b="0" src="{shot('shot03.png')}"><img class="ly" data-b="1" src="{shot('shot05.png')}"><img class="ly" data-b="2" src="{shot('shot08.png')}"><img class="ly" data-b="3" src="{shot('shot02.png')}"></div></div>
 <div class="pop" id="pd" style="left:420px;top:150px">{crop('shot05.png', 40, 767, 1000, 250, 420)}</div>
 <div class="pop" id="pb" style="left:420px;top:340px">{crop('shot05.png', 40, 1318, 1000, 250, 420)}</div>
</div></div>
<div class="co" id="co0" style="top:760px;--lw:70px"><span class="ic">?</span>1 question</div>
<div class="co" id="co1" style="top:900px;--lw:70px"><span class="ic">&#9201;</span>10 seconds</div>
<div class="co" id="co2" style="top:1040px;--lw:70px"><span class="ic hearts">&#9829;&#9829;&#9829;</span>3 lives</div>
<div id="run"><div id="hud"><div class="hp"><i>&#9829;</i><i>&#9829;</i><i>&#9829;</i></div><div class="sc">SCORE<b id="scv">0</b></div></div>
 <div id="rwin">{run_html}</div><div id="gameover">SAMPLE QUESTIONS &middot; QUICK QUIZ STYLE</div></div>
{bub_html}
<div id="same"><div class="ln l1" style="top:560px">Same thumb.</div><div class="ln l2" style="top:720px">Same scroll.</div><div class="ln l3" style="top:930px">Now it counts.</div><div id="sthumb"><b></b><i></i></div></div>
<div class="stamp" id="st1" style="left:500px;top:640px">FREE</div>
<div class="badge" id="badge"><small>FIRST</small>1 WEEK<small>FREE</small></div>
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
const SUBS={json.dumps(SUBS)}, SNAPS={json.dumps(snaps)}, NCARD={NCARD}, SNAP={SNAP}, MAIN_T={MAIN_T}, STILL_T={STILL_T}, FINE_T={FINE_T}, KEEP_T={KEEP_T},
  S_QQ={S_QQ}, S_RUN={S_RUN}, S_GAME={S_GAME}, S_SAME={S_SAME}, S_FREE={S_FREE}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={FBT}, CALL={json.dumps(CALL)},
  RUN0={RUN0}, RUN_D={RUN_D}, RUNN={len(RUNQ)}, G_DAILY={G_DAILY}, G_BRAIN={G_BRAIN}, G_PRIME={G_PRIME}, SAME={json.dumps(SAME)}, FREE1={FREE1}, FREE2={FREE2}, WEEK_T={WEEK_T}, CMT_T={CMT_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.6,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
const $=id=>document.getElementById(id);
function feedPos(t){{ let p=0; for(const s of SNAPS){{ if(t>=s) p+= (t-s>=0.26?1:io(cl((t-s)/0.26))); }} return p; }}
function render(t){{
  // ambience
  $('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  $('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  $('heat').style.opacity = t<S_QQ ? 0.6+0.4*Math.sin(t*3) : 0;
  let fl=0; for(const k of [SNAP, S_RUN, S_GAME, SAME[2], S_FREE]) if(t>=k) fl=Math.max(fl,(k===SNAP||k===SAME[2]?0.7:0.35)*(1-cl((t-k)/0.2)));
  $('flash').style.opacity=fl;
  // ---- hook: 5 WEEKS + calendar + a feed that will not stop ----
  const hook=t<S_QQ+0.4;
  const h0=$('h0'); h0.style.display = t<FINE_T+0.2?'block':'none';
  h0.style.opacity = 1-cl((t-FINE_T)/0.15);
  const pulse=1+0.04*Math.max(0,Math.sin(t*6));
  h0.querySelector('.big').style.transform=`scale(${{pulse}})`; h0.querySelector('.big').style.transformOrigin='left center';
  const sp=cl((t-STILL_T)/0.25); $('stl').style.opacity = t<0.01?1:1; $('stl').style.transform=`translateX(${{4*Math.sin(t*40)*sp}}px)`;
  const ca=$('cal'), cp=cl((t-MAIN_T)/0.3); ca.style.opacity = t<FINE_T ? cp : 1-cl((t-FINE_T)/0.15); ca.style.transform=`scale(${{2.2-1.2*ease(cp)}}) rotate(${{8-14*ease(cp)}}deg)`;
  const h1=$('h1'); h1.style.opacity = (t>=FINE_T && t<S_QQ) ? cl((t-FINE_T)/0.12)*(1-cl((t-(SNAP-0.1))/0.15)) : 0;
  $('h1b').style.opacity = cl((t-KEEP_T)/0.12); $('h1b').style.transform=`translateY(${{(1-ease(cl((t-KEEP_T)/0.25)))*60}}px)`;
  const fpos=feedPos(t), CH=900;
  document.querySelectorAll('.fc').forEach(el=>{{ const i=+el.dataset.i, y=(i-fpos)*CH; el.style.transform=`translateY(${{y}}px)`; el.style.display=(y>-CH&&y<CH)?'block':'none';
    const moving = SNAPS.some(s=>t>=s&&t<s+0.26); el.style.filter = moving ? 'blur(4px)' : 'none'; }});
  const fw=$('feedwin'), sw=$('stop'), sn=cl((t-SNAP)/0.35);
  // after the snap the feed card shrinks into the phone position
  const mv=io(cl((t-S_QQ)/0.45));
  fw.style.opacity = t<S_QQ+0.45 ? 1 : 0; fw.style.display=hook?'block':'none';
  const sc=(1-mv)*(1+0.05*(1-ease(sn))*(t>=SNAP?1:0)) + mv*0.7, tx=mv*(-160), ty=mv*(-118);
  fw.style.transform=`translate(${{tx}}px,${{ty}}px) scale(${{sc}})`;
  sw.style.display=hook?'block':'none'; sw.style.transform=fw.style.transform;
  sw.style.boxShadow = t>=SNAP && t<S_QQ ? `0 0 0 ${{10+16*(1-ease(sn))}}px rgba(255,200,61,${{0.9*(1-0.5*sn)}})` : 'none';
  const th=$('thumb'), thp=(t%0.72)/0.72, fast=t>=KEEP_T; const tp2=fast?(t%0.3)/0.3:thp;
  th.style.opacity = t<SNAP ? 0.9*(1-tp2*0.6) : 0; th.style.transform=`translateY(${{-160*ease(tp2)}}px)`;
  // ---- headings for later scenes ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- phone scenes: Quick Quiz (0), Game tab (1), Prime Pop (2), lessons (3) ----
  const inPhone = (t>=S_QQ+0.4 && t<S_RUN) || (t>=S_GAME && t<S_SAME) || (t>=S_FREE && t<QR_T);
  $('scene').style.opacity = inPhone ? 1 : 0;
  let sb = t<S_RUN ? 0 : (t<S_SAME ? (t>=G_PRIME ? 2 : 1) : 3);
  document.querySelectorAll('.ly').forEach(el=>{{ el.style.opacity = (+el.dataset.b===sb)?1:0; }});
  const st = t<S_RUN ? S_QQ+0.4 : (t<S_SAME ? S_GAME : S_FREE), since=t-st;
  const whip = since<0.5 ? 26*(1-ease(cl(since/0.5)))*(t>=S_GAME?1:0) : 0;
  const ry = (t<S_RUN? -8 : -18) + 4*Math.sin(t*0.5) + whip, rx = 6+2*Math.sin(t*0.4);
  $('rig').style.transform=`rotateY(${{ry}}deg) rotateX(${{rx}}deg)`;
  const pd=$('pd'), pb=$('pb'), gp=t>=S_GAME&&t<S_SAME;
  [[pd,G_DAILY,160],[pb,G_BRAIN,200]].forEach(([el,tt,z])=>{{ const p=backo(cl((t-tt)/0.45)); el.style.opacity = gp ? cl((t-tt)/0.15)*(1-cl((t-G_PRIME+0.1)/0.25)) : 0; el.style.transform=`translateZ(${{z*p}}px)`; }});
  // callouts on the Quick Quiz screen
  ['co0','co1','co2'].forEach((id,k)=>{{ const el=$(id), p=cl((t-CALL[k])/0.35); el.style.opacity = (t<S_RUN) ? cl(p*3)*(1-cl((t-S_RUN+0.2)/0.2)) : 0;
    el.style.transform=`translateX(${{(1-backo(p))*120}}px) scale(${{0.9+0.1*backo(p)}})`; }});
  // ---- sample run ----
  const rn=$('run'); rn.style.opacity = (t>=S_RUN && t<S_GAME) ? cl((t-S_RUN)/0.2)*(1-cl((t-S_GAME+0.15)/0.15)) : 0;
  let score=0, lives=3;
  document.querySelectorAll('.rq').forEach(el=>{{ const k=+el.dataset.k, t0=RUN0+k*RUN_D, lt=t-t0, tap=t0+RUN_D*0.45;
    let y = k===0 ? 0 : 800*(1-io(cl((t-(t0-0.22))/0.22)));
    if(lt>RUN_D-0.22 && k<RUNN-1) y = -800*io(cl((lt-(RUN_D-0.22))/0.22));
    if(t<RUN0 && k>0) y=800;
    el.style.transform=`translateY(${{y}}px)`;
    el.querySelector('.rbar b').style.width = `${{100*(1-cl((t-Math.max(t0,S_RUN))/(RUN_D*0.45)))}}%`;
    el.querySelectorAll('.o').forEach(o=>{{ const pk=o.dataset.pick==='1', ok=o.dataset.ok==='1', on=t>=tap, q=cl((t-tap)/0.2);
      if(on && pk && ok){{ o.style.background='#0D9488'; o.style.borderColor='#2DD4BF'; o.style.color='#fff'; o.style.transform=`scale(${{0.94+0.06*backo(q)}})`; }}
      else if(on && pk && !ok){{ o.style.background='#E5484D'; o.style.borderColor='#FF8A7E'; o.style.color='#fff'; o.style.transform=`translateX(${{10*Math.sin((t-tap)*50)*(1-q)}}px)`; }}
      else if(on && ok && t>=tap+0.15){{ o.style.background='#CCFBF1'; o.style.borderColor='#2DD4BF'; o.style.color='#0F766E'; o.style.transform='none'; }}
      else {{ o.style.background='#fff'; o.style.borderColor='#E3DACB'; o.style.color='#1B1D33'; o.style.transform='none'; }} }});
    if(t>=tap){{ const pk=el.querySelector('.o[data-pick="1"]'); if(pk.dataset.ok==='1') score++; else lives--; }} }});
  $('scv').textContent=score; const bump=document.querySelectorAll('.rq');
  document.querySelectorAll('#hud .hp i').forEach((h,j)=>{{ h.style.opacity = j<lives ? 1 : 0.18; }});
  let lastTap=-9; for(let k=0;k<RUNN;k++){{ const tp=RUN0+k*RUN_D+RUN_D*0.45; if(t>=tp) lastTap=tp; }}
  $('scv').style.transform=`scale(${{1+0.35*(1-ease(cl((t-lastTap)/0.3)))}})`;
  $('gameover').style.opacity = rn.style.opacity;
  // ---- Prime Pop bubbles ----
  document.querySelectorAll('.bub').forEach(el=>{{ const k=+el.dataset.k, prime=el.dataset.p==='1', a=G_PRIME+0.05*k, p=cl((t-a)/0.35);
    const popT = G_PRIME+0.55+0.16*k, pp=cl((t-popT)/0.25), live=t>=G_PRIME && t<S_SAME;
    let o = live ? cl(p*2) : 0, s = 0.6+0.4*backo(p);
    if(prime && t>=popT){{ s *= 1+0.5*pp; o *= 1-pp; el.querySelector('i').style.opacity = 1-pp; el.querySelector('i').style.transform=`scale(${{1+0.8*pp}})`; }} else el.querySelector('i').style.opacity=0;
    el.style.opacity=o; el.style.transform=`translate(${{8*Math.sin(t*1.7+k)}}px,${{-14*Math.sin(t*1.3+k*0.7)}}px) scale(${{s}})`; }});
  // ---- same thumb, same scroll, now it counts ----
  const sm=$('same'); sm.style.opacity = (t>=S_SAME && t<S_FREE) ? cl((t-S_SAME)/0.15)*(1-cl((t-S_FREE+0.12)/0.12)) : 0;
  sm.querySelectorAll('.ln').forEach((el,k)=>{{ const p=cl((t-SAME[k])/0.3); el.style.opacity=cl(p*3);
    el.style.transform = k<2 ? `translateY(${{(1-ease(p))*80}}px)` : `scale(${{2.2-1.2*ease(p)}}) rotate(${{-3*(1-p)-2}}deg)`; }});
  const stp=((t-S_SAME)%0.6)/0.6; $('sthumb').style.opacity=0.9*(1-stp*0.7); $('sthumb').style.transform=`translateY(${{-170*ease(stp)}}px)`;
  // ---- free ----
  const s1=$('st1'), p1=cl((t-FREE1)/0.3); s1.style.opacity = (t>=FREE1 && t<QR_T) ? cl(p1*3)*(1-cl((t-WEEK_T)/0.2)) : 0; s1.style.transform=`rotate(-10deg) scale(${{2.4-1.4*ease(p1)}})`;
  const bd=$('badge'), bp=cl((t-WEEK_T)/0.45); bd.style.opacity = (t>=WEEK_T && t<QR_T) ? cl(bp*3) : 0; bd.style.transform=`scale(${{0.4+0.6*backo(bp)}}) rotate(${{-10+6*Math.sin(t)+ (t>=FREE2? 8*Math.sin((t-FREE2)*30)*(1-cl((t-FREE2)/0.3)) : 0)}}deg)`;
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
  if(s && t<FOL_T && !(t>=S_SAME && t<S_FREE)){{ sbx.style.display='block'; sbx.textContent=s[2]; }} else sbx.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_quizv2.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "quiz_v2"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    taps = [RUN0 + k * RUN_D + RUN_D * 0.45 for k in range(len(RUNQ))]
    ev = ([["tick", s] for s in snaps[:-1]] + [["stamp", MAIN_T], ["hit", SNAP], ["wipe", S_QQ]]
          + [["stamp", c] for c in CALL] + [["wipe", S_RUN]]
          + [["chime" if RUNQ[k][2] == RUNQ[k][3] else "buzz", taps[k]] for k in range(len(RUNQ))]
          + [["wipe", RUN0 + k * RUN_D - 0.2] for k in range(1, len(RUNQ))]
          + [["wipe", S_GAME], ["tick", G_DAILY], ["tick", G_BRAIN]]
          + [["tickhi", G_PRIME + 0.55 + 0.16 * k] for k, (n, p_) in enumerate(BUB) if p_]
          + [["stamp", SAME[0]], ["stamp", SAME[1]], ["hit", SAME[2]], ["stamp", FREE1], ["stamp", WEEK_T], ["chime", FREE2]]
          + [["wipe", QR_T], ["stamp", CMT_T], ["wordmark", FOL_T], ["chime", FBT + 0.75]])
    json.dump(ev, open(os.path.join(KIT, "out", "quizv2_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_quizv2 as A; A.make_audio('../out/quiz_v2/mix.wav')\" > /dev/null"], check=True)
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
