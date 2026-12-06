"""TutorDA LMS app promo reel v2 (1080x1920, ~29.7 s), matching the v2 carousel.

v2 (6 Dec 2026, Aro): real app screens in every scene (all 11 unique listing screenshots), the app's
indigo stage, and the corrected offer: every lesson of every course is free; a subscription is needed
only for a few competitive-exam tracks. No price on screen. Safe zone: content inside x 70-852, y 230-1450.
Picture: one HTML page whose JS render(t) poses every element; Playwright captures each frame.
Sound: the kit's voice + music + sfx mix (engine/aud_app.py, topics/app_promo).
Usage: python3 build_reel.py [draft] | python3 build_reel.py preview t1 t2 ...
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


def tw(clip, word, nth=0):
    hits = [t for w, t in W[clip] if w.strip(",.?!").lower() == word.lower()]
    return round(hits[nth], 3)


S = {
    1: (0.0, C[1] - 0.08),
    2: (C[1] - 0.08, tw(1, "Twenty") - 0.12),
    3: (tw(1, "Twenty") - 0.12, tw(1, "Twenty-one") - 0.12),
    4: (tw(1, "Twenty-one") - 0.12, C[2] - 0.08),
    5: (C[2] - 0.08, tw(2, "In") - 0.12),
    6: (tw(2, "In") - 0.12, tw(2, "And") - 0.12),
    7: (tw(2, "And") - 0.12, C[3] - 0.08),
    8: (C[3] - 0.08, C[3] + OFF[3][1] - 0.12),
    9: (C[3] + OFF[3][1] - 0.12, DUR),
}
FOLLOW_T = C[3] + OFF[3][1]

DISPLAY = [(r"\bT\. N\. P\. S\. C\.", "TNPSC"), (r"\bC S I R (?:net|NET)\b", "CSIR-NET"), (r"\bDaisy\b", "Dayzi"),
           (r"\bclass one\b", "Class 1"), (r"\bTwenty thousand\b", "20,000"), (r"\bTwenty-one\b", "21")]
clips = json.load(open(os.path.join(KIT, "topics", "app_promo", "clips.json")))
SUBS = []
for i in range(3):
    segs = [s.strip() for s in clips[i][2].split("|")]
    n = [len(s.split()) for s in segs]
    assert sum(n) == len(W[i]), (i, sum(n), len(W[i]))
    k = 0; starts = []
    for c in n:
        starts.append(W[i][k][1] - 0.05); k += c
    end_clip = C[i + 1] - 0.05
    for j, s in enumerate(segs):
        e = starts[j + 1] if j + 1 < len(segs) else min(end_clip, W[i][-1][1] + 0.9)
        txt = s
        for a, b in DISPLAY:
            txt = re.sub(a, b, txt)
        SUBS.append([round(starts[j], 3), round(e, 3), txt])


def shot(n):
    return "file://" + os.path.join(PLAY, n)


def font(n):
    return "file://" + os.path.join(FONTS, n)


def A(kind, t, d=0.38):
    return f'data-a="{kind}" data-t="{t:.3f}" data-d="{d}"'


def hdr(dark):
    return f'<div class="hdr {"hd" if dark else ""}"><div class="wm"><b>Tutor</b><i>DA</i></div><div class="tag">NEW APP · ANDROID</div></div>'


def ph(src, x, y, w, rot=0, z=1, t_in=None, kb=None, pos="top", h=None, extra=""):
    """A phone holding a real listing screenshot. x, y are inside its parent (stage or scene)."""
    h = h or round(w * 2400 / 1080) + 20
    anim = A("up", t_in, 0.45) if t_in is not None else ""
    kbs = f'data-kb="{kb[0]:.3f},{kb[1]:.3f}"' if kb else ""
    return (f'<div class="ph" style="left:{x}px;top:{y}px;width:{w + 20}px;height:{h}px;z-index:{z}" data-rot="{rot}" {anim} {kbs}>'
            f'<img src="{shot(src)}" style="object-position:{pos}">{extra}</div>')


def co(text, x, y, t):
    return f'<div class="co" style="left:{x}px;top:{y}px" {A("pop", t, 0.3)}>{text}</div>'


def stage(top, inner, h=None):
    h = h or (1450 - top)
    return f'<div class="stage" style="top:{top}px;height:{h}px"><div class="dots"></div>{inner}</div>'


s1, s2, s3, s4, s5, s6, s7, s8, s9 = (S[i] for i in range(1, 10))

# scene 2: level chips appear on the word that names them (unspoken ones fill in between)
lv = [("Class 1 to 12", tw(1, "class")), ("JEE Main &amp; Adv.", tw(1, "JEE")), ("Calculus I", tw(1, "JEE") + 0.3),
      ("TNPSC", tw(1, "T")), ("GATE", tw(1, "T") + 0.45), ("CSIR-NET", tw(1, "C", 1)), ("Olympiad", tw(1, "C", 1) + 0.35)]
chips2 = '<div class="chips" style="top:540px">' + "".join(
    f'<span class="chip{" k" if i == 0 else ""}" {A("pop", t - 0.05, 0.28)}>{x}</span>' for i, (x, t) in enumerate(lv)) + "</div>"

langs = [("English", "P", "English"), ("தமிழ்", "Ta", "Tamil"), ("हिन्दी", "Hi", "Hindi"),
         ("తెలుగు", "Te", "Telugu"), ("ಕನ್ನಡ", "Kn", "Kannada"), ("മലയാളം", "Ml", "Malayalam")]
lang_html = "".join(
    f'<div class="lg" style="top:{40 + k * 100}px;font-family:{f},P" {A("pop", tw(2, en) - 0.04, 0.28)}>{t}</div>'
    for k, (t, f, en) in enumerate(langs))

HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>
@font-face{{font-family:P;src:url({font('Poppins-Medium.ttf')});font-weight:500}}
@font-face{{font-family:P;src:url({font('Poppins-SemiBold.ttf')});font-weight:600}}
@font-face{{font-family:P;src:url({font('Poppins-Bold.ttf')});font-weight:700}}
@font-face{{font-family:P;src:url({font('Poppins-ExtraBold.ttf')});font-weight:800}}
@font-face{{font-family:Ta;src:url({font('noto-sans-tamil-tamil-700-normal.woff2')})}}
@font-face{{font-family:Hi;src:url({font('noto-sans-devanagari-devanagari-700-normal.woff2')})}}
@font-face{{font-family:Te;src:url({font('noto-sans-telugu-telugu-700-normal.woff2')})}}
@font-face{{font-family:Kn;src:url({font('noto-sans-kannada-kannada-700-normal.woff2')})}}
@font-face{{font-family:Ml;src:url({font('noto-sans-malayalam-malayalam-700-normal.woff2')})}}
:root{{--paper:#F2ECE3;--ink:#121326;--body:#45434F;--or:#E8641B;--bl:#1F4FD8;--yel:#FFC83D;--app:#4F46E5}}
*{{box-sizing:border-box;margin:0;padding:0}}
body{{width:1080px;height:1920px;overflow:hidden;font-family:P;background:var(--paper);color:var(--ink)}}
.sc{{position:absolute;inset:0;background:var(--paper);overflow:hidden}}.dk{{background:var(--ink);color:#fff}}
.hdr{{position:absolute;left:70px;width:782px;top:230px;height:88px;display:flex;align-items:center;justify-content:space-between;border-bottom:3px solid #DDD3C6}}
.hd{{border-color:#2A2C45}}
.wm{{font-weight:800;font-size:50px;letter-spacing:-.5px}}.wm b{{color:var(--bl);font-weight:800}}.wm i{{font-style:normal;color:var(--or)}}
.hd .wm b{{color:#8DAAFF}}
.tag{{font-weight:700;font-size:30px;color:var(--or);letter-spacing:.5px}}
.h{{position:absolute;left:70px;width:782px;font-weight:800;letter-spacing:-1.5px;line-height:1.04}}
.o{{color:var(--or)}}.y{{color:var(--yel)}}
.stage{{position:absolute;left:70px;width:782px;background:var(--app);border-radius:44px;overflow:hidden}}
.stage .dots{{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,.10) 2px,transparent 2px);background-size:34px 34px}}
.ph{{position:absolute;border-radius:50px;background:#090A14;padding:10px;box-shadow:0 30px 64px rgba(10,10,40,.45),0 6px 14px rgba(10,10,40,.3)}}
.ph img{{width:100%;height:100%;object-fit:cover;border-radius:41px;display:block}}
.ph .ov{{position:absolute;left:10px;top:10px;width:calc(100% - 20px);height:calc(100% - 20px)}}
.co{{position:absolute;display:flex;align-items:center;gap:14px;background:#fff;color:var(--ink);font-weight:700;font-size:34px;padding:16px 26px;border-radius:18px;box-shadow:0 14px 34px rgba(10,10,40,.35);white-space:nowrap;z-index:20}}
.co:before{{content:"";width:16px;height:16px;border-radius:50%;background:var(--or);flex:0 0 16px}}
.chips{{position:absolute;left:70px;width:782px;display:flex;flex-wrap:wrap;gap:12px}}
.chip{{font-weight:700;font-size:32px;padding:10px 20px;border-radius:14px;background:#fff;border:2px solid #E3D9CC}}
.chip.k{{background:var(--ink);color:#fff;border-color:var(--ink)}}
.lg{{position:absolute;left:40px;width:330px;height:84px;border-radius:18px;background:#fff;color:var(--ink);font-weight:700;font-size:42px;display:flex;align-items:center;padding:0 28px;box-shadow:0 10px 24px rgba(10,10,40,.25)}}
.stamp{{position:absolute;left:141px;top:820px;width:640px;height:290px;border:14px solid var(--or);border-radius:36px;color:var(--or);font-weight:800;font-size:200px;letter-spacing:6px;display:flex;align-items:center;justify-content:center;background:var(--paper)}}
.note{{position:absolute;left:70px;width:782px;top:1210px;text-align:center;background:#fff;border:2px solid #E3D9CC;border-radius:22px;padding:20px 24px;font-weight:600;font-size:34px;line-height:1.35;color:var(--body)}}
.note b{{color:var(--ink)}}
.flash{{position:absolute;inset:0;background:#fff;opacity:0;pointer-events:none;z-index:50}}
.glow{{position:absolute;border-radius:50%;background:var(--app);opacity:.5;filter:blur(90px)}}
.srch{{position:absolute;left:96px;width:730px;top:900px;height:116px;border-radius:58px;background:#fff;display:flex;align-items:center;gap:26px;padding:0 44px;font-weight:700;font-size:48px;color:var(--ink)}}
.caret{{display:inline-block;width:4px;height:54px;background:var(--or);margin-left:4px;vertical-align:middle}}
.fbtn{{position:absolute;left:206px;width:510px;top:1060px;height:130px;border-radius:65px;background:var(--yel);color:var(--ink);font-weight:800;font-size:58px;display:flex;align-items:center;justify-content:center;gap:18px}}
#sub{{z-index:100;position:absolute;left:461px;top:1560px;transform:translate(-50%,-50%);max-width:782px;background:rgba(18,19,38,.92);color:#fff;font-weight:600;font-size:44px;line-height:1.25;padding:18px 34px;border-radius:24px;text-align:center;white-space:nowrap;display:none;box-shadow:0 10px 30px rgba(0,0,0,.25)}}
</style></head><body>

<div class="sc dk" id="s1" data-s="{s1[0]}" data-e="{s1[1]}">{hdr(True)}
 <div class="glow" style="left:220px;top:820px;width:480px;height:560px"></div>
 <div class="h" style="top:350px;font-size:86px;color:#fff">Stuck on a sum?<br><span class="y">Snap it.</span></div>
 {ph('shot02.png', 116, 690, 280, -6, 1, None, s1)}
 {ph('shot05.png', 500, 690, 280, 6, 1, None, s1)}
 {ph('shot06.png', 266, 600, 370, 0, 3, None, s1, extra=f'<img class="ov" id="rev" src="{shot("shot01.png")}" style="border-radius:41px;object-position:top;clip-path:inset(0 0 100% 0)">')}
 <div class="co" style="left:90px;top:1250px" {A("pop", tw(0, "writes") - 0.05, 0.3)}>Every step, written out</div>
 <div class="flash" id="flash"></div>
</div>

<div class="sc" id="s2" data-s="{s2[0]}" data-e="{s2[1]}">{hdr(False)}
 <div class="h" style="top:350px;font-size:96px" {A("up", s2[0] + 0.05, 0.35)}>One app.</div>
 <div class="h o" style="top:455px;font-size:64px" {A("up", s2[0] + 0.15, 0.35)}>Class 1 to CSIR-NET.</div>
 {chips2}
 {stage(720, ph('shot09.png', 400, 60, 330, 5, 1, s2[0] + 0.25, s2) + ph('shot02.png', 50, 40, 350, -3, 2, s2[0] + 0.15, s2))}
</div>

<div class="sc" id="s3" data-s="{s3[0]}" data-e="{s3[1]}">{hdr(False)}
 <div class="h" style="top:340px;font-size:150px" id="cnt" data-c0="{tw(1, 'Twenty') - 0.05}" data-c1="{tw(1, 'practice')}">0</div>
 <div class="h" style="top:505px;font-size:56px" {A("up", tw(1, "practice") - 0.05, 0.3)}>practice questions,<br><span class="o" {A("fade", tw(1, "with") - 0.05, 0.2)}>with hints.</span></div>
 {stage(690, ph('shot10.png', 40, 70, 320, -4, 1, s3[0] + 0.1, s3) + ph('shot07.png', 380, 40, 350, 3, 2, s3[0] + 0.05, s3) + co("Stuck? Open a hint", 30, 420, tw(1, "hints") - 0.05))}
</div>

<div class="sc" id="s4" data-s="{s4[0]}" data-e="{s4[1]}">{hdr(False)}
 <div class="h" style="top:350px;font-size:82px" {A("up", tw(1, "Twenty-one") - 0.05, 0.35)}>21 maths games.</div>
 <div class="h o" style="top:455px;font-size:48px;letter-spacing:-.5px" {A("up", tw(1, "new") - 0.05, 0.35)}>A new challenge every day.</div>
 {stage(600, ph('shot08.png', 20, 120, 260, -7, 1, s4[0] + 0.15, s4) + ph('shot03.png', 500, 120, 260, 7, 1, s4[0] + 0.2, s4) + ph('shot05.png', 216, 50, 330, 0, 3, s4[0] + 0.05, s4) + co("Daily challenge", 230, 680, tw(1, "challenge") - 0.05))}
</div>

<div class="sc" id="s5" data-s="{s5[0]}" data-e="{s5[1]}">{hdr(False)}
 <div class="h" style="top:350px;font-size:100px" {A("up", s5[0] + 0.05, 0.35)}>Meet Dayzi,</div>
 <div class="h o" style="top:465px;font-size:70px" {A("up", tw(2, "AI") - 0.05, 0.35)}>your AI mentor.</div>
 {stage(620, ph('shot05.png', 400, 80, 320, 5, 1, s5[0] + 0.2, s5) + ph('shot04.png', 50, 40, 350, -3, 2, s5[0] + 0.1, s5) + co("Picks what you learn next", 120, 560, tw(2, "picks") - 0.05))}
</div>

<div class="sc" id="s6" data-s="{s6[0]}" data-e="{s6[1]}">{hdr(False)}
 <div class="h" style="top:350px;left:80px;font-size:96px" {A("up", s6[0] + 0.05, 0.35)}>Learn in<br><span class="o">your language.</span></div>
 {stage(620, lang_html + ph('shot11.png', 400, 40, 340, 0, 2, s6[0] + 0.1, s6, pos="bottom", h=620))}
</div>

<div class="sc" id="s7" data-s="{s7[0]}" data-e="{s7[1]}">{hdr(False)}
 <div class="h" style="top:390px;font-size:96px" {A("up", tw(2, "every", 1) - 0.05, 0.35)}>Every lesson,<br>in every course,<br>is</div>
 <div class="stamp" {A("stamp", tw(2, "free") - 0.05, 0.45)}>FREE</div>
 <div class="note" {A("up", s7[0] + 0.6, 0.35)}><b>Subscription</b> only for a few competitive-exam tracks</div>
</div>

<div class="sc dk" id="s8" data-s="{s8[0]}" data-e="{s8[1]}">{hdr(True)}
 <div class="glow" style="left:120px;top:1040px;width:680px;height:600px"></div>
 <img src="{shot('icon1.png')}" style="position:absolute;left:356px;top:370px;width:210px;height:210px;border-radius:48px;box-shadow:0 20px 50px rgba(0,0,0,.45)" {A("pop", s8[0] + 0.05, 0.35)}>
 <div class="h" style="top:620px;font-size:82px;color:#fff;text-align:center" {A("up", s8[0] + 0.15, 0.35)}>Get it on<br><span class="y">Google Play</span></div>
 <div class="srch" {A("up", s8[0] + 0.25, 0.3)}><svg width="52" height="52" viewBox="0 0 24 24" fill="none" stroke="#6B6577" stroke-width="2.6" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/></svg><span id="typed" data-t0="{s8[0] + 0.45}" data-t1="{s8[0] + 1.5}" data-text="TutorDA LMS"></span><span class="caret" id="caret"></span></div>
 <div class="h" style="top:1050px;font-size:38px;font-weight:600;color:#C9CBE0;text-align:center;letter-spacing:0" {A("fade", s8[0] + 1.0, 0.3)}><span class="y">Every lesson free</span> · Android app</div>
 {ph('shot04.png', 110, 1170, 220, -8, 1, s8[0] + 0.5)}{ph('shot05.png', 592, 1170, 220, 8, 1, s8[0] + 0.6)}{ph('shot01.png', 341, 1130, 240, 0, 3, s8[0] + 0.4)}
</div>

<div class="sc dk" id="s9" data-s="{s9[0]}" data-e="{s9[1]}">
 <div class="glow" style="left:160px;top:520px;width:600px;height:600px;opacity:.35"></div>
 <div class="h" style="top:560px;font-size:150px;text-align:center;letter-spacing:-3px" {A("pop", s9[0] + 0.05, 0.4)}><span style="color:#8DAAFF">Tutor</span><span class="o">DA</span></div>
 <div class="h" style="top:790px;font-size:52px;font-weight:700;color:#C9CBE0;text-align:center;letter-spacing:0" {A("up", s9[0] + 0.2, 0.35)}>@tutorda_</div>
 <div class="fbtn" {A("pop", FOLLOW_T - 0.05, 0.35)}><svg width="54" height="54" viewBox="0 0 24 24" fill="none" stroke="#121326" stroke-width="3.2" stroke-linecap="round"><path d="M12 5v14M5 12h14"/></svg>Follow</div>
</div>

<div id="sub"></div>
<script>
const SUBS = {json.dumps(SUBS)};
const cl = (x) => Math.max(0, Math.min(1, x));
const ease = (p) => 1 - Math.pow(1 - p, 3);
function back(p){{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);}}
function render(t){{
  document.querySelectorAll('.sc').forEach((s,i)=>{{
    const a=+s.dataset.s, e=+s.dataset.e;
    s.style.display = (t>=a && t<e+0.2) ? 'block' : 'none';
    s.style.zIndex = i+1;
    s.style.opacity = a===0 ? 1 : ease(cl((t-a)/0.18));
  }});
  document.querySelectorAll('[data-a]').forEach(el=>{{
    const t0=+el.dataset.t, d=+el.dataset.d, p=cl((t-t0)/d), q=ease(p), k=el.dataset.a;
    let tf='';
    if(k==='up'){{ el.style.opacity=q; tf=`translateY(${{(1-q)*50}}px)`; }}
    else if(k==='fade'){{ el.style.opacity=q; }}
    else if(k==='pop'){{ el.style.opacity=cl(p*2.5); tf=`scale(${{0.82+0.18*q}})`; }}
    else if(k==='stamp'){{ el.style.opacity=cl(p*3); tf=`rotate(-6deg) scale(${{p<=0?1.8:1.8-0.8*back(p)}})`; }}
    el.dataset.tf = tf;
    if(!el.classList.contains('ph')) el.style.transform = tf;
  }});
  document.querySelectorAll('.ph').forEach(el=>{{
    let sc=1;
    if(el.dataset.kb){{ const [a,e]=el.dataset.kb.split(',').map(Number); sc=1+0.035*cl((t-a)/(e-a)); }}
    el.style.transform = (el.dataset.tf||'') + ` rotate(${{el.dataset.rot||0}}deg) scale(${{sc}})`;
  }});
  const fl=document.getElementById('flash'), tf={tw(0, "photo")};
  fl.style.opacity = t<tf ? 0 : Math.max(0, 0.6-(t-tf)/0.3);
  const r0={tw(0, "photo") + 0.15}, r1={tw(0, "step") + 0.3};
  const rp = ease(cl((t-r0)/(r1-r0)));
  document.getElementById('rev').style.clipPath = t<r0 ? 'inset(0 0 100% 0)' : `inset(0 0 ${{(1-rp)*100}}% 0)`;
  const c=document.getElementById('cnt'), c0=+c.dataset.c0, c1=+c.dataset.c1, cp=ease(cl((t-c0)/(c1-c0)));
  c.textContent = Math.round(cp*20000).toLocaleString('en-IN') + (cp>=1?'+':'');
  const ty=document.getElementById('typed'), a0=+ty.dataset.t0, a1=+ty.dataset.t1, s=ty.dataset.text;
  ty.textContent = s.slice(0, Math.round(cl((t-a0)/(a1-a0))*s.length));
  document.getElementById('caret').style.opacity = (Math.floor(t*2.5)%2===0 || (t>a0&&t<a1)) ? 1 : 0;
  const sb=document.getElementById('sub'); const cur=SUBS.find(x=>t>=x[0]&&t<x[1]);
  if(cur){{ sb.style.display='block'; sb.textContent=cur[2]; }} else sb.style.display='none';
}}
window.render=render;
</script></body></html>"""


def preview(ts, path):
    from PIL import Image, ImageDraw
    f = os.path.join(HERE, "_reel.html"); open(f, "w", encoding="utf-8").write(HTML)
    ims = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        pg.goto("file://" + f); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
        for t in ts:
            pg.evaluate(f"render({t})"); pg.screenshot(path=path)
            im = Image.open(path).convert("RGB").resize((270, 480)); ImageDraw.Draw(im).text((6, 6), f"{t}s", fill="red"); ims.append(im)
        b.close()
    os.remove(f)
    cols = 7; sh = Image.new("RGB", (cols * 275, ((len(ims) + cols - 1) // cols) * 485), "white")
    for k, im in enumerate(ims): sh.paste(im, ((k % cols) * 275, (k // cols) * 485))
    sh.save(path)


def main():
    out = os.path.join(KIT, "out", "app_reel")
    fr = os.path.join(out, "frames"); os.makedirs(fr, exist_ok=True)
    for f in os.listdir(fr): os.remove(os.path.join(fr, f))
    page_f = os.path.join(HERE, "_reel.html"); open(page_f, "w", encoding="utf-8").write(HTML)
    ev = [["wipe", S[i][0]] for i in (2, 3, 4, 5, 6, 8)] + [["stamp", tw(2, "free") - 0.05], ["wordmark", S[9][0]], ["chime", FOLLOW_T]]
    json.dump(ev, open(os.path.join(KIT, "out", "app_events.json"), "w"))
    n = int(DUR * FPS)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1920}, device_scale_factor=1)
        pg.goto("file://" + page_f); pg.wait_for_load_state("networkidle"); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(400)
        for i in range(n):
            pg.evaluate(f"render({i / FPS:.4f})")
            pg.screenshot(path=os.path.join(fr, f"f{i:05d}.jpg"), type="jpeg", quality=92)
        b.close()
    subprocess.run(["bash", "-c", f"cd {KIT}/engine && python3 -c \"import aud_app as A; A.make_audio('../out/app_reel/mix.wav')\" > /dev/null"], check=True)
    name = "TutorDA_App_Launch_reel" + ("_draft" if DRAFT else "")
    dst = os.path.join(KIT, "media" if not DRAFT else "out", name + ".mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", os.path.join(fr, "f%05d.jpg"),
                    "-i", os.path.join(out, "mix.wav"), "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-maxrate", "5500k",
                    "-bufsize", "11000k", "-pix_fmt", "yuv420p", "-r", "30", "-af", "loudnorm=I=-14:TP=-1.5:LRA=9", "-c:a", "aac",
                    "-b:a", "192k", "-ar", "48000", "-shortest", "-movflags", "+faststart", dst], check=True)
    os.remove(page_f)
    print(dst, n, "frames")


if __name__ == "__main__":
    if "preview" in sys.argv:
        preview([float(x) for x in sys.argv[sys.argv.index("preview") + 1:]], "/tmp/claude-0/-home-claude/e6c84629-6587-5520-9af9-68613b079764/scratchpad/app/reel_v2_sheet.png")
    else:
        main()
