"""Tập 33 — Thick nail doesn't mean it's strong. Kiểu chữ theo video mẫu 2 (style/edit-style.md):
hook 2 dòng trắng đậm trái trên + phụ đề nhỏ vàng kem giữa khung, thêm ảnh ví dụ và sơ đồ.
Chạy: python3 graphics.py <work_dir>  -> <work_dir>/overlay.html (render bằng pipeline/gfx/render.js)."""
import json, os, re, sys, glob, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = sys.argv[1]
FONTS = os.path.join(ROOT, ".cache", "fonts")

# ------------------------------------------------------------------ phụ đề
segs = json.load(open(os.path.join(HERE, "transcript.json")))
lines = [l.rstrip("\n") for l in open(os.path.join(HERE, "lines.txt"), encoding="utf-8")]
lines = [l for l in lines if l.strip() and not l.startswith("#")]
phrases = []
for seg, line in zip(segs, lines):
    ws = seg["words"]
    k = 0
    for part in line.split("|"):
        toks = part.split()
        if not toks:
            continue
        a, b = ws[k]["s"], ws[k + len(toks) - 1]["e"]
        phrases.append({"t0": a - 0.05, "e": b, "text": " ".join(toks)})
        k += len(toks)
for i, p in enumerate(phrases):
    nxt = phrases[i + 1]["t0"] if i + 1 < len(phrases) else 1e9
    p["t1"] = min(nxt, p["e"] + 0.6)


def cap_y(t):
    """Phụ đề ngang ngực; dời xuống khi ảnh lớn chiếm giữa khung."""
    if 0.8 <= t < 3.6:
        return 1480
    return 1210


def fmt(text):
    text = html.escape(text)
    return re.sub(r"\*\*(.+?)\*\*", r'<b>\1</b>', text)


caps = "".join(f'<div class="cap" data-t0="{p["t0"]:.3f}" data-t1="{p["t1"]:.3f}" style="top:{cap_y(p["t0"])}px">'
               f'{fmt(p["text"])}</div>' for p in phrases)


def t(word, nth=1):
    """Mốc giây của chữ trong transcript (lần thứ nth)."""
    flat = [(w["s"], re.sub(r"[^\w]", "", w["w"].lower())) for s in segs for w in s["words"]]
    hits = [s for s, w in flat if w == word.lower()]
    return hits[nth - 1]


# ------------------------------------------------------------------ đồ hoạ
def el(t0, t1, x, y, inner, w=None, rot=0, cls="", anim="pop"):
    st = f"left:{x}px;top:{y}px;--r:{rot}deg;" + (f"width:{w}px;" if w else "")
    return f'<div class="el {cls}" data-t0="{t0:.3f}" data-t1="{t1:.3f}" data-a="{anim}" style="{st}">{inner}</div>'


HOOK = el(0.0, 6.9, 64, 200, '<div class="hook"><div>Thick nail</div><div>doesn\'t mean it\'s strong</div></div>',
          anim="hook")

# Ảnh 1: móng nhọn đắp dày cục ở vùng cuticle (628x826) — rộng 600 => tỉ lệ 0.955
# Hiện ngay từ khung đầu, không hiện dần (chủ kênh, 06/12)
thick = el(0.0, 3.6, 226, 440,
           '<div class="card"><div class="pic"><img src="img/thick-stiletto.webp" style="width:600px">'
           '<svg class="draw" width="600" height="789" viewBox="0 0 600 789">'
           '<ellipse cx="312" cy="388" rx="66" ry="46" pathLength="1"/>'
           '<ellipse cx="226" cy="306" rx="58" ry="40" pathLength="1" style="--d:.25"/></svg></div>'
           '<div class="lbl">thick <span class="ne">≠</span> strong</div></div>', w=628, rot=-2, anim="static")

# Ảnh 2: gel hở ở vùng cuticle (604x788) — rộng 300 => tỉ lệ 0.497
def lifting(t0, t1, x, y, rot):
    return el(t0, t1, x, y,
              '<div class="card small"><div class="pic"><img src="img/lifting.webp" style="width:360px">'
              '<svg class="draw" width="360" height="470" viewBox="0 0 300 391">'
              '<path d="M285 330 C250 300 215 280 168 252" pathLength="1"/>'
              '<path d="M168 252 L190 248 M168 252 L176 272" pathLength="1" style="--d:.35"/></svg></div>'
              '<div class="lbl red">lifting</div></div>', w=384, rot=rot)


# Nhãn bước
def step(t0, t1, n, name):
    return el(t0, t1, 0, 375, f'<div class="step"><span>{n}</span>{name}</div>', w=1080, anim="bounce")
# Sơ đồ nhìn ngang kiểu European apex (ảnh tham khảo chủ kênh gửi 05/12): ngón tay + móng, dày nhất ở apex.


# Hình lấy toạ độ trực tiếp từ đường viền ảnh tham khảo (toạ độ ảnh 380x326, viewBox cắt 40..370 x 88..220).
# Mặt trên cong đều; free edge thon nhờ MẶT DƯỚI cong lên tới đầu móng (chủ kênh sửa 05/12).
VB = 'viewBox="40 88 330 132" preserveAspectRatio="xMidYMid meet"'


def layer(svg_inner, d):
    return (f'<div class="tag" style="left:0;top:0;--d:{d}"><svg width="900" height="360" {VB}>'
            f'{svg_inner}</svg></div>')


SKIN = ('<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#eeb894"/>'
        '<stop offset="1" stop-color="#d48a66"/></linearGradient>'
        '<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fdf0f2"/>'
        '<stop offset="1" stop-color="#efc6cd"/></linearGradient></defs>'
        '<path d="M30 99 C35.0 99.2 50.3 99.2 60.0 100.0 C69.7 100.8 81.3 101.8 88.0 104.0 C94.7 106.2 97.3 109.7 100.0 113.0 C102.7 116.3 99.0 119.3 104.0 124.0 C109.0 128.7 119.8 135.7 130.0 141.0 C140.2 146.3 152.2 152.5 165.0 156.0 C177.8 159.5 195.2 161.2 207.0 162.0 C218.8 162.8 230.3 157.2 236.0 161.0 C241.7 164.8 241.7 174.8 241.0 185.0 C240.3 195.2 238.8 211.5 232.0 222.0 C225.2 232.5 213.7 242.3 200.0 248.0 C186.3 253.7 178.3 254.3 150.0 256.0 C121.7 257.7 50.0 257.7 30.0 258.0 Z" fill="url(#sk)"/>')
GEL = ('<path d="M101.7 123.3 C109.2 122.1 133.6 117.6 146.7 116.0 C159.7 114.4 166.1 114.0 180.0 114.0 C193.9 114.0 213.3 114.4 230.0 116.0 C246.7 117.6 263.3 120.2 280.0 123.3 C296.7 126.5 318.2 131.6 330.0 135.0 C341.8 138.4 347.2 142.2 350.7 143.7 C344.4 145.0 325.1 149.5 313.3 151.7 C301.6 153.8 292.8 155.2 280.0 156.7 C267.2 158.2 248.9 159.8 236.7 160.7 C224.4 161.5 218.9 162.6 206.7 161.7 C194.4 160.7 176.1 158.6 163.3 155.0 C150.6 151.4 140.3 145.3 130.0 140.0 C119.7 134.7 106.4 126.1 101.7 123.3 Z" fill="url(#gl)" stroke="#e2a3ad" stroke-width="1"/>'
       '<path d="M236 104 L236 113" stroke="#f6f0a4" stroke-width="1.6" stroke-linecap="round"/>'
       '<circle cx="236" cy="116.6" r="2.4" fill="#f6f0a4"/>'
       # mũi tên nhỏ chỉ mặt dưới free edge cong lên
       '<path d="M300 176 C305 168 310 162 313 156" stroke="#f6f0a4" stroke-width="1.4" fill="none" stroke-linecap="round"/>'
       '<path d="M309.5 158.5 L313 156 L313.6 160.2" stroke="#f6f0a4" stroke-width="1.4" fill="none" stroke-linecap="round"/>')

DIAG = el(t("thin", 3) - 0.1, 63.7, 90, 375,
          '<div class="diag">'
          + layer(SKIN, 0.0) + layer(GEL, 0.3)
          + '<div class="tag" style="left:96px;top:6px;--d:.7">thin</div>'
            '<div class="tag y" style="left:440px;top:-6px;--d:.9">strength</div>'
            '<div class="tag" style="left:690px;top:240px;--d:1.1">thin</div></div>', w=900, anim="fade")

# Handle + nút follow: hiện từ khoảng 1/3 video (sau phần giới thiệu tập) tới hết, ngang nhau ở mép trên (chủ kênh, 06/12)
# y 290, cách mép trái/phải 120px: tránh vùng icon của app Instagram/Facebook ở mép trên (chủ kênh gửi ảnh chụp, 08/12)
BRAND = el(23.3, 68.8, 0, 290, '<div class="brand"><div class="h">nailart.bytheresa</div>'
           '<div class="f"><i>+</i>follow for more</div></div>', w=1080, anim="fade")

# Thẻ giới thiệu tập: "Fix Your Foundation" đổi font mỗi 2-3 khung trong lúc nhảy cắt cận mặt,
# chốt Montserrat đúng lúc cắt sang cảnh rộng, ~2 khung sau hiện "Episode 33" + tên bài (edit-style.md).
SHUF = [("MS", 800, ""), ("raleway", 200, ""), ("playfair-display", 700, ""), ("dancing-script", 700, ""),
        ("bebas-neue", 400, "u"), ("cormorant-garamond", 500, ""), ("poppins", 800, ""), ("great-vibes", 400, ""),
        ("oswald", 300, "u"), ("lobster", 400, ""), ("josefin-sans", 300, "s"), ("abril-fatface", 400, ""),
        ("comfortaa", 700, ""), ("anton", 400, "u"), ("pacifico", 400, ""), ("roboto-slab", 700, ""),
        ("caveat", 600, ""), ("righteous", 400, ""), ("lora", 500, ""), ("archivo-black", 400, ""), ("newsreader", 400, "")]
I0, I1, I2 = 12.667, 14.533, 16.933          # bắt đầu nhảy cắt cận mặt · cắt sang cảnh rộng · cắt sang cảnh tay
seq, k = [], 0
while len(seq) < round((I1 - I0) * 30):
    seq += [k % len(SHUF)] * (2 + (k % 2)); k += 1
INTRO = el(I0, I2, 0, 330,
           '<div class="intro" data-seq="' + ",".join(map(str, seq)) + '">'
           + "".join(f'<div class="t f{i}">Fix Your Foundation</div>' for i in range(len(SHUF)))
           + '<div class="t fin">Fix Your Foundation</div><div class="sub">'
             '<div class="ep">Episode 33</div><div class="tl">To Build Thin Strong Nails</div></div></div>',
           w=1080, anim="intro")

E = [
    HOOK,
    INTRO,
    BRAND,
    thick,
    lifting(5.0, 6.95, 30, 460, 3),
    step(16.94, 33.2, 1, "Thin at the cuticle"),
    step(33.25, 44.9, 2, "Strength at the apex"),
    step(44.95, 59.7, 3, "Thin at the tip"),
    lifting(30.95, 33.3, 34, 480, -3),
    DIAG,
]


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
  color:#f6f0a4;letter-spacing:-.035em;text-shadow:0 2px 6px rgba(0,0,0,.6),0 0 18px rgba(0,0,0,.35)}
.cap b{font-weight:800;color:#fff}
.intro{position:relative;text-align:center;color:#fff;text-shadow:0 2px 12px rgba(0,0,0,.45)}
.intro .t{font-size:74px;line-height:1.1;display:none;white-space:nowrap}
.intro .fin{font-family:MS;font-weight:800;letter-spacing:-.01em}
.intro .sub{display:none;margin-top:6px}
.intro .ep{font-family:MS;font-weight:700;font-size:54px;line-height:1.2}
.intro .tl{font-family:MS;font-weight:700;font-style:italic;font-size:60px;line-height:1.25;color:#f6f0a4}
.el{position:absolute;opacity:0;transform-origin:50% 50%}
.hook{font-weight:800;font-size:80px;line-height:.98;color:#fff;letter-spacing:-.04em;
  text-shadow:0 3px 10px rgba(0,0,0,.45),0 0 30px rgba(0,0,0,.25)}
.card{background:#fff;padding:14px 14px 10px;border-radius:16px;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.card.small{padding:12px 12px 8px}
.pic{position:relative;line-height:0}.pic img{border-radius:8px;display:block}
.pic svg{position:absolute;left:0;top:0;overflow:visible}
.draw ellipse,.draw path{fill:none;stroke:#ff3b30;stroke-width:7;stroke-linecap:round;stroke-dasharray:1;stroke-dashoffset:var(--o,1)}
.lbl{font-weight:800;font-size:58px;color:#222;text-align:center;letter-spacing:-.03em;padding-top:6px}
.lbl .ne{color:#ff3b30}.lbl.red{color:#ff3b30;font-size:46px}
.step{display:flex;justify-content:center;align-items:center;gap:16px;font-family:MS;font-weight:700;font-size:50px;color:#fff;
  text-shadow:0 2px 6px rgba(0,0,0,.55)}
.step span{display:inline-flex;width:72px;height:72px;border-radius:50%;background:#f6f0a4;color:#222;
  justify-content:center;align-items:center;font-weight:800;text-shadow:none}
.brand{display:flex;justify-content:space-between;align-items:center;width:1080px;padding:0 120px;box-sizing:border-box}
.brand .h{font-family:OS;font-weight:600;font-size:32px;color:#fff;text-shadow:0 2px 6px rgba(0,0,0,.5)}
.brand .f{display:flex;align-items:center;gap:10px;font-family:MS;font-weight:700;font-size:26px;color:#222;background:rgba(255,255,255,.92);
  border-radius:40px;padding:9px 20px 9px 10px;box-shadow:0 3px 10px rgba(0,0,0,.25)}
.brand .f i{display:inline-flex;width:38px;height:38px;border-radius:50%;background:#f6f0a4;justify-content:center;align-items:center;
  font-style:normal;font-weight:800;font-size:30px;line-height:1}
.diag{position:relative;background:rgba(20,16,14,.55);border-radius:28px;height:360px;overflow:hidden}
.diag .lab{font-family:MS;font-weight:600;font-size:30px;fill:#e9b9a3}
.tag{position:absolute;font-weight:800;font-size:46px;color:#fff;opacity:var(--p,0)}
.tag.y{color:#f6f0a4;font-size:56px}
""")

JS = """
const caps=[...document.querySelectorAll('.cap')], els=[...document.querySelectorAll('.el')];
const cl=x=>Math.max(0,Math.min(1,x)), ease=x=>1-Math.pow(1-x,3);
const back=x=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(x-1,3)+c1*Math.pow(x-1,2)};
window.setT=function(t){
  for(const c of caps){const on=t>=+c.dataset.t0&&t<+c.dataset.t1;c.style.display=on?'block':'none';
    if(on){const a=ease(cl((t-c.dataset.t0)/0.10));c.style.opacity=a;c.style.transform=`translateY(${(1-a)*8}px)`}}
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
    const a=cl((t-t0)/(k=='hook'?0.35:0.3)),b=cl((t1-t)/0.18),o=Math.min(ease(a),b);
    e.style.opacity=o;
    if(k=='hook')e.style.transform=`translateX(${(1-ease(a))*-30}px)`;
    else if(k=='bounce'){const x=t-t0,sp=1-Math.exp(-6*x)*Math.cos(15*x),sn=1-Math.exp(-6*(x-.08))*Math.cos(15*(x-.08));
      e.style.opacity=Math.min(cl(x/0.08),b);e.style.transformOrigin='540px 36px';
      e.style.transform=`translateY(${(1-sp)*70}px) scale(${0.35+0.65*sp})`;
      const n=e.querySelector('.step span');if(n)n.style.transform=`scale(${x<.08?0:0.3+0.7*sn})`;}
    else if(k=='static'){e.style.opacity=b;e.style.transform=`rotate(var(--r)) scale(${1+0.03*cl((t-t0)/2.5)})`}
    else if(k=='fade')e.style.transform=`translateY(${(1-ease(a))*12}px)`;
    else e.style.transform=`translateY(${(1-ease(a))*40}px) rotate(var(--r)) scale(${0.86+0.14*back(a)})`
      +` scale(${1+0.03*cl((t-t0)/2.5)})`;
    for(const p of e.querySelectorAll('svg [pathLength]')){
      const d=parseFloat(getComputedStyle(p).getPropertyValue('--d')||0)||0;
      p.style.setProperty('--o',1-ease(cl((t-t0-0.35-d)/0.45)));}
    for(const g of e.querySelectorAll('.tag')){
      const d=parseFloat(g.style.getPropertyValue('--d'))||0;
      const q=ease(cl((t-t0-d)/0.25));g.style.setProperty('--p',q);g.style.transform=`translateY(${(1-q)*14}px)`;}
  }
};
"""

out = os.path.join(WORK, "overlay.html")
open(out, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                                       f'<body>{caps}{"".join(E)}<script>{JS}</script></body></html>')
print(f"{len(phrases)} cụm phụ đề, {len(E)} đồ hoạ -> {out}")
