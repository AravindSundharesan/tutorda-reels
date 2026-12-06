"""TutorDA LMS student demo walkthrough (1080x1920, ~71 s).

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
QR_T = tw(7, "Search") - 0.1           # the download card replaces the phone here
STEPS = [  # (pill, title) per clip; clip 8 is the follow card
    ("APP DEMO · 1 MINUTE", "Your app tour"),
    ("STEP 1 OF 6 · AI SOLVER", "Snap it. Solve it."),
    ("STEP 2 OF 6 · LEARN", "Lessons for every level"),
    ("STEP 3 OF 6 · PRACTICE", "Test yourself"),
    ("STEP 4 OF 6 · GAMES", "Learn by playing"),
    ("STEP 5 OF 6 · AI MENTOR", "Dayzi guides you"),
    ("STEP 6 OF 6 · PROGRESS", "Progress you can see"),
    ("WHAT IT COSTS", "Every lesson free"),
]

# ---------------- what the phone shows: (t, screenshot) ----------------
SCREENS = [
    (0.0, "shot04.png"), (tw(0, "pick") - 0.15, "shot11.png"),
    (C[1] - 0.08, "shot04.png"), (tw(1, "Type") - 0.15, "shot06.png"), (tw(1, "every") - 0.25, "shot01.png"),
    (C[2] - 0.08, "shot04.png"), (tw(2, "Filter") - 0.15, "shot02.png"),
    (C[3] - 0.08, "shot10.png"), (tw(3, "Stuck") - 0.15, "shot07.png"),
    (C[4] - 0.08, "shot05.png"), (tw(4, "Prime") - 0.15, "shot08.png"), (tw(4, "streak") - 0.2, "shot06.png"),
    (C[5] - 0.08, "shot05.png"),
    (C[6] - 0.08, "shot09.png"),
    (C[7] - 0.08, "shot02.png"),
]

# ---------------- camera: (t, duration, zoom, focus x 0-1, focus y 0-1) ----------------
def cut(t, z=1.0, fx=0.5, fy=0.5):
    return (t, 0.01, z, fx, fy)


CAM = [
    cut(0.0, 1.0), (tw(0, "First"), 0.8, 1.25, 0.45, 0.55),
    cut(SCREENS[1][0], 1.0), (tw(0, "language"), 0.7, 1.4, 0.45, 0.62),
    cut(C[1] - 0.08, 1.0), (tw(1, "Open") - 0.2, 0.6, 1.4, 0.45, 0.52),
    cut(SCREENS[3][0], 1.0), (tw(1, "problem"), 0.6, 1.4, 0.45, 0.66), (tw(1, "tap", 1) - 0.3, 0.6, 1.25, 0.45, 0.8),
    cut(SCREENS[4][0], 1.25, 0.45, 0.3), (tw(1, "step"), 1.0, 1.35, 0.5, 0.55), (tw(1, "download") - 0.3, 0.6, 1.4, 0.45, 0.84),
    cut(C[2] - 0.08, 1.0), (tw(2, "go") - 0.2, 0.6, 1.4, 0.45, 0.58),
    cut(SCREENS[6][0], 1.0), (tw(2, "level"), 0.6, 1.4, 0.45, 0.25), (tw(2, "tap") - 0.25, 0.6, 1.4, 0.45, 0.45), (tw(2, "Each"), 0.8, 1.4, 0.45, 0.52),
    cut(C[3] - 0.08, 1.0), (tw(3, "easy") - 0.3, 0.6, 1.4, 0.45, 0.5),
    cut(SCREENS[8][0], 1.4, 0.45, 0.33), (tw(3, "answer") - 0.3, 0.7, 1.4, 0.45, 0.58), (tw(3, "explanation") - 0.2, 0.7, 1.4, 0.45, 0.86),
    cut(C[4] - 0.08, 1.0), (tw(4, "quick") - 0.2, 0.6, 1.35, 0.45, 0.32), (tw(4, "twenty-one") - 0.2, 0.7, 1.4, 0.45, 0.8),
    cut(SCREENS[10][0], 1.0), (tw(4, "numbers"), 0.8, 1.2, 0.35, 0.6),
    cut(SCREENS[11][0], 1.4, 0.4, 0.2),
    cut(C[5] - 0.08, 1.0), (tw(5, "AI") - 0.2, 0.6, 1.4, 0.45, 0.5),
    cut(C[6] - 0.08, 1.0), (tw(6, "real") - 0.3, 0.6, 1.4, 0.45, 0.21), (tw(6, "progress") - 0.2, 0.8, 1.35, 0.45, 0.7),
    cut(C[7] - 0.08, 1.0),
]

# ---------------- taps on real buttons: (t, x px, y px) in the 1080x2400 screenshot ----------------
TAPS = [
    (tw(0, "language") + 0.1, 540, 1080), (tw(0, "Tamil"), 540, 1240),
    (tw(1, "AI"), 300, 1180), (tw(1, "camera"), 936, 1600), (tw(1, "solve"), 540, 2022), (tw(1, "share"), 540, 2030),
    (tw(2, "Learn", 1) - 0.1, 300, 1392), (tw(2, "JEE"), 318, 618), (tw(2, "Calculus"), 612, 618), (tw(2, "start"), 924, 1212),
    (tw(3, "easy"), 540, 1116), (tw(3, "hint"), 300, 800), (tw(3, "answer"), 540, 1278),
    (tw(4, "quick"), 540, 600), (tw(4, "daily"), 540, 890),
    (tw(4, "tap"), 120, 855), (tw(4, "prime", 1), 279, 1410), (tw(4, "numbers"), 279, 1690), (tw(4, "float"), 456, 1968),
    (tw(5, "AI"), 540, 1160),
]

# ---------------- callout chips beside the phone: (t_in, t_out, text, side, y) ----------------
CHIPS = [
    (tw(0, "six"), ST[0][1], "6 languages", "r", 900),
    (tw(1, "photo") - 0.2, tw(1, "tap", 1) - 0.1, "Photo or typed", "l", 1050),
    (tw(1, "every") - 0.1, tw(1, "Then") - 0.1, "Every step shown", "r", 780),
    (tw(2, "JEE"), tw(2, "Each") - 0.1, "JEE · Calculus · TNPSC", "l", 1460),
    (tw(2, "picture"), ST[2][1], "Picture summary per step", "l", 1250),
    (tw(3, "unlock"), tw(3, "Stuck") - 0.1, "Easy → Moderate → Difficult", "l", 1250),
    (tw(3, "hint"), ST[3][1], "Hints + explanations", "r", 760),
    (tw(4, "twenty-one"), tw(4, "Prime") - 0.1, "21 maths games", "r", 1250),
    (tw(4, "streak"), ST[4][1], "Streaks + XP", "r", 760),
    (tw(5, "certificate") - 0.2, ST[5][1], "Certificate per course", "l", 1250),
    (tw(6, "assignments") - 0.1, ST[6][1], "Scores · Assignments · Reminders", "l", 1300),
]

DISPLAY = [(r"\bDaisy\b", "Dayzi"), (r"\bX P\b", "XP"), (r"\btwenty-one\b", "21"), (r"\bL M S\b", "LMS")]
clips = json.load(open(os.path.join(KIT, "topics", "app_demo", "clips.json")))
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

PH_W, PH_X, PH_Y = 500, 211, 520            # outer phone; inner screen 480 x 1067
SW, SH = 480, round(480 * 2400 / 1080)

imgs = sorted({s for _, s in SCREENS})
layers = "".join(f'<img class="ly" data-src="{s}" src="{shot(s)}">' for s in imgs)
steps_html = "".join(
    f'<div class="stp" data-s="{(-1 if k == 0 else ST[k][0]):.3f}" data-e="{(QR_T if k == 7 else ST[k][1]):.3f}"><div class="pill">{p}</div><div class="ttl">{t}</div></div>'
    for k, (p, t) in enumerate(STEPS))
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
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:var(--paper);color:var(--ink);position:relative}}
.hdr{{position:absolute;left:70px;width:782px;top:230px;height:88px;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #DDD3C6}}
.wm{{font-weight:800;font-size:50px;letter-spacing:-.5px}}.wm b{{color:var(--bl);font-weight:800}}.wm i{{font-style:normal;color:var(--or)}}
.tag{{font-weight:700;font-size:30px;color:var(--or);letter-spacing:.5px}}
.stp{{position:absolute;left:70px;width:782px;top:345px;opacity:0}}
.pill{{display:inline-block;font-weight:700;font-size:28px;letter-spacing:1.5px;color:#fff;background:var(--or);padding:6px 16px;border-radius:10px}}
.ttl{{font-weight:800;font-size:66px;letter-spacing:-1.5px;line-height:1.05;margin-top:12px;white-space:nowrap}}
.stage{{position:absolute;left:70px;width:782px;top:650px;height:900px;background:var(--app);border-radius:44px;overflow:hidden}}
.stage:after{{content:"";position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2px,transparent 2px);background-size:34px 34px}}
#phone{{position:absolute;left:{PH_X}px;top:{PH_Y}px;width:{PH_W}px;height:{SH + 20}px;border-radius:56px;background:#090A14;padding:10px;box-shadow:0 34px 70px rgba(10,10,40,.45),0 6px 16px rgba(10,10,40,.3);z-index:5}}
#scr{{position:relative;width:{SW}px;height:{SH}px;border-radius:46px;overflow:hidden;background:#000}}
#cam{{position:absolute;left:0;top:0;width:{SW}px;height:{SH}px;transform-origin:0 0}}
.ly{{position:absolute;left:0;top:0;width:{SW}px;height:{SH}px;opacity:0}}
.tap{{position:absolute;width:64px;height:64px;margin:-32px 0 0 -32px;border-radius:50%;border:5px solid var(--yel);background:rgba(255,200,61,.35);opacity:0;z-index:3}}
.chip{{position:absolute;z-index:8;display:flex;align-items:center;gap:12px;background:#fff;color:var(--ink);font-weight:700;font-size:32px;padding:14px 22px;border-radius:16px;box-shadow:0 14px 34px rgba(10,10,40,.32);white-space:nowrap;opacity:0}}
.chip:before{{content:"";width:14px;height:14px;border-radius:50%;background:var(--or);flex:0 0 14px}}
#sub{{z-index:20;position:absolute;left:461px;top:1700px;transform:translate(-50%,-50%);max-width:800px;background:rgba(18,19,38,.92);color:#fff;font-weight:600;font-size:42px;line-height:1.25;padding:16px 30px;border-radius:22px;text-align:center;white-space:nowrap;display:none}}
.badge{{position:absolute;z-index:9;left:556px;top:540px;width:260px;height:260px;border-radius:50%;background:var(--yel);color:var(--ink);display:flex;flex-direction:column;align-items:center;justify-content:center;font-weight:800;font-size:56px;line-height:.95;box-shadow:0 16px 40px rgba(10,10,40,.35);opacity:0}}
.badge small{{font-size:26px;font-weight:700;letter-spacing:2px}}
.note{{position:absolute;z-index:9;left:70px;width:782px;top:1420px;text-align:center;background:#fff;border:2px solid #E3D9CC;border-radius:22px;padding:18px 24px;font-weight:600;font-size:33px;line-height:1.3;color:var(--body);opacity:0}}
.note b{{color:var(--ink)}}
.end{{position:absolute;inset:0;background:var(--ink);color:#fff;opacity:0;z-index:30}}
.end .h{{position:absolute;left:70px;width:782px;text-align:center;font-weight:800}}
.qr{{position:absolute;left:291px;top:930px;width:340px;height:340px;background:#fff;border-radius:28px;padding:18px}}
.qr img{{width:100%;height:100%;display:block;image-rendering:pixelated}}
.srch{{position:absolute;left:111px;width:700px;top:760px;height:110px;border-radius:55px;background:#fff;display:flex;align-items:center;gap:22px;padding:0 40px;font-weight:700;font-size:46px;color:var(--ink)}}
.fbtn{{position:absolute;left:206px;width:510px;top:1060px;height:130px;border-radius:65px;background:var(--yel);color:var(--ink);font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:18px}}
.glow{{position:absolute;border-radius:50%;background:var(--app);opacity:.45;filter:blur(90px)}}
</style></head><body>
<div class="hdr"><div class="wm"><b>Tutor</b><i>DA</i></div><div class="tag">APP DEMO</div></div>
{steps_html}
<div class="stage"></div>
<div id="phone"><div id="scr"><div id="cam">{layers}{''.join(f'<div class="tap" id="tap{i}" style="left:{x * SW / 1080:.1f}px;top:{y * SH / 2400:.1f}px"></div>' for i, (t, x, y) in enumerate(TAPS))}</div></div></div>
{chips_html}
<div class="badge" id="badge"><small>EVERY</small>LESSON<small>FREE</small></div>
<div class="note" id="note"><b>Subscription</b> only for a few competitive-exam tracks</div>

<div class="end" id="qrsc">
 <div class="glow" style="left:200px;top:880px;width:520px;height:520px"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:371px;top:330px;width:180px;height:180px;border-radius:42px;box-shadow:0 18px 44px rgba(0,0,0,.5)">
 <div class="h" style="top:560px;font-size:70px;letter-spacing:-1.5px">Get it on <span style="color:var(--yel)">Google Play</span></div>
 <div class="srch"><svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg>TutorDA LMS</div>
 <div class="qr"><img src="{shot('qr_play.png')}"></div>
 <div class="h" style="top:1300px;font-size:38px;font-weight:600;color:#C9CBE0">Scan to download · Android</div>
</div>
<div class="end" id="fol">
 <div class="glow" style="left:160px;top:520px;width:600px;height:600px;opacity:.35"></div>
 <div class="h" style="top:560px;font-size:150px;letter-spacing:-3px"><span style="color:#8DAAFF">Tutor</span><span style="color:var(--or)">DA</span></div>
 <div class="h" style="top:790px;font-size:52px;font-weight:700;color:#C9CBE0">@tutorda_</div>
 <div class="fbtn" id="fbtn"><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</div>
</div>
<div id="sub"></div>
<script>
const SCREENS={json.dumps(SCREENS)}, CAM={json.dumps(CAM)}, TAPS={json.dumps(TAPS)}, SUBS={json.dumps(SUBS)};
const SW={SW}, SH={SH}, QR_T={QR_T}, FOL_T={ST[8][0]}, FBT={C[8] + 0.05}, FREE_T={tw(7, "free")}, SUBT={tw(7, "Only")};
const cl=x=>Math.max(0,Math.min(1,x)), ease=p=>1-Math.pow(1-p,3), io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2;
function render(t){{
  document.querySelectorAll('.stp').forEach(el=>{{ const a=+el.dataset.s, e=+el.dataset.e;
    const p=ease(cl((t-a)/0.35)), q=cl((e-t)/0.15); el.style.opacity=Math.min(p,q); el.style.transform=`translateY(${{(1-p)*30}}px)`; }});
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
  const fb=document.getElementById('fbtn'), fp=ease(cl((t-FBT)/0.35)); fb.style.opacity=fp; fb.style.transform=`scale(${{0.82+0.18*fp}})`;
  const sb=document.getElementById('sub'); const s=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(s && t<FOL_T){{ sb.style.display='block'; sb.textContent=s[2]; }} else sb.style.display='none';
}}
window.render=render;
</script></body></html>"""


def open_page(p):
    f = os.path.join(HERE, "_demo.html"); open(f, "w", encoding="utf-8").write(HTML)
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
    sh.save(SCR + "demo_sheet.png")


def main():
    out = os.path.join(KIT, "out", "app_demo"); fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    ev = [["wipe", ST[k][0]] for k in range(1, 7)] + [["stamp", tw(7, "free") - 0.05], ["wordmark", ST[8][0]], ["chime", C[8] + 0.05]]
    json.dump(ev, open(os.path.join(KIT, "out", "demo_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b, pg, f = open_page(p)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=90)
        b.close(); os.remove(f)
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_demo as A; A.make_audio('../out/app_demo/mix.wav')\" > /dev/null"], check=True)
    dst = os.path.join(KIT, "out" if DRAFT else "media", "TutorDA_App_Student_Demo" + ("_draft" if DRAFT else "") + ".mp4")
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
