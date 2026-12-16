"""Tập 35 — Fixing downward curving nails. Dựng theo tập 33/34 (style/edit-style.md):
hook to nháy, thẻ giới thiệu đổi font, phụ đề vàng kem, chữ to !!…!!, nhãn 4 bước nảy, handle + follow y 290.
Chạy: python3 graphics.py <work_dir>  -> <work_dir>/overlay.html (render bằng pipeline/gfx/render.js)."""
import json, os, re, sys, glob, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = sys.argv[1]
FONTS = os.path.join(ROOT, ".cache", "fonts")
END = 46.167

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
        if not shown:
            k += n; continue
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


# Hook: chữ to (120px, chủ kênh 15/12), hiện từ khung đầu, nháy như tập 33, giữ hết câu mở đầu.
# Bản 4 (chủ kênh 16/12): hook nằm SAU người — render riêng (hook.html), ghép giữa video và lớp người cắt ra;
# giữ vị trí cũ y 280 (chủ kênh 16/12: thấy hiệu ứng nhưng chữ không bị che quá nhiều, dễ đọc).
HOOK = el(0.0, 3.15, 90, 280, '<div class="hook"><div>10 minutes on</div><div>ONE downward</div><div>curving nail?</div></div>',
          anim="hook")

# Thẻ giới thiệu: đổi font từ "Welcome" tới lúc cắt sang cảnh tay (12,767), chốt Montserrat, ~2 khung sau
# hiện "Episode 35" + tên bài, tắt khi cắt về mặt (15,8).
SHUF = [("MS", 800, ""), ("raleway", 200, ""), ("playfair-display", 700, ""), ("dancing-script", 700, ""),
        ("bebas-neue", 400, "u"), ("cormorant-garamond", 500, ""), ("poppins", 800, ""), ("great-vibes", 400, ""),
        ("oswald", 300, "u"), ("lobster", 400, ""), ("josefin-sans", 300, "s"), ("abril-fatface", 400, ""),
        ("comfortaa", 700, ""), ("anton", 400, "u"), ("pacifico", 400, ""), ("roboto-slab", 700, ""),
        ("caveat", 600, ""), ("righteous", 400, ""), ("lora", 500, ""), ("archivo-black", 400, ""), ("newsreader", 400, "")]
I0, I1, I2 = t("welcome") - 0.03, 12.767, 15.8
seq, k = [], 0
while len(seq) < round((I1 - I0) * 30):
    seq += [k % len(SHUF)] * (2 + (k % 2)); k += 1
INTRO = el(I0, I2, 0, 330,
           '<div class="intro" data-seq="' + ",".join(map(str, seq)) + '">'
           + "".join(f'<div class="t f{i}">Fix Your Foundation</div>' for i in range(len(SHUF)))
           + '<div class="t fin">Fix Your Foundation</div><div class="sub">'
             '<div class="ep">Episode 35</div><div class="tl">Fixing Downward<br>Curving Nails</div></div></div>',
           w=1080, anim="intro")

# Handle + follow: từ sau phần giới thiệu (15,8s ~ 1/3 video) tới hết.
BRAND = el(15.8, END, 0, 290, '<div class="brand"><div class="h">nailart.bytheresa</div>'
           '<div class="f"><i>+</i>follow for more</div></div>', w=1080, anim="fade")


# Nhãn bước nảy lên (edit-style.md), ngay dưới hàng handle
def step(t0, t1, n, name):
    # chữ to gấp đôi tập 33/34 (chủ kênh, 15/12): 100px, vòng số 130px
    return el(t0, t1, 0, 375, f'<div class="step"><span>{n}</span><div>{name}</div></div>', w=1080, anim="bounce")


S1, S2, S3, S4, S5 = t("first") - 0.05, t("second") - 0.05, t("third") - 0.05, t("fourth") - 0.05, t("so", 39) - 0.05
STEPS = [step(S1, S2 - 0.05, 1, "Pick the<br>right form"), step(S2, S3 - 0.05, 2, "Gel in the form"),
         step(S3, S4 - 0.05, 3, "File both sides"), step(S4, S5, 4, "File underneath")]

# Giây 42 (chủ kênh 15/12, bản 3): giữ khung hình có chủ kênh. Kính lúp nhỏ che móng đỏ thật ở ngón trỏ
# (toạ độ dò trên base.mov: móng ở ~(500,755) từ 42,5 tới 42,95s), rồi bật ra vòng tròn lớn bên phải mặt
# đựng ảnh móng cong xuống chủ kênh gửi (lật ngang cho cùng hướng ngón tay) (curve.jpg 1500x2000, móng ở ~(680,975)), vẽ mũi tên đỏ theo mặt móng.
M0, M1, MOFF = 42.42, t("follow", 43) - 0.1, 42.95  # vòng tròn giữ tới trước "Follow for more" (chủ kênh 15/12)
SM, BG, R1, R2 = (500, 755), (830, 640), 62, 210
MAG = el(M0, M1, 0, 0, f'''<div class="mag" data-off="{MOFF}">
<svg class="lines" width="1080" height="1920"><path d="M520 813 L899 838 M480 697 L761 442"/></svg>
<div class="lens big" style="left:{BG[0]-R2}px;top:{BG[1]-R2}px;width:{2*R2}px;height:{2*R2}px">
 <div class="flip"><img src="src/curve.jpg" style="left:-470px;top:-765px;width:1500px">
 <svg class="draw" width="420" height="420"><path d="M40 172 C 130 145, 260 148, 380 205" pathLength="1"/>
  <path d="M380 205 L345 208 M380 205 L361 176" pathLength="1" style="--d:.25"/></svg></div></div>
<div class="lens small" style="left:{SM[0]-R1}px;top:{SM[1]-R1}px;width:{2*R1}px;height:{2*R1}px">
 <div class="flip"><img src="src/curve.jpg" style="left:-144px;top:-232px;width:450px"></div></div>
<div class="handle" style="left:{SM[0]+40}px;top:{SM[1]+40}px"></div>
<div class="ztag" style="left:{BG[0]-260}px;top:{BG[1]+R2+18}px">downward<br>curve</div></div>''', w=1080, anim="mag")

# Sticker SAVE (chủ kênh 16/12) ở "So save it… next time": bật ra trên đầu, lệch phải; đúng chữ "it" bookmark tô đen
# như vừa bấm lưu.
SV0, SV1, SVT = t("save") - 0.04, t("hi") - 0.12, t("it", 7.5)
SAVE = el(SV0, SV1, 560, 400, f'''<div class="save" data-tap="{SVT:.3f}"><svg width="78" height="96" viewBox="0 0 24 30">
<path class="bm" d="M3 2.5h18v25l-9-7-9 7z"/></svg><span>SAVE</span></div>''', rot=-7, anim="sticker")

E = [INTRO, BRAND] + STEPS + [MAG, SAVE]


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
.save{display:inline-flex;align-items:center;gap:22px;background:#fff;border-radius:34px;padding:22px 38px 22px 30px;
  box-shadow:0 14px 34px rgba(0,0,0,.35);font-family:MS;font-weight:800;font-size:96px;line-height:1;color:#222;letter-spacing:-.02em}
.save .bm{fill:var(--fill,transparent);stroke:#222;stroke-width:2.6;stroke-linejoin:round}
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
.draw path{fill:none;stroke:#ff3b30;stroke-width:10;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:var(--o,1)}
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
    else if(k=='sticker'){const x=t-t0,sp=1-Math.exp(-7*x)*Math.cos(16*x),tp=t-(+e.firstChild.dataset.tap);
      const tap=tp>=0&&tp<0.25?1-0.12*Math.sin(Math.PI*tp/0.25):1;e.style.opacity=Math.min(cl(x/0.06),b);
      e.style.transform=`rotate(${-7+4*Math.sin(x*5)*Math.exp(-x)}deg) scale(${(0.3+0.7*sp)*tap})`;
      e.firstChild.style.setProperty('--fill',tp>=0?'#222':'transparent');continue}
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
print(f"steps {S1:.2f} {S2:.2f} {S3:.2f} {S4:.2f} {S5:.2f}; intro {I0:.2f}")
