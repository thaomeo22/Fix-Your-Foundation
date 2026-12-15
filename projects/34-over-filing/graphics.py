"""Tập 34 — Stop over-filing the natural nail. Dựng theo tập 33 đã chốt (style/edit-style.md):
hook nháy, thẻ giới thiệu đổi font, phụ đề vàng kem, handle + follow y 290, ảnh ví dụ, bản vẽ ngôi nhà.
Cụm !!…!! trong lines.txt = chữ to gấp đôi (chủ kênh, 15/12).
Chạy: python3 graphics.py <work_dir>  -> <work_dir>/overlay.html (render bằng pipeline/gfx/render.js)."""
import json, os, re, sys, glob, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
WORK = sys.argv[1]
FONTS = os.path.join(ROOT, ".cache", "fonts")
END = 55.267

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


# Hook: hiện từ khung đầu, nháy như tập 33, giữ hết câu mở đầu (tới lúc hiệu ứng bóng trắng 4,13s).
# Chữ hook 120px = to gấp rưỡi tập 33 (chủ kênh, 15/12). Đặt y 300, cách mép 90px: ngoài vùng icon của app (edit-style.md, vùng an toàn).
HOOK = el(0.0, 4.10, 90, 300, '<div class="hook"><div>Stop over-filing</div><div>the natural nail</div></div>',
          anim="hook")

# Thẻ giới thiệu: đổi font trong cảnh cận "Welcome back to Fix Your Foundation" (5,267–6,367),
# chốt Montserrat lúc cắt sang cảnh tay dũa móng, ~2 khung sau hiện "Episode 34" + tên bài, tắt khi cắt về mặt.
SHUF = [("MS", 800, ""), ("raleway", 200, ""), ("playfair-display", 700, ""), ("dancing-script", 700, ""),
        ("bebas-neue", 400, "u"), ("cormorant-garamond", 500, ""), ("poppins", 800, ""), ("great-vibes", 400, ""),
        ("oswald", 300, "u"), ("lobster", 400, ""), ("josefin-sans", 300, "s"), ("abril-fatface", 400, ""),
        ("comfortaa", 700, ""), ("anton", 400, "u"), ("pacifico", 400, ""), ("roboto-slab", 700, ""),
        ("caveat", 600, ""), ("righteous", 400, ""), ("lora", 500, ""), ("archivo-black", 400, ""), ("newsreader", 400, "")]
I0, I1, I2 = 5.267, 6.367, 8.733
seq, k = [], 0
while len(seq) < round((I1 - I0) * 30):
    seq += [k % len(SHUF)] * (2 + (k % 2)); k += 1
INTRO = el(I0, I2, 0, 330,
           '<div class="intro" data-seq="' + ",".join(map(str, seq)) + '">'
           + "".join(f'<div class="t f{i}">Fix Your Foundation</div>' for i in range(len(SHUF)))
           + '<div class="t fin">Fix Your Foundation</div><div class="sub">'
             '<div class="ep">Episode 34</div><div class="tl">The Right Way To File<br>Natural Nails</div></div></div>',
           w=1080, anim="intro")

# Handle + follow: từ khoảng 1/3 video (cắt cảnh 18,9s) tới hết.
BRAND = el(18.9, END, 0, 290, '<div class="brand"><div class="h">nailart.bytheresa</div>'
           '<div class="f"><i>+</i>follow for more</div></div>', w=1080, anim="fade")


def photo(t0, t1, src, w, x, y, rot, label, cls=""):
    return el(t0, t1, x, y, f'<div class="card"><div class="pic"><img src="{src}" style="width:{w}px"></div>'
                            f'<div class="lbl {cls}">{label}</div></div>', w=w + 28, rot=rot)


# Ảnh chủ kênh gửi (15/12) — dời sang trái để không che mặt chủ kênh (mặt ở x ~650–900)
THIN = photo(t("youre") - 0.1, t("now") - 0.05, "img/thin-nails.png", 420, 80, 450, -2, "thin nail plate", "red")
THICK = photo(t("ill") - 0.1, t("when", 28) - 0.05, "img/thick-gel.png", 470, 80, 470, 2, "thicker gel?")
# Clip móng uốn cong: khung trắng có lỗ, video chèn bằng ffmpeg vào lỗ (x 80+14, y 400+14, 480x672)
BV = dict(x=80, y=400, w=480, h=672)
BEND = el(t("bends") - 0.1, t("think", 33) - 0.1, BV["x"], BV["y"],
          f'<div class="vcard" style="width:{BV["w"]}px;height:{BV["h"]}px"></div>'
          '<div class="vlbl">it bends</div>', w=BV["w"] + 28, anim="still")

# Bản vẽ ngôi nhà (33,6–42,25): nhà = gel, nền móng = nail plate; "weak foundation" -> nền nứt, nhà nghiêng.
# Tắt trước "Nails are the same" (42,32) để thấy rõ biểu cảm chủ kênh (chủ kênh, 15/12).
H0 = t("think", 33) - 0.08
A_BUILD = t("building") - 0.05
A_HOUSE, A_FOUND, A_WEAK = t("the", 35) - 0.05, t("and", 37) - 0.05, t("weak") - 0.05
HOUSE_SVG = f'''<svg width="940" height="700" viewBox="0 0 940 700">
<line x1="70" y1="562" x2="870" y2="562" stroke="#b9a99a" stroke-width="5" stroke-linecap="round"/>
<g class="slab" data-at="{A_BUILD - 0.15:.3f}">
 <rect x="190" y="500" width="560" height="62" rx="12" fill="#f3d6d0" stroke="#7a5c52" stroke-width="5"/>
 <path d="M230 520 h60 M330 540 h70 M450 518 h80 M580 542 h70 M680 522 h40" stroke="#dcaea6" stroke-width="5" stroke-linecap="round"/>
</g>
<g class="crack" data-at="{A_WEAK:.3f}" fill="none" stroke="#ff3b30" stroke-width="7" stroke-linecap="round" stroke-linejoin="round">
 <path d="M318 500 L336 520 L322 536 L340 562" pathLength="1"/>
 <path d="M612 500 L598 516 L616 532 L602 562" pathLength="1" style="--d:.15"/>
 <path d="M462 500 L474 524 L462 546" pathLength="1" style="--d:.3"/>
</g>
<g class="house" data-at="{A_BUILD:.3f}">
 <rect x="560" y="196" width="44" height="80" fill="#e9dcd2" stroke="#7a5c52" stroke-width="5"/>
 <rect x="262" y="318" width="416" height="182" fill="#fffaf6" stroke="#7a5c52" stroke-width="5"/>
 <polygon points="232,326 470,170 708,326" fill="#f7b9c6" stroke="#7a5c52" stroke-width="5" stroke-linejoin="round"/>
 <path d="M300 300 Q 360 262 430 228" stroke="#fde3e8" stroke-width="9" fill="none" stroke-linecap="round"/>
 <rect x="436" y="398" width="68" height="102" rx="6" fill="#f6f0a4" stroke="#7a5c52" stroke-width="5"/>
 <circle cx="490" cy="452" r="5" fill="#7a5c52"/>
 <rect x="306" y="360" width="84" height="70" rx="4" fill="#cfe6f2" stroke="#7a5c52" stroke-width="5"/>
 <path d="M348 360 V430 M306 395 H390" stroke="#7a5c52" stroke-width="4"/>
 <rect x="550" y="360" width="84" height="70" rx="4" fill="#cfe6f2" stroke="#7a5c52" stroke-width="5"/>
 <path d="M592 360 V430 M550 395 H634" stroke="#7a5c52" stroke-width="4"/>
</g>
</svg>'''
HOUSE = el(H0, t("nails", 42) - 0.1, 70, 440,
           '<div class="hpanel">' + HOUSE_SVG
           + f'<div class="hl top" data-at="{A_HOUSE:.3f}"><b class="pk">Gel</b> = the house</div>'
           + f'<div class="hl bot" data-at="{A_FOUND:.3f}" data-until="{A_WEAK:.3f}"><b class="nl">Nail plate</b> = the foundation</div>'
           + f'<div class="hl bot red" data-at="{A_WEAK + 0.1:.3f}">weak nail plate = it falls</div></div>',
           w=940, anim="house")

E = [HOOK, INTRO, BRAND, THIN, THICK, BEND, HOUSE]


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
.hook{font-weight:800;font-size:120px;line-height:.98;color:#fff;letter-spacing:-.04em;
  text-shadow:0 3px 10px rgba(0,0,0,.45),0 0 30px rgba(0,0,0,.25)}
.card{background:#fff;padding:14px 14px 10px;border-radius:16px;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.pic{position:relative;line-height:0}.pic img{border-radius:8px;display:block}
.lbl{font-weight:800;font-size:52px;color:#222;text-align:center;letter-spacing:-.03em;padding-top:6px}
.lbl.red{color:#ff3b30}
.vcard{border:14px solid #fff;border-bottom-width:0;border-radius:16px 16px 0 0;box-shadow:0 18px 44px rgba(0,0,0,.38)}
.vlbl{background:#fff;border-radius:0 0 16px 16px;font-weight:800;font-size:52px;color:#ff3b30;text-align:center;
  letter-spacing:-.03em;padding:6px 0 10px;box-shadow:0 18px 44px rgba(0,0,0,.38)}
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
    if(k=='still'){e.style.opacity=Math.min(cl((t-t0)/0.2),cl((t1-t)/0.18));e.style.transform='none'}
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

out = os.path.join(WORK, "overlay.html")
open(out, "w", encoding="utf-8").write(f'<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head>'
                                       f'<body>{caps}{"".join(E)}<script>{JS}</script></body></html>')
json.dump({"bend": BV, "bend_t0": t("bends") - 0.1, "bend_t1": t("think", 33) - 0.1},
          open(os.path.join(WORK, "gfx.json"), "w"))
print(f"{len(phrases)} cụm phụ đề, {len(E)} đồ hoạ -> {out}")
for p in phrases:
    if p["big"]:
        print("TO:", round(p["t0"], 2), p["text"])
print("thin", THIN[:90]); print("house", H0, A_HOUSE, A_FOUND, A_WEAK)
