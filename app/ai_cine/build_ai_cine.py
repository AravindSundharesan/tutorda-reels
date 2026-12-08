"""TutorDA LMS AI features promo (AI Solver + Dayzi), cinematic 3D, fear first (Aro, 8 Dec 2026:
"same start with fear, what problem they are facing, what solution we get from our app").
Panic: 11 pm homework, stuck on Q7, the study group leaves you on "seen", tomorrow's plan is ???; "Stop waiting."
sucks it away, then the app: AI Solver (type or snap, every step, share) and Dayzi (picks what to learn next,
tracks progress), every lesson free + first week free, Google Play QR, follow card. No price, no invented numbers.
Usage: python3 build_ai_cine.py [draft] | python3 build_ai_cine.py preview t1 t2 ... [big]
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


# clips: 0 stuck at 11, 1 group/nobody, 2 tomorrow?, 3 stop + two AI helpers, 4 solver type/snap, 5 steps/share, 6 Dayzi,
#        7 free, 8 search, 9 follow
P1, P2 = C[1] - 0.08, C[2] - 0.08
STOP = tw(3, "stop") - 0.06
A = [tw(3, "tutorda's") - 0.15] + [C[k] - 0.08 for k in range(4, 8)]       # app beats 0..4
QR_T, FOL_T = C[8] - 0.08, C[9] - 0.08
BA = A + [QR_T]

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (0, P1, "LATE NIGHT", "Stuck on", "one question.", "r"),
    (P1, P2, "YOUR STUDY GROUP", "Nobody", "replies.", "r"),
    (P2, STOP, "AND TOMORROW?", "What do I", "study next?", "r"),
    (STOP, A[0], "&nbsp;", "Stop", "waiting.", "y"),
    (A[0], A[1], "TUTORDA LMS", "Two AI", "helpers.", "y"),
    (A[1], A[2], "1 · AI SOLVER", "Type or", "snap it.", "y"),
    (A[2], A[3], "1 · AI SOLVER", "Every step,", "shown.", "y"),
    (A[3], A[4], "2 · DAYZI", "Your AI", "mentor.", "y"),
    (A[4], QR_T, "FREE TO START", "First week", "free.", "y"),
]
# panic props: the homework card (clock ticks on), the study-group chat (left on seen), the unknown plan card
CLK = [round(0.4 + 0.55 * k, 3) for k in range(6)]                  # 11:47 -> 11:52
Q7_T = tw(0, "stuck") - 0.05
MSG_T, SEEN_T, NOREP_T = tw(1, "ask") - 0.05, tw(1, "nobody") - 0.05, tw(1, "replies") + 0.1
UNK_ROWS = [("Study next", tw(2, "tomorrow") - 0.05), ("Weak topics", tw(2, "study") - 0.1), ("Revise", tw(2, "next") + 0.1)]

SCREEN = ["shot06.png", "shot06.png", "shot01.png", "shot10.png", "shot02.png"]
# pop-out cards: whole UI cards cut on their own edges. (beat, screenshot, crop x, y, w, h, card width, left, top, depth, delay or None)
SH_T = tw(5, "share") - 0.1
POPS = [
    (0, "shot04.png", 48, 1097, 984, 197, 600, 250, 150, 220, None),   # AISolver · AI-powered math solutions
    (1, "shot06.png", 40, 1505, 1000, 290, 600, 240, 90, 220, None),   # the question box with the camera
    (1, "shot06.png", 40, 1950, 1000, 148, 600, 250, 330, 170, None),  # Solve
    (2, "shot01.png", 117, 431, 846, 1497, 420, 340, 50, 190, None),    # every step
    (2, "shot01.png", 38, 1963, 1004, 134, 560, 260, 800, 240, round(SH_T - A[2], 3)),  # Download · Share · New
    (3, "shot04.png", 40, 760, 1000, 200, 600, 230, 40, 220, None),    # "Your personalised math learning companion"
]
NODES = [("Lesson", tw(6, "picks") - 0.1), ("Quiz", tw(6, "learn") - 0.1), ("Next topic", tw(6, "next") - 0.05)]
PROG_T = tw(6, "tracks") - 0.1
TAGS = [  # (beat, text, page left, page top, word it lands on)
    (1, "Type or snap", 420, 1300, ("4", "snap")),
    (3, "Picks what's next", 380, 1395, ("6", "picks")),
    (4, "Every lesson free", 420, 1300, ("7", "free")),
]
TAGS = [(b, txt, l, t, round(tw(int(c), w) - 0.1 - A[b], 3)) for b, txt, l, t, (c, w) in TAGS]
BADGE_T = tw(7, "week") - 0.1

DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bDaisy\b", "Dayzi")]
clips = json.load(open(os.path.join(KIT, "topics", "ai_cine", "clips.json")))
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
hw_html = (f'<div id="hw"><div class="hh"><span>Homework · Maths</span><b id="clk">11:47 PM</b></div>'
           '<div class="hr ok"><span>5.&nbsp; Factorise x² − 9</span><i>✓</i></div>'
           '<div class="hr ok"><span>6.&nbsp; Solve 2x + 5 = 15</span><i>✓</i></div>'
           f'<div class="hr q7" data-t="{Q7_T}"><span>7.&nbsp; Solve x² − 5x + 6 = 0</span><b class="qq"><i>?</i><i>?</i></b><div class="ring"></div></div></div>')
chat_html = (f'<div id="chat"><div class="ch"><div class="av"><u>R</u><u>S</u><u>K</u></div><span>Class 10 · Study group</span></div>'
             f'<div class="me" data-t="{MSG_T}">anyone solved Q7??<em>11:52 PM</em></div>'
             f'<div class="seen" data-t="{SEEN_T}">Seen by 23</div>'
             f'<div class="norep" data-t="{NOREP_T}">0 replies</div></div>')
unk_html = ('<div id="unk"><div class="uh">TOMORROW&rsquo;S PLAN</div>' + "".join(
    f'<div class="ur" data-t="{t_}"><span>{lab}</span><b><i>?</i><i>?</i><i>?</i></b></div>' for lab, t_ in UNK_ROWS) + '</div>')
nodes_html = ''.join(f'<div class="node" data-t="{t_}" style="left:560px;top:{230 + k * 150}px"><span>{k + 1}</span>{txt}</div>' for k, (txt, t_) in enumerate(NODES))
nodes_html += (f'<svg class="pline" data-t="{NODES[0][1] + 0.1}" data-d="{NODES[2][1] - NODES[0][1]:.3f}" style="position:absolute;left:592px;top:290px" width="40" height="300" viewBox="0 0 40 300">'
               '<path d="M20 0V300" stroke="#FFC83D" stroke-width="6" stroke-dasharray="2 14" stroke-linecap="round" fill="none"/></svg>')
nodes_html += f'<div class="prog" data-t="{PROG_T}" style="left:170px;top:640px"><span>Your progress</span><div><i></i></div></div>'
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
.hd .y span{{color:#FFC83D}} .hd .r span{{color:#FF6B5B}} .hd .kick.y span{{color:#FFC83D}} .hd .kick.r span{{color:#FF8A7E}}
#hw{{position:absolute;left:100px;top:680px;width:740px;z-index:4;background:#F6F1E7;color:#1B1D33;border-radius:28px;padding:26px 34px 20px;box-shadow:0 40px 90px rgba(0,0,0,.7);transform-origin:50% 50%}}
#hw .hh{{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:30px;color:#6B6577;letter-spacing:1px;padding-bottom:12px;border-bottom:3px solid #E3DACB}}
#hw .hh b{{font-weight:800;font-size:34px;color:#E5484D;letter-spacing:2px}}
#hw .hr{{position:relative;display:flex;justify-content:space-between;align-items:center;height:108px;border-bottom:2px dashed #E3DACB;font-weight:600;font-size:44px}}
#hw .hr.ok{{color:#8A8597}} #hw .hr.ok i{{font-style:normal;color:#0D9488;font-weight:800;font-size:44px}}
#hw .q7{{font-weight:700;color:#1B1D33;border-bottom:none}} #hw .qq{{color:#E5484D;font-weight:800;font-size:54px;letter-spacing:4px}} #hw .qq i{{font-style:normal;display:inline-block;opacity:0}}
#hw .ring{{position:absolute;left:-18px;top:8px;width:calc(100% + 36px);height:92px;border:5px solid #E5484D;border-radius:44px;opacity:0;clip-path:inset(0 100% 0 0)}}
#chat{{position:absolute;left:150px;top:900px;width:640px;z-index:6;background:#101426;border:3px solid rgba(255,255,255,.12);border-radius:30px;padding:24px 30px 26px;opacity:0;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#chat .ch{{display:flex;align-items:center;gap:18px;font-weight:700;font-size:32px;color:#C9CBE0;padding-bottom:16px;border-bottom:2px solid rgba(255,255,255,.08)}}
#chat .av{{display:flex}} #chat .av u{{text-decoration:none;width:50px;height:50px;border-radius:50%;margin-right:-12px;display:flex;align-items:center;justify-content:center;font-size:24px;font-weight:800;color:#fff;border:3px solid #101426}}
#chat .av u:nth-child(1){{background:#4F46E5}} #chat .av u:nth-child(2){{background:#0F766E}} #chat .av u:nth-child(3){{background:#B45309}}
#chat .me{{margin:24px 0 0 auto;width:max-content;max-width:520px;background:#4F46E5;color:#fff;font-weight:700;font-size:42px;padding:16px 26px;border-radius:26px 26px 6px 26px;opacity:0}}
#chat .me em{{display:block;font-style:normal;font-size:24px;font-weight:600;color:#C7C4FF;text-align:right;margin-top:4px}}
#chat .seen{{text-align:right;font-weight:600;font-size:30px;color:#8A8FB3;margin-top:10px;opacity:0}}
#chat .norep{{margin-top:18px;text-align:center;font-weight:800;font-size:40px;color:#FF6B5B;letter-spacing:1px;opacity:0}}
.node{{position:absolute;display:flex;align-items:center;gap:16px;font-weight:800;font-size:38px;background:#121326;border:3px solid #FFC83D;color:#fff;padding:12px 26px 12px 14px;border-radius:40px;white-space:nowrap;opacity:0;box-shadow:0 20px 40px rgba(0,0,0,.55)}}
.node span{{width:52px;height:52px;border-radius:50%;background:#FFC83D;color:#121326;display:flex;align-items:center;justify-content:center;font-size:30px}}
.pline{{opacity:0}}
.prog{{position:absolute;width:560px;background:#121326;border:3px solid rgba(255,255,255,.16);border-radius:24px;padding:18px 24px;opacity:0;box-shadow:0 24px 50px rgba(0,0,0,.6)}}
.prog span{{font-weight:700;font-size:30px;color:#C9CBE0}} .prog div{{margin-top:12px;height:22px;border-radius:11px;background:rgba(255,255,255,.12);overflow:hidden}} .prog i{{display:block;height:100%;width:0;background:linear-gradient(90deg,#0D9488,#2DD4BF);border-radius:11px}}
#unk{{position:absolute;left:150px;top:820px;width:620px;z-index:7;background:#0E1022;border:3px solid rgba(255,255,255,.14);border-radius:30px;padding:30px 38px 18px;opacity:0;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#unk .uh{{font-weight:700;font-size:28px;letter-spacing:5px;color:#9EA3C7;margin-bottom:10px}}
#unk .ur{{display:flex;justify-content:space-between;align-items:center;height:86px;border-top:2px solid rgba(255,255,255,.08);font-weight:700;font-size:46px;opacity:0}}
#unk .ur b{{color:#FF5B4F;font-weight:800;font-size:56px;letter-spacing:6px}} #unk .ur i{{font-style:normal;display:inline-block}}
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
{hw_html}
{chat_html}
{unk_html}
<div class="scene" id="scene"><div id="rig">
 <div id="phone"><div id="scr">{screens_html}</div></div>
 {pops_html}
 <div id="nodes" style="position:absolute;inset:0;transform:translateZ(160px)">{nodes_html}</div>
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
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1030px"><img src="{shot('shot10.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:990px;z-index:3"><img src="{shot('shot01.png')}"></div>
</div>
<div id="flash"></div>
<div id="sub"></div>
<script>
const BA={json.dumps(BA)}, SUBS={json.dumps(SUBS)}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={C[9] + 0.05}, P1={P1}, P2={P2}, STOP={STOP}, BADGE_T={BADGE_T}, CLK={json.dumps(CLK)};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.5,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
function beat(t){{ let b=-1; for(let k=0;k<5;k++) if(t>=BA[k]) b=k; return b; }}
function render(t){{
  const b=beat(t), since=b<0?0:t-BA[b], A0=BA[0];
  // ambience: red panic glow until "Stop", indigo spotlights from the app on
  const pa=(t<STOP?1:1-cl((t-STOP)/0.35)); document.getElementById('panic').style.opacity=pa*(0.75+0.25*Math.abs(Math.sin(t*4.2)));
  const so=cl((t-STOP-0.2)/0.8);
  document.getElementById('sp1').style.opacity=so; document.getElementById('sp2').style.opacity=so;
  document.getElementById('sp1').style.transform=`translate(${{40+60*Math.sin(t*0.5)}}px,${{460+40*Math.cos(t*0.4)}}px)`;
  document.getElementById('sp2').style.transform=`translate(${{380+50*Math.cos(t*0.6)}}px,${{960+30*Math.sin(t*0.5)}}px)`;
  document.getElementById('flash').style.opacity = t>=STOP ? 0.65*(1-cl((t-STOP)/0.2)) : 0;
  // headlines: lines rise out of a mask, the old one rises away
  document.querySelectorAll('.hd').forEach(el=>{{ const s=+el.dataset.s, e=+el.dataset.e;
    const vis = t>=s-0.01 && t<e+0.3 && t<QR_T; el.style.display=vis?'block':'none'; if(!vis) return;
    const shake = (t<STOP && t>P2) ? 3*Math.sin(t*37) : 0; el.style.transform=`translateX(${{shake}}px)`;
    el.querySelectorAll('span').forEach((sp,j)=>{{ const pin=s===0?1:ease(cl((t-s-j*0.07)/(s===STOP?0.25:0.45))), pout=ease(cl((t-(e-0.18)-j*0.04)/0.3));
      sp.style.transform=`translateY(${{(1-pin)*110 - pout*110}}%)`; }}); }});
  // panic props: homework (clock ticking, Q7 circled), the chat left on "seen", the unknown plan; "Stop" sucks them away
  const amp = t<STOP ? 1+3*cl((t-2)/7) : 0, suck = io(cl((t-STOP-0.3)/0.5)), tt=Math.min(t,STOP);
  const hw=document.getElementById('hw'); let k=0; for(let i=0;i<CLK.length;i++) if(t>=CLK[i]) k=i;
  document.getElementById('clk').textContent = '11:'+(47+k)+' PM';
  const q7=hw.querySelector('.q7'), q7t=+q7.dataset.t, rp=cl((t-q7t)/0.45);
  hw.querySelector('.ring').style.opacity = rp>0?1:0; hw.querySelector('.ring').style.clipPath=`inset(0 ${{(1-ease(rp))*100}}% 0 0)`;
  hw.querySelectorAll('.qq i').forEach((q,i)=>{{ q.style.opacity = t<q7t+0.2+i*0.15 ? 0 : 0.5+0.5*Math.abs(Math.sin(t*7+i)); q.style.transform=`translateY(${{3*Math.sin(t*21+i*2)}}px)`; }});
  const back = ease(cl((t-P1)/0.45)), hdim = 1-0.65*cl((t-P1)/0.45);
  hw.style.opacity = (1-suck)*hdim; hw.style.filter=`blur(${{(1-hdim)*4}}px)`;
  hw.style.transform=`translate(${{amp*Math.sin(tt*29)+(540-460)*suck}}px,${{-130*back+amp*Math.cos(tt*23)+(1060-850)*suck}}px) rotate(${{-2*back+amp*0.3*Math.sin(tt*17)}}deg) scale(${{(1-0.12*back)*(1-0.9*suck)}})`;
  const ch=document.getElementById('chat'), cu=ease(cl((t-P1-0.05)/0.4)), cdim=1-0.6*cl((t-P2)/0.45);
  if(t<P1 || suck>=1) ch.style.opacity=0; else {{ ch.style.opacity=cu*cdim*(1-suck); ch.style.filter=`blur(${{(1-cdim)*4}}px)`;
    ch.style.transform=`translate(${{amp*Math.sin(tt*31)+(540-470)*suck}}px,${{(1-cu)*140+(1060-1080)*suck}}px) rotate(${{1.5+amp*0.3*Math.sin(tt*19)}}deg) scale(${{1-0.9*suck}})`;
    ch.querySelectorAll('[data-t]').forEach(e=>{{ const q=ease(cl((t-(+e.dataset.t))/0.3)); e.style.opacity=q; e.style.transform=`translateY(${{(1-q)*24}}px)`; }}); }}
  const uk=document.getElementById('unk'), up=ease(cl((t-P2-0.05)/0.4));
  if(t<P2 || suck>=1) uk.style.opacity=0; else {{
    const cx=460, cy=995;
    uk.style.opacity=up*(1-suck);
    uk.style.transform=`translate(${{2*Math.sin(tt*29)+(540-cx)*suck}}px,${{(1-up)*120+(1060-cy)*suck}}px) rotate(${{-2+Math.sin(tt*21)*0.8}}deg) scale(${{1-0.9*suck}})`;
    uk.querySelectorAll('.ur').forEach(r=>{{ const rt=+r.dataset.t, q=ease(cl((t-rt)/0.3)); r.style.opacity=q; r.style.transform=`translateX(${{(1-q)*-40}}px)`; }});
    uk.querySelectorAll('i').forEach((q,i)=>{{ q.style.opacity = t<STOP ? 0.45+0.55*Math.abs(Math.sin(t*8+i*1.3)) : 1;
      q.style.transform=`translateY(${{t<STOP?4*Math.sin(t*23+i*2):0}}px)`; }}); }}
  // the app: phone flies in on "Meet", then a whip turn on every beat, face front for the free beat
  document.getElementById('scene').style.opacity = b<0 ? 0 : ease(cl(since/0.25)+(b>0?1:0));
  const fly = b===0 ? 1-ease(cl(since/0.75)) : 0, whip = b>0 ? 30*(1-ease(cl(since/0.5))) : 0;
  let ry = -22 + 5*Math.sin(t*0.45) + whip + 75*fly, rx = 8 + 2*Math.sin(t*0.35);
  if(b===4){{ const f=io(cl(since/0.8)); ry = ry*(1-f) + (-6)*f; }}
  document.getElementById('rig').style.transform=`translateZ(${{-40*(1-ease(cl(since/0.7)))*(b>0?1:0) - 500*fly}}px) rotateY(${{ry}}deg) rotateX(${{rx}}deg)`;
  document.querySelectorAll('.ly').forEach(el=>{{ const k=+el.dataset.b; el.style.opacity = k===b ? (b===0?1:ease(cl(since/0.25))) : (k===b-1 && since<0.25 ? 1 : 0); el.style.zIndex = k===b?2:1; }});
  document.querySelectorAll('.pop').forEach(el=>{{ const k=+el.dataset.b, z=+el.dataset.z, j=+el.dataset.k;
    if(k!==b){{ el.style.opacity=0; return; }}
    const dl=+el.dataset.dl, d = dl>=0 ? dl : (k===0?0.35:0.08) + 0.14*(j%3), p = backo(cl((since-d)/0.45)), out=cl((t-(BA[k+1]-0.25))/0.25);
    el.style.opacity = Math.min(cl((since-d)/0.15),1-out);
    el.style.transform=`translateZ(${{z*p + 14*Math.sin(t*1.3+j)}}px)`; }});
  // Dayzi beat: the suggested path draws itself, then the progress bar fills
  document.getElementById('nodes').style.display = b===3 ? 'block' : 'none';
  document.querySelectorAll('.node').forEach((n,i)=>{{ const p=backo(cl((t-(+n.dataset.t))/0.4)), out=cl((t-(BA[4]-0.25))/0.25); n.style.opacity=Math.min(cl((t-(+n.dataset.t))/0.12),1-out); n.style.transform=`scale(${{0.5+0.5*p}})`; }});
  const pl=document.querySelector('.pline'), pp=cl((t-(+pl.dataset.t))/(+pl.dataset.d)); pl.style.opacity=pp>0?1-cl((t-(BA[4]-0.25))/0.25):0; pl.style.clipPath=`inset(0 0 ${{(1-pp)*100}}% 0)`;
  const pgb=document.querySelector('.prog'), gp=cl((t-(+pgb.dataset.t))/0.35); pgb.style.opacity=Math.min(gp,1-cl((t-(BA[4]-0.25))/0.25)); pgb.style.transform=`translateY(${{(1-ease(gp))*30}}px)`;
  pgb.querySelector('i').style.width = (8+70*ease(cl((t-(+pgb.dataset.t)-0.2)/1.4)))+'%';
  const bd=document.getElementById('badge'), bp=cl((t-BADGE_T)/0.5);
  bd.style.opacity = b===4 && t<QR_T ? cl(bp*3) : 0; bd.style.transform=`translateZ(${{260*backo(bp)}}px) rotate(${{-10+8*Math.sin(t)}}deg)`;
  document.querySelectorAll('.tag').forEach(el=>{{ const k=+el.dataset.b, d=+el.dataset.d;
    if(k!==b || t>=QR_T){{ el.style.opacity=0; return; }} const p=ease(cl((since-d)/0.4)), out=cl((t-(BA[k+1]-0.2))/0.2);
    el.style.opacity=Math.min(p,1-out); el.style.transform=`translateX(${{(1-p)*160}}px) rotate(-3deg)`; }});
  const qt=document.getElementById('qtype'), qa=QR_T+0.3, qs='TutorDA LMS'; qt.textContent=qs.slice(0,Math.round(cl((t-qa)/0.9)*qs.length));
  document.getElementById('qcar').style.opacity=(Math.floor(t*2.5)%2===0||(t>qa&&t<qa+0.9))?1:0;
  document.getElementById('qbox').style.boxShadow=`0 0 0 ${{10+8*Math.abs(Math.sin(t*3))}}px rgba(255,200,61,.3)`;
  document.getElementById('qbox').style.transform=`scale(${{0.85+0.15*ease(cl((t-QR_T-0.6)/0.4))}})`;
  document.getElementById('qrsc').style.opacity = t>=FOL_T ? 0 : ease(cl((t-QR_T)/0.3));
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
    f = os.path.join(HERE, "_aicine.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "ai_cine"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["tick", c] for c in CLK] + [["stamp", Q7_T], ["tick", MSG_T], ["glitch", NOREP_T]] + [["glitch", t_] for _, t_ in UNK_ROWS]
          + [["hit", STOP], ["wipe", STOP + 0.3]] + [["wipe", A[k]] for k in range(0, 5)] + [["tick", t_] for _, t_ in NODES]
          + [["stamp", BADGE_T], ["wipe", QR_T], ["wordmark", FOL_T], ["chime", C[9] + 0.05]])
    json.dump(ev, open(os.path.join(KIT, "out", "aicine_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_aicine as A; A.make_audio('../out/ai_cine/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_AI_Dayzi_promo_reel" + ("_draft" if DRAFT else "") + ".mp4")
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
