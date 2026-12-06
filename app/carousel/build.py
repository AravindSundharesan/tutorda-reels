"""TutorDA LMS app launch carousel: 11 slides, 1080x1350, rendered with Playwright.

Every claim on the slides comes from the Play Store listing (org.tutorda.app, read 6 Dec 2026).
No price on screen (Aro, 6 Dec): only "first lesson of every course free".
Screenshots are the listing's own (app/play/shotNN.png, fetched by .github/workflows/fetch-play.yml).
"""
import os, sys
from playwright.sync_api import sync_playwright

HERE = os.path.dirname(os.path.abspath(__file__))
PLAY = os.path.join(HERE, "..", "play")
OUT = os.path.join(HERE, "out")
N = 11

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
:root{--paper:#F2ECE3;--ink:#121326;--body:#3B3A48;--or:#E8641B;--bl:#1F4FD8;--yel:#FFC83D;--rule:#DDD3C6;--card:#FBF8F3}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;font-family:P;background:var(--paper);color:var(--ink);position:relative;overflow:hidden}
.dark{background:var(--ink);color:#fff}
.hdr{position:absolute;left:90px;right:90px;top:70px;height:80px;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid var(--rule)}
.dark .hdr{border-color:#2A2C45}
.wm{font-weight:800;font-size:46px;letter-spacing:-.5px}.wm b{color:var(--bl);font-weight:800}.wm i{font-style:normal;color:var(--or)}
.dark .wm b{color:#7FA2FF}
.tag{font-weight:700;font-size:30px;color:var(--or);letter-spacing:.5px}
.ftr{position:absolute;left:90px;right:90px;bottom:62px;display:flex;justify-content:space-between;font-weight:700;font-size:32px;color:var(--ink)}
.dark .ftr{color:#C9CBE0}
.ftr .n{color:#8C8576}.dark .ftr .n{color:#8D90AE}
.col{position:absolute;left:90px;top:220px;width:468px}
.kick{display:inline-block;font-weight:700;font-size:30px;letter-spacing:2px;color:#fff;background:var(--or);padding:8px 20px;border-radius:12px}
h1{font-weight:800;font-size:62px;line-height:1.08;letter-spacing:-1px;margin-top:30px}
h1 em{font-style:normal;color:var(--or)}
.bd{font-weight:500;font-size:34px;line-height:1.45;color:var(--body);margin-top:30px}
.facts{margin-top:34px;display:flex;flex-direction:column;gap:18px}
.f{font-weight:700;font-size:32px;line-height:1.25;display:flex;gap:16px;align-items:flex-start}
.f:before{content:"";flex:0 0 18px;height:18px;border-radius:50%;background:var(--or);margin-top:13px}
.phone{position:absolute;width:388px;height:862px;border-radius:58px;background:#0B0C18;padding:13px;box-shadow:0 30px 60px rgba(18,19,38,.28),0 6px 14px rgba(18,19,38,.18)}
.phone img{width:100%;height:100%;object-fit:cover;object-position:top;border-radius:46px;display:block}
.ph-r{right:90px;top:240px}
"""

def page(body, dark=False, n=None, tag="NEW APP · ANDROID"):
    ftr = f'<div class="ftr"><span>@tutorda_</span><span class="n">{n}/{N}</span></div>' if n else ""
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>
<body class="{'dark' if dark else ''}"><div class="hdr"><div class="wm"><b>Tutor</b><i>DA</i></div><div class="tag">{tag}</div></div>
{body}{ftr}</body></html>"""

def shot(name):
    return "file://" + os.path.abspath(os.path.join(PLAY, name))

def feature(n, kick, h1, bd, img, facts=()):
    fx = "".join(f'<div class="f">{x}</div>' for x in facts)
    return page(f"""<div class="col"><span class="kick">{kick}</span><h1>{h1}</h1><p class="bd">{bd}</p>
<div class="facts">{fx}</div></div><div class="phone ph-r"><img src="{shot(img)}"></div>""", n=n)

S = {}

# 1 COVER: the product is the hook (lesson from the promo reviews: open on what it does, not on an ad)
S[1] = page(f"""
<style>
.cv{{position:absolute;left:120px;right:120px;top:210px}}
.cv h1{{font-size:104px;line-height:1.02;letter-spacing:-2px;margin:0;color:#fff}}
.cv h1 em{{color:var(--yel)}}
.cv p{{font-weight:500;font-size:38px;line-height:1.4;color:#C9CBE0;margin-top:30px}}
.cv p b{{color:#fff;font-weight:700}}
.p1{{left:150px;top:720px;transform:none;width:360px;height:800px}}
.p2{{left:560px;top:650px;width:360px;height:800px}}
.arrow{{position:absolute;left:478px;top:960px;width:110px;height:110px;border-radius:50%;background:var(--yel);display:flex;align-items:center;justify-content:center;z-index:5;box-shadow:0 10px 30px rgba(0,0,0,.35)}}
</style>
<div class="cv"><h1>Stuck on a sum?<br><em>Snap it.</em></h1>
<p>Take a photo, get every step. <b>The TutorDA LMS app</b> is now on Android.</p></div>
<div class="phone p1"><img src="{shot('shot06.png')}"></div>
<div class="arrow"><svg width="56" height="56" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg></div>
<div class="phone p2"><img src="{shot('shot01.png')}"></div>
""", dark=True)

# 2 STAKE / scope: everything it covers, readable on its own
rows = [("Class 1 to 12", "CBSE-aligned lessons"), ("JEE Main &amp; Adv.", "Maths, Physics, Chemistry"),
        ("Calculus I", "University level"), ("TNPSC", "Groups I to IV"), ("GATE", "Mathematics"),
        ("CSIR-NET", "Mathematical Sciences"), ("Olympiad", "Classes 1 to 12")]
rw = "".join(f'<div class="rw"><span class="k">{a}</span><span class="v">{b}</span></div>' for a, b in rows)
S[2] = page(f"""
<style>
.lad{{position:absolute;left:90px;right:90px;top:510px;display:flex;flex-direction:column;gap:12px}}
.rw{{display:flex;justify-content:space-between;align-items:center;background:var(--card);border-radius:20px;padding:16px 34px;border:2px solid #E6DDD0}}
.rw .k{{font-weight:800;font-size:38px}}.rw .v{{font-weight:600;font-size:32px;color:#6B6577;text-align:right}}
.rw:first-child{{background:var(--ink);border-color:var(--ink)}}.rw:first-child .k{{color:#fff}}.rw:first-child .v{{color:#C9CBE0}}
</style>
<div class="col" style="width:900px"><span class="kick">ONE APP</span>
<h1 style="font-size:84px">Class 1 to <em>CSIR-NET.</em></h1>
<p class="bd" style="margin-top:20px">Every level in one place. Pick yours and start.</p></div>
<div class="lad">{rw}</div>""", n=2)

S[3] = feature(3, "AI SOLVER", "Type it,<br>or <em>snap it.</em>",
    "Take a photo of a maths problem. The AI Solver writes out every step.",
    "shot01.png", ["Download or share the answer as an image", "Works on typed problems too"])

S[4] = feature(4, "LESSONS", "Lessons that show <em>every step.</em>",
    "Clear step-by-step explanations, with a picture summary for each step.",
    "shot02.png", ["CBSE-aligned, Class 1 to 12", "JEE, Calculus I and TNPSC", "TNPSC: 64+ lessons, 3,840+ questions"])

S[5] = feature(5, "PRACTICE", "20,000+<br>questions,<br><em>with hints.</em>",
    "273+ topic quizzes at easy, moderate and difficult levels.",
    "shot07.png", ["Stuck? Open a hint", "Wrong? Get a second chance", "An explanation for every answer"])

S[6] = feature(6, "GAMES", "21 maths games.<br><em>A new challenge daily.</em>",
    "Prime Pop, Speed Arithmetic, Fraction Match and more.",
    "shot05.png", ["30-second quiz with 3 lives", "Keep your streak going", "Earn XP as you play"])

S[7] = feature(7, "AI MENTOR", "Meet Dayzi, <em>your AI mentor.</em>",
    "Choose your grade and Dayzi suggests what to learn next.",
    "shot04.png", ["A learning path made for you", "Progress you can see", "A certificate for every course you finish"])

langs = [("English", "P"), ("தமிழ்", "Ta"), ("हिन्दी", "Hi"), ("తెలుగు", "Te"), ("ಕನ್ನಡ", "Kn"), ("മലയാളം", "Ml")]
lg = "".join(f'<span class="lg" style="font-family:{f},P">{t}</span>' for t, f in langs)
S[8] = page(f"""
<style>.lgs{{display:flex;flex-wrap:wrap;gap:14px;margin-top:36px}}
.lg{{font-weight:700;font-size:38px;line-height:1;padding:18px 24px;border-radius:16px;background:var(--card);border:2px solid #E6DDD0}}
.lg:first-child{{background:var(--ink);color:#fff;border-color:var(--ink)}}</style>
<div class="col"><span class="kick">6 LANGUAGES</span><h1>Learn in <em>your language.</em></h1>
<p class="bd">Switch lessons and quizzes to the language you think in.</p><div class="lgs">{lg}</div></div>
<div class="phone ph-r"><img src="{shot('shot11.png')}" style="object-position:bottom"></div>""", n=8)

S[9] = feature(9, "FOR TEACHERS", "Track every <em>student.</em>",
    "Mentor tools for tutors and teachers.",
    "shot09.png", ["Real quiz scores", "Set and edit assignments", "Send reminders", "Export results as CSV"])

recap = ["AI Solver: photo in, every step out", "Lessons from Class 1 to CSIR-NET", "20,000+ questions with hints",
         "21 maths games and a daily challenge", "Dayzi, your AI mentor, and certificates",
         "6 languages, including Tamil and Hindi", "Mentor tools for teachers",
         "First lesson of every course free"]
rc = "".join(f'<div class="ri"><span class="ck"><svg width="30" height="30" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg></span>{t}</div>' for t in recap)
S[10] = page(f"""
<style>.rl{{position:absolute;left:90px;right:90px;top:500px;display:flex;flex-direction:column;gap:22px}}
.ri{{display:flex;align-items:center;gap:24px;font-weight:700;font-size:36px;line-height:1.2}}
.ck{{flex:0 0 52px;height:52px;border-radius:50%;background:var(--or);display:flex;align-items:center;justify-content:center}}
.ri:last-child{{color:var(--or)}}</style>
<div class="col" style="width:900px"><span class="kick">SAVE THIS</span><h1>Everything in<br><em>TutorDA LMS</em></h1></div>
<div class="rl">{rc}</div>""", n=10, tag="RECAP")

S[11] = page(f"""
<style>.ct{{position:absolute;left:120px;right:120px;top:250px;text-align:center}}
.ic{{width:300px;height:300px;border-radius:66px;margin:0 auto;display:block;box-shadow:0 20px 50px rgba(0,0,0,.4)}}
.ct h1{{font-size:78px;margin-top:60px;color:#fff;letter-spacing:-1.5px}}
.ct h1 em{{color:var(--yel)}}
.srch{{margin:46px auto 0;width:760px;height:110px;border-radius:55px;background:#fff;display:flex;align-items:center;gap:24px;padding:0 40px;font-weight:700;font-size:42px;color:var(--ink)}}
.ct p{{font-weight:600;font-size:36px;color:#C9CBE0;margin-top:44px;line-height:1.45}}
.ct p b{{color:var(--yel)}}</style>
<div class="ct"><img class="ic" src="{shot('icon1.png')}">
<h1>Get it on <em>Google Play</em></h1>
<div class="srch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>TutorDA LMS</div>
<p>Android app · <b>first lesson of every course free</b></p></div>""", dark=True, n=11, tag="DOWNLOAD")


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
            pg.goto("file://" + f)
            pg.wait_for_load_state("networkidle")
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(OUT, f"TutorDA_App_{i:02d}.png"))
            # overflow check: anything outside the 1080x1350 page or past the 90 px side margins
            bad = pg.evaluate("""() => { const r=[]; for (const e of document.querySelectorAll('h1,p,.f,.rw,.ri,.lg,.srch,.kick,.ftr span,.wm,.tag,.phone')) {
                const b=e.getBoundingClientRect(); if (b.left<60||b.right>1020||b.top<40||b.bottom>1310) r.push(e.className+' '+e.tagName+' '+Math.round(b.left)+','+Math.round(b.top)+','+Math.round(b.right)+','+Math.round(b.bottom)); } return r; }""")
            print(i, "OK" if not bad else bad)
        b.close()


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or None)
