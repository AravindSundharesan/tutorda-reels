"""TutorDA LMS app launch carousel v2: 11 slides, 1080x1350, rendered with Playwright.

v2 (6 Dec 2026, Aro): stronger design, real app screens on every slide, corrected offer:
every lesson of every course is free; a subscription is needed only for a few competitive-exam tracks.
Every claim comes from the Play Store listing (org.tutorda.app). No price on screen.
Screens: app/play/shot01..11.png are all 11 unique screenshots on the listing (its 24 slots repeat them).
"""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, "..", "play")
OUT = os.path.join(HERE, "out")
N = 11
OFFER = "Every lesson free"
OFFER_SUB = "Subscription only for a few competitive-exam tracks"


def img(n):
    return "file://" + os.path.abspath(os.path.join(PLAY, n))


CSS = """
@font-face{font-family:P;src:url(fonts/Poppins-Medium.ttf);font-weight:500}
@font-face{font-family:P;src:url(fonts/Poppins-SemiBold.ttf);font-weight:600}
@font-face{font-family:P;src:url(fonts/Poppins-Bold.ttf);font-weight:700}
@font-face{font-family:P;src:url(fonts/Poppins-ExtraBold.ttf);font-weight:800}
@font-face{font-family:Ta;src:url(fonts/noto-sans-tamil-tamil-700-normal.woff2)}
@font-face{font-family:Hi;src:url(fonts/noto-sans-devanagari-devanagari-700-normal.woff2)}
@font-face{font-family:Te;src:url(fonts/noto-sans-telugu-telugu-700-normal.woff2)}
@font-face{font-family:Kn;src:url(fonts/noto-sans-kannada-kannada-700-normal.woff2)}
@font-face{font-family:Ml;src:url(fonts/noto-sans-malayalam-malayalam-700-normal.woff2)}
:root{--paper:#F2ECE3;--ink:#121326;--body:#45434F;--or:#E8641B;--bl:#1F4FD8;--yel:#FFC83D;--app:#4F46E5;--app2:#3F37C9}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:P;background:var(--paper);color:var(--ink);position:relative;overflow:hidden}
.dark{background:var(--ink);color:#fff}
.hdr{position:absolute;left:80px;right:80px;top:56px;height:70px;display:flex;align-items:center;justify-content:space-between}
.wm{font-weight:800;font-size:44px;letter-spacing:-.5px}.wm b{color:var(--bl);font-weight:800}.wm i{font-style:normal;color:var(--or)}
.dark .wm b{color:#8DAAFF}
.hdl{font-weight:700;font-size:30px;color:#7C7568}.dark .hdl{color:#9A9DB8}
.txt{position:absolute;left:80px;right:80px;top:160px}
.kick{display:flex;align-items:center;gap:16px;font-weight:700;font-size:30px;letter-spacing:2px;color:var(--or)}
.kick .n{color:#fff;background:var(--or);border-radius:10px;padding:4px 14px;letter-spacing:0}
h1{font-weight:800;font-size:78px;line-height:1.04;letter-spacing:-1.8px;margin-top:20px}
h1 em{font-style:normal;color:var(--or)}
.bd{font-weight:500;font-size:34px;line-height:1.4;color:var(--body);margin-top:18px;max-width:900px}
.stage{position:absolute;left:0;right:0;bottom:0;background:var(--app);overflow:hidden;border-radius:56px 56px 0 0}
.stage .grid{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2px,transparent 2px);background-size:36px 36px}
.ph{position:absolute;border-radius:52px;background:#090A14;padding:11px;box-shadow:0 34px 70px rgba(10,10,40,.45),0 6px 16px rgba(10,10,40,.3)}
.ph img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:42px;display:block}
.co{position:absolute;display:flex;align-items:center;gap:14px;background:#fff;color:var(--ink);font-weight:700;font-size:32px;padding:16px 26px;border-radius:18px;box-shadow:0 14px 34px rgba(10,10,40,.35);white-space:nowrap;z-index:20}
.co:before{content:"";width:16px;height:16px;border-radius:50%;background:var(--or);flex:0 0 16px}
.chips{display:flex;flex-wrap:wrap;gap:12px;margin-top:24px}
.chip{font-weight:700;font-size:30px;padding:10px 20px;border-radius:14px;background:#fff;border:2px solid #E3D9CC}
.chip.k{background:var(--ink);color:#fff;border-color:var(--ink)}
"""


def phone(src, x, y, w, rot=0, z=1, pos="top"):
    h = round(w * 2400 / 1080) + 22
    return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w + 22}px;height:{h}px;transform:rotate({rot}deg);z-index:{z}">'
            f'<img src="{img(src)}" style="object-position:{pos}"></div>')


def co(text, x, y):
    return f'<div class="co" style="left:{x}px;top:{y}px">{text}</div>'


def page(inner, n, dark=False, right="@tutorda_"):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{'dark' if dark else ''}"><div class="hdr"><div class="wm"><b>Tutor</b><i>DA</i></div><div class="hdl">{right}</div></div>
{inner}</body></html>"""


def head(n, kick, h1, bd="", extra=""):
    return (f'<div class="txt"><div class="kick"><span class="n">{n:02d}/{N}</span>{kick}</div>'
            f'<h1>{h1}</h1>{f"<p class=bd>{bd}</p>" if bd else ""}{extra}</div>')


def stage(top, inner):
    return f'<div class="stage" style="top:{top}px"><div class="grid"></div>{inner}</div>'


S = {}

# 1 COVER: three real screens fanned, the solver in front
S[1] = page(f"""
<style>.cv{{position:absolute;left:80px;right:80px;top:170px}}
.pill{{display:inline-block;background:var(--yel);color:var(--ink);font-weight:800;font-size:30px;letter-spacing:1.5px;padding:10px 22px;border-radius:12px}}
.cv h1{{font-size:112px;color:#fff;letter-spacing:-3px;margin-top:26px;line-height:.98}}.cv h1 em{{color:var(--yel)}}
.cv p{{font-weight:500;font-size:36px;color:#B9BCD6;margin-top:22px}}.cv p b{{color:#fff}}
.glow{{position:absolute;left:140px;top:620px;width:800px;height:800px;border-radius:50%;background:var(--app);opacity:.55;filter:blur(90px)}}</style>
<div class="glow"></div>
<div class="cv"><span class="pill">NEW · ANDROID APP</span><h1>Stuck on a sum?<br><em>Snap it.</em></h1>
<p><b>TutorDA LMS</b> writes out every step.</p></div>
{phone('shot06.png', 30, 690, 360, -9, 1)}
{phone('shot05.png', 668, 690, 360, 9, 1)}
{phone('shot01.png', 319, 610, 420, 0, 3)}
""", 1, dark=True, right="NEW APP")

# 2 LEVELS / LESSONS
lv = ["Class 1 to 12", "JEE Main &amp; Advanced", "Calculus I", "TNPSC", "GATE", "CSIR-NET", "Olympiad"]
chips = '<div class="chips">' + "".join(f'<span class="chip{" k" if i == 0 else ""}">{t}</span>' for i, t in enumerate(lv)) + "</div>"
S[2] = page(head(2, "LESSONS", "Class 1 to <em>CSIR-NET.</em>", "", chips) + stage(610,
    phone('shot09.png', 560, 80, 360, 5, 1) + phone('shot02.png', 150, 60, 380, -3, 2) +
    co("Step-by-step lessons", 560, 470) + co("A picture summary per step", 80, 590)), 2)

# 3 AI SOLVER
S[3] = page(head(3, "AI SOLVER", "Type it, or <em>snap it.</em>", "Take a photo of a maths problem. The AI Solver writes out every step.") + stage(590,
    phone('shot06.png', 110, 90, 350, -4, 1) + phone('shot01.png', 520, 50, 380, 3, 2) +
    co("Snap a photo", 80, 380) + co("Every step, written out", 470, 600)), 3)

# 4 PRACTICE
S[4] = page(head(4, "PRACTICE", "20,000+ questions,<br><em>with hints.</em>", "273+ topic quizzes at easy, moderate and difficult levels.") + stage(590,
    phone('shot10.png', 110, 90, 350, -4, 1) + phone('shot07.png', 520, 50, 380, 3, 2) +
    co("Easy · Moderate · Difficult", 80, 520) + co("Stuck? Open a hint", 560, 330) + co("Wrong? Second chance", 520, 640)), 4)

# 5 GAMES + DAILY
S[5] = page(head(5, "GAMES", "21 maths games.<br><em>A new challenge daily.</em>", "Prime Pop, Speed Arithmetic, Fraction Match and more.") + stage(640,
    phone('shot08.png', 40, 120, 300, -7, 1) + phone('shot03.png', 740, 120, 300, 7, 1) + phone('shot05.png', 345, 60, 370, 0, 3) +
    co("30-second quiz · 3 lives", 300, 560)), 5)

# 6 DAYZI
S[6] = page(head(6, "AI MENTOR", "Meet Dayzi,<br><em>your AI mentor.</em>", "Choose your grade. Dayzi suggests your path and tracks your progress.") + stage(610,
    phone('shot05.png', 560, 90, 350, 4, 1) + phone('shot04.png', 150, 50, 380, -3, 2) +
    co("A path made for you", 560, 380) + co("A certificate for every course", 90, 540)), 6)

# 7 LANGUAGES
langs = [("English", "P"), ("தமிழ்", "Ta"), ("हिन्दी", "Hi"), ("తెలుగు", "Te"), ("ಕನ್ನಡ", "Kn"), ("മലയാളം", "Ml")]
lst = "".join(f'<div class="lg" style="top:{70 + k * 96}px;font-family:{f},P">{t}</div>' for k, (t, f) in enumerate(langs))
S[7] = page(head(7, "6 LANGUAGES", "Learn in <em>your language.</em>", "Switch lessons and quizzes to the language you think in.") +
    "<style>.lg{position:absolute;left:80px;width:380px;height:80px;border-radius:18px;background:#fff;color:var(--ink);font-weight:700;font-size:40px;display:flex;align-items:center;padding:0 30px;box-shadow:0 10px 24px rgba(10,10,40,.25)}.lg:first-child{background:var(--yel)}</style>" +
    stage(590, lst + '<div class="ph" style="left:520px;top:60px;width:420px;height:640px;z-index:2"><img src="' + img('shot11.png') + '" style="object-position:bottom"></div>'), 7)

# 8 TEACHERS
cl = "".join(co(t, 80, 120 + k * 120) for k, t in enumerate(["Real quiz scores", "Editable assignments", "Reminders", "Export as CSV"]))
S[8] = page(head(8, "FOR TEACHERS", "Track every <em>student.</em>", "Mentor tools for tutors and teachers, inside the same app.") + stage(590,
    cl + phone('shot09.png', 540, 50, 380, 3, 2)), 8)

# 9 THE OFFER (corrected 6 Dec)
S[9] = page(f"""
<style>.big{{position:absolute;left:80px;right:80px;top:170px}}
.big h1{{font-size:128px;letter-spacing:-3.5px;line-height:.95}}
.note{{display:inline-flex;align-items:center;gap:16px;margin-top:30px;background:#fff;border:2px solid #E3D9CC;border-radius:18px;padding:16px 24px;font-weight:600;font-size:31px;color:var(--body)}}
.note b{{color:var(--ink)}}
.seal{{position:absolute;right:90px;top:30px;width:260px;height:260px;border-radius:50%;background:var(--yel);color:var(--ink);display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:54px;line-height:.95;transform:rotate(-10deg);box-shadow:0 16px 40px rgba(10,10,40,.35);z-index:10}}
.seal small{{font-size:28px;font-weight:700;letter-spacing:2px}}</style>
<div class="big"><div class="kick"><span class="n">09/{N}</span>WHAT IT COSTS</div>
<h1 style="margin-top:22px">Every lesson.<br><em>Free.</em></h1>
<div class="note"><b>Subscription</b>&nbsp;only for a few competitive-exam tracks</div></div>
{stage(700, phone('shot07.png', 560, 90, 340, 5, 1) + phone('shot02.png', 170, 60, 370, -3, 2) + '<div class="seal"><small>EVERY</small>LESSON<small>FREE</small></div>')}
""", 9)

# 10 RECAP: real screens as tiles (the screenshot slide)
tiles = [("shot01.png", "AI Solver"), ("shot02.png", "Lessons"), ("shot07.png", "20,000+ Qs"), ("shot05.png", "21 games"),
         ("shot03.png", "Daily quiz"), ("shot04.png", "Dayzi mentor"), ("shot11.png", "6 languages"), ("shot09.png", "For teachers")]
tl = "".join(
    f'<div class="tile" style="left:{80 + (k % 4) * 235}px;top:{310 + (k // 4) * 420}px"><div class="ti"><img src="{img(s)}" style="object-position:{"bottom" if s == "shot11.png" else "top"}"></div><span>{t}</span></div>'
    for k, (s, t) in enumerate(tiles))
S[10] = page(f"""
<style>.tile{{position:absolute;width:215px}}
.ti{{width:215px;height:345px;border-radius:24px;overflow:hidden;background:#090A14;padding:7px;box-shadow:0 14px 30px rgba(18,19,38,.22)}}
.ti img{{width:100%;height:100%;object-fit:cover;border-radius:18px;display:block}}
.tile span{{display:block;margin-top:14px;font-weight:700;font-size:30px;text-align:center;white-space:nowrap}}
.foot{{position:absolute;left:80px;right:80px;top:1150px;text-align:center;font-weight:600;font-size:31px;color:var(--body);line-height:1.35;background:#fff;border:2px solid #E3D9CC;border-radius:20px;padding:16px 20px}}
.foot b{{display:block;color:var(--or);font-weight:800;font-size:40px}}</style>
{head(10, "SAVE THIS", "Everything in <em>TutorDA LMS</em>").replace('<h1>', '<h1 style="font-size:62px">')}
{tl}
<div class="foot"><b>{OFFER}</b>{OFFER_SUB}</div>
""", 10)

# 11 CTA
S[11] = page(f"""
<style>.ct{{position:absolute;left:80px;right:80px;top:150px;text-align:center}}
.ic{{width:210px;height:210px;border-radius:48px;display:block;margin:0 auto;box-shadow:0 18px 44px rgba(0,0,0,.5)}}
.ct h1{{font-size:80px;color:#fff;margin-top:34px;letter-spacing:-2px}}.ct h1 em{{color:var(--yel)}}
.srch{{margin:30px auto 0;width:720px;height:104px;border-radius:52px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 38px;font-weight:700;font-size:42px;color:var(--ink)}}
.ct p{{font-weight:600;font-size:32px;color:#B9BCD6;margin-top:24px}}.ct p b{{color:var(--yel)}}
.glow{{position:absolute;left:140px;top:800px;width:800px;height:700px;border-radius:50%;background:var(--app);opacity:.5;filter:blur(90px)}}</style>
<div class="glow"></div>
<div class="ct"><img class="ic" src="{img('icon1.png')}"><h1>Get it on <em>Google Play</em></h1>
<div class="srch"><svg width="46" height="46" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>TutorDA LMS</div>
<p><b>{OFFER}</b> · Android app</p></div>
{phone('shot04.png', 70, 900, 310, -8, 1)}{phone('shot05.png', 678, 900, 310, 8, 1)}{phone('shot01.png', 364, 840, 330, 0, 3)}
""", 11, dark=True, right="DOWNLOAD")


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for i in sorted(S):
            if only and i not in only:
                continue
            f = os.path.join(HERE, f"_s{i:02d}.html")
            open(f, "w", encoding="utf-8").write(S[i])
            pg.goto("file://" + f); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(OUT, f"TutorDA_App_{i:02d}.png"))
            # text and callouts must sit inside the 60 px side margins and inside the page
            bad = pg.evaluate("""() => { const r=[]; for (const e of document.querySelectorAll('h1,.bd,.kick,.chip,.co,.lg,.srch,.tile span,.foot,.note,.wm,.hdl,.seal')) {
                const b=e.getBoundingClientRect(); if (b.left<60||b.right>1020||b.top<40||b.bottom>1320) r.push((e.className||e.tagName)+' '+Math.round(b.left)+','+Math.round(b.top)+','+Math.round(b.right)+','+Math.round(b.bottom)); } return r; }""")
            print(i, "OK" if not bad else bad)
        b.close()
    for f in os.listdir(HERE):
        if f.startswith("_s") and f.endswith(".html"):
            os.remove(os.path.join(HERE, f))


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
