"""Tập 36 — Why manicure after the gel makes sense. Dựng theo tập 33–35 (style/edit-style.md):
hook to nháy, thẻ giới thiệu đổi font, phụ đề vàng kem, chữ to !!…!!, nhãn 4 bước nảy, handle + follow y 290.
Chạy: python3 graphics.py <work_dir>  -> <work_dir>/overlay.html (render bằng pipeline/gfx/render.js)."""
import json, os, re, sys, glob, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = sys.argv[1]
FONTS = os.path.join(ROOT, ".cache", "fonts")
END = 69.267

# ------------------------------------------------------------------ phụ đề
segs = json.load(open(os.path.join(HERE, "transcript.json")))
lines = [l.rstrip("\n") for l in open(os.path.join(HERE, "lines.txt"), encoding="utf-8")]
lines = [l for l in lines if l.strip() and not l.startswith("#")]
phrases = []
for seg, line in zip(segs, lines):
    ws = seg["words"]
    k = 0
    for part in line.split("|"):
        part = part.strip()
        big = part.startswith("!!")
        part = part.replace("!!", "")
        toks = part.split()
        n = len([x for x in toks if x != "/"])
        if not n:
            continue
        shown = [("<br>" if x == "/" else x.replace("~", " ")) for x in toks if x != "_"]
        a, b = ws[k]["s"], ws[k + n - 1]["e"]
        phrases.append({"t0": a - 0.05, "e": b, "text": " ".join(shown).replace(" <br> ", "<br>"), "big": big})
        k += n
for i, p in enumerate(phrases):
    nxt = phrases[i + 1]["t0"] if i + 1 < len(phrases) else 1e9
    p["t1"] = min(nxt, p["e"] + (0.9 if p["big"] else 0.6))


def fmt(text):
    text = html.escape(text).replace("&lt;br&gt;", "<br>")
    return re.sub(r"\*\*(.+?)\*\*", r'<b>\1</b>', text)


caps = "".join(f'<div class="cap{" big" if p["big"] else ""}" data-t0="{p["t0"]:.3f}" data-t1="{p["t1"]:.3f}" '
               f'style="top:1210px">{fmt(p["text"])}</div>' for p in phrases)


def t(word, after=0.0):
    """Mốc giây của chữ trong transcript (lần đầu tiên sau mốc `after`)."""
    flat = [(w["s"], re.sub(r"[^\w]", "", w["w"].lower())) for s in segs for w in s["words"]]
    return [s for s, w in flat if w == word.lower() and s >= after][0]


# ------------------------------------------------------------------ đồ hoạ
def el(t0, t1, x, y, inner, w=None, rot=0, cls="", anim="pop"):
    st = f"left:{x}px;top:{y}px;--r:{rot}deg;" + (f"width:{w}px;" if w else "")
    return f'<div class="el {cls}" data-t0="{t0:.3f}" data-t1="{t1:.3f}" data-a="{anim}" style="{st}">{inner}</div>'


# Hook nằm SAU người (chủ kênh 16/12, như tập 35 bản 5): render riêng hook.html, ghép giữa video và lớp người cắt ra.
# Hook: chữ to (120px), hiện từ khung đầu, nháy như tập 33, giữ hết câu mở đầu (tới 3,9s).
HOOK = el(0.0, 3.85, 90, 280, '<div class="hook"><div>Manicure</div><div>AFTER the gel?</div><div class="y">Here&rsquo;s why.</div></div>',
          anim="hook")

# Thẻ giới thiệu: đổi font từ "welcome" tới lúc cắt sang cảnh rộng (11,867), chốt Montserrat, hiện "Episode 36" + tên bài,
# tắt lúc vào bước 1 (15,1).
SHUF = [("MS", 800, ""), ("raleway", 200, ""), ("playfair-display", 700, ""), ("dancing-script", 700, ""),
        ("bebas-neue", 400, "u"), ("cormorant-garamond", 500, ""), ("poppins", 800, ""), ("great-vibes", 400, ""),
        ("oswald", 300, "u"), ("lobster", 400, ""), ("josefin-sans", 300, "s"), ("abril-fatface", 400, ""),
        ("comfortaa", 700, ""), ("anton", 400, "u"), ("pacifico", 400, ""), ("roboto-slab", 700, ""),
        ("caveat", 600, ""), ("righteous", 400, ""), ("lora", 500, ""), ("archivo-black", 400, ""), ("newsreader", 400, "")]
I0, I1, I2 = t("welcome") - 0.03, 11.867, t("1") - 0.05
seq, k = [], 0
while len(seq) < round((I1 - I0) * 30):
    seq += [k % len(SHUF)] * (2 + (k % 2)); k += 1
INTRO = el(I0, I2, 0, 330,
           '<div class="intro" data-seq="' + ",".join(map(str, seq)) + '">'
           + "".join(f'<div class="t f{i}">Fix Your Foundation</div>' for i in range(len(SHUF)))
           + '<div class="t fin">Fix Your Foundation</div><div class="sub">'
             '<div class="ep">Episode 36</div><div class="tl">Why Manicure After<br>the Gel Makes Sense</div></div></div>',
           w=1080, anim="intro")

# Handle + follow: từ sau phần giới thiệu tới hết.
BRAND = el(I2, END, 0, 290, '<div class="brand"><div class="h">nailart.bytheresa</div>'
           '<div class="f"><i>+</i>follow for more</div></div>', w=1080, anim="fade")


def step(t0, t1, n, name):
    # chữ to gấp đôi (từ tập 35): 100px, vòng số 130px
    return el(t0, t1, 0, 375, f'<div class="step"><span>{n}</span><div>{name}</div></div>', w=1080, anim="bounce")


S1, S2, S3, S4 = t("1") - 0.05, t("2") - 0.05, t("3") - 0.05, t("i", 56.6) - 0.05
STEPS = [step(S1, S2 - 0.05, 1, "Will the<br>gel stay?"), step(S2, S3 - 0.05, 2, "Saves time"),
         step(S3, S4, 3, "It's safer")]

# "a tiny bit of gel floods onto it" (chủ kênh gửi clip + ảnh, 15/12): khung bên trái, không che mặt
# (chủ kênh ngồi lệch phải, mặt ở x ~620–780). Clip 400x400 ghép bằng ffmpeg vào lỗ của khung (FV), sau đó ảnh
# kết quả + vòng đỏ khoanh chỗ gel tràn lên da.
F0 = t("then", 47.9) - 0.05
F1 = F0 + 2.4
F2 = t("thats", 53) - 0.1
FV = {"x": 70, "y": 560, "w": 400, "h": 400}
FLOODV = el(F0, F1 + 0.05, FV["x"], FV["y"],
            f'<div class="vcard" style="width:{FV["w"]}px;height:{FV["h"]}px"></div>'
            '<div class="vlbl">gel floods</div>', w=FV["w"] + 28, anim="still")
FLOODP = el(F1, F2, FV["x"], FV["y"],
            '<div class="card"><div class="pic"><img src="src/flood.png" style="width:400px">'
            '<svg class="draw" width="400" height="389" style="position:absolute;left:0;top:0">'
            '<ellipse cx="300" cy="120" rx="80" ry="105" transform="rotate(-20 300 120)" pathLength="1"/></svg></div>'
            '<div class="lbl red">gel on skin</div></div>', w=428, anim="photo")

E = [INTRO, BRAND] + STEPS + [FLOODV, FLOODP]


# ------------------------------------------------------------------ html
def ff(name, fam, w, style="normal"):
    f = glob.glob(f"{FONTS}/**/files/{fam}-latin-{w}-{style}.woff2", recursive=True)[0]
    return f"@font-face{{font-family:'{name}';src:url('file://{f}') format('woff2');font-weight:{w};font-style:{style}}}"


def shuf_css():
    out = ""
    for i, (fam, w, fx) in enumerate(SHUF):
        name = "MS" if fam == "MS" else f"S{i}"
        if fam != "MS":
            out += ff(name, fam, w)
        out += (f".intro .f{i}{{font-family:{name};font-weight:{w};"
                + ("text-transform:uppercase;" if "u" in fx else "")
                + ("letter-spacing:.12em;" if "s" in fx else "") + "}")
    return out


CSS = (ff("MS", "montserrat", 600) + ff("MS", "montserrat", 700) + ff("MS", "montserrat", 800)
       + ff("MS", "montserrat", 700, "italic") + ff("OS", "open-sans", 600) + ff("OS", "open-sans", 700)
       + ff("OS", "open-sans", 800) + shuf_css() + """
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:MS}
.cap{position:absolute;left:0;width:1080px;text-align:center;display:none;font-family:OS;font-weight:600;font-size:50px;
  color:#f6f0a4;letter-spacing:-.035em;text-shadow:0 2px 6px rgba(0,0,0,.6),0 0 18px rgba(0,0,0,.35);transform-origin:50% 0}
.cap b{font-weight:800;color:#fff}
.cap.big{font-size:100px;font-weight:800;line-height:1.02;letter-spacing:-.04em;
  text-shadow:0 3px 10px rgba(0,0,0,.6),0 0 26px rgba(0,0,0,.35)}
.intro{position:relative;text-align:center;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.45)}
.intro .t{font-size:74px;line-height:1.1;display:none;white-space:nowrap}
.intro .fin{font-family:MS;font-weight:800;letter-spacing:-.01em}
.intro .sub{display:none;margin-top:6px}
.intro .ep{font-family:MS;font-weight:700;font-size:54px;line-height:1.2}
.intro .tl{font-family:MS;font-weight:700;font-style:italic;font-size:60px;line-height:1.25;color:#f6f0a4}
.el{position:absolute;opacity:0;transform-origin:50% 50%}
.hook .y{color:#f6f0a4}
.hook{font-weight:800;font-size:120px;line-height:.95;white-space:nowrap;color:#fff;letter-spacing:-.04em;
  text-shadow:0 3px 10px rgba(0,0,0,.45),0 0 30px rgba(0,0,0,.25)}
.card{background:#fff;padding:14px 14px 10px;border-radius:16px;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.pic{position:relative;line-height:0}.pic img{border-radius:8px;display:block}
.lbl{font-weight:800;font-size:52px;color:#222;text-align:center;letter-spacing:-.03em;padding-top:6px}
.lbl.red{color:#ff3b30}
.vcard{border:14px solid #fff;border-bottom-width:0;border-radius:16px 16px 0 0;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.vlbl{background:#fff;border-radius:0 0 16px 16px;font-weight:800;font-size:52px;color:#ff3b30;text-align:center;
  letter-spacing:-.03em;padding:6px 0 10px;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.step{display:flex;justify-content:center;align-items:center;gap:26px;font-family:MS;font-weight:800;font-size:100px;line-height:.98;
  letter-spacing:-.035em;color:#fff;text-shadow:0 3px 10px rgba(0,0,0,.55);padding:0 40px}
.step span{display:inline-flex;flex:none;width:130px;height:130px;border-radius:50%;background:#f6f0a4;color:#222;
  justify-content:center;align-items:center;font-weight:800;text-shadow:none}
.mag{position:relative;width:1080px;height:1920px}
.mag .lens{position:absolute;border-radius:50%;overflow:hidden;border:9px solid #fff;box-sizing:border-box;
  box-shadow:0 10px 30px rgba(0,0,0,.45),inset 0 0 0 2px rgba(0,0,0,.15);background:#ddd}
.mag .lens.small{border-width:7px}
.mag .lens img{position:absolute;max-width:none}
.mag .flip{position:absolute;inset:0;transform:scaleX(-1)}  /* lật ngang: đầu móng cùng hướng ngón tay chủ kênh (chỉ sang trái) */
.mag .lens svg{position:absolute;left:-9px;top:-9px}
.mag .handle{position:absolute;width:26px;height:110px;border-radius:13px;background:linear-gradient(90deg,#3b2a22,#6b4a3a);
  transform:rotate(-45deg);transform-origin:13px 0;box-shadow:0 6px 14px rgba(0,0,0,.4)}
.mag .lines{position:absolute;left:0;top:0}
.mag .lines path{stroke:#fff;stroke-width:5;fill:none;stroke-dasharray:14 10;filter:drop-shadow(0 2px 4px rgba(0,0,0,.5))}
.draw ellipse,.draw path{fill:none;stroke:#ff3b30;stroke-width:10;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:var(--o,1)}
.ztag{position:absolute;width:520px;text-align:center;font-family:MS;font-weight:800;font-size:62px;line-height:1;color:#fff;
  letter-spacing:-.03em;text-shadow:0 3px 10px rgba(0,0,0,.6)}
.brand{display:flex;justify-content:space-between;align-items:center;width:1080px;padding:0 120px;box-sizing:border-box}
.brand .h{font-family:OS;font-weight:600;font-size:32px;color:#fff;text-shadow:0 2px 6px rgba(0,0,0,.5)}
.brand .f{display:flex;align-items:center;gap:10px;font-family:MS;font-weight:700;font-size:26px;color:#222;background:rgba(255,255,255,.92);
  border-radius:40px;padding:9px 20px 9px 10px;box-shadow:0 3px 10px rgba(0,0,0,.25)}
.brand .f i{display:inline-flex;width:38px;height:38px;border-radius:50%;background:#f6f0a4;justify-content:center;align-items:center;
  font-style:normal;font-weight:800;font-size:30px;line-height:1}
.hpanel{position:relative;width:940px;height:700px;background:rgba(253,249,244,.97);border-radius:32px;
  box-shadow:0 18px 44px rgba(0,0,0,.35);overflow:hidden}
.hpanel svg{position:absolute;left:0;top:0}
.crack path{stroke-dasharray:1;stroke-dashoffset:var(--o,1)}
.hl{position:absolute;left:0;width:940px;text-align:center;font-family:MS;font-weight:700;font-size:50px;color:#3a2c26;opacity:0}
.hl.top{top:58px}.hl.bot{top:598px}
.hl .pk{color:#e8738b;font-weight:800}.hl .nl{color:#b0685c;font-weight:800}
.hl.red{color:#ff3b30;font-weight:800}
""")

JS = """
const caps=[...document.querySelectorAll('.cap')], els=[...document.querySelectorAll('.el')];
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-x,3);
const back=x=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
window.setT=function(t){
  for(const c of caps){const on=t>=+c.dataset.t0&&t<+c.dataset.t1;c.style.display=on?'block':'none';
    if(on){const x=cl((t-c.dataset.t0)/(c.classList.contains('big')?0.22:0.10));c.style.opacity=ease(x);
      c.style.transform=c.classList.contains('big')?`scale(${0.7+0.3*back(x)})`:`translateY(${(1-ease(x))*8}px)`}}
  for(const e of els){
    const t0=+e.dataset.t0,t1=+e.dataset.t1,k=e.dataset.a;
    if(t<t0||t>t1){e.style.opacity=0;continue}
    if(k=='intro'){const f=Math.floor((t-t0)*30+1e-6),sq=e.firstChild.dataset.seq.split(',').map(Number);
      e.style.opacity=1;e.style.transform='none';
      e.querySelectorAll('.t').forEach(x=>x.style.display='none');
      if(f<sq.length)e.querySelector('.f'+sq[f]).style.display='block';
      else{e.querySelector('.fin').style.display='block';e.querySelector('.sub').style.display=f>=sq.length+2?'block':'none'}
      continue}
    if(k=='hook'){const f=Math.floor(t*30+1e-6);e.style.opacity=(f==2||f==5)?0:1;e.style.transform='none';continue}
    const a=cl((t-t0)/0.3),b=cl((t1-t)/0.18),o=Math.min(ease(a),b);
    e.style.opacity=o;
    if(k=='bounce'){const x=t-t0,sp=1-Math.exp(-6*x)*Math.cos(15*x),sn=1-Math.exp(-6*(x-.08))*Math.cos(15*(x-.08));
      e.style.opacity=Math.min(cl(x/0.08),b);e.style.transformOrigin='540px 65px';
      e.style.transform=`translateY(${(1-sp)*70}px) scale(${0.35+0.65*sp})`;
      const n=e.querySelector('.step span');if(n)n.style.transform=`scale(${x<.08?0:0.3+0.7*sn})`;}
    else if(k=='mag'){const x=t-t0,off=+e.firstChild.dataset.off;e.style.opacity=1;e.style.transform='none';
      const out=1-ease(cl((t-(t1-0.2))/0.2)),so=ease(cl(x/0.1))*(1-ease(cl((t-off)/0.15)));
      const sm=e.querySelector('.lens.small'),hd=e.querySelector('.handle'),bg=e.querySelector('.lens.big');
      sm.style.opacity=so;hd.style.opacity=so;sm.style.transform=`scale(${0.3+0.7*back(cl(x/0.18))})`;
      const g=ease(cl((x-0.13)/0.3)),dx=(1-g)*(500-830),dy=(1-g)*(755-640);
      bg.style.opacity=Math.min(1,g*3)*out;bg.style.transform=`translate(${dx}px,${dy}px) scale(${0.28+0.72*g})`;
      e.querySelector('.lines').style.opacity=g*so;
      for(const p of bg.querySelectorAll('svg [pathLength]')){const d=parseFloat(p.style.getPropertyValue('--d'))||0;
        p.style.setProperty('--o',1-ease(cl((x-0.42-d)/0.3)))}
      e.querySelector('.ztag').style.opacity=ease(cl((x-0.5)/0.2))*out;continue}
    else if(k=='photo'){e.style.opacity=Math.min(cl((t-t0)/0.12),b);e.style.transform='none';
      for(const p of e.querySelectorAll('[pathLength]'))p.style.setProperty('--o',1-ease(cl((t-t0-0.15)/0.4)));continue}
    else if(k=='still'){e.style.opacity=Math.min(cl((t-t0)/0.2),cl((t1-t)/0.18));e.style.transform='none'}
    else if(k=='fade')e.style.transform=`translateY(${(1-ease(a))*12}px)`;
    else e.style.transform=`translateY(${(1-ease(a))*40}px) rotate(var(--r)) scale(${0.86+0.14*back(a)})`
      +(k=='house'?'':` scale(${1+0.03*cl((t-t0)/2.5)})`);
    if(k=='house'){
      for(const g of e.querySelectorAll('[data-at]')){
        const at=+g.dataset.at,u=g.dataset.until;let q=ease(cl((t-at)/0.3));
        if(u!==undefined)q=Math.min(q,1-ease(cl((t-u)/0.15)));
        if(g.classList.contains('crack')){g.style.opacity=t>=at?1:0;
          for(const p of g.querySelectorAll('path')){const d=parseFloat(p.style.getPropertyValue('--d'))||0;
            p.style.setProperty('--o',1-ease(cl((t-at-d)/0.3)))}}
        else if(g.classList.contains('house')){const w=ease(cl((t-e.querySelector('.crack').dataset.at)/0.5));
          g.style.opacity=q;g.setAttribute('transform',`translate(0 ${(1-back(cl((t-at)/0.35)))*-60+w*10}) rotate(${-6*w} 262 500)`)}
        else if(g.tagName=='g'){g.style.opacity=q}
        else{g.style.opacity=q;g.style.transform=`translateY(${(1-q)*14}px)`}}}
  }
};
"""

open(os.path.join(WORK, "hook.html"), "w", encoding="utf-8").write(
    f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body>{HOOK}<script>{JS}</script></body></html>')
out = os.path.join(WORK, "overlay.html")
open(out, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                                       f'<body>{caps}{"".join(E)}<script>{JS}</script></body></html>')
print(f"steps {S1:.2f} {S2:.2f} {S3:.2f} {S4:.2f}; intro {I0:.2f}-{I2:.2f}; flood {F0:.2f} {F1:.2f} {F2:.2f}")
json.dump({"flood": FV, "t0": F0}, open(os.path.join(WORK, "flood.json"), "w"))
