"""TutorDA LMS "learn in your language" promo, cinematic 3D, fear first (Aro, 12 Dec 2026: "promotional reel to explain
a novelty feature of the app, resembling the past reels"). Feature: 6 languages (English, Tamil, Hindi, Telugu, Kannada,
Malayalam); the app's own words: "Lessons and quizzes will be translated automatically".
Panic: an English word problem whose words (locus, equidistant, hence, coefficient) turn red, the question blurs away,
a mock-test timer drains; "Stop translating." sucks it away, then the app: the language picker, each language row
popping on its spoken name, a quiz + lesson, free offer, QR, follow. No price, no invented numbers.
Usage: python3 build_lang_cine.py [draft] | python3 build_lang_cine.py preview t1 t2 ... [big]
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
#        (lang reel) 0 own language, 1 jargon, 2 translate + clock, 3 stop + speaks your language, 4 pick languages,
#        5 translated automatically, 6 free, 7 search, 8 follow
P1, P2 = C[1] - 0.08, C[2] - 0.08
STOP = tw(3, "stop") - 0.06
A = [tw(3, "tutorda's") - 0.15] + [C[k] - 0.08 for k in range(4, 7)]       # app beats 0..3
QR_T, FOL_T = C[7] - 0.08, C[8] - 0.08
BA = A + [QR_T]

HD = [  # start, end, kicker, line 1, line 2, colour of line 2
    (0, P1, "MATHS IN ENGLISH?", "You knew it.", "Lost marks.", "r"),
    (P1, P2, "SOUND FAMILIAR?", "Lost in", "the words.", "r"),
    (P2, STOP, "MEANWHILE", "Everyone else", "moves on.", "r"),
    (STOP, A[0], "&nbsp;", "Stop", "translating.", "y"),
    (A[0], A[1], "TUTORDA LMS", "Maths in", "your language.", "y"),
    (A[1], A[2], "6 LANGUAGES", "Pick", "yours.", "y"),
    (A[2], A[3], "TRANSLATED AUTOMATICALLY", "Lessons and", "quizzes too.", "y"),
    (A[3], QR_T, "FREE TO START", "First week", "free.", "y"),
]
# panic props: the word problem (jargon turns red, the rest blurs), a draining mock-test timer
WORDS = [("locus", tw(1, "locus") - 0.05), ("equidistant", tw(1, "equidistant") - 0.05), ("Hence", tw(1, "hence") - 0.05), ("coefficient", tw(1, "coefficient") - 0.05)]
LOST_T = tw(1, "gone") - 0.1
TM_T = tw(2, "translate") - 0.1
STAMP_T = tw(0, "lost") - 0.05
OTH = [tw(2, "everyone") - 0.05, tw(2, "question") + 0.1]
CMT_T = tw(7, "comment") - 0.1

SCREEN = ["shot11.png", "shot11.png", "shot03.png", "shot02.png"]
# pop-out cards: whole UI cards cut on their own edges. (beat, screenshot, crop x, y, w, h, card width, left, top, depth, delay or None)
LANG_ROWS = [("english", 1076), ("tamil", 1273), ("hindi", 1465), ("telugu", 1657), ("kannada", 1849), ("malayalam", 2041)]
POPS = [(0, "shot11.png", 56, 895, 940, 140, 600, 240, 160, 220, None)]   # Select Language · translated automatically
POPS += [(1, "shot11.png", 60, y0 - 2, 960, 186, 600, 230, -10 + k * 120, 150 + 12 * k, round(tw(4, w) - 0.12 - A[1], 3))
         for k, (w, y0) in enumerate(LANG_ROWS)]
POPS += [(2, "shot03.png", 44, 395, 992, 540, 600, 240, 40, 220, None),    # a timed quiz
         (2, "shot02.png", 40, 799, 1000, 475, 560, 270, 400, 170, None)]  # a lesson card
TAGS = [  # (beat, text, page left, page top, word it lands on)
    (2, "Translated automatically", 220, 1395, ("5", "translated")),
    (3, "Every lesson free", 420, 1300, ("6", "free")),
]
TAGS = [(b, txt, l, t, round(tw(int(c), w) - 0.1 - A[b], 3)) for b, txt, l, t, (c, w) in TAGS]
BADGE_T = tw(6, "week") - 0.1

DISPLAY = [(r"\bL M S\b", "LMS"), (r"\bD M\b", "DM")]
clips = json.load(open(os.path.join(KIT, "topics", "lang_cine", "clips.json")))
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
def _w(x):
    t_ = dict(WORDS)[x]
    return f'<span class="jw" data-t="{t_}">{x}<b>?</b></span>'
qc_html = ('<div id="qc"><div class="hh"><span>Exercise 7.4 · Coordinate Geometry</span><b>Q 12</b></div>'
           f'<div class="qt">Find the {_w("locus")} of a point which is {_w("equidistant")} from A(1, 2) and B(3, 4). '
           f'{_w("Hence")} find the {_w("coefficient")} of x in its equation.</div>'
           '<div class="ans"><span>Ans:</span><i>x + y = 5</i><em>✓ maths right</em></div>'
           f'<div id="stamp" data-t="{STAMP_T}"><span>✕</span>0 MARKS</div></div>')
tm_html = (f'<div id="tm" data-t="{TM_T}"><div class="tl">MOCK TEST · TIME LEFT</div><div class="td" id="tmd">02:00</div>'
           '<div class="tb"><i id="tmb"></i></div>'
           '<div class="race"><span>You <b class="me">Q 12</b></span><span>Everyone else <b id="oth">Q 13</b></span></div></div>')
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
#qc{{position:absolute;left:96px;top:660px;width:736px;z-index:4;background:#F6F1E7;color:#1B1D33;border-radius:28px;padding:26px 36px 30px;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#qc .hh{{display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:28px;color:#6B6577;letter-spacing:.5px;padding-bottom:14px;border-bottom:3px solid #E3DACB}}
#qc .hh b{{font-weight:800;color:#1B1D33;font-size:30px}}
#qc .qt{{font-weight:600;font-size:46px;line-height:1.5;margin-top:18px}} #qc .qt .rest{{transition:none}}
#qc .jw{{position:relative;display:inline-block;padding:0 4px;border-radius:10px}}
#qc .jw b{{position:absolute;left:calc(100% - 20px);top:-22px;transform:translateX(-50%) scale(0);width:36px;height:36px;border-radius:50%;background:#E5484D;color:#fff;font-size:24px;font-weight:800;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 14px rgba(0,0,0,.35)}}
#qc .ans{{margin-top:14px;padding-top:14px;border-top:3px dashed #E3DACB;font-weight:600;font-size:38px;color:#6B6577;display:flex;align-items:center;gap:18px;white-space:nowrap}}
#qc .ans i{{font-style:italic;font-weight:700;color:#1F4FD8;font-family:Georgia,serif;font-size:46px}} #qc .ans em{{font-style:normal;font-size:28px;font-weight:700;color:#0D9488;background:rgba(13,148,136,.12);padding:4px 12px;border-radius:10px}}
#stamp{{position:absolute;right:22px;bottom:118px;display:flex;align-items:center;gap:12px;padding:8px 22px;border:6px solid #E5484D;border-radius:16px;color:#E5484D;font-weight:800;font-size:52px;letter-spacing:3px;background:rgba(246,241,231,.92);opacity:0;transform-origin:50% 50%}}
#stamp span{{font-size:48px}}
#tm .race{{display:flex;justify-content:space-between;margin-top:18px;font-weight:700;font-size:30px;color:#C9CBE0}} #tm .race b{{display:inline-block;margin-left:10px;padding:2px 14px;border-radius:12px;font-size:34px}}
#tm .race .me{{background:rgba(229,72,77,.25);color:#FF6B5B}} #tm .race #oth{{background:rgba(45,212,191,.2);color:#2DD4BF}}
#tm{{position:absolute;left:190px;top:1120px;width:580px;z-index:6;background:#140E1C;border:3px solid rgba(255,107,91,.6);border-radius:30px;padding:22px 32px 28px;opacity:0;box-shadow:0 40px 90px rgba(0,0,0,.7)}}
#tm .tl{{font-weight:700;font-size:28px;letter-spacing:4px;color:#FF8A7E}} #tm .td{{font-weight:800;font-size:120px;line-height:1.05;color:#fff;letter-spacing:4px;font-variant-numeric:tabular-nums}}
#tm .tb{{height:20px;border-radius:10px;background:rgba(255,255,255,.12);overflow:hidden;margin-top:8px}} #tm .tb i{{display:block;height:100%;width:100%;background:#E5484D;border-radius:10px}}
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
{tm_html}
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
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1030px"><img src="{shot('shot10.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:990px;z-index:3"><img src="{shot('shot01.png')}"></div>
</div>
<div id="flash"></div>
<div id="sub"></div>
<script>
const BA={json.dumps(BA)}, SUBS={json.dumps(SUBS)}, QR_T={QR_T}, FOL_T={FOL_T}, FBT={C[8] + 0.05}, P1={P1}, P2={P2}, STOP={STOP}, BADGE_T={BADGE_T}, LOST_T={LOST_T}, STAMP_T={STAMP_T}, OTH={json.dumps(OTH)}, CMT_T={CMT_T};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function backo(p){{const c1=1.5,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
function beat(t){{ let b=-1; for(let k=0;k<BA.length-1;k++) if(t>=BA[k]) b=k; return b; }}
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
  // panic props: the word problem (jargon turns red, the rest blurs out), then a mock-test timer drains; "Stop" sucks them away
  const amp = t<STOP ? 1+3*cl((t-2)/7) : 0, suck = io(cl((t-STOP-0.3)/0.5)), tt=Math.min(t,STOP);
  const qc=document.getElementById('qc'), lost=cl((t-LOST_T)/0.5), back=ease(cl((t-P2)/0.45));
  qc.querySelectorAll('.jw').forEach((e,i)=>{{ const q=cl((t-(+e.dataset.t))/0.25);
    e.style.color = q>0 ? '#E5484D' : ''; e.style.background = q>0 ? `rgba(229,72,77,${{0.14*q}})` : 'transparent';
    e.style.transform = `scale(${{1+0.18*(1-ease(q))*(q>0?1:0)}})`;
    const bb=e.querySelector('b'); bb.style.transform=`translateX(-50%) scale(${{backo(q)}}) translateY(${{q>0?3*Math.sin(t*9+i):0}}px)`; }});
  const st=document.getElementById('stamp'), sp_=cl((t-STAMP_T)/0.22); st.style.opacity=sp_; st.style.transform=`rotate(-8deg) scale(${{1+1.2*(1-ease(sp_))}})`;
  const qtx=qc.querySelector('.qt'); qtx.style.color = `rgba(27,29,51,${{1-0.82*lost}})`;
  qc.style.opacity = (1-suck)*(1-0.45*back); qc.style.filter=`blur(${{back*3}}px)`;
  qc.style.transform=`translate(${{amp*Math.sin(tt*29)+(540-480)*suck}}px,${{-120*back+amp*Math.cos(tt*23)+(1060-900)*suck}}px) rotate(${{-1.5*back+amp*0.3*Math.sin(tt*17)}}deg) scale(${{(1-0.1*back)*(1-0.9*suck)}})`;
  const tm=document.getElementById('tm'), tmt=+tm.dataset.t, tu=ease(cl((t-P2-0.05)/0.4));
  if(t<P2 || suck>=1) tm.style.opacity=0; else {{
    const left = Math.max(12, 120 - Math.floor(108*cl((t-tmt)/Math.max(1,STOP-tmt-0.2))));
    document.getElementById('tmd').textContent = '0'+Math.floor(left/60)+':'+String(left%60).padStart(2,'0');
    document.getElementById('tmd').style.color = left<30 ? '#FF5B4F' : '#fff';
    document.getElementById('tmb').style.width = (100*left/120)+'%';
    document.getElementById('oth').textContent = 'Q '+(13+Math.floor(6*cl((t-OTH[0])/(OTH[1]-OTH[0]))));
    tm.style.opacity=tu*(1-suck);
    tm.style.transform=`translate(${{amp*Math.sin(tt*31)+(540-480)*suck}}px,${{(1-tu)*140+(1060-1240)*suck}}px) rotate(${{1.5+amp*0.4*Math.sin(tt*19)}}deg) scale(${{(1+0.04*Math.abs(Math.sin(t*6))*(left<30?1:0))*(1-0.9*suck)}})`; }}
  // the app: phone flies in on "Meet", then a whip turn on every beat, face front for the free beat
  document.getElementById('scene').style.opacity = b<0 ? 0 : ease(cl(since/0.25)+(b>0?1:0));
  const fly = b===0 ? 1-ease(cl(since/0.75)) : 0, whip = b>0 ? 30*(1-ease(cl(since/0.5))) : 0;
  let ry = -22 + 5*Math.sin(t*0.45) + whip + 75*fly, rx = 8 + 2*Math.sin(t*0.35);
  if(b===3){{ const f=io(cl(since/0.8)); ry = ry*(1-f) + (-6)*f; }}
  document.getElementById('rig').style.transform=`translateZ(${{-40*(1-ease(cl(since/0.7)))*(b>0?1:0) - 500*fly}}px) rotateY(${{ry}}deg) rotateX(${{rx}}deg)`;
  document.querySelectorAll('.ly').forEach(el=>{{ const k=+el.dataset.b; el.style.opacity = k===b ? (b===0?1:ease(cl(since/0.25))) : (k===b-1 && since<0.25 ? 1 : 0); el.style.zIndex = k===b?2:1; }});
  document.querySelectorAll('.pop').forEach(el=>{{ const k=+el.dataset.b, z=+el.dataset.z, j=+el.dataset.k;
    if(k!==b){{ el.style.opacity=0; return; }}
    const dl=+el.dataset.dl, d = dl>=0 ? dl : (k===0?0.35:0.08) + 0.14*(j%3), p = backo(cl((since-d)/0.45)), out=cl((t-(BA[k+1]-0.25))/0.25);
    el.style.opacity = Math.min(cl((since-d)/0.15),1-out);
    el.style.transform=`translateZ(${{z*p + 14*Math.sin(t*1.3+j)}}px)`; }});
  const bd=document.getElementById('badge'), bp=cl((t-BADGE_T)/0.5);
  bd.style.opacity = b===3 && t<QR_T ? cl(bp*3) : 0; bd.style.transform=`translateZ(${{260*backo(bp)}}px) rotate(${{-10+8*Math.sin(t)}}deg)`;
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
    f = os.path.join(HERE, "_langcine.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    out = os.path.join(KIT, "out", "lang_cine"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = ([["stamp", STAMP_T]] + [["glitch", t_] for _, t_ in WORDS] + [["stamp", LOST_T], ["tick", TM_T], ["tick", TM_T + 0.5], ["tick", TM_T + 1.0]]
          + [["tick", OTH[0] + k * (OTH[1] - OTH[0]) / 6] for k in range(1, 7)] + [["stamp", CMT_T]]
          + [["hit", STOP], ["wipe", STOP + 0.3]] + [["wipe", A[k]] for k in range(0, 4)]
          + [["tick", A[1] + p_[-1]] for p_ in POPS if p_[0] == 1]
          + [["stamp", BADGE_T], ["wipe", QR_T], ["wordmark", FOL_T], ["chime", C[8] + 0.05]])
    json.dump(ev, open(os.path.join(KIT, "out", "langcine_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_langcine as A; A.make_audio('../out/lang_cine/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_Languages_promo_reel" + ("_draft" if DRAFT else "") + ".mp4")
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
