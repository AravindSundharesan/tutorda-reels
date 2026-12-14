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
BUB = [(17, 1), (42, 0), (47, 1), (49, 0), (13, 1), (16, 0)]   # Prime Pop: primes pop
BUB_XY = [(150, 1378), (276, 1350), (402, 1383), (528, 1350), (654, 1378), (776, 1350)]

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (S_QQ, S_RUN, "INSIDE TUTORDA&rsquo;S NEW APP", "Quick", "Quiz.", "y"),
    (S_RUN, S_GAME, "QUICK QUIZ &middot; SAMPLE RUN", "How far can", "you go?", "y"),
    (S_GAME, S_SAME, "THE GAME TAB", "Out of lives?", "Keep playing.", "y"),
    (S_FREE, QR_T, "THE OFFER", "Start for", "free.", "y"),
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


# hook feed: a realistic reel feed in a phone (AI-generated stock scenes, no faces, no brands); the last card is Quick Quiz
FEED = ["cricket", "biryani", "gaming", "puppy", "beach"]
LIKES = ["48.2K", "12.9K", "203K", "91.4K", "7.3K", "66K", "31.8K"]
ICON_H = '<svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 5.3 3 1.7-1.8 3.2-3 5.3-3 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg>'
ICON_C = '<svg viewBox="0 0 24 24"><path d="M21 12a8.5 8.5 0 0 1-12.6 7.4L3 21l1.7-5A8.5 8.5 0 1 1 21 12z"/></svg>'
ICON_S = '<svg viewBox="0 0 24 24"><path d="M22 3 2 10.5l8 3 3 8z"/></svg>'
feed = []
for i in range(NCARD - 1):
    img = FEED[i % len(FEED)]
    feed.append(f'<div class="fc" data-i="{i}"><img src="{shot("feed/" + img + ".jpg")}"><div class="shade"></div>'
                f'<div class="rtop"><b>Reels</b><svg viewBox="0 0 24 24"><rect x="3" y="6" width="18" height="14" rx="3"/><circle cx="12" cy="13" r="3.5"/></svg></div>'
                f'<div class="rail"><div>{ICON_H}<span>{LIKES[i % len(LIKES)]}</span></div><div>{ICON_C}<span>{(i * 137) % 900 + 64}</span></div><div>{ICON_S}<span>Share</span></div></div>'
                f'<div class="meta"><div class="who"><i class="av" style="background:linear-gradient(135deg,{["#F59E0B","#EC4899","#8B5CF6","#10B981","#0EA5E9"][i % 5]},#111)"></i><b></b><span>Follow</span></div><p></p><p style="width:52%"></p></div>'
                f'<div class="pbar"><i style="width:{20 + (i * 23) % 70}%"></i></div></div>')
feed.append(f'<div class="fc qq" data-i="{NCARD - 1}"><img src="{shot("shot03.png")}"></div>')
feed_html = "".join(feed)

heads_html = "".join(
    f'<div class="hd" data-s="{a0}" data-e="{e0}"><div class="kick {c}"><span>{kk}</span></div><div class="l"><span>{a}</span></div><div class="l {c}"><span>{b}</span></div></div>'
    for (a0, e0, kk, a, b, c) in HD)

CHECK = '<svg viewBox="0 0 24 24"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
CROSS = '<svg viewBox="0 0 24 24"><path d="M6 6l12 12M18 6 6 18"/></svg>'
run_html = "".join(
    f'<div class="rq" data-k="{k}"><div class="rh"><span class="chip">&#9889; Quick Quiz</span><span class="qn">Q {k + 1}</span></div><i class="rbar"><b></b></i><div class="rt">{q}</div><div class="ro">'
    + "".join(f'<div class="o" data-j="{j}" data-pick="{1 if j == pk else 0}" data-ok="{1 if j == ok else 0}"><em>{"ABCD"[j]}</em><span>{o}</span><s>{CHECK if j == ok else CROSS}</s>'
              + "".join(f'<u style="--a:{a}deg"></u>' for a in range(0, 360, 45)) + '</div>' for j, o in enumerate(opts))
    + '</div></div>' for k, (q, opts, pk, ok) in enumerate(RUNQ))
GCARDS = [  # exact text from the app's Game tab (shot05)
    ("gd", G_DAILY, "#10B981", "#047857", '<circle cx="12" cy="12" r="8"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1.2"/>', "Daily Challenge", "Today&rsquo;s randomised calculus quiz", ["15 min", "20Q"]),
    ("gb", G_BRAIN, "#F59E0B", "#C2410C", '<path d="M9 4a3 3 0 0 0-3 3 3 3 0 0 0-2 5 3 3 0 0 0 2 5 3 3 0 0 0 6 1V5a2 2 0 0 0-3-1zM15 4a3 3 0 0 1 3 3 3 3 0 0 1 2 5 3 3 0 0 1-2 5 3 3 0 0 1-6 1"/>', "Brain Teaser", "Sequences, patterns &amp; logic puzzles", ["60 sec", "28Q"]),
    ("gp", G_PRIME, "#8B5CF6", "#6366F1", '<rect x="3" y="7" width="18" height="11" rx="5"/><path d="M8 11v3M6.5 12.5h3"/><circle cx="15.5" cy="11.5" r=".9"/><circle cx="17.5" cy="13.5" r=".9"/>', "Prime Pop", "Tap prime bubbles before they escape", ["Maths game"]),
]
gcards_html = "".join(
    f'<div class="gc" id="{i}" data-t="{tt}" style="top:{660 + 196 * k}px"><div class="gi" style="background:linear-gradient(145deg,{c1},{c2})"><svg viewBox="0 0 24 24">{ic}</svg></div>'
    f'<div class="gt"><b>{tt_}</b><p>{sub}</p><div class="gm">' + "".join(f'<span>{m}</span>' for m in meta) + '</div></div></div>'
    for k, (i, tt, c1, c2, ic, tt_, sub, meta) in enumerate(GCARDS))
bub_html = "".join(f'<div class="bub" data-k="{k}" data-p="{p}" style="left:{x}px;top:{y}px"><span>{n}</span><i></i>' + "".join(f'<u style="--a:{a}deg"></u>' for a in range(0, 360, 45)) + '</div>' for k, ((n, p), (x, y)) in enumerate(zip(BUB, BUB_XY)))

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
#grid{{position:absolute;inset:0;z-index:0;background-image:linear-gradient(rgba(141,170,255,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(141,170,255,.07) 2px,transparent 2px);background-size:90px 90px;
  -webkit-mask-image:radial-gradient(ellipse 70% 55% at 50% 45%,#000,transparent 75%)}}
#kick{{position:absolute;left:70px;top:290px;z-index:21;display:flex;align-items:center;gap:14px;background:rgba(229,72,77,.16);border:2px solid rgba(255,107,91,.7);color:#FF8A7E;font-weight:800;font-size:28px;letter-spacing:3px;padding:10px 22px;border-radius:30px;white-space:nowrap}}
#kick i{{width:16px;height:16px;border-radius:50%;background:#FF5B4F;box-shadow:0 0 0 6px rgba(255,91,79,.25)}}
.lk{{position:absolute;left:70px;top:360px;width:800px;height:300px;z-index:20}}
.lk .m{{overflow:hidden;position:absolute}} .lk .m>span{{display:block;white-space:nowrap;font-weight:800}}
#lk0 .n{{left:0;top:-30px;height:330px}} #lk0 .n>span{{font-size:330px;line-height:1;letter-spacing:-14px;color:#FFC83D}}
#lk0 .w{{left:230px;top:22px;height:140px}} #lk0 .w>span{{font-size:130px;line-height:1.05;letter-spacing:-5px;color:#fff}}
#lk0 .j{{left:236px;top:170px;height:90px}} #lk0 .j>span{{font-size:66px;line-height:1.2;letter-spacing:-1px;color:#fff;opacity:.92}}
#lk1 .a{{left:0;top:-10px;height:190px}} #lk1 .a>span{{font-size:180px;line-height:1.02;letter-spacing:-8px;color:#fff}}
#lk1 .b{{left:0;top:170px;height:120px}} #lk1 .b>span{{font-size:100px;line-height:1.1;letter-spacing:-4px;color:#FFC83D}}
#lk2 .a{{left:0;top:-10px;height:170px}} #lk2 .a>span{{font-size:160px;line-height:1.02;letter-spacing:-7px;color:#fff}}
#lk2 .b{{left:0;top:140px;height:170px}} #lk2 .b>span{{font-size:160px;line-height:1.02;letter-spacing:-7px;color:#FFC83D}}
#still{{position:absolute;left:96px;top:676px;z-index:24;background:#E5484D;color:#fff;font-weight:800;font-size:56px;letter-spacing:-1px;padding:10px 28px 14px;border-radius:18px;white-space:nowrap;opacity:0;box-shadow:0 20px 50px rgba(229,72,77,.45)}}
#hstage{{position:absolute;left:0;top:0;width:1080px;height:1920px;perspective:1800px;z-index:6}}
#hp{{position:absolute;left:340px;top:690px;width:480px;height:860px;border-radius:66px;background:#0B0C14;padding:12px;transform-style:preserve-3d;
  box-shadow:0 70px 140px rgba(0,0,0,.85),0 0 0 3px rgba(255,255,255,.10),inset 0 0 0 2px rgba(255,255,255,.06)}}
#hscr{{position:relative;width:456px;height:836px;border-radius:54px;overflow:hidden;background:#000}}
#isl{{position:absolute;left:50%;top:14px;width:120px;height:34px;margin-left:-60px;border-radius:18px;background:#000;z-index:5}}
#ring{{position:absolute;inset:-10px;border-radius:74px;pointer-events:none;box-shadow:0 0 0 0 rgba(255,200,61,0)}}
.fc{{position:absolute;left:0;top:0;width:456px;height:836px;overflow:hidden}}
.fc img{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}}
.fc .shade{{position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.35),rgba(0,0,0,0) 18%,rgba(0,0,0,0) 62%,rgba(0,0,0,.6))}}
.rtop{{position:absolute;left:26px;right:26px;top:56px;display:flex;justify-content:space-between;align-items:center;font-weight:800;font-size:32px}}
.rtop svg{{width:40px;height:40px;fill:none;stroke:#fff;stroke-width:2.2}}
.rail{{position:absolute;right:16px;bottom:150px;display:flex;flex-direction:column;gap:24px;align-items:center}}
.rail div{{display:flex;flex-direction:column;align-items:center;gap:4px}} .rail svg{{width:46px;height:46px;fill:#fff}} .rail span{{font-weight:700;font-size:20px}}
.meta{{position:absolute;left:22px;bottom:44px;width:330px}}
.who{{display:flex;align-items:center;gap:12px}} .av{{width:46px;height:46px;border-radius:50%;border:2px solid #fff}} .who b{{display:block;width:120px;height:16px;border-radius:8px;background:rgba(255,255,255,.9)}}
.who span{{font-weight:700;font-size:20px;border:2px solid rgba(255,255,255,.8);border-radius:10px;padding:2px 12px}}
.meta p{{height:14px;border-radius:7px;background:rgba(255,255,255,.7);margin-top:12px;width:88%}}
.pbar{{position:absolute;left:0;right:0;bottom:0;height:6px;background:rgba(255,255,255,.3)}} .pbar i{{display:block;height:100%;background:#fff}}
.fc.qq{{background:#000}} .fc.qq img{{object-position:top}}
#touch{{position:absolute;left:250px;top:620px;width:90px;height:90px;margin:-45px 0 0 -45px;border-radius:50%;z-index:6;background:rgba(255,255,255,.55);box-shadow:0 0 0 14px rgba(255,255,255,.18);opacity:0}}
#ctr{{position:absolute;left:70px;top:860px;width:250px;z-index:21}}
#ctr .lb{{font-weight:800;font-size:26px;letter-spacing:4px;color:#C9CBE0;line-height:1.3}}
#ctr .nv{{font-weight:800;font-size:150px;letter-spacing:-6px;line-height:1;color:#fff;font-variant-numeric:tabular-nums;margin-top:6px}}
#ctr .ft{{font-weight:600;font-size:24px;color:#8A8FB0;margin-top:4px}}
#ctr .bar{{margin-top:22px;width:200px;height:14px;border-radius:7px;background:rgba(255,255,255,.12);overflow:hidden}} #ctr .bar i{{display:block;height:100%;background:#E5484D;width:0}}
#qtag{{position:absolute;left:60px;top:1180px;z-index:21;opacity:0;width:250px}}
#qtag .c{{display:inline-flex;align-items:center;gap:10px;background:#0D9488;color:#fff;font-weight:800;font-size:30px;padding:10px 18px;border-radius:18px;white-space:nowrap}}
#qtag .s{{font-weight:600;font-size:28px;color:#C9CBE0;margin-top:14px;line-height:1.3}}
/* headings for later scenes */
.hd{{position:absolute;left:70px;top:296px;width:800px;z-index:20}}
.hd .kick{{overflow:hidden;height:58px}} .hd .kick span{{display:inline-block;font-weight:800;font-size:26px;letter-spacing:4px;color:#FFC83D;white-space:nowrap;background:rgba(255,200,61,.12);border:2px solid rgba(255,200,61,.6);border-radius:26px;padding:6px 18px}}
.hd .l{{overflow:hidden;height:122px}} .hd .l span{{display:block;font-weight:800;font-size:112px;line-height:1.06;letter-spacing:-5px;white-space:nowrap}}
.hd .y span{{color:#FFC83D}}
/* phone */
.scene{{position:absolute;left:0;top:560px;width:1080px;height:1000px;perspective:1700px;z-index:8;opacity:0}}
#rig{{position:absolute;inset:0;transform-style:preserve-3d}}
#phone{{position:absolute;left:110px;top:40px;width:{PW}px;height:{PH}px;border-radius:60px;background:#0B0C14;padding:11px;box-shadow:0 70px 140px rgba(0,0,0,.85),0 0 0 3px rgba(255,255,255,.10),0 0 120px rgba(79,70,229,.35);transform-style:preserve-3d}}
#scr{{position:relative;width:100%;height:100%;border-radius:49px;overflow:hidden;background:#000}}
#scr .isl{{position:absolute;left:50%;top:12px;width:104px;height:30px;margin-left:-52px;border-radius:16px;background:#000;z-index:5}}
.ly{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:top;opacity:0}}
/* Quick Quiz stat tiles */
.tile{{position:absolute;left:556px;width:296px;height:172px;z-index:12;border-radius:30px;background:linear-gradient(160deg,#1E2150,#121430);border:3px solid rgba(255,200,61,.55);box-shadow:0 30px 60px rgba(0,0,0,.55);padding:18px 26px;opacity:0}}
.tile b{{display:block;font-weight:800;font-size:84px;line-height:1;color:#FFC83D;letter-spacing:-3px}} .tile b.h{{color:#FF5B4F;font-size:66px;letter-spacing:4px;padding:6px 0 4px}}
.tile span{{display:block;font-weight:700;font-size:34px;color:#fff;margin-top:8px}}
.tile:before{{content:"";position:absolute;right:100%;top:50%;width:56px;height:4px;margin-top:-2px;background:linear-gradient(90deg,rgba(255,200,61,0),#FFC83D)}}
/* sample run */
#run{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:9;opacity:0}}
#rglow{{position:absolute;left:90px;top:620px;width:900px;height:900px;border-radius:50%;background:radial-gradient(closest-side,rgba(13,148,136,.35),rgba(13,148,136,0))}}
#rred{{position:absolute;inset:0;background:radial-gradient(ellipse 80% 60% at 50% 55%,rgba(229,72,77,0) 40%,rgba(229,72,77,.55));opacity:0}}
#hud{{position:absolute;left:110px;top:612px;width:740px;height:96px;display:flex;justify-content:space-between;align-items:center}}
#hud .hp{{display:flex;gap:12px}} #hud .hp svg{{width:66px;height:66px;fill:#FF4D5E;filter:drop-shadow(0 0 14px rgba(255,77,94,.7))}}
#hud .sc{{display:flex;align-items:center;gap:14px;background:#FFC83D;color:#121326;border-radius:48px;padding:6px 30px 6px 26px;box-shadow:0 0 40px rgba(255,200,61,.45)}}
#hud .sc span{{font-weight:800;font-size:28px;letter-spacing:3px}} #hud .sc b{{font-weight:800;font-size:72px;line-height:1;display:inline-block;min-width:46px;text-align:center}}
#deck{{position:absolute;left:110px;top:740px;width:740px;height:660px}}
.ghost{{position:absolute;left:0;top:0;width:740px;height:620px;border-radius:44px;background:#181B40;border:3px solid rgba(141,170,255,.25)}}
.rq{{position:absolute;left:0;top:0;width:740px;height:620px;border-radius:44px;padding:30px 34px;background:linear-gradient(165deg,#23275C,#141632);border:3px solid rgba(141,170,255,.45);box-shadow:0 40px 90px rgba(0,0,0,.6);opacity:0}}
.rh{{display:flex;justify-content:space-between;align-items:center}}
.rh .chip{{font-weight:800;font-size:30px;color:#FFC83D;background:rgba(255,200,61,.12);padding:6px 18px;border-radius:20px}} .rh .qn{{font-weight:800;font-size:30px;color:#C9CBE0;letter-spacing:2px}}
.rbar{{display:block;height:10px;border-radius:5px;background:rgba(255,255,255,.12);overflow:hidden;margin-top:18px}} .rbar b{{display:block;height:100%;width:100%;background:linear-gradient(90deg,#2DD4BF,#FFC83D)}}
.rt{{font-weight:800;font-size:118px;letter-spacing:-3px;color:#fff;text-align:center;margin:26px 0 26px;white-space:nowrap;line-height:1.1}} .rt sup{{font-size:66px}}
.ro{{display:grid;grid-template-columns:1fr 1fr;gap:20px}}
.o{{position:relative;height:126px;border-radius:28px;background:#2A2E66;border:3px solid rgba(141,170,255,.4);display:flex;align-items:center;gap:20px;padding:0 24px;font-weight:800;font-size:58px;color:#fff}}
.o em{{font-style:normal;width:62px;height:62px;border-radius:50%;background:rgba(255,255,255,.14);color:#C9D3FF;font-size:30px;display:flex;align-items:center;justify-content:center;flex:none}}
.o s{{position:absolute;right:18px;top:50%;margin-top:-28px;width:56px;height:56px;border-radius:50%;background:#fff;opacity:0;display:flex;align-items:center;justify-content:center}}
.o s svg{{width:38px;height:38px;fill:none;stroke-width:3.6;stroke-linecap:round;stroke-linejoin:round}}
.o[data-ok="1"] s svg{{stroke:#0D9488}} .o[data-ok="0"] s svg{{stroke:#E5484D}}
.o u,.bub u{{position:absolute;left:50%;top:50%;width:14px;height:14px;margin:-7px;border-radius:50%;background:#FFC83D;opacity:0}}
.fl{{position:absolute;z-index:11;font-weight:800;font-size:76px;opacity:0;white-space:nowrap;text-shadow:0 8px 24px rgba(0,0,0,.5)}}
#gameover{{position:absolute;left:110px;top:1418px;width:740px;text-align:center;font-weight:700;font-size:28px;letter-spacing:3px;color:#C9CBE0;opacity:0}}
/* game tab cards */
.gc{{position:absolute;left:226px;width:626px;height:176px;z-index:12;display:flex;align-items:center;gap:24px;padding:0 26px;border-radius:32px;background:linear-gradient(160deg,rgba(38,42,92,.96),rgba(22,24,52,.96));border:3px solid rgba(141,170,255,.35);box-shadow:0 30px 70px rgba(0,0,0,.6);opacity:0}}
.gi{{width:112px;height:112px;border-radius:30px;flex:none;display:flex;align-items:center;justify-content:center;box-shadow:0 12px 30px rgba(0,0,0,.4)}}
.gi svg{{width:62px;height:62px;fill:none;stroke:#fff;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}}
.gt b{{display:block;font-weight:800;font-size:46px;color:#fff;line-height:1.1;white-space:nowrap}} .gt p{{font-weight:600;font-size:27px;color:#C9CBE0;margin-top:4px;white-space:nowrap}}
.gm{{display:flex;gap:10px;margin-top:10px}} .gm span{{font-weight:700;font-size:22px;color:#E4E7FF;background:rgba(255,255,255,.1);border-radius:12px;padding:3px 12px}}
/* prime pop bubbles */
.bub{{position:absolute;width:124px;height:124px;margin:-62px 0 0 -62px;border-radius:50%;z-index:14;opacity:0;display:flex;align-items:center;justify-content:center;
  background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.95),rgba(167,139,250,.75) 45%,rgba(99,102,241,.9));box-shadow:0 18px 40px rgba(0,0,0,.45),inset 0 0 0 3px rgba(255,255,255,.5)}}
.bub span{{font-weight:800;font-size:52px;color:#fff;text-shadow:0 3px 10px rgba(30,20,90,.7)}}
.bub i{{position:absolute;inset:-10px;border-radius:50%;border:8px solid #FFC83D;opacity:0}}
#ppl{{position:absolute;left:110px;top:1248px;width:800px;z-index:14;font-weight:800;font-size:30px;letter-spacing:3px;color:#C4B5FD;opacity:0}}
/* same thumb */
#same{{position:absolute;left:0;top:0;width:1080px;height:1920px;z-index:16;opacity:0}}
#same .ln{{position:absolute;left:70px;width:800px;font-weight:800;font-size:112px;letter-spacing:-5px;white-space:nowrap;color:#fff;opacity:0}}
#same .now{{position:absolute;left:100px;top:1384px;width:730px;text-align:center;font-weight:800;font-size:104px;letter-spacing:-4px;color:#121326;background:#FFC83D;border-radius:30px;padding:8px 0 14px;opacity:0;box-shadow:0 30px 80px rgba(255,200,61,.35)}}
.sp{{position:absolute;top:700px;width:330px;height:640px;border-radius:52px;background:#0B0C14;padding:10px;box-shadow:0 50px 100px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.1)}}
.sp .in{{position:relative;width:100%;height:100%;border-radius:43px;overflow:hidden}} .sp img{{width:100%;height:100%;object-fit:cover;object-position:top;display:block}}
.sp .lab{{position:absolute;left:50%;top:-62px;transform:translateX(-50%);font-weight:800;font-size:30px;letter-spacing:3px;white-space:nowrap;padding:6px 18px;border-radius:20px}}
.sp .tp{{position:absolute;left:50%;top:70%;width:70px;height:70px;margin:-35px;border-radius:50%;background:rgba(255,255,255,.6);box-shadow:0 0 0 12px rgba(255,255,255,.18);z-index:3}}
/* free */
.fr2{{position:absolute;left:110px;width:740px;height:176px;z-index:12;display:flex;align-items:center;gap:24px;padding:0 28px;border-radius:34px;background:linear-gradient(160deg,#1F2352,#131531);border:3px solid rgba(45,212,191,.45);box-shadow:0 30px 70px rgba(0,0,0,.55);opacity:0}}
.fr2 .gi{{width:104px;height:104px}} .fr2 .gt b{{font-size:48px}} .fr2 .gt p{{font-size:28px}}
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
<div class="spot" id="sp1" style="width:1000px;height:1200px;background:radial-gradient(closest-side,rgba(79,70,229,.55),rgba(79,70,229,0))"></div>
<div class="spot" id="sp2" style="width:760px;height:760px;background:radial-gradient(closest-side,rgba(255,200,61,.20),rgba(255,200,61,0))"></div>
<div id="heat"></div>
<div class="wm"><b>Tutor</b><i>DA</i></div>
<div id="grid"></div>
<div id="kick"><i></i>JEE MAIN 2027 &middot; STARTS 20 JAN</div>
<div class="lk" id="lk0"><div class="m n"><span>5</span></div><div class="m w"><span>WEEKS</span></div><div class="m j"><span>to JEE Main.</span></div></div>
<div class="lk" id="lk1"><div class="m a"><span>Fine.</span></div><div class="m b"><span>Keep scrolling.</span></div></div>
<div class="lk" id="lk2"><div class="m a"><span>Scroll</span></div><div class="m b"><span>this.</span></div></div>
<div id="still">Still scrolling?</div>
<div id="ctr"><div class="lb">REELS<br>SCROLLED</div><div class="nv" id="ctrn">1</div><div class="ft">in this reel</div><div class="bar"><i id="ctrb"></i></div></div>
<div id="qtag"><div class="c">&#10003; Quick Quiz</div><div class="s">in TutorDA&rsquo;s<br>new app</div></div>
<div id="hstage"><div id="hp"><div id="hscr">{feed_html}<div id="isl"></div><div id="touch"></div></div><div id="ring"></div></div></div>
{heads_html}
<div class="scene" id="scene"><div id="rig">
 <div id="phone"><div id="scr"><img class="ly" data-b="0" src="{shot('shot03.png')}"><img class="ly" data-b="1" src="{shot('shot05.png')}"><div class="isl"></div></div></div>
</div></div>
<div class="tile" id="co0" style="top:700px"><b>1</b><span>question</span></div>
<div class="tile" id="co1" style="top:900px"><b>10s</b><span>to answer</span></div>
<div class="tile" id="co2" style="top:1100px"><b class="h">&#9829;&#9829;&#9829;</b><span>lives</span></div>
<div id="run"><div id="rglow"></div><div id="rred"></div>
 <div id="hud"><div class="hp"><svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 5.3 3 1.7-1.8 3.2-3 5.3-3 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg><svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 5.3 3 1.7-1.8 3.2-3 5.3-3 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg><svg viewBox="0 0 24 24"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.7 4.5c2.1 0 3.6 1.2 5.3 3 1.7-1.8 3.2-3 5.3-3 3.7 0 5.8 3.9 4.3 7.3C19.5 16.4 12 21 12 21z"/></svg></div><div class="sc"><span>SCORE</span><b id="scv">0</b></div></div>
 <div id="deck"><div class="ghost" id="gh2"></div><div class="ghost" id="gh1"></div>{run_html}</div>
 <div class="fl" id="plus" style="color:#FFC83D">+1</div><div class="fl" id="minus" style="color:#FF5B4F">&minus;1 &#9829;</div>
 <div id="gameover">SAMPLE QUESTIONS &middot; QUICK QUIZ STYLE</div></div>
{gcards_html}
<div id="ppl">TAP THE PRIMES &rarr;</div>
{bub_html}
<div id="same"><div class="ln" id="sl1" style="top:316px">Same thumb.</div><div class="ln" id="sl2" style="top:436px;color:#fff">Same scroll.</div>
 <div class="sp" id="spl" style="left:110px"><div class="lab" style="background:rgba(255,255,255,.12);color:#C9CBE0">REELS</div><div class="in"><img src="{shot('feed/puppy.jpg')}"><div class="tp"></div></div></div>
 <div class="sp" id="spr" style="left:496px"><div class="lab" style="background:#FFC83D;color:#121326">QUICK QUIZ</div><div class="in"><img src="{shot('shot03.png')}"><div class="tp"></div></div></div>
 <div class="now" id="snow">Now it counts.</div></div>
<div class="fr2" id="fr1" style="top:680px"><div class="gi" style="background:linear-gradient(145deg,#2DD4BF,#0D9488)"><svg viewBox="0 0 24 24"><path d="M4 5.5A2.5 2.5 0 0 1 6.5 3H20v15H6.5A2.5 2.5 0 0 0 4 20.5zM4 20.5A2.5 2.5 0 0 0 6.5 23H20v-5"/></svg></div><div class="gt"><b>Every lesson</b><p>in every course</p></div><div class="pill">FREE</div></div>
<div class="fr2" id="fr2" style="top:880px"><div class="gi" style="background:linear-gradient(145deg,#FFC83D,#E8641B)"><svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="16" rx="3"/><path d="M3 10h18M8 3v4M16 3v4"/></svg></div><div class="gt"><b>First week</b><p>of the subscription</p></div><div class="pill">FREE</div></div>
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
  $('heat').style.opacity = t<SNAP ? (t>=KEEP_T?0.9:0.45)+0.35*Math.sin(t*(t>=KEEP_T?9:3)) : 0;
  let fl=0; for(const k of [SNAP, S_RUN, S_GAME, SAME[2], S_FREE]) if(t>=k) fl=Math.max(fl,(k===SNAP||k===SAME[2]?0.7:0.35)*(1-cl((t-k)/0.2)));
  $('flash').style.opacity=fl;
  // ---- h_hook: lockup + a phone with a real-looking feed that will not stop ----
  const h_hook=t<S_QQ+0.5;
  $('grid').style.opacity = t<S_QQ ? 1 : 0.4;
  $('grid').style.backgroundPosition = `0 ${{-feedPos(t)*90}}px`;
  const kk=$('kick'); kk.style.display = t<SNAP-0.4 ? 'flex':'none'; kk.querySelector('i').style.opacity = 0.4+0.6*Math.abs(Math.sin(t*4));
  const h_BUT_T=SNAP-0.68;
  const h_LK=[[0,FINE_T-0.05],[FINE_T,h_BUT_T],[h_BUT_T,S_QQ+0.1]];
  h_LK.forEach(([s0,e0],k)=>{{ const el=$('lk'+k), vis=t>=s0-0.01&&t<e0+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('.m>span').forEach((h_sp,j)=>{{ const pin = (k===0)?1:io(cl((t-s0-j*0.08)/0.28)), pout=io(cl((t-(e0-0.12)-j*0.03)/0.22));
      const d = k===1&&j===1 ? cl((t-KEEP_T+0.1)/0.25) : 1; const p2 = k===1&&j===1 ? io(d) : pin;
      h_sp.style.transform=`translateY(${{(1-p2)*105 - pout*105}}%)`; }}); }});
  // the 5 breathes, WEEKS lands with the calendar beat
  const h_fv=$('lk0').querySelector('.n>span'); h_fv.style.transform += ` scale(${{1+0.03*Math.max(0,Math.sin(t*5))}})`; h_fv.style.transformOrigin='left 60%';
  const stl=$('still'), h_sp=cl((t-STILL_T)/0.28); stl.style.opacity = t<FINE_T-0.05 ? cl(h_sp*3) : 0; stl.style.transform=`rotate(-6deg) scale(${{2.3-1.3*ease(h_sp)}})`;
  // phone + feed
  const h_fpos=feedPos(t), h_CH=836, h_hp=$('hp'), h_stg=$('hstage');
  const h_sn=cl((t-SNAP)/0.5), h_brake=t>=SNAP?Math.sin(h_sn*Math.PI)*(1-h_sn)*0.08:0;
  document.querySelectorAll('.fc').forEach(el=>{{ const i=+el.dataset.i, y=(i-h_fpos-h_brake)*h_CH; el.style.transform=`translateY(${{y}}px)`; el.style.display=(y>-h_CH&&y<h_CH)?'block':'none';
    const moving = SNAPS.some(s=>t>=s&&t<s+0.26); el.style.filter = moving ? `blur(${{t>=KEEP_T?7:4}}px)` : 'none'; }});
  const h_zoomIn = t>=FINE_T ? 0.06*io(cl((t-FINE_T)/0.6)) : 0;
  const h_face = io(cl((t-SNAP+0.05)/0.45));
  const h_mv=io(cl((t-S_QQ)/0.45));
  let h_ry = (-16+3*Math.sin(t*0.9))*(1-h_face) + (-8+4*Math.sin(t*0.5))*h_mv*0, h_rx = (7+1.5*Math.sin(t*0.7))*(1-h_face) + 6*h_mv, h_rz=(-2)*(1-h_face);
  h_ry = h_ry*(1-h_mv) + (-8+4*Math.sin(t*0.5))*h_mv;
  const h_shake = (t>=KEEP_T && t<SNAP) ? 4*Math.sin(t*41) : 0;
  const h_sc=(1+h_zoomIn+0.05*h_face*(1-h_mv))*(1-h_mv) + 0.833*h_mv;
  h_hp.style.transform=`translate(${{-270*h_mv+h_shake}}px,${{-108*h_mv}}px) rotateY(${{h_ry}}deg) rotateX(${{h_rx}}deg) rotateZ(${{h_rz}}deg) scale(${{h_sc}})`;
  h_stg.style.display = h_hook?'block':'none'; h_stg.style.opacity = t<S_QQ+0.4 ? 1 : 1-cl((t-S_QQ-0.4)/0.1);
  $('ring').style.boxShadow = (t>=SNAP && t<S_QQ+0.4) ? `0 0 0 ${{6+18*(1-ease(h_sn))}}px rgba(255,200,61,${{0.95-0.45*h_sn}}), 0 0 90px rgba(255,200,61,.35)` : 'none';
  const h_tc=$('touch'), h_per=t>=KEEP_T?0.3:0.72, h_ph=((t-0.35)%h_per+h_per)%h_per/h_per; h_tc.style.opacity = t<SNAP-0.25 ? 0.85*(1-h_ph) : 0; h_tc.style.transform=`translateY(${{-300*ease(h_ph)}}px) scale(${{1-0.3*h_ph}})`;
  // counter: counts the reels this video actually scrolls past
  const h_n=1+SNAPS.filter(s=>t>=s+0.13).length - (t>=SNAP-0.3+0.13?1:0); const h_ce=$('ctr');
  h_ce.style.opacity = t<SNAP ? 1 : 1-cl((t-SNAP)/0.15); $('ctrn').textContent=h_n;
  const h_lastS = Math.max(...SNAPS.filter(s=>t>=s+0.13).concat([-9]));
  $('ctrn').style.transform=`scale(${{1+0.18*(1-ease(cl((t-h_lastS-0.13)/0.25)))}})`; $('ctrn').style.color = t>=KEEP_T ? '#FF6B5B' : '#fff';
  $('ctrb').style.width = `${{100*cl(t/SNAP)}}%`;
  const h_qg=$('qtag'), h_qp=cl((t-SNAP-0.1)/0.35); h_qg.style.opacity = t<S_QQ+0.1 ? cl(h_qp*3) : 1-cl((t-S_QQ-0.1)/0.2); h_qg.style.transform=`translateX(${{(1-backo(h_qp))*-80}}px)`;
  // ---- headings for later scenes ----
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3; el.style.display=vis?'block':'none'; if(!vis) return;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=ease(cl((t-s-j*0.06)/0.3)), pout=ease(cl((t-(e-0.15)-j*0.03)/0.25));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // ---- phone: Quick Quiz (0) and the Game tab (1) ----
  const inPhone = (t>=S_QQ+0.4 && t<S_RUN) || (t>=S_GAME && t<S_SAME);
  $('scene').style.opacity = inPhone ? (t>=S_GAME ? cl((t-S_GAME)/0.2) : 1) : 0;
  const sb = t<S_RUN ? 0 : 1;
  document.querySelectorAll('.ly').forEach(el=>{{ el.style.opacity = (+el.dataset.b===sb)?1:0; }});
  const pst = t<S_RUN ? S_QQ+0.4 : S_GAME, psince=t-pst;
  const whip = t>=S_GAME ? 30*(1-ease(cl(psince/0.6))) : 0;
  const pry = (t<S_RUN? -8 : -22) + 4*Math.sin(t*0.5) + whip, prx = 6+2*Math.sin(t*0.4), pz = t>=S_GAME ? -120*ease(cl((t-G_DAILY)/0.5)) : 0;
  $('rig').style.transform=`translateZ(${{pz}}px) rotateY(${{pry}}deg) rotateX(${{prx}}deg)`;
  // stat tiles on the Quick Quiz screen
  ['co0','co1','co2'].forEach((id,k)=>{{ const el=$(id), p=cl((t-CALL[k])/0.4); el.style.opacity = (t<S_RUN) ? cl(p*3)*(1-cl((t-S_RUN+0.2)/0.2)) : 0;
    el.style.transform=`translateX(${{(1-backo(p))*140}}px) scale(${{0.92+0.08*backo(p)}})`;
    el.querySelector('b').style.transform=`scale(${{1+0.25*(1-ease(cl((t-CALL[k]-0.1)/0.35)))}})`; el.querySelector('b').style.transformOrigin='left center'; }});
  // ---- sample run: a card deck, real lives and score ----
  const rn=$('run'); rn.style.opacity = (t>=S_RUN && t<S_GAME) ? cl((t-S_RUN)/0.2)*(1-cl((t-S_GAME+0.15)/0.15)) : 0;
  let score=0, lives=3, lastOk=-9, lastBad=-9, okBtn=null, badBtn=null;
  document.querySelectorAll('.rq').forEach(el=>{{ const k=+el.dataset.k, t0=RUN0+k*RUN_D, tap=t0+RUN_D*0.45;
    const inP = k===0 ? ease(cl((t-S_RUN)/0.3)) : io(cl((t-(t0-0.2))/0.22));
    const outP = k<RUNN-1 ? io(cl((t-(t0+RUN_D-0.2))/0.22)) : 0;
    el.style.opacity = Math.min(cl(inP*2), 1-outP);
    el.style.transform = `translate(${{-220*outP}}px,${{(1-inP)*48 - 260*outP}}px) rotate(${{-9*outP}}deg) scale(${{0.95+0.05*inP}})`;
    el.querySelector('.rbar b').style.width = `${{100*(1-cl((t-Math.max(t0,S_RUN))/(RUN_D*0.45)))}}%`;
    const shake = 0;
    el.querySelectorAll('.o').forEach(o=>{{ const pk=o.dataset.pick==='1', ok=o.dataset.ok==='1', on=t>=tap, q=cl((t-tap)/0.25);
      const sv=o.querySelector('s'); sv.style.opacity=0;
      o.querySelectorAll('u').forEach(u=>{{ u.style.opacity=0; }});
      if(on && pk && ok){{ o.style.background='#0D9488'; o.style.borderColor='#5EEAD4'; o.style.boxShadow='0 0 40px rgba(45,212,191,.6)'; o.style.transform=`scale(${{0.92+0.08*backo(q)}})`; sv.style.opacity=1;
        o.querySelectorAll('u').forEach(u=>{{ const a=parseFloat(u.style.getPropertyValue('--a'))*Math.PI/180, r=30+150*ease(q); u.style.opacity=1-q; u.style.transform=`translate(${{Math.cos(a)*r}}px,${{Math.sin(a)*r*0.6}}px) scale(${{1-0.5*q}})`; }});
        okBtn=o; lastOk=tap; }}
      else if(on && pk && !ok){{ o.style.background='#E5484D'; o.style.borderColor='#FF8A7E'; o.style.boxShadow='0 0 40px rgba(229,72,77,.6)'; o.style.transform=`translateX(${{14*Math.sin((t-tap)*55)*(1-q)}}px)`; sv.style.opacity=1; badBtn=o; lastBad=tap; }}
      else if(on && ok && t>=tap+0.12){{ o.style.background='#2A2E66'; o.style.borderColor='#2DD4BF'; o.style.boxShadow='inset 0 0 0 3px #2DD4BF'; o.style.transform='none'; sv.style.opacity=0.9; }}
      else {{ o.style.background='#2A2E66'; o.style.borderColor='rgba(141,170,255,.4)'; o.style.boxShadow='none'; o.style.transform= (on||t<t0) ? 'none' : 'none'; }} }});
    if(t>=tap){{ if(el.querySelector('.o[data-pick="1"]').dataset.ok==='1') score++; else lives--; }} }});
  // deck ghosts behind the live card
  [['gh1',1],['gh2',2]].forEach(([id,d])=>{{ const g=$(id), left=RUNN-1-Math.max(0,Math.floor((t-RUN0)/RUN_D)); g.style.opacity = rn.style.opacity*(left>=d?0.75/d:0);
    g.style.transform=`translateY(${{d*34}}px) scale(${{1-d*0.05}})`; }});
  $('scv').textContent=score;
  document.querySelectorAll('#hud .hp svg').forEach((h,j)=>{{ const lost=j>=lives, lp=cl((t-lastBad)/0.35); h.style.opacity = lost ? 0.18 : 1;
    h.style.transform = lost ? `scale(${{1+0.6*(1-lp)}}) rotate(${{20*(1-lp)}}deg)` : `scale(${{1+0.06*Math.sin(t*8)}})`; }});
  $('scv').style.transform=`scale(${{1+0.45*(1-ease(cl((t-lastOk)/0.35)))}})`;
  const pl=$('plus'), pq=cl((t-lastOk)/0.6); pl.style.opacity = (t>=lastOk && pq<1 && t<S_GAME) ? 1-pq*pq : 0;
  pl.style.left = `${{560+160*pq}}px`; pl.style.top=`${{1150-480*ease(pq)}}px`; pl.style.transform=`scale(${{1.3-0.5*pq}})`;
  const mi=$('minus'), mq=cl((t-lastBad)/0.7); mi.style.opacity = (t>=lastBad && mq<1 && t<S_GAME) ? 1-mq*mq : 0;
  mi.style.left = `${{430-260*mq}}px`; mi.style.top=`${{1150-480*ease(mq)}}px`;
  $('rred').style.opacity = t>=lastBad ? 0.9*(1-cl((t-lastBad)/0.45)) : 0;
  $('gameover').style.opacity = rn.style.opacity;
  // ---- Game tab: big readable cards (the app's own words), then Prime Pop ----
  document.querySelectorAll('.gc').forEach(el=>{{ const tt=+el.dataset.t, p=cl((t-tt)/0.45), on=t>=S_GAME&&t<S_SAME;
    el.style.opacity = on ? cl(p*3)*(1-cl((t-S_SAME+0.15)/0.15)) : 0;
    el.style.transform=`translateX(${{(1-backo(p))*260}}px) rotate(${{(1-ease(p))*4}}deg)`;
    el.querySelector('.gi').style.transform=`scale(${{1+0.3*(1-ease(cl((t-tt-0.15)/0.35)))}}) rotate(${{(1-ease(cl((t-tt-0.1)/0.4)))*-14}}deg)`; }});
  $('ppl').style.opacity = (t>=G_PRIME+0.2 && t<S_SAME) ? cl((t-G_PRIME-0.2)/0.2)*(1-cl((t-S_SAME+0.15)/0.15)) : 0;
  document.querySelectorAll('.bub').forEach(el=>{{ const k=+el.dataset.k, prime=el.dataset.p==='1', a=G_PRIME+0.15+0.05*k, p=cl((t-a)/0.3);
    const popT = G_PRIME+0.5+0.1*k, pp=cl((t-popT)/0.3), live=t>=G_PRIME && t<S_SAME;
    let o = live ? cl(p*2)*(1-cl((t-S_SAME+0.15)/0.15)) : 0, sc = 0.5+0.5*backo(p);
    const ring=el.querySelector('i'); ring.style.opacity=0;
    el.querySelectorAll('u').forEach(u=>{{ u.style.opacity=0; }});
    if(prime && t>=popT){{ sc *= 1+0.4*pp; o *= 1-pp; ring.style.opacity = (1-pp)*(live?1:0); ring.style.transform=`scale(${{1+0.9*pp}})`;
      el.querySelectorAll('u').forEach(u=>{{ const an=parseFloat(u.style.getPropertyValue('--a'))*Math.PI/180, r=60+90*ease(pp); u.style.opacity=(1-pp)*(live?1:0); u.style.transform=`translate(${{Math.cos(an)*r}}px,${{Math.sin(an)*r}}px)`; }}); }}
    el.style.opacity=o; el.style.transform=`translate(${{6*Math.sin(t*1.7+k)}}px,${{-12*Math.sin(t*1.3+k*0.7)}}px) scale(${{sc}})`; }});
  // ---- same thumb, same scroll: two phones; then "Now it counts." ----
  const sm=$('same'); sm.style.opacity = (t>=S_SAME && t<S_FREE) ? cl((t-S_SAME)/0.15)*(1-cl((t-S_FREE+0.12)/0.12)) : 0;
  [['sl1',SAME[0]],['sl2',SAME[1]]].forEach(([id,tt])=>{{ const p=cl((t-tt)/0.3); $(id).style.opacity=cl(p*3); $(id).style.transform=`translateY(${{(1-ease(p))*70}}px)`; }});
  $('sl2').style.color = t>=SAME[1] ? '#FFC83D' : '#fff';
  const np=cl((t-SAME[2])/0.35);
  [['spl',SAME[0],-1],['spr',SAME[1],1]].forEach(([id,tt,dir])=>{{ const el=$(id), p=cl((t-tt+0.25)/0.45);
    const dim = id==='spl' ? np : 0, glow = id==='spr' ? np : 0;
    el.style.opacity = cl(p*2)*(1-0.55*dim); el.style.filter = id==='spl' ? `grayscale(${{dim}})` : 'none';
    el.style.transform = `translateY(${{(1-ease(p))*120}}px) rotate(${{dir*(4-2*glow)}}deg) scale(${{(1-0.06*dim)*(1+0.05*glow)}})`;
    el.style.boxShadow = glow>0 ? `0 50px 100px rgba(0,0,0,.8),0 0 0 ${{4+10*glow}}px rgba(255,200,61,${{0.9*glow}}),0 0 90px rgba(255,200,61,${{0.4*glow}})` : '0 50px 100px rgba(0,0,0,.8),0 0 0 3px rgba(255,255,255,.1)';
    const tp=el.querySelector('.tp'), ph=((t-S_SAME)%0.7)/0.7; tp.style.opacity = t<SAME[2] ? 0.9*(1-ph) : 0; tp.style.transform=`translateY(${{-260*ease(ph)}}px)`; }});
  const sn2=$('snow'); sn2.style.opacity=cl(np*3); sn2.style.transform=`scale(${{2.0-1.0*ease(np)}}) rotate(${{-2-3*(1-np)}}deg)`;
  // ---- the offer ----
  [['fr1',S_FREE+0.1,FREE1],['fr2',WEEK_T,FREE2]].forEach(([id,tin,tst])=>{{ const el=$(id), p=cl((t-tin)/0.45), on=t>=S_FREE&&t<QR_T;
    el.style.opacity = on ? cl(p*3) : 0; el.style.transform=`translateX(${{(1-backo(p))*-200}}px)`;
    const pl=el.querySelector('.pill'), q=cl((t-tst)/0.3); pl.style.opacity=cl(q*3); pl.style.transform=`scale(${{2.2-1.2*ease(q)}}) rotate(${{-8*(1-q)}}deg)`; }});
  const lc=$('lcrop'), lp2=cl((t-S_FREE-0.3)/0.5); lc.style.opacity = (t>=S_FREE&&t<QR_T) ? lp2 : 0; lc.style.transform=`translateY(${{(1-ease(lp2))*80}}px)`;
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
          + [["wipe", S_GAME], ["wipe", G_DAILY], ["wipe", G_BRAIN], ["wipe", G_PRIME]]
          + [["tickhi", G_PRIME + 0.5 + 0.1 * k] for k, (n, p_) in enumerate(BUB) if p_]
          + [["stamp", SAME[0]], ["stamp", SAME[1]], ["hit", SAME[2]], ["wipe", S_FREE], ["stamp", FREE1], ["wipe", WEEK_T], ["stamp", FREE2]]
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
