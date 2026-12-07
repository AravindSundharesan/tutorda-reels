"""TutorDA LMS CSIR-NET promo reel: a 3-card true/false quiz, then the app. Built from the JEE app reel (1080x1920, ~30.7 s): the short cut of app/demo/build_demo.py.

A student's tour of the app on one phone that stays on screen: real listing screenshots (app/play/shot01-11),
tap ripples on the real buttons, camera zooms into the part being talked about, step labels and subtitles.
Audience: school students (Class 6-12), JEE aspirants, parents. Claims match the Play listing; the offer is
"every lesson in every course is free; a few competitive-exam tracks need a subscription". No price on screen.
Usage: python3 build_demo.py [draft] | python3 build_demo.py preview t1 t2 ...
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
    hits = [t for w, t in W[clip] if w.strip(",.?!'").lower() == word.lower().strip("'")]
    return round(hits[nth], 3)


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


# ---------------- steps (one per voice clip) ----------------
ST = [(C[k] - 0.08, C[k + 1] - 0.08) for k in range(len(C) - 1)] + [(C[-1] - 0.08, DUR)]
QR_T = tw(5, "Search") - 0.1           # the download card replaces the phone here
PHONE_IN = tw(4, "Practise") - 0.15     # the quiz has no phone; the app arrives after "How many did you get?"
TITLES = [  # (t_in, t_out, pill, title)
    (-1, C[1] - 0.08, "CSIR-NET MATHS · QUICK QUIZ", "True or false?"),
    (C[1] - 0.08, C[2] - 0.08, "STATEMENT 1 OF 3", "Linear algebra"),
    (C[2] - 0.08, C[3] - 0.08, "STATEMENT 2 OF 3", "Group theory"),
    (C[3] - 0.08, C[4] - 0.08, "STATEMENT 3 OF 3", "Real analysis"),
    (C[4] - 0.08, C[5] - 0.08, "IN THE TUTORDA APP", "Practise for CSIR-NET"),
    (C[5] - 0.08, QR_T, "SUBSCRIPTION", "First week free"),
]

SCREENS = [(0.0, "shot07.png"), (C[5] - 0.08, "shot02.png")]


def cut(t, z=1.0, fx=0.5, fy=0.5):
    return (t, 0.01, z, fx, fy)


CAM = [cut(0.0, 1.0)]

TAPS = [(tw(4, "hints"), 300, 800)]

CHIPS = [(tw(4, "NET") - 0.05, C[5] - 0.1, "CSIR-NET Mathematical Sciences", "l", 1290)]

SEC = [(max(0.0, a), b) for a, b, _, _ in TITLES]
STAGES = [  # colour, giant word behind the phone, word colour
    ("#0F766E", "", ""),
    ("#1E3A8A", "", ""),
    ("#0F766E", "", ""),
    ("#C2410C", "", ""),
    ("#4F46E5", "CSIR", "rgba(255,255,255,.15)"),
    ("#FFC83D", "FREE", "rgba(18,19,38,.12)"),
]

def sx(x): return 231 + 10 + x * 440 / 1080
def sy(y): return 495 + 10 + y * 978 / 2400

def an(kind, t_in, t_out, style, inner, cls="", extra=""):
    return f'<div class="an {cls}" data-k="{kind}" data-i="{t_in:.3f}" data-o="{t_out:.3f}" {extra} style="{style}">{inner}</div>'

def tex(n):
    return "file://" + os.path.join(HERE, n)

# ---- the quiz cards: (appear, decide-from, flip, leave, verdict, front html, back html) ----
CARDS = [
    (C[1] - 0.08, tw(1, "six") + 0.35, tw(1, "True") - 0.15, C[2] - 0.4, True,
     f'<div class="cf-l">STATEMENT 1</div><div class="cf-t">This 5×5 matrix has determinant 6.</div><img src="{tex("m1.svg")}" style="height:250px;margin-top:18px">',
     f'<img src="{tex("e1.svg")}" style="width:500px">'),
    (C[2] - 0.08, tw(2, "cyclic") + 0.35, tw(2, "False") - 0.15, C[3] - 0.4, False,
     '<div class="cf-l">STATEMENT 2</div><div class="cf-t" style="font-size:62px;margin-top:40px">Every group of order 6 is cyclic.</div>',
     f'<img src="{tex("e2.svg")}" style="height:150px"><div class="cb-x">S₃ has order 6, so a group of order 6 need not be cyclic.</div>'),
    (C[3] - 0.08, tw(3, "converges") + 0.35, tw(3, "False") - 0.15, C[4] - 0.4, False,
     f'<div class="cf-l">STATEMENT 3</div><img src="{tex("s3.svg")}" style="height:190px;margin-top:26px"><div class="cf-t" style="margin-top:14px">converges.</div>',
     f'<img src="{tex("e3.svg")}" style="height:190px"><div class="cb-x">So the series diverges, like the harmonic series.</div>'),
]
FX = []
# recap of the three answers while the voice asks "How many did you get?"
FX.append(an("pop", C[4] - 0.05, PHONE_IN + 0.25, "left:131px;top:900px;width:660px", '<span class="rt">1 · TRUE</span><span class="rf">2 · FALSE</span><span class="rf">3 · FALSE</span>', "recap"))
FX.append(an("draw", tw(4, "explanations") - 0.3, C[5] - 0.1, f"left:{sx(880):.0f}px;top:{sy(1044) - 30:.0f}px", '<svg width="60" height="60" viewBox="0 0 60 60"><path class="dp" d="M14 14L46 46M46 14L14 46" stroke="#E5484D" stroke-width="9" stroke-linecap="round" fill="none"/></svg>', "mark"))
FX.append(an("draw", tw(4, "explanations"), C[5] - 0.1, f"left:{sx(880):.0f}px;top:{sy(1278) - 30:.0f}px", '<svg width="60" height="60" viewBox="0 0 60 60"><path class="dp" d="M10 32L25 46L50 15" stroke="#16A34A" stroke-width="9" stroke-linecap="round" stroke-linejoin="round" fill="none"/></svg>', "mark"))
FX_HTML = "".join(FX)

DISPLAY = [(r"\bC S I R NET\b", "CSIR-NET"), (r"\bL M S\b", "LMS"), (r"\bfive by five\b", "5 × 5"), (r"\bS three\b", "S₃"), (r"\bI plus J\b", "I + J")]
clips = json.load(open(os.path.join(KIT, "topics", "csir_app", "clips.json")))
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

PH_W, PH_X, PH_Y = 460, 231, 495            # outer phone; inner screen 440 x 978 (ends above the subtitle pill)
SW, SH = 440, round(440 * 2400 / 1080)

imgs = sorted({s for _, s in SCREENS})
layers = "".join(f'<img class="ly" data-src="{s}" src="{shot(s)}">' for s in imgs)
cards_html = '<div class="card hero" id="card0"><div class="face front"><div class="hero-tf"><span class="t">TRUE</span><span class="o">or</span><span class="f">FALSE</span></div><div class="hero-s">3 CSIR-NET maths statements</div><div class="hero-d"><i></i><i></i><i></i></div><div class="hero-n">Decide before the card flips</div></div></div>' + "".join(
    f'<div class="card" id="card{k + 1}" data-a="{a:.3f}" data-d="{d:.3f}" data-f="{f:.3f}" data-o="{o:.3f}" data-v="{1 if v else 0}">'
    f'<div class="face front">{fr}<div class="timer"><i></i></div></div>'
    f'<div class="face back"><div class="verdict {"vt" if v else "vf"}">{"TRUE" if v else "FALSE"}</div>{bk}</div></div>'
    for k, (a, d, f, o, v, fr, bk) in enumerate(CARDS))
steps_html = "".join(
    f'<div class="stp" data-s="{a:.3f}" data-e="{b:.3f}"><div class="pill">{p}</div><div class="ttl">{t}</div></div>'
    for a, b, p, t in TITLES)
chips_html = "".join(
    f'<div class="chip" data-a="{a:.3f}" data-b="{b:.3f}" style="top:{y}px;{"left:84px" if side == "l" else "right:250px"}">{txt}</div>'
    for a, b, txt, side, y in CHIPS)

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({font('Poppins-Medium.ttf')});font-weight:500}}
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
:root{{--paper:#F2ECE3;--ink:#121326;--body:#45434F;--or:#E8641B;--bl:#1F4FD8;--yel:#FFC83D;--app:#4F46E5}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:#061A1A;color:#fff;position:relative}}
.bgl{{position:absolute;border-radius:50%;filter:blur(110px);pointer-events:none}}
.bgd{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.06) 2px,transparent 2px);background-size:34px 34px}}
.hdr{{position:absolute;left:70px;width:782px;top:230px;height:88px;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #262B52}}
.wm{{font-weight:800;font-size:50px;letter-spacing:-.5px}}.wm b{{color:#8DAAFF;font-weight:800}}.wm i{{font-style:normal;color:var(--or)}}
.tag{{font-weight:700;font-size:30px;color:var(--yel);letter-spacing:.5px}}
.stp{{position:absolute;left:70px;width:782px;top:345px;opacity:0}}
.pill{{display:inline-block;font-weight:700;font-size:28px;letter-spacing:1.5px;color:#fff;background:var(--or);padding:6px 16px;border-radius:10px}}
.ttl{{font-weight:800;font-size:66px;letter-spacing:-1.5px;line-height:1.05;margin-top:12px;white-space:nowrap;color:#fff}}
@font-face{{font-family:Ta;src:url({font('noto-sans-tamil-tamil-700-normal.woff2')})}}
@font-face{{font-family:Hi;src:url({font('noto-sans-devanagari-devanagari-700-normal.woff2')})}}
@font-face{{font-family:Te;src:url({font('noto-sans-telugu-telugu-700-normal.woff2')})}}
@font-face{{font-family:Kn;src:url({font('noto-sans-kannada-kannada-700-normal.woff2')})}}
@font-face{{font-family:Ml;src:url({font('noto-sans-malayalam-malayalam-700-normal.woff2')})}}
.stg{{position:absolute;left:70px;width:782px;top:630px;height:830px;border-radius:44px;overflow:hidden;opacity:0}}
.stg .dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.12) 2px,transparent 2px);background-size:34px 34px}}
.stg .word{{position:absolute;left:-40px;top:250px;font-weight:800;font-size:250px;letter-spacing:-6px;white-space:nowrap;color:transparent;transform:rotate(-8deg)}}
.stg .ring{{position:absolute;left:50%;top:50%;border-radius:50%;border:3px solid rgba(255,255,255,.14)}}
.an{{position:absolute;opacity:0;z-index:25}}
.vf{{z-index:23}} .vf i{{position:absolute;width:44px;height:44px;border:7px solid #FFC83D}}
.vf i:nth-child(1){{left:0;top:0;border-right:0;border-bottom:0;border-radius:10px 0 0 0}} .vf i:nth-child(2){{right:0;top:0;border-left:0;border-bottom:0;border-radius:0 10px 0 0}}
.vf i:nth-child(3){{left:0;bottom:0;border-right:0;border-top:0;border-radius:0 0 0 10px}} .vf i:nth-child(4){{right:0;bottom:0;border-left:0;border-top:0;border-radius:0 0 10px 0}}
.hl{{z-index:22;background:rgba(255,200,61,.28);border-left:6px solid #FFC83D;border-radius:8px;transform-origin:left center}}
.num{{width:64px;height:64px;border-radius:50%;background:#FFC83D;color:#121326;font-weight:800;font-size:36px;display:flex;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(10,10,40,.35)}}
.lvl{{font-weight:800;font-size:34px;color:#121326;background:#fff;padding:14px 24px;border-radius:16px;box-shadow:0 14px 30px rgba(10,10,40,.35);white-space:nowrap}}
.bulb{{width:100px;height:100px;border-radius:50%;background:#FFC83D;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 12px rgba(255,200,61,.28),0 14px 30px rgba(10,10,40,.3)}}
.mark{{z-index:23}}
.card{{position:absolute;left:131px;top:690px;width:660px;height:600px;perspective:1600px;z-index:30;opacity:0}}
.card .face{{position:absolute;inset:0;border-radius:36px;background:#fff;color:#121326;backface-visibility:hidden;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;padding:36px 40px;box-shadow:0 30px 70px rgba(0,0,0,.45);transition:none}}
.card .back{{transform:rotateY(180deg);justify-content:center;gap:22px}}
.cf-l{{font-weight:800;font-size:26px;letter-spacing:3px;color:#C2410C}}
.cf-t{{font-weight:800;font-size:46px;line-height:1.15;text-align:center;margin-top:16px;letter-spacing:-.5px}}
.cb-x{{font-weight:600;font-size:30px;line-height:1.3;text-align:center;color:#45434F}}
.verdict{{font-weight:800;font-size:80px;letter-spacing:4px;padding:6px 40px;border-radius:24px;color:#fff}}
.vt{{background:#16A34A}} .vf{{background:#E5484D}}
.timer{{position:absolute;left:40px;right:40px;bottom:34px;height:14px;border-radius:7px;background:#EEE7DC;overflow:hidden}}
.timer i{{position:absolute;left:0;top:0;bottom:0;width:100%;background:#FFC83D;transform-origin:left center}}
.hero .face{{background:#121326;color:#fff;justify-content:center;gap:28px;border:4px solid rgba(255,255,255,.12)}}
.hero-tf{{display:flex;align-items:baseline;gap:22px;font-weight:800}} .hero-tf .t{{font-size:96px;color:#22C55E}} .hero-tf .o{{font-size:44px;color:#9A9DB8}} .hero-tf .f{{font-size:96px;color:#F87171}}
.hero-s{{font-weight:700;font-size:38px;color:#fff}} .hero-n{{font-weight:600;font-size:30px;color:#FFC83D}}
.hero-d{{display:flex;gap:18px}} .hero-d i{{width:26px;height:26px;border-radius:50%;background:#FFC83D}}
.tf{{position:absolute;left:131px;width:660px;top:1340px;display:flex;justify-content:space-between;z-index:31;opacity:0}}
.tf span{{width:310px;height:96px;border-radius:48px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:44px;letter-spacing:2px;color:#fff;border:4px solid rgba(255,255,255,.7);background:rgba(255,255,255,.08)}}
.recap{{display:flex;flex-direction:column;gap:18px;align-items:center}}
.recap span{{width:520px;text-align:center;font-weight:800;font-size:48px;padding:16px 0;border-radius:22px;color:#fff}}
.recap .rt{{background:#16A34A}} .recap .rf{{background:#E5484D}}

.hq{{z-index:25}} .hm{{z-index:25}}
.cd{{width:180px;height:180px;border-radius:50%;border:10px solid #FFC83D;color:#fff;font-weight:800;font-size:110px;display:flex;align-items:center;justify-content:center;background:rgba(18,19,38,.35)}}
.ha{{display:flex;align-items:center;justify-content:center;gap:20px;background:#fff;border-radius:28px;padding:16px 24px;border:6px solid #FFC83D;box-shadow:0 18px 40px rgba(10,10,40,.4)}}
.ha .ok{{width:80px;height:80px;border-radius:50%;background:#16A34A;color:#fff;font-size:52px;font-weight:800;display:flex;align-items:center;justify-content:center}}
.cal{{width:230px;background:#fff;border-radius:22px;overflow:hidden;text-align:center;box-shadow:0 16px 36px rgba(10,10,40,.4)}}
.cal-m{{background:#E5484D;color:#fff;font-weight:800;font-size:28px;letter-spacing:2px;padding:8px 0}}
.cal-d{{font-weight:800;font-size:110px;line-height:1.05;color:#121326}}
.cal-t{{font-weight:700;font-size:22px;color:#45434F;padding:0 0 12px}}

.big21{{width:170px;height:170px;border-radius:50%;background:#fff;color:#E8641B;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 14px 34px rgba(10,10,40,.35)}}
.big21 b{{font-size:78px;line-height:.9;font-weight:800}} .big21 span{{font-size:22px;font-weight:700;color:#121326}}
.bub{{width:96px;height:96px;border-radius:50%;background:#2A2C45;border:4px solid #FFC83D;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;box-shadow:0 10px 24px rgba(10,10,40,.35)}}
.bub b{{font-size:38px;line-height:1;font-weight:800}} .bub span{{font-size:18px;font-weight:700;color:#FFC83D}}
.week{{background:#fff;border-radius:20px;padding:16px 18px;box-shadow:0 14px 34px rgba(10,10,40,.35)}}
.wk-t{{font-weight:800;font-size:28px;color:#121326;margin-bottom:10px}} .wk{{display:flex;gap:6px}}
.wk i{{font-style:normal;width:34px;height:34px;border-radius:50%;background:#EEE7DC;color:#7C7568;font-weight:700;font-size:18px;display:flex;align-items:center;justify-content:center}}
.wk i.on{{background:#E8641B;color:#fff}}
.node{{display:flex;align-items:center;gap:14px;background:#fff;color:#121326;font-weight:800;font-size:32px;padding:12px 22px 12px 12px;border-radius:40px;box-shadow:0 14px 30px rgba(10,10,40,.35);white-space:nowrap}}
.node span{{width:48px;height:48px;border-radius:50%;background:#FFC83D;display:flex;align-items:center;justify-content:center;font-size:26px}}
.pline{{z-index:24}}
.gl{{width:110px;height:110px;border-radius:50%;background:#fff;color:#121326;font-weight:700;font-size:58px;display:flex;align-items:center;justify-content:center;box-shadow:0 0 0 10px rgba(255,255,255,.18),0 14px 30px rgba(10,10,40,.35)}}

#phone{{position:absolute;left:{PH_X}px;top:{PH_Y}px;width:{PH_W}px;height:{SH + 20}px;border-radius:56px;background:#090A14;padding:10px;box-shadow:0 34px 70px rgba(10,10,40,.45),0 6px 16px rgba(10,10,40,.3);z-index:20}}
#scr{{position:relative;width:{SW}px;height:{SH}px;border-radius:46px;overflow:hidden;background:#000}}
#cam{{position:absolute;left:0;top:0;width:{SW}px;height:{SH}px;transform-origin:0 0}}
.ly{{position:absolute;left:0;top:0;width:{SW}px;height:{SH}px;opacity:0}}
.tap{{position:absolute;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid var(--yel);background:rgba(255,200,61,.35);opacity:0;z-index:3}}
.chip{{position:absolute;z-index:25;display:flex;align-items:center;gap:12px;background:#fff;color:var(--ink);font-weight:700;font-size:32px;padding:14px 22px;border-radius:16px;box-shadow:0 14px 34px rgba(10,10,40,.32);white-space:nowrap;opacity:0}}
.chip:before{{content:"";width:14px;height:14px;border-radius:50%;background:var(--or);flex:0 0 14px}}
#sub{{z-index:60;position:absolute;left:461px;top:1560px;transform:translate(-50%,-50%);max-width:800px;background:#fff;color:#121326;box-shadow:0 12px 30px rgba(0,0,0,.35);font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:22px;text-align:center;white-space:nowrap;display:none}}
.badge{{position:absolute;z-index:26;left:540px;top:520px;width:260px;height:260px;border-radius:50%;background:var(--yel);color:var(--ink);display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:56px;line-height:.95;box-shadow:0 16px 40px rgba(10,10,40,.35);opacity:0}}
.badge small{{font-size:26px;font-weight:700;letter-spacing:2px}}
.note{{position:absolute;z-index:26;left:70px;width:782px;top:1250px;text-align:center;background:#fff;border:2px solid #E3D9CC;border-radius:22px;padding:18px 24px;font-weight:600;font-size:33px;line-height:1.3;color:var(--body);opacity:0}}
.note b{{color:var(--ink)}}
.end{{position:absolute;inset:0;background:var(--ink);color:#fff;opacity:0;z-index:50}}
.end .h{{position:absolute;left:70px;width:782px;text-align:center;font-weight:800}}
.qr{{position:absolute;left:291px;top:930px;width:340px;height:340px;background:#fff;border-radius:28px;padding:18px}}
.qr img{{width:100%;height:100%;display:block;image-rendering:pixelated}}
.srch{{position:absolute;left:111px;width:700px;top:760px;height:110px;border-radius:55px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 40px;font-weight:700;font-size:46px;color:var(--ink)}}
.fbtn{{position:absolute;left:206px;width:510px;top:1060px;height:130px;border-radius:65px;background:var(--yel);color:var(--ink);font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:18px}}
.glow{{position:absolute;border-radius:50%;background:var(--app);opacity:.45;filter:blur(90px)}}
.pr{{position:absolute;border-radius:40px;border:4px solid rgba(255,200,61,.6);opacity:0}}
.mph{{position:absolute;width:220px;height:470px;border-radius:30px;background:#090A14;padding:7px;box-shadow:0 24px 50px rgba(0,0,0,.5);opacity:0}}
.mph img{{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:24px;display:block}}

</style></head><body>
<div class="bgl" style="left:-180px;top:380px;width:760px;height:760px;background:#0D9488;opacity:.40"></div><div class="bgl" style="left:520px;top:1180px;width:700px;height:700px;background:#FFC83D;opacity:.16"></div><div class="bgd"></div>
<div class="hdr"><div class="wm"><b>Tutor</b><i>DA</i></div><div class="tag">CSIR-NET MATHS</div></div>
{steps_html}
{"".join(f'<div class="stg" data-k="{k}" style="background:{c}"><div class="dots"></div><div class="ring" style="width:660px;height:660px;margin:-330px 0 0 -330px"></div><div class="ring" style="width:900px;height:900px;margin:-450px 0 0 -450px"></div><div class="word" style="-webkit-text-stroke:4px {wc}">{w}</div></div>' for k, (c, w, wc) in enumerate(STAGES))}
<div id="phone"><div id="scr"><div id="cam">{layers}{''.join(f'<div class="tap" id="tap{i}" style="left:{x * SW / 1080:.1f}px;top:{y * SH / 2400:.1f}px"></div>' for i, (t, x, y) in enumerate(TAPS))}</div></div></div>
{chips_html}
{FX_HTML}
{cards_html}
<div class="tf" id="tfb"><span id="bt">TRUE</span><span id="bf">FALSE</span></div>
<div class="badge" id="badge"><small>FIRST</small>1 WEEK<small>FREE</small></div>
<div class="note" id="note"><b>Plus:</b> every lesson in every course is free</div>

<div class="end" id="qrsc">
 <div class="glow" style="left:200px;top:880px;width:520px;height:520px"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:371px;top:330px;width:180px;height:180px;border-radius:42px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h" style="top:560px;font-size:70px;letter-spacing:-1.5px">Get it on <span style="color:var(--yel)">Google Play</span></div>
 <div class="srch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>TutorDA LMS</div>
 <div class="qr"><img src="{shot('qr_play.png')}"></div>
 <div class="h" style="top:1300px;font-size:38px;font-weight:600;color:#C9CBE0">Scan to download · Android</div>
</div>
<div class="end" id="fol">
 <div class="glow" style="left:-60px;top:160px;width:640px;height:640px;opacity:.55"></div>
 <div class="glow" style="left:520px;top:980px;width:560px;height:560px;opacity:.35;background:var(--or)"></div>
 <div style="position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.07) 2px,transparent 2px);background-size:34px 34px"></div>
 <div class="pr" style="left:376px;top:255px;width:170px;height:170px"></div><div class="pr pr2" style="left:376px;top:255px;width:170px;height:170px"></div>
 <img class="fa" data-i="0.05" src="{shot('icon1.png')}" style="position:absolute;left:376px;top:255px;width:170px;height:170px;border-radius:40px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h fa" data-i="0.15" style="top:470px;font-size:132px;letter-spacing:-3px;line-height:1"><span style="color:#8DAAFF">Tutor</span><span style="color:var(--or)">DA</span></div>
 <div class="fa" data-i="0.3" style="position:absolute;left:311px;top:640px;width:300px;height:70px;border:3px solid rgba(255,255,255,.35);border-radius:35px;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:38px;color:#fff">@tutorda_</div>
 <div class="h fa" data-i="0.4" style="top:740px;font-size:38px;font-weight:600;color:#C9CBE0">Maths tricks · App updates</div>
 <div class="fbtn" id="fbtn" style="top:830px;height:120px"><span id="fl1" style="display:flex;align-items:center;gap:16px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</span><span id="fl2" style="display:none;align-items:center;gap:14px"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>Following</span></div>
 <div class="tap" id="ftap" style="left:461px;top:890px;z-index:40"></div>
 <div class="mph fr" data-i="0.35" data-r="-9" style="left:96px;top:1030px"><img src="{shot('shot05.png')}"></div>
 <div class="mph fr" data-i="0.45" data-r="9" style="left:606px;top:1030px"><img src="{shot('shot02.png')}"></div>
 <div class="mph fr" data-i="0.25" data-r="0" style="left:351px;top:990px;z-index:3"><img src="{shot('shot01.png')}"></div>
</div>
<div id="sub"></div>
<script>
const SCREENS={json.dumps(SCREENS)}, CAM={json.dumps(CAM)}, TAPS={json.dumps(TAPS)}, SUBS={json.dumps(SUBS)};
const SW={SW}, SH={SH}, QR_T={QR_T}, FOL_T={ST[6][0]}, FBT={C[6] + 0.05}, FREE_T={tw(5, "first") - 0.05}, SUBT={tw(5, "subscription")}, PHONE_IN={PHONE_IN};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
const SEC={json.dumps(SEC)};
function backo(p){{const c1=1.4,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
function render(t){{
  document.querySelectorAll('.stp').forEach(el=>{{ const a=+el.dataset.s, e=+el.dataset.e;
    const p=ease(cl((t-a)/0.35)), q=cl((e-t)/0.15); el.style.opacity=Math.min(p,q); el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  // section backdrops: cross-fade, giant word drifts, rings breathe
  document.querySelectorAll('.stg').forEach(el=>{{ const k=+el.dataset.k, [a,b]=SEC[k];
    const vis = t>=a-0.001 && t<b+0.3 && t<QR_T+0.3; el.style.display=vis?'block':'none';
    el.style.opacity = a<=0 ? 1 : ease(cl((t-a)/0.3)); el.style.zIndex=1+k;
    const w=el.querySelector('.word'); w.style.transform=`rotate(-8deg) translateX(${{-60*cl((t-a)/Math.max(1,b-a))}}px)`;
    el.querySelectorAll('.ring').forEach((r,j)=>{{ r.style.transform=`scale(${{1+0.05*Math.sin(t*2.2+j)}})`; }}); }});
  const pin=ease(cl((t-PHONE_IN)/0.55)); const ph=document.getElementById('phone'); ph.style.opacity = t<PHONE_IN ? 0 : 1; ph.style.transform=`translateY(${{8*Math.sin(t*1.7) + (1-pin)*900}}px)`;
  // animated explanations
  document.querySelectorAll('.an').forEach(el=>{{ const i=+el.dataset.i, o=+el.dataset.o, k=el.dataset.k;
    if(t<i-0.01 || t>o+0.25){{ el.style.opacity=0; return; }}
    const p=cl((t-i)/0.4), q=cl((o-t)/0.2+1)*0+cl((o+0.2-t)/0.2);
    let op=Math.min(ease(p),q), tf='';
    if(k==='pop') tf=`scale(${{0.5+0.5*backo(p)}})`;
    else if(k==='up') tf=`translateY(${{(1-ease(p))*40}}px)`;
    else if(k==='sweep'){{ tf=`scaleX(${{ease(cl((t-i)/0.35))}})`; }}
    else if(k==='fly'){{ const fx=+el.dataset.fx, fy=+el.dataset.fy, e=ease(cl((t-i)/0.5)); tf=`translate(${{fx*(1-e)}}px,${{fy*(1-e)}}px) scale(${{0.4+0.6*e}})`; }}
    else if(k==='draw'){{ op=q; const d=+(el.dataset.d||0.35); el.querySelectorAll('.dp').forEach(pth=>{{ const L=pth.getTotalLength(); pth.style.strokeDasharray = pth.getAttribute('stroke-dasharray') ? pth.getAttribute('stroke-dasharray') : L; if(!pth.getAttribute('stroke-dasharray')) pth.style.strokeDashoffset=L*(1-ease(cl((t-i)/d))); }});
      if(el.classList.contains('pline')){{ el.style.clipPath=`inset(0 0 ${{(1-cl((t-i)/d))*100}}% 0)`; }} }}
    el.style.opacity=op; el.style.transform=tf;
    el.querySelectorAll('.wk i').forEach(d=>{{ d.classList.toggle('on', t>=+d.dataset.d); }}); }});
  // quiz cards: slide in, a timer runs while you decide, the card flips to the verdict, then swipes away
  const c0=document.getElementById('card0'); {{ const o=SEC[1][0]-0.25, p=ease(cl((t-o)/0.4)); c0.style.opacity = t<o ? 1 : 1-p; c0.style.transform=`translateY(${{-700*p}}px) rotate(${{-8*p}}deg)`; }}
  document.querySelectorAll('.card[data-a]').forEach(el=>{{ const a=+el.dataset.a, d=+el.dataset.d, f=+el.dataset.f, o=+el.dataset.o, v=+el.dataset.v;
    if(t<a || t>o+0.45){{ el.style.opacity=0; return; }}
    const pin=ease(cl((t-a)/0.45)), pf=io(cl((t-f)/0.5)), po=ease(cl((t-o)/0.4));
    el.style.opacity=1;
    el.style.transform=`translateY(${{(1-pin)*500}}px) translateX(${{(v?1:-1)*1100*po}}px) rotate(${{(v?1:-1)*18*po}}deg)`;
    el.querySelector('.front').style.transform=`rotateY(${{180*pf}}deg)`; el.querySelector('.back').style.transform=`rotateY(${{180+180*pf}}deg)`;
    el.querySelector('.timer i').style.transform=`scaleX(${{1-cl((t-d)/Math.max(0.3,f-d))}})`; }});
  {{ const tfb=document.getElementById('tfb'); let on=null; document.querySelectorAll('.card[data-a]').forEach(el=>{{ if(t>=+el.dataset.d && t<+el.dataset.o) on=el; }});
    tfb.style.opacity = on ? 1 : 0;
    if(on){{ const f=+on.dataset.f, v=+on.dataset.v, pul=0.5+0.5*Math.sin(t*9), rev=t>=f+0.25;
      const bt=document.getElementById('bt'), bf=document.getElementById('bf');
      bt.style.background = rev ? (v?'#16A34A':'rgba(255,255,255,.05)') : `rgba(34,197,94,${{0.15+0.25*pul}})`;
      bf.style.background = rev ? (!v?'#E5484D':'rgba(255,255,255,.05)') : `rgba(248,113,113,${{0.15+0.25*(1-pul)}})`;
      bt.style.opacity = rev && !v ? .35 : 1; bf.style.opacity = rev && v ? .35 : 1; }} }}
  // screens: the latest one whose time has come, cross-faded in over 0.22 s
  let cur=0; SCREENS.forEach((s,i)=>{{ if(t>=s[0]) cur=i; }});
  document.querySelectorAll('.ly').forEach(el=>{{ el.style.opacity=0; el.style.zIndex=1; }});
  const prev = cur>0 ? SCREENS[cur-1][1] : null, k=cl((t-SCREENS[cur][0])/0.22);
  if(prev && k<1){{ const pe=document.querySelector(`.ly[data-src="${{prev}}"]`); pe.style.opacity=1; pe.style.zIndex=1; }}
  const ce=document.querySelector(`.ly[data-src="${{SCREENS[cur][1]}}"]`); ce.style.opacity=prev?k:1; ce.style.zIndex=2;
  // camera
  let z=1, fx=.5, fy=.5;
  for(const [a,d,Z,FX,FY] of CAM){{ if(t<a) break; const p=io(cl((t-a)/d)); z+= (Z-z)*p; fx+=(FX-fx)*p; fy+=(FY-fy)*p; }}
  let tx=SW/2 - z*fx*SW, ty=SH/2 - z*fy*SH; tx=Math.min(0,Math.max(SW-z*SW,tx)); ty=Math.min(0,Math.max(SH-z*SH,ty));
  document.getElementById('cam').style.transform=`translate(${{tx}}px,${{ty}}px) scale(${{z}})`;
  TAPS.forEach((tp,i)=>{{ const el=document.getElementById('tap'+i), p=(t-tp[0])/0.6;
    if(p<0||p>1){{ el.style.opacity=0; return; }} el.style.opacity=1-p; el.style.transform=`scale(${{(0.5+1.3*ease(p))/z}})`; }});
  document.querySelectorAll('.chip').forEach(el=>{{ const a=+el.dataset.a, b=+el.dataset.b;
    const p=ease(cl((t-a)/0.3)), q=cl((b-t)/0.2); el.style.opacity=Math.min(p,q); el.style.transform=`scale(${{0.85+0.15*p}})`; }});
  const bp=cl((t-FREE_T+0.05)/0.45); const bg=document.getElementById('badge');
  bg.style.opacity = t<QR_T ? cl(bp*3) : 0; bg.style.transform=`rotate(-10deg) scale(${{bp<=0?1.6:1.6-0.6*(1+2.7*Math.pow(bp-1,3)+1.7*Math.pow(bp-1,2))}})`;
  const nt=document.getElementById('note'); nt.style.opacity = t<QR_T ? ease(cl((t-SUBT)/0.35)) : 0;
  document.getElementById('qrsc').style.opacity = t>=FOL_T ? 0 : ease(cl((t-QR_T)/0.25));
  document.getElementById('fol').style.opacity = ease(cl((t-FOL_T)/0.25));
  const fb=document.getElementById('fbtn'), fp=cl((t-FOL_T-0.45)/0.4); fb.style.opacity=cl(fp*3); fb.style.transform=`scale(${{0.6+0.4*backo(fp)}})`;
  const on = t>=FBT+0.75; document.getElementById('fl1').style.display=on?'none':'flex'; document.getElementById('fl2').style.display=on?'flex':'none';
  fb.style.background = on ? '#0D9488' : 'var(--yel)'; fb.style.color = on ? '#fff' : 'var(--ink)';
  const ft=document.getElementById('ftap'), tp=(t-FBT-0.6)/0.6; ft.style.opacity = (tp<0||tp>1)?0:1-tp; ft.style.transform=`scale(${{0.6+1.6*ease(cl(tp))}})`;
  document.querySelectorAll('#fol .fa').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.4)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
  document.querySelectorAll('#fol .fr').forEach(el=>{{ const p=ease(cl((t-FOL_T-(+el.dataset.i))/0.5)); el.style.opacity=p; el.style.transform=`translateY(${{(1-p)*260}}px) rotate(${{el.dataset.r}}deg)`; }});
  document.querySelectorAll('#fol .pr').forEach((el,j)=>{{ const p=((t-FOL_T-0.3)/1.4 + j*0.5)%1; el.style.opacity = t<FOL_T+0.3 ? 0 : (1-p)*0.9; el.style.transform=`scale(${{1+0.6*p}})`; }});
  const sb=document.getElementById('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sb.style.display='block'; sb.textContent=s[2]; }} else sb.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_csir.html"); open(f, "w", encoding="utf-8").write(HTML)
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
    pg.goto("file://" + f); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
    return b, pg, f


def preview(ts):
    from PIL import Image, ImageDraw
    ims = []
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for t in ts:
            pg.evaluate(f"render({t})"); pg.screenshot(path=SCR + "dk.png")
            im = Image.open(SCR + "dk.png").convert("RGB").resize((270, 480)); ImageDraw.Draw(im).text((6, 6), f"{t}s", fill="red"); ims.append(im)
        b.close(); os.remove(f)
    cols = 8; sh = Image.new("RGB", (cols * 275, ((len(ims) + cols - 1) // cols) * 485), "white")
    for k, im in enumerate(ims): sh.paste(im, ((k % cols) * 275, (k // cols) * 485))
    sh.save(SCR + "csir_sheet.png")


def main():
    out = os.path.join(KIT, "out", "csir_app"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = [["wipe", t[0]] for t in TITLES[1:]] + [["stamp", c[2] + 0.2] for c in CARDS] + [["stamp", tw(5, "first") - 0.1], ["wordmark", ST[6][0]], ["chime", C[6] + 0.05]]
    json.dump(ev, open(os.path.join(KIT, "out", "csirapp_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_csirapp as A; A.make_audio('../out/csir_app/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_CSIR_promo_reel" + ("_draft" if DRAFT else "") + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fr, "f%05d.jpg"),
                    "-i", os.path.join(out, "mix.wav"), "-c:v", "libx264", "-preset", "slow", "-crf", "22", "-maxrate", "3800k",
                    "-bufsize", "7600k", "-pix_fmt", "yuv420p", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac",
                    "-b:a", "160k", "-ar", "48000", "-shortest", "-movflags", "+faststart", dst], check=True)
    print(dst, n, "frames")


if __name__ == "__main__":
    if "preview" in sys.argv:
        preview([float(x) for x in sys.argv[sys.argv.index("preview") + 1:]])
    else:
        main()
