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
thick = el(0.85, 3.6, 226, 440,
           '<div class="card"><div class="pic"><img src="img/thick-stiletto.webp" style="width:600px">'
           '<svg class="draw" width="600" height="789" viewBox="0 0 600 789">'
           '<ellipse cx="312" cy="388" rx="66" ry="46" pathLength="1"/>'
           '<ellipse cx="226" cy="306" rx="58" ry="40" pathLength="1" style="--d:.25"/></svg></div>'
           '<div class="lbl">thick <span class="ne">≠</span> strong</div></div>', w=628, rot=-2)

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
    return el(t0, t1, 0, 120, f'<div class="step"><span>{n}</span>{name}</div>', w=1080, anim="fade")


# Sơ đồ nhìn ngang kiểu European apex (ảnh tham khảo chủ kênh gửi 05/12):
# ngón tay + móng thật, lớp gel mỏng sát cuticle -> dày nhất ở apex (chỗ free edge bắt đầu) -> thon mỏng tới đầu móng.
def layer(svg_inner, d):
    return (f'<div class="tag" style="left:0;top:0;--d:{d}"><svg width="900" height="360" viewBox="0 0 900 360">'
            f'{svg_inner}</svg></div>')


SKIN = ('<defs><linearGradient id="sk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#f1c3a5"/>'
        '<stop offset="1" stop-color="#d9946f"/></linearGradient>'
        '<linearGradient id="gl" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fdeef0"/>'
        '<stop offset="1" stop-color="#f2c9cf"/></linearGradient></defs>'
        # ngón tay: đầu ngón tròn, kết thúc dưới free edge
        '<path d="M0 128 C70 124 120 118 150 121 C260 128 380 134 452 146 C492 156 508 196 500 238'
        ' C490 296 430 332 340 336 L0 340Z" fill="url(#sk)"/>'
        # nếp da cuticle
        '<path d="M120 116 C135 112 148 114 156 121" stroke="#c98361" stroke-width="5" fill="none" stroke-linecap="round"/>')
NAIL = ('<path d="M150 121 C260 116 380 124 470 146 L470 155 C380 133 260 126 150 129Z" fill="#f7d9cf"'
        ' stroke="#e3b2a4" stroke-width="2"/>')
GEL = ('<path d="M150 120 C225 100 315 84 405 84 C495 85 560 115 640 137 C725 152 800 153 878 155'
       ' L878 157 C790 163 660 167 470 156 C380 132 260 117 150 122Z" fill="url(#gl)" stroke="#e7aab3" stroke-width="2.5"/>'
       # đánh dấu apex
       '<path d="M405 40 L405 76" stroke="#f6f0a4" stroke-width="4" stroke-linecap="round"/>'
       '<circle cx="405" cy="84" r="7" fill="#f6f0a4"/>')

DIAG = el(t("thin", 3) - 0.1, 63.7, 90, 150,
          '<div class="diag">'
          + layer(SKIN, 0.0) + layer(NAIL, 0.15) + layer(GEL, 0.4)
          + '<div class="tag" style="left:70px;top:44px;--d:.8">thin</div>'
            '<div class="tag y" style="left:300px;top:-16px;--d:1.0">strength</div>'
            '<div class="tag" style="left:745px;top:84px;--d:1.2">thin</div></div>', w=900, anim="fade")

E = [
    HOOK,
    thick,
    lifting(5.0, 6.95, 30, 460, 3),
    step(16.8, 33.2, 1, "Thin at the cuticle"),
    step(33.25, 44.9, 2, "Strength at the apex"),
    step(44.95, 59.7, 3, "Thin free edge"),
    lifting(30.95, 33.3, 34, 220, -3),
    DIAG,
]


# ------------------------------------------------------------------ html
def ff(name, fam, w):
    f = glob.glob(f"{FONTS}/**/files/{fam}-latin-{w}-normal.woff2", recursive=True)[0]
    return f"@font-face{{font-family:'{name}';src:url('file://{f}') format('woff2');font-weight:{w}}}"


CSS = ff("IT", "inter-tight", 500) + ff("IT", "inter-tight", 600) + ff("IT", "inter-tight", 700) + ff("IT", "inter-tight", 800) + """
html,body{margin:0;width:1080px;height:1920px;background:transparent;overflow:hidden;font-family:IT}
.cap{position:absolute;left:0;width:1080px;text-align:center;display:none;font-weight:500;font-size:50px;
  color:#f6f0a4;letter-spacing:-.035em;text-shadow:0 2px 6px rgba(0,0,0,.6),0 0 18px rgba(0,0,0,.35)}
.cap b{font-weight:800;color:#fff}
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
.step{display:flex;justify-content:center;align-items:center;gap:14px;font-weight:700;font-size:40px;color:#fff;
  text-shadow:0 2px 6px rgba(0,0,0,.55)}
.step span{display:inline-flex;width:58px;height:58px;border-radius:50%;background:#f6f0a4;color:#222;
  justify-content:center;align-items:center;font-weight:800;text-shadow:none}
.diag{position:relative;background:rgba(20,16,14,.55);border-radius:28px;height:360px;overflow:hidden}
.diag .lab{font-family:IT;font-weight:600;font-size:30px;fill:#e9b9a3}
.tag{position:absolute;font-weight:800;font-size:46px;color:#fff;opacity:var(--p,0)}
.tag.y{color:#f6f0a4;font-size:56px}
"""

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
    const a=cl((t-t0)/(k=='hook'?0.35:0.3)),b=cl((t1-t)/0.18),o=Math.min(ease(a),b);
    e.style.opacity=o;
    if(k=='hook')e.style.transform=`translateX(${(1-ease(a))*-30}px)`;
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
