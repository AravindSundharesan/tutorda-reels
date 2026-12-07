"""TutorDA LMS JEE Main promo, cinematic 3D, fear-first (Aro, 7 Dec 2026: "exam nearing, stuck on practice,
what am I weak at, make the audience fear first, then the product demo"). Same look as the CSIR v3 reel.
Panic: a calendar flips from 7 Dec towards January, JEE chapters pile up with red crosses, an unknown "my prep" card,
"Stop guessing." sucks it all away, then the app demo. No dates or scores invented.
Usage: python3 build_jee_cine.py [draft] | python3 build_jee_cine.py preview t1 t2 ... [big]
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


# clips: 0 closer, 1 practice/mistakes, 2 weak?, 3 stop + meet, 4 assessments, 5 lessons, 6 solver, 7 free, 8 search, 9 follow
P1, P2 = C[1] - 0.08, C[2] - 0.08
STOP = tw(3, "stop") - 0.06
A = [tw(3, "meet") - 0.15] + [C[k] - 0.08 for k in range(4, 8)]       # app beats 0..4
QR_T, FOL_T = C[8] - 0.08, C[9] - 0.08
BA = A + [QR_T]

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (0, P1, "JEE MAIN 2027", "Exam day is", "getting close.", "r"),
    (P1, P2, "SOUND FAMILIAR?", "Stuck on", "practice.", "r"),
    (P2, STOP, "BE HONEST", "What am I", "weak at?", "r"),
    (STOP, A[0], "&nbsp;", "Stop", "guessing.", "y"),
    (A[0], A[1], "MEET TUTORDA LMS", "Prep that", "adapts to you.", "y"),
    (A[1], A[2], "1 · ASSESSMENTS", "Dynamic", "assessments.", "y"),
    (A[2], A[3], "2 · LESSONS", "Dynamic", "lessons.", "y"),
    (A[3], A[4], "3 · DOUBTS", "AI Solver,", "any time.", "y"),
    (A[4], QR_T, "FREE TO START", "First week", "free.", "y"),
]
# the calendar: flips from today (7 Dec) to 31 Dec, speeding up, and lands on January 2027
CAL_END = tw(0, "day") + 0.1
FLIPS = [round(0.25 + (CAL_END - 0.25) * ((k / 24) ** 0.5), 3) for k in range(25)]   # day 7 + k
# JEE Main maths chapters piling up, each stamped with a red cross (mistakes)
CH = [("Definite Integrals", 130, 640, -4, "practise", 0), ("Limits", 600, 700, 6, "every", 0), ("Probability", 160, 800, 3, "day", 0),
      ("Complex Numbers", 360, 900, -5, "stuck", 0), ("Vectors & 3D", 140, 1010, 5, "same", 0), ("Matrices", 560, 1080, -7, "mistakes", 0),
      ("Conic Sections", 220, 1180, 4, "every", 1), ("Binomial Theorem", 360, 1280, -3, "mock", 0), ("Sequences & Series", 130, 1370, 2, "test", 0)]
CHIPS = [(txt, l, t_, r, round(tw(1, w, n) - 0.05, 3)) for txt, l, t_, r, w, n in CH]
UNK_ROWS = [("Weak chapters", tw(2, "weak") - 0.1), ("Revise next", tw(2, "don't") - 0.1), ("Exam ready?", tw(2, "know") - 0.05)]

SCREEN = ["shot02.png", "shot07.png", "shot05.png", "shot01.png", "shot10.png"]
# pop-out cards: whole UI cards cut on their own edges. (beat, screenshot, crop x, y, w, h, card width, left, top, depth)
POPS = [
    (0, "shot09.png", 572, 1126, 472, 402, 440, 330, 20, 170),     # JEE Mathematics course card
    (0, "shot02.png", 40, 799, 1000, 475, 600, 240, 420, 240),     # a JEE Math (Advanced) lesson card
    (1, "shot07.png", 60, 520, 960, 150, 600, 235, 30, 170),       # the quiz question
    (1, "shot07.png", 80, 679, 920, 256, 600, 245, 170, 230),      # hint (feedback)
    (1, "shot07.png", 80, 1174, 920, 207, 600, 235, 380, 190),     # right answer
    (2, "shot05.png", 40, 1043, 1000, 250, 600, 225, 80, 210),     # AI Path · adaptive
    (2, "shot05.png", 40, 767, 1000, 250, 600, 240, 300, 170),     # daily challenge
    (3, "shot01.png", 117, 431, 846, 1497, 460, 310, 0, 200),      # full worked solution
]
TAGS = [  # (beat, text, page left, page top, word it lands on)
    (1, "Built on your feedback", 330, 1300, ("4", "feedback")),
    (2, "Shaped by your feedback", 250, 1300, ("5", "feedback")),
    (3, "Every step, any time", 360, 1300, ("6", "every")),
    (4, "Every lesson free", 420, 1300, ("7", "free")),
]
TAGS = [(b, txt, l, t, round(tw(int(c), w) - 0.1 - A[b], 3)) for b, txt, l, t, (c, w) in TAGS]
BADGE_T = tw(7, "week") - 0.1

DISPLAY = [(r"\bL M S\b", "LMS")]
clips = json.load(open(os.path.join(KIT, "topics", "jee_cine", "clips.json")))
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
chips_html = "".join(f'<div class="chip" data-t="{t_}" data-r="{r}" data-k="{j}" style="left:{l}px;top:{tp}px">{txt}<span class="x">✕</span></div>'
                     for j, (txt, l, tp, r, t_) in enumerate(CHIPS))
cal_html = ('<div id="cal"><div class="cb"><span id="calm">DECEMBER</span></div><div class="cn"><span id="cald">7</span></div>'
            '<div class="cy" id="caly">2026</div></div>')
unk_html = ('<div id="unk"><div class="uh">MY JEE MAIN PREP</div>' + "".join(
    f'<div class="ur" data-t="{t_}"><span>{lab}</span><b><i>?</i><i>?</i><i>?</i></b></div>' for lab, t_ in UNK_ROWS) + '</div>')
pops_html = "".join(
    f'<div class="pop" data-b="{b}" data-z="{z}" data-k="{k}" style="left:{l}px;top:{t}px">{crop(img, x, y, w, h, cw)}</div>'
    for k, (b, img, x, y, w, h, cw, l, t, z) in enumerate(POPS))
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
.chip{{position:absolute;z-index:4;font-weight:700;font-size:40px;color:#fff;background:rgba(22,16,30,.94);border:3px solid rgba(255,107,91,.75);padding:10px 24px;border-radius:18px;white-space:nowrap;opacity:0;box-shadow:0 16px 36px rgba(0,0,0,.55)}}
#unk{{position:absolute;left:150px;top:820px;width:620px;z-index:7;background:#0E1022;border:3px solid rgba(255,255,255,.14);border-radius:30px;padding:30px 38px 18px;opacity:0;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#unk .uh{{font-weight:700;font-size:28px;letter-spacing:5px;color:#9EA3C7;margin-bottom:10px}}
#unk .ur{{display:flex;justify-content:space-between;align-items:center;height:86px;border-top:2px solid rgba(255,255,255,.08);font-weight:700;font-size:46px;opacity:0}}
#unk .ur b{{color:#FF5B4F;font-weight:800;font-size:56px;letter-spacing:6px}} #unk .ur i{{font-style:normal;display:inline-block}}
.chip .x{{position:absolute;right:-24px;top:-24px;width:56px;height:56px;border-radius:50%;background:#E5484D;color:#fff;font-size:32px;font-weight:800;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 16px rgba(0,0,0,.5);opacity:0}}
#cal{{position:absolute;left:290px;top:660px;width:500px;height:580px;z-index:6;border-radius:40px;overflow:hidden;background:#F4F5FB;box-shadow:0 50px 110px rgba(0,0,0,.75),0 0 0 6px rgba(229,72,77,.35);transform-origin:0 0}}
#cal .cb{{height:140px;background:#E5484D;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:58px;letter-spacing:8px;color:#fff}}
#cal .cn{{height:340px;display:flex;align-items:center;justify-content:center;overflow:hidden}}
#cal .cn span{{display:block;font-weight:800;font-size:270px;line-height:1;color:#121326;letter-spacing:-8px}}
#cal .cy{{text-align:center;font-weight:700;font-size:44px;letter-spacing:6px;color:#6B6577}}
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
{cal_html}
{chips_html}
{unk_html}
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
const BA={json.dumps(BA)}, SUBS={json.dumps(SUBS)}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={C[9] + 0.05}, P1={P1}, P2={P2}, STOP={STOP}, BADGE_T={BADGE_T}, FLIPS={json.dumps(FLIPS)}, CAL_END={CAL_END};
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
  // panic: topics slam in and shake harder and harder; "Stop" freezes them, then they are sucked away
  const amp = t<STOP ? 1.5+5*cl((t-3.5)/6.5) : 0, dim = 1-0.6*cl((t-P2-0.1)/0.4), suck = io(cl((t-STOP-0.3)/0.5));
  // calendar: days flip faster and faster, then January 2027; it shrinks to the corner while the chapters pile up
  const cal=document.getElementById('cal'); let k=0; for(let i=0;i<FLIPS.length;i++) if(t>=FLIPS[i]) k=i;
  const jan = t>=CAL_END; document.getElementById('calm').textContent = jan?'JANUARY':'DECEMBER'; document.getElementById('caly').textContent = jan?'2027':'2026';
  const cd=document.getElementById('cald'); cd.textContent = jan ? 'JAN' : String(7+k); cd.style.fontSize = jan ? '190px' : '270px'; cd.style.color = jan ? '#E5484D' : '#121326';
  const cfp = jan ? cl((t-CAL_END)/0.2) : t<FLIPS[0] ? 1 : (k<24 ? cl((t-FLIPS[k])/Math.max(0.05,(FLIPS[k+1]-FLIPS[k])*0.6)) : 1);
  cd.style.transform=`translateY(${{(1-ease(cfp))*35}}%)`;
  const mini = ease(cl((t-P1+0.05)/0.45)), csh = t<STOP ? (jan?6:2+3*cl(t/CAL_END))*Math.sin(t*41) : 0;
  if(suck>=1) cal.style.opacity=0; else {{ cal.style.opacity=1-suck;
    cal.style.transform=`translate(${{(640-290)*mini+csh+(540-540)*suck}}px,${{(330-660)*mini+(1060-950)*suck}}px) scale(${{(1-0.66*mini)*(1-0.9*suck)}}) rotate(${{(jan?-3:0)*(1-mini)+4*mini}}deg)`; }}
  document.querySelectorAll('.chip').forEach(el=>{{ const ct=+el.dataset.t, r=+el.dataset.r, j=+el.dataset.k;
    if(t<ct || suck>=1){{ el.style.opacity=0; return; }}
    const p=ct===0?1:cl((t-ct)/0.25), sc=1+0.5*(1-ease(p)), tt=Math.min(t,STOP);
    const dx=amp*Math.sin(tt*31+j*1.7), dy=amp*Math.cos(tt*27+j*2.3);
    const cx=el.offsetLeft+el.offsetWidth/2, cy=el.offsetTop+el.offsetHeight/2;
    el.style.opacity=Math.min(1,p*2)*dim*(1-suck);
    el.style.filter=`blur(${{(1-dim)*5}}px)`;
    el.style.transform=`translate(${{dx+(540-cx)*suck}}px,${{dy+(1060-cy)*suck}}px) rotate(${{r+amp*0.5*Math.sin(tt*19+j)}}deg) scale(${{sc*(1-0.9*suck)}})`;
    const xp=cl((t-ct-0.22)/0.18), x=el.querySelector('.x'); x.style.opacity=xp; x.style.transform=`scale(${{1+1.4*(1-ease(xp))}}) rotate(${{-12*(1-xp)}}deg)`; }});
  const uk=document.getElementById('unk'), up=ease(cl((t-P2-0.05)/0.4));
  if(t<P2 || suck>=1) uk.style.opacity=0; else {{
    const tt=Math.min(t,STOP), cx=460, cy=995;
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
    const d = (k===0?0.35:0.08) + 0.14*(j%3), p = backo(cl((since-d)/0.45)), out=cl((t-(BA[k+1]-0.25))/0.25);
    el.style.opacity = Math.min(cl((since-d)/0.15),1-out);
    el.style.transform=`translateZ(${{z*p + 14*Math.sin(t*1.3+j)}}px)`; }});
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
    f = os.path.join(HERE, "_jcine.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "jee_cine"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    flips = [FLIPS[0]] + [FLIPS[k] for k in range(1, 25) if FLIPS[k] - FLIPS[k - 1] >= 0.09]
    ev = ([["tick", f] for f in flips] + [["stamp", CAL_END]] + [["cross", c[4] + 0.22] for c in CHIPS] + [["glitch", t_] for _, t_ in UNK_ROWS]
          + [["hit", STOP], ["wipe", STOP + 0.3]] + [["wipe", A[k]] for k in range(0, 5)]
          + [["stamp", BADGE_T], ["wipe", QR_T], ["wordmark", FOL_T], ["chime", C[9] + 0.05]])
    json.dump(ev, open(os.path.join(KIT, "out", "jeecine_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_jeecine as A; A.make_audio('../out/jee_cine/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_JEE_promo_reel" + ("_draft" if DRAFT else "") + ".mp4")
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
