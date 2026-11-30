"""原稿mdから、スマホ縦(1080x1920)のハンドブックpptxを作る（v3）。
配色：特典動画のスライド（薄いブルー #EDF7FF・ネイビー・ベージュ・ブラウン）
組み方：参考ガイドブックの「整い方」——章ページは全面ネイビー、見出しは細い明朝で字間広め、
        ページ上部に章ラベルと細線、大事な一文や項目は細線の枠、大きな数字、下部にページ番号。
"""
import re, sys, unicodedata
from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import qn

SRC, OUT = sys.argv[1], sys.argv[2]
PX = 9525
W, H = 1080, 1920
ML = 110
CW = W - ML * 2
C = lambda h: RGBColor.from_string(h)
BG = C("EDF7FF")
NAVY = C("2B5280")
HEAD = C("5C4A42")
INK = C("4F433D")
GOLD = C("B39A68")
BEIGE = C("C8B48A")
LINE = C("9DB4CC")
SUB = C("8A9BB0")
WHITE = C("FFFFFF")
PALE = C("C9DBEE")
HILITE = C("D0ECF3")
SERIF, SANS = "Noto Serif JP", "Noto Sans JP"

# ---------- helpers ----------
def wu(s):
    return sum(1.0 if unicodedata.east_asian_width(c) in "WFA" else 0.55 for c in s)

def nlines(text, size, width, k=0.88):
    per = width / size * k
    return sum(max(1, -(-int(wu(p) * 100) // int(per * 100))) for p in text.split("\n"))

def set_font(run, family, size, color, bold=False, italic=False, spc=0):
    f = run.font
    f.size = Pt(size * 0.75); f.bold = bold; f.italic = italic; f.color.rgb = color
    f.name = family
    rPr = run._r.get_or_add_rPr()
    if spc:
        rPr.set("spc", str(int(spc * 75)))  # px -> 1/100pt
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {}); rPr.append(el)
        el.set("typeface", family)

def tb(slide, top, left, width, paras, size, lh=1.9, align=PP_ALIGN.LEFT, space_after=0,
       height=None, anchor=MSO_ANCHOR.TOP, spc=0):
    """paras: list of paragraphs; paragraph = list of (text, family, color, bold, italic)"""
    n = sum(nlines("".join(r[0] for r in p), size + spc, width) for p in paras)
    h = height or int(n * size * lh * 1.12 + max(0, len(paras) - 1) * space_after + size * 0.4)
    box = slide.shapes.add_textbox(Emu(int(left * PX)), Emu(int(top * PX)), Emu(int(width * PX)), Emu(int(h * PX)))
    tf = box.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = lh
        p.space_after = Pt(space_after * 0.75)
        for (t, fam, col, b, it) in para:
            r = p.add_run(); r.text = t
            set_font(r, fam, size, col, b, it, spc)
    return top + h

def tb_h(paras, size, width, lh=1.9, space_after=0, spc=0):
    n = sum(nlines("".join(r[0] for r in p), size + spc, width) for p in paras)
    return int(n * size * lh * 1.12 + max(0, len(paras) - 1) * space_after + size * 0.4)

def shp(slide, kind, top, left, w, h, fill=None, line=None, lw=0):
    s = slide.shapes.add_shape(kind, Emu(int(left * PX)), Emu(int(top * PX)), Emu(int(w * PX)), Emu(int(h * PX)))
    if fill is None: s.fill.background()
    else: s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None: s.line.fill.background()
    else: s.line.color.rgb = line; s.line.width = Emu(int(lw * PX))
    s.shadow.inherit = False
    return s

def hline(slide, top, left, w, color, weight=2):
    return shp(slide, MSO_SHAPE.RECTANGLE, top, left, w, weight, fill=color)

def R(text, color=INK, fam=SANS, bold=False, italic=False):
    return (text, fam, color, bold, italic)

def rich(line, color=INK, fam=SANS, accent=NAVY):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", line):
        if not part: continue
        if part.startswith("**"): out.append(R(part[2:-2], accent, fam, True))
        else: out.append(R(part, color, fam))
    return out

MANUAL = {
    "「私ばっかり」が終わらなかった理由": "「私ばっかり」が\n終わらなかった理由",
    "どんなときも、私が私の一番の味方でいる": "どんなときも、\n私が私の一番の味方でいる",
    "1人でも幸せになると決める": "1人でも\n幸せになると決める",
    "今日からできる4つのこと": "今日からできる\n4つのこと",
    "② 誰といても、どこにいても、居心地よくいられる自分でいる": "② 誰といても、どこにいても、\n居心地よくいられる自分でいる",
    "「1人でも幸せになる」4つのあり方": "「1人でも幸せになる」\n4つのあり方",
    "③ 寂しさを埋め合う関係から卒業する": "③ 寂しさを埋め合う\n関係から卒業する",
    "自分を責めそうになったときのページ": "自分を責めそうに\nなったときのページ",
    "気づく → フラットにする → 選び直す → 実践する": "気づく → フラットにする\n→ 選び直す → 実践する",
}

def L(t, color, fam=SERIF):
    return [[R(x, color, fam)] for x in t.split("\n")]

def wrap(t, size, width, spc=0):
    if t in MANUAL: return MANUAL[t]
    per = width / (size + spc) * 0.86
    if wu(t) <= per or "\n" in t: return t
    cands = [i + 1 for i, c in enumerate(t) if c in "、。" and i + 1 < len(t)]
    cands = [i for i in cands if wu(t[:i]) <= per]
    if not cands:
        cands = [i for i, c in enumerate(t) if c in "「" and 0 < i and wu(t[:i]) <= per]
    if not cands: return t
    mid = wu(t) / 2
    i = min(cands, key=lambda i: abs(wu(t[:i]) - mid))
    return t[:i] + "\n" + t[i:]

def footer(slide, no, dark=False):
    col = PALE if dark else SUB
    tb(slide, 1800, 0, W, [[R(f"- {no} -", col, SERIF)]], 24, lh=1.2, align=PP_ALIGN.CENTER)
    tb(slide, 1806, W - ML - 300, 300, [[R("Coa-Terasu", col, SERIF)]], 18, lh=1.2, align=PP_ALIGN.RIGHT)

# ---------- parse ----------
md = open(SRC, encoding="utf-8").read()
blocks = re.split(r"^## (P\d+.*)$", md, flags=re.M)[1:]
pages = []
for i in range(0, len(blocks), 2):
    hd, body = blocks[i], blocks[i + 1]
    m = re.match(r"P(\d+)(?:｜(.*))?", hd.strip())
    lines = [l.rstrip() for l in body.strip().split("\n") if l.strip() and l.strip() != "---"]
    pages.append({"no": int(m.group(1)), "label": (m.group(2) or "").strip(), "lines": lines})

TOC_TARGET = {}
for pg in pages:
    m = re.match(r"第(\d)章", pg["label"])
    if m: TOC_TARGET[f"第{m.group(1)}章"] = pg["no"]
    for key in ("自分を責めそうになったときのページ", "自分を見つめる問い", "選び直していく4つの段階", "おわりに"):
        if pg["label"] == key: TOC_TARGET[key] = pg["no"]

KEY = {  # 枠で囲む「大事な一文」（デザイン上の強調。文章は変えない）
    7: "その前提が、「5つの当たり前」です。",
    14: "「そのままの私では、大切にされない」という深い恐れ。",
    15: "責められることは、ひとつもありません。",
    17: "パートナーシップで何より大切なのは、相手に幸せにしてもらおうとするのをやめて、「1人でも幸せになる」と決めることです。",
    18: "誰といても、どこにいても、自分と居心地よくいられる心の自立です。",
    24: "1人でも幸せになれるから、誰かに幸せにしてもらうのを待つのではなく、「一緒に幸せをつくる」関係になれるのです。",
    27: "「そんなふうに感じてしまう自分を、自分が許せていなかったこと」ではありませんでしたか。",
    34: "「こうしてくれたら助かるな」「それは悲しかったな」と、落ち着いて本音を差し出せるようになります。",
    40: "留まるにしても、離れるにしても、「私が選んだ」と思える人生を。",
}
OUTSIDE = ("自分を責めそうになったときのページ", "自分を見つめる問い", "選び直していく4つの段階", "おわりに", "個別相談のご案内")
SECTION_EN = {"自分を責めそうになったときのページ": "For the moment", "自分を見つめる問い": "Check & Reflect",
              "選び直していく4つの段階": "The Four Steps", "おわりに": "Closing", "個別相談のご案内": "Invitation",
              "はじめに": "Introduction", "このハンドブックの使い方": "How to use", "目次": "Contents"}

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(W * PX), Emu(H * PX)
blank = prs.slide_layouts[6]
chap, chap_name, section = 0, "", ""
report = []

def new_slide(dark=False):
    s = prs.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = NAVY if dark else BG
    return s

def frame(s):
    """章ページ・表紙の細い枠線"""
    hline(s, 120, 150, W - 300, PALE, 2)
    hline(s, 1800, 150, W - 300, PALE, 2)
    shp(s, MSO_SHAPE.RECTANGLE, 180, 120, 2, 1560, fill=PALE)
    shp(s, MSO_SHAPE.RECTANGLE, 180, W - 122, 2, 1560, fill=PALE)
    for (y, x) in ((120, 120), (120, W - 120), (1800, 120), (1800, W - 120)):
        shp(s, MSO_SHAPE.DIAMOND, y - 9, x - 9, 18, 18, fill=PALE)

def header(s, text):
    tb(s, 118, ML, CW, [[R(text, NAVY, SERIF)]], 26, lh=1.2, spc=1)
    hline(s, 168, ML, CW, NAVY, 2)

def title(s, text, top=230, size=56, sub=None):
    t = wrap(text, size, CW, spc=4)
    n = sum(nlines(x, size + 4, CW, k=0.9) for x in t.split("\n"))
    h = int(n * size * 1.95)
    tb(s, top, ML, CW, L(t, HEAD), size, lh=1.55, height=h, spc=4)
    y = top + h
    if sub:
        y = tb(s, y + 6, ML, CW, [[R(sub, GOLD, SERIF, italic=True)]], 30, lh=1.3)
    hline(s, y + 30, ML, 70, NAVY, 2)
    return y + 32

# ---------- content block builders (each returns height; draw(s, y) draws) ----------
def para_block(lines, size=34, align=PP_ALIGN.LEFT, width=CW, left=ML, color=INK):
    paras = [rich(l, color) for l in lines]
    h = tb_h(paras, size, width, lh=1.95, space_after=22)
    return h, lambda s, y: tb(s, y, left, width, paras, size, lh=1.95, align=align, space_after=22)

def key_block(text):
    inner = CW - 160
    paras = [[R(text, HEAD, SERIF)]]
    th = tb_h(paras, 36, inner, lh=1.9)
    h = 70 + 40 + th + 60
    def draw(s, y):
        shp(s, MSO_SHAPE.RECTANGLE, y, ML + 20, CW - 40, h, fill=WHITE, line=BEIGE, lw=2)
        tb(s, y + 36, ML, CW, [[R("- Message -", GOLD, SERIF, italic=True)]], 24, lh=1.2, align=PP_ALIGN.CENTER)
        tb(s, y + 100, ML + 80, inner, paras, 36, lh=1.9, align=PP_ALIGN.CENTER)
    return h, draw

def card_block(label, lines, border=NAVY, bullets=False):
    inner = CW - 120
    paras = []
    for l in lines:
        if bullets and l.startswith("・"):
            paras.append([R("・", NAVY, SANS, True)] + rich(l[1:]))
        else:
            paras.append(rich(l))
    th = tb_h(paras, 30, inner, lh=1.7, space_after=12)
    h = 50 + 56 + th + 36
    def draw(s, y):
        shp(s, MSO_SHAPE.RECTANGLE, y, ML, CW, h, fill=WHITE, line=border, lw=2)
        tb(s, y + 36, ML + 60, inner, [[R(label, NAVY if border == NAVY else GOLD, SERIF, True)]], 30, lh=1.2, spc=2)
        hline(s, y + 82, ML + 60, 50, border, 2)
        tb(s, y + 106, ML + 60, inner, paras, 30, lh=1.7, space_after=12)
    return h, draw

def num_rows_block(items, boxed_each=True, numsize=60):
    """items: [(num, title, text)]"""
    inner = CW - 200
    rows = []
    for num, ttl, txt in items:
        paras = []
        if ttl: paras.append([R(ttl, HEAD, SERIF, True)])
        if txt: paras.append(rich(txt))
        th = tb_h(paras, 30, inner, lh=1.6, space_after=6) if paras else 0
        rows.append((num, paras, max(th, numsize * 1.2) + 56))
    gap = 16
    h = sum(r[2] for r in rows) + gap * (len(rows) - 1)
    def draw(s, y):
        for num, paras, rh in rows:
            shp(s, MSO_SHAPE.RECTANGLE, y, ML, CW, rh, fill=WHITE, line=NAVY, lw=2)
            tb(s, y + 26, ML + 36, 140, [[R(num, GOLD, SERIF)]], numsize if len(num) <= 2 else int(numsize * 0.8), lh=1.0)
            tb(s, y + 28, ML + 170, inner, paras, 30, lh=1.6, space_after=6)
            y += rh + gap
    return h, draw

def check_block(items, note):
    inner = CW - 170
    rows = [(it, tb_h([rich(it)], 32, inner, lh=1.6)) for it in items]
    h = 70 + sum(r[1] + 24 for r in rows) + 30
    nh, ndraw = para_block([note], size=32)
    def draw(s, y):
        shp(s, MSO_SHAPE.RECTANGLE, y, ML, CW, h, fill=WHITE, line=NAVY, lw=2)
        yy = y + 60
        for it, rh in rows:
            shp(s, MSO_SHAPE.RECTANGLE, yy + 8, ML + 60, 34, 34, fill=WHITE, line=NAVY, lw=2)
            tb(s, yy, ML + 120, inner, [rich(it)], 32, lh=1.6)
            yy += rh + 24
        ndraw(s, y + h + 40)
    return h + 40 + nh, draw

def layout(s, top, blocks, bottom=1750, gap=44):
    total = sum(b[0] for b in blocks) + gap * (len(blocks) - 1)
    free = bottom - top - total
    y = top + max(0, int(free * 0.3))
    for h, draw in blocks:
        draw(s, y); y += h + gap
    return y - gap

# ---------- pages ----------
for pg in pages:
    label, lines, no = pg["label"], pg["lines"], pg["no"]
    mch = re.match(r"第(\d)章", label)
    if mch: chap = int(mch.group(1))
    if label in OUTSIDE: chap = 6
    heading = next((l for l in lines if re.fullmatch(r"\*\*[^*]+\*\*", l)), None)
    eng = next((l for l in lines if re.fullmatch(r"\*[^*]+\*", l)), None)
    rest = [l for l in lines if l not in (heading, eng)]
    ht = heading[2:-2] if heading else None
    et = eng[1:-1] if eng else None

    # 表紙
    if no == 1:
        s = new_slide(dark=True)
        shp(s, MSO_SHAPE.RECTANGLE, 300, 120, W - 240, 1180, fill=BG, line=BEIGE, lw=3)
        tb(s, 140, 0, W, [[R("HANDBOOK", PALE, SERIF)]], 30, lh=1.2, align=PP_ALIGN.CENTER, spc=8)
        tb(s, 430, 0, W, [[R("誰かのための毎日から、自分のための人生へ", NAVY, SERIF)]], 30, lh=1.3, align=PP_ALIGN.CENTER, spc=2)
        tb(s, 590, 0, W, [[R("自分の一番の", HEAD, SERIF)], [R("味方になる", HEAD, SERIF)]], 84, lh=1.45,
           align=PP_ALIGN.CENTER, spc=6)
        hline(s, 910, (W - 80) / 2, 80, BEIGE, 3)
        tb(s, 960, 0, W, [[R("ハンドブック", HEAD, SERIF)]], 56, lh=1.3, align=PP_ALIGN.CENTER, spc=12)
        tb(s, 1090, 0, W, [[R(et, GOLD, SERIF, italic=True)]], 40, lh=1.3, align=PP_ALIGN.CENTER)
        tb(s, 1600, 0, W, [[R("PRESENTED BY", PALE, SERIF)]], 24, lh=1.2, align=PP_ALIGN.CENTER, spc=6)
        tb(s, 1655, 0, W, [[R("東山知帆里", WHITE, SERIF)]], 44, lh=1.3, align=PP_ALIGN.CENTER, spc=6)
        tb(s, 1735, 0, W, [[R("Coa-Terasu", PALE, SERIF)]], 28, lh=1.3, align=PP_ALIGN.CENTER, spc=4)
        continue

    # 章のページ（全面ネイビー）
    if mch:
        chap_name = ht
        s = new_slide(dark=True); frame(s)
        tb(s, 400, 0, W, [[R("CHAPTER", PALE, SERIF)]], 34, lh=1.2, align=PP_ALIGN.CENTER, spc=10)
        tb(s, 470, 0, W, [[R(f"{chap:02d}", WHITE, SERIF)]], 220, lh=1.1, align=PP_ALIGN.CENTER)
        hline(s, 760, (W - 80) / 2, 80, BEIGE, 3)
        t = wrap(ht, 64, CW, 4); n = sum(nlines(x, 68, CW, k=0.9) for x in t.split("\n"))
        y = tb(s, 830, 0, W, L(t, WHITE), 64, lh=1.5, align=PP_ALIGN.CENTER, spc=4, height=int(n * 64 * 1.7))
        y = tb(s, y + 40, 0, W, [[R(f"- {et} -", PALE, SERIF, italic=True)]], 34, lh=1.3, align=PP_ALIGN.CENTER)
        tb(s, y + 90, 170, W - 340, [[R("\n".join(rest), WHITE, SANS)]], 34, lh=2.0, align=PP_ALIGN.CENTER)
        footer(s, no, dark=True)
        continue

    s = new_slide()
    if 1 <= chap <= 5:
        header(s, f"Chapter {chap}　{chap_name}")
    else:
        en = SECTION_EN.get(label) or SECTION_EN.get(ht or "", "")
        if label in OUTSIDE: section = label
        header(s, en if en else section)

    # 見出しの決定
    sub = et
    ttl = ht or label
    m5 = re.match(r"(\d)つ目", label)
    if m5:
        ttl = ht
    y = title(s, ttl, size=56 if wu(ttl) <= 13 else 50, sub=sub) if not m5 else None
    if m5:
        # 5つの当たり前：大きな金の数字＋見出し
        tb(s, 220, ML, 200, [[R(f"0{m5.group(1)}", GOLD, SERIF)]], 120, lh=1.1)
        t = wrap(ttl, 48, CW - 220, 3); n = sum(nlines(x, 51, CW - 220, k=0.9) for x in t.split("\n"))
        tb(s, 236, ML + 220, CW - 220, L(t, HEAD), 48, lh=1.55, spc=3, height=int(n * 48 * 1.95))
        y = max(236 + int(n * 48 * 1.95), 380)
        hline(s, y + 30, ML, 70, NAVY, 2)
        y += 32

    blocks = []
    body_top = y + 56

    if no == 4:  # 目次
        items = []
        for l in rest:
            mm = re.match(r"(第\d章)　(.*)", l)
            if mm:
                items.append((mm.group(1)[1], mm.group(2), TOC_TARGET.get(mm.group(1))))
            else:
                key = l.split("／")[0]
                items.append(("", l, TOC_TARGET.get(key)))
        def draw_toc(s, y, items=items):
            for num, name, pno in items:
                if num:
                    tb(s, y, ML, 90, [[R(num, GOLD, SERIF)]], 52, lh=1.0)
                tb(s, y + 8, ML + 100, CW - 220, [[R(name, HEAD, SERIF)]], 32, lh=1.5)
                if pno: tb(s, y + 8, W - ML - 100, 100, [[R(f"{pno:02d}", SUB, SERIF)]], 28, lh=1.5, align=PP_ALIGN.RIGHT)
                rh = tb_h([[R(name, HEAD, SERIF)]], 32, CW - 220, lh=1.5) + 40
                hline(s, y + rh - 14, ML, CW, LINE, 1)
                y += rh + 14
        th = sum(tb_h([[R(n_, HEAD, SERIF)]], 32, CW - 220, lh=1.5) + 54 for _, n_, _ in items)
        blocks.append((th, draw_toc))
    elif m5:
        k = rest.index("**その奥で**")
        blocks.append(card_block("こんなとき", rest[:k], border=NAVY, bullets=True))
        blocks.append(card_block("その奥で", rest[k + 1:], border=BEIGE))
    elif no == 35:  # 責めそうになったとき
        items = []
        for l in rest:
            mm = re.match(r"\*\*(\d)　(.+?)\*\*　(.*)", l)
            if mm: items.append((f"0{mm.group(1)}", mm.group(2), mm.group(3)))
        last = [l for l in rest if not l.startswith("**")]
        blocks.append(num_rows_block(items))
        blocks.append(key_block(last[0]))
    elif no == 36:
        items = [l[2:] for l in rest if l.startswith("□")]
        note = [l for l in rest if not l.startswith("□")][-1]
        blocks.append(check_block(items, note))
    elif no == 37:
        lead = [l for l in rest if not l.startswith("Q")]
        items = [(mm.group(1) + ".", "", mm.group(2)) for l in rest if (mm := re.match(r"(Q\d)　(.*)", l))]
        blocks.append(para_block(lead))
        blocks.append(num_rows_block([(a, c, "") for a, b, c in items], numsize=56))
    elif no in (19, 38):
        circ = "①②③④"
        items, others = [], []
        for l in rest:
            if l[0] in circ:
                body = l[1:].strip()
                if "：" in body:
                    a, b = body.split("：", 1); items.append((f"0{circ.index(l[0]) + 1}", a, b))
                else:
                    items.append((f"0{circ.index(l[0]) + 1}", body, ""))
            else:
                others.append(l)
        blocks.append(num_rows_block(items))
        if others: blocks.append(para_block(others, size=32))
    elif no == 41:  # 個別相談
        info = [l[1:] for l in rest if l.startswith("・")]
        body = [l for l in rest if not l.startswith("・") and not l.startswith("**お申し込み") and l not in ("東山知帆里",)]
        apply_ = next(l for l in rest if l.startswith("**お申し込み"))
        def draw_info(s, y, info=info):
            shp(s, MSO_SHAPE.RECTANGLE, y, ML, CW, 70 + len(info) * 70, fill=WHITE, line=NAVY, lw=2)
            yy = y + 40
            for it in info:
                shp(s, MSO_SHAPE.DIAMOND, yy + 18, ML + 60, 16, 16, fill=GOLD)
                tb(s, yy, ML + 100, CW - 160, [rich(it)], 32, lh=1.5); yy += 70
        blocks.append((70 + len(info) * 70, draw_info))
        blocks.append(para_block(body[:1], size=32))
        ap = apply_.replace("**お申し込み**：", "")
        def draw_apply(s, y, ap=ap):
            shp(s, MSO_SHAPE.RECTANGLE, y, ML, CW, 200, fill=NAVY)
            tb(s, y + 40, ML, CW, [[R("お申し込み", PALE, SERIF, True)]], 28, lh=1.2, align=PP_ALIGN.CENTER, spc=4)
            tb(s, y + 95, ML + 40, CW - 80, [[R(ap, WHITE, SANS)]], 30, lh=1.6, align=PP_ALIGN.CENTER)
        blocks.append((200, draw_apply))
        blocks.append(para_block(body[1:] + ["東山知帆里"], size=32, align=PP_ALIGN.CENTER, color=HEAD))
    elif no == 3:
        lead = [l for l in rest if not l.startswith("・")]
        items = [l[1:].split("：", 1) for l in rest if l.startswith("・")]
        blocks.append(para_block(lead[:-1]))
        blocks.append(num_rows_block([(f"0{i + 1}", a, b) for i, (a, b) in enumerate(items)], numsize=52))
        blocks.append(para_block(lead[-1:], size=32))
    else:
        key = KEY.get(no)
        normal = [l for l in rest if l != key]
        if normal: blocks.append(para_block(normal))
        if key and key in rest: blocks.append(key_block(key))

    end = layout(s, body_top, blocks)
    footer(s, no)
    report.append((no, end))

prs.save(OUT)
print("pages:", len(pages), "overflow:", [(n, int(e)) for n, e in report if e > 1740])
