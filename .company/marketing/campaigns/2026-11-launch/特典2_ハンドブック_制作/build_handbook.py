"""原稿mdから、スマホ縦(1080x1920)のハンドブックpptxを作る。"""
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
ML, CW = 110, 860
BG = RGBColor(0xF7, 0xF3, 0xEC)
INK = RGBColor(0x3A, 0x36, 0x32)
SUB = RGBColor(0x8C, 0x82, 0x79)
CARD = RGBColor(0xEF, 0xE8, 0xDD)
SERIF, SANS = "Noto Serif JP", "Noto Sans JP"
ACCENT = {0: "B5694A", 1: "B5694A", 2: "5F7A8C", 3: "7A7F4A", 4: "8A3B44", 5: "A8842A", 6: "B5694A"}

def rgb(h): return RGBColor.from_string(h)

def width_units(s):
    return sum(1.0 if unicodedata.east_asian_width(c) in "WFA" else 0.55 for c in s)

def est_lines(text, size, width=CW):
    per = width / size * 0.85
    return sum(max(1, -(-int(width_units(p) * 100) // int(per * 100))) for p in text.split("\n"))

def wrap_heading(t, size, width=CW):
    per = width / size * 0.97
    if width_units(t) <= per or "\n" in t:
        return t
    cands = [i + 1 for i, c in enumerate(t) if c in "、。" and i + 1 < len(t)]
    cands = [i for i in cands if width_units(t[:i]) <= per and width_units(t[i:]) <= per * 2]
    if not cands:
        return t
    mid = width_units(t) / 2
    i = min(cands, key=lambda i: abs(width_units(t[:i]) - mid))
    return t[:i] + "\n" + t[i:]

MANUAL = {"「私ばっかり」が終わらなかった理由": "「私ばっかり」が\n終わらなかった理由"}

def put_heading(slide, top, text, size, color, lh=1.45):
    t = MANUAL.get(text) or wrap_heading(text, size)
    n = sum(max(1, -(-int(width_units(l) * 100) // int(CW / size * 0.97 * 100))) for l in t.split("\n"))
    return textbox(slide, top, [[(t, SERIF, color, True, False)]], size, lh=lh, height=int(n * size * lh + 10))

def set_font(run, family, size, color, bold=False, italic=False):
    f = run.font
    f.size = Pt(size * 0.75); f.bold = bold; f.italic = italic; f.color.rgb = color
    f.name = family
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = rPr.makeelement(qn(tag), {}); rPr.append(el)
        el.set("typeface", family)

def textbox(slide, top, text_runs_paras, size, lh=1.8, left=ML, width=CW, align=PP_ALIGN.LEFT, space_after=0, height=None):
    """text_runs_paras: list of paragraphs; each paragraph = list of (text, family, color, bold, italic)."""
    nlines = sum(est_lines("".join(r[0] for r in p), size, width) for p in text_runs_paras)
    h = height or int(nlines * size * lh + len(text_runs_paras) * space_after + size)
    tb = slide.shapes.add_textbox(Emu(left * PX), Emu(top * PX), Emu(width * PX), Emu(h * PX))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.TOP
    for i, para in enumerate(text_runs_paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = lh
        p.space_after = Pt(space_after * 0.75)
        for (t, fam, col, b, it) in para:
            r = p.add_run(); r.text = t
            set_font(r, fam, size, col, b, it)
    return top + h

def rect(slide, top, left, w, h, color, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Emu(left * PX), Emu(top * PX), Emu(w * PX), Emu(h * PX))
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.04
    return s

def runs(line, size_family, color, accent):
    """**bold** 部分はアクセント色の太字にする。"""
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", line):
        if not part: continue
        if part.startswith("**"):
            out.append((part[2:-2], size_family, accent, True, False))
        else:
            out.append((part, size_family, color, False, False))
    return out

# ---- parse ----
md = open(SRC, encoding="utf-8").read()
blocks = re.split(r"^## (P\d+.*)$", md, flags=re.M)[1:]
pages = []
for i in range(0, len(blocks), 2):
    head, body = blocks[i], blocks[i + 1]
    m = re.match(r"P(\d+)(?:｜(.*))?", head.strip())
    lines = [l.rstrip() for l in body.strip().split("\n") if l.strip() and l.strip() != "---"]
    pages.append({"no": int(m.group(1)), "label": (m.group(2) or "").strip(), "lines": lines})

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(W * PX), Emu(H * PX)
blank = prs.slide_layouts[6]
total = len(pages)
chapter_no, chapter_name = 0, ""
report = []

for pg in pages:
    s = prs.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    label, lines, no = pg["label"], pg["lines"], pg["no"]
    mch = re.match(r"第(\d)章", label)
    if mch:
        chapter_no = int(mch.group(1))
    if label in ("自分を責めそうになったときのページ", "自分を見つめる問い", "選び直していく4つの段階", "おわりに", "個別相談のご案内"):
        chapter_no = 6
    acc = rgb(ACCENT[chapter_no])

    heading = next((l for l in lines if re.fullmatch(r"\*\*[^*]+\*\*", l)), None)
    eng = next((l for l in lines if re.fullmatch(r"\*[^*]+\*", l)), None)
    rest = [l for l in lines if l not in (heading, eng)]
    heading_t = heading[2:-2] if heading else None
    eng_t = eng[1:-1] if eng else None

    # ---- 表紙 ----
    if no == 1:
        textbox(s, 520, [[(eng_t, SERIF, acc, False, True)]], 40, lh=1.3)
        textbox(s, 600, [[("自分の一番の", SERIF, INK, True, False)], [("味方になる", SERIF, INK, True, False)], [("ハンドブック", SERIF, INK, True, False)]], 88, lh=1.4)
        rect(s, 1010, ML, 120, 4, acc)
        textbox(s, 1060, [[("誰かのための毎日から、", SANS, INK, False, False)], [("自分のための人生へ", SANS, INK, False, False)]], 40, lh=1.7)
        textbox(s, 1700, [[("Coa-Terasu　東山知帆里", SANS, SUB, False, False)]], 32, lh=1.4)
        continue

    # ---- 章のページ ----
    if mch:
        chapter_name = heading_t
        textbox(s, 620, [[(f"第{chapter_no}章", SERIF, acc, True, False)]], 40, lh=1.3)
        y = put_heading(s, 700, heading_t, 64, INK)
        y = textbox(s, y + 10, [[(eng_t, SERIF, acc, False, True)]], 36, lh=1.3)
        rect(s, y + 30, ML, 120, 4, acc)
        lead = "\n".join(rest)
        textbox(s, y + 90, [[(lead, SANS, INK, False, False)]], 38, lh=1.8)
        textbox(s, 1780, [[(f"{no}", SANS, SUB, False, False)]], 26, lh=1.2, align=PP_ALIGN.CENTER)
        report.append((no, y + 90 + est_lines(lead, 38) * 38 * 1.8))
        continue

    # ---- 通常ページ ----
    y = 170
    running = f"第{chapter_no}章　{chapter_name}" if 1 <= chapter_no <= 5 else ""
    if running:
        textbox(s, 120, [[(running, SANS, SUB, False, False)]], 26, lh=1.3)
    if label and heading_t:
        y = textbox(s, 230, [[(label, SERIF, acc, True, False)]], 34, lh=1.3)
    elif not heading_t:
        heading_t = label
        y = 230 - 40
    else:
        y = 230 - 40
    hsize = 56 if width_units(heading_t) <= 15 else 48
    y = put_heading(s, y + 40, heading_t, hsize, INK, lh=1.5)
    if eng_t:
        y = textbox(s, y + 4, [[(eng_t, SERIF, acc, False, True)]], 34, lh=1.3)
    rect(s, y + 26, ML, 100, 4, acc)
    y += 80

    bsize = 36
    # その奥で で分割（カード表示）
    if "**その奥で**" in rest:
        k = rest.index("**その奥で**")
        before, after = rest[:k], rest[k + 1:]
    else:
        before, after = rest, None
    paras = [runs(l, SANS, INK, acc) for l in before]
    if paras:
        y = textbox(s, y, paras, bsize, lh=1.75, space_after=18)
    if after is not None:
        top = y + 20
        inner = [runs(l, SANS, INK, acc) for l in after]
        n = sum(est_lines(l.replace("**", ""), bsize, CW - 80) for l in after)
        ch = int(70 + n * bsize * 1.75 + len(after) * 18 + 110)
        rect(s, top, ML - 30, CW + 60, ch, CARD, MSO_SHAPE.ROUNDED_RECTANGLE)
        textbox(s, top + 40, [[("その奥で", SERIF, acc, True, False)]], 36, lh=1.3, left=ML + 20, width=CW - 80)
        textbox(s, top + 110, inner, bsize, lh=1.75, left=ML + 20, width=CW - 80, space_after=18)
        y = top + ch
    textbox(s, 1780, [[(f"{no}", SANS, SUB, False, False)]], 26, lh=1.2, align=PP_ALIGN.CENTER)
    report.append((no, y))

prs.save(OUT)
over = [(n, int(y)) for n, y in report if y > 1740]
print("pages:", total, "overflow:", over)
