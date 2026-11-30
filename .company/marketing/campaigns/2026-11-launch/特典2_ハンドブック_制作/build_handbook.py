"""原稿mdから、スマホ縦(1080x1920)のハンドブックpptxを作る。
デザイン：特典動画のスライドに合わせる（2026-11-30 ちほさん指定）
  背景 薄いブルー #EDF7FF／見出し 明朝・ブラウン／ラベル ネイビー／ベージュの枠／水色のハイライト／番号の丸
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
ML, CW = 110, 860
C = lambda h: RGBColor.from_string(h)
BG = C("EDF7FF")        # 背景（ちほさん指定）
HEAD = C("6B5850")      # 見出し：ブラウン
INK = C("4F433D")       # 本文：濃いブラウン
NAVY = C("2B5280")      # ラベル・縦ライン
BLUE = C("4A90D9")      # 英字・番号・強調
SUB = C("8A9BB0")       # 柱・ページ番号
BEIGE = C("C8B48A")     # 枠線
TAG = C("EFE9E2")       # ラベルの下地（ベージュ）
HILITE = C("D0ECF3")    # 水色のハイライト
WHITE = C("FFFFFF")
MAUVE = C("B49A90")     # ♦
CIRCLE = C("7FA9D9")    # 番号の丸
SERIF, SANS = "Noto Serif JP", "Noto Sans JP"

def width_units(s):
    return sum(1.0 if unicodedata.east_asian_width(c) in "WFA" else 0.55 for c in s)

def est_lines(text, size, width=CW):
    per = width / size * 0.85
    return sum(max(1, -(-int(width_units(p) * 100) // int(per * 100))) for p in text.split("\n"))

MANUAL = {"「私ばっかり」が終わらなかった理由": "「私ばっかり」が\n終わらなかった理由",
          "③ 寂しさを埋め合う関係から卒業する": "③ 寂しさを埋め合う関係から\n卒業する",
          "3　小さな「私はどうしたい？」を聞く": "3　小さな\n「私はどうしたい？」を聞く"}

def wrap_heading(t, size, width):
    if t in MANUAL:
        return MANUAL[t]
    per = width / size * 0.9
    if width_units(t) <= per or "\n" in t:
        return t
    cands = [i + 1 for i, c in enumerate(t) if c in "、。" and i + 1 < len(t)]
    cands = [i for i in cands if width_units(t[:i]) <= per and width_units(t[i:]) <= per * 2]
    if not cands:
        return t
    mid = width_units(t) / 2
    i = min(cands, key=lambda i: abs(width_units(t[:i]) - mid))
    return t[:i] + "\n" + t[i:]

def nlines_exact(t, size, width):
    per = width / size * 0.9
    return sum(max(1, -(-int(width_units(l) * 100) // int(per * 100))) for l in t.split("\n"))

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

def textbox(slide, top, paras, size, lh=1.8, left=ML, width=CW, align=PP_ALIGN.LEFT,
            space_after=0, height=None, anchor=MSO_ANCHOR.TOP):
    nl = sum(est_lines("".join(r[0] for r in p), size, width) for p in paras)
    h = height or int(nl * size * lh + len(paras) * space_after + size)
    tb = slide.shapes.add_textbox(Emu(left * PX), Emu(top * PX), Emu(width * PX), Emu(h * PX))
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align; p.line_spacing = lh
        p.space_after = Pt(space_after * 0.75)
        for (t, fam, col, b, it) in para:
            r = p.add_run(); r.text = t
            set_font(r, fam, size, col, b, it)
    return top + h

def shape(slide, kind, top, left, w, h, fill=None, line=None, line_w=0, radius=None):
    s = slide.shapes.add_shape(kind, Emu(int(left * PX)), Emu(int(top * PX)), Emu(int(w * PX)), Emu(int(h * PX)))
    if fill is None:
        s.fill.background()
    else:
        s.fill.solid(); s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line; s.line.width = Emu(int(line_w * PX))
    if radius is not None and kind == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = radius
    s.shadow.inherit = False
    return s

def heading_block(slide, top, text, size):
    """特典スライドと同じ：ネイビーの縦ライン＋♦＋明朝ブラウンの見出し"""
    tw = CW - 60
    t = wrap_heading(text, size, tw)
    n = nlines_exact(t, size, tw)
    h = int(n * size * 1.45 + 10)
    shape(slide, MSO_SHAPE.RECTANGLE, top - 6, ML - 30, 10, h + 12, fill=NAVY)
    textbox(slide, top + size * 0.25, [[("♦", SERIF, MAUVE, False, False)]], int(size * 0.55), lh=1.0, left=ML + 6, width=40)
    textbox(slide, top, [[(t, SERIF, HEAD, True, False)]], size, lh=1.45, left=ML + 50, width=tw, height=h)
    return top + h

def tag(slide, top, text, size=32, fill=TAG, color=NAVY, left=ML):
    w = int(width_units(text) * size + 56)
    h = int(size * 1.9)
    shape(slide, MSO_SHAPE.ROUNDED_RECTANGLE, top, left, w, h, fill=fill, radius=0.2)
    textbox(slide, top, [[(text, SERIF, color, True, False)]], size, lh=1.0, left=left, width=w,
            align=PP_ALIGN.CENTER, height=h, anchor=MSO_ANCHOR.MIDDLE)
    return top + h

def runs(line, fam, color, accent):
    out = []
    for part in re.split(r"(\*\*[^*]+\*\*)", line):
        if not part: continue
        if part.startswith("**"):
            out.append((part[2:-2], fam, accent, True, False))
        else:
            out.append((part, fam, color, False, False))
    return out

def page_no(slide, no):
    textbox(slide, 1790, [[(f"{no:02d}", SANS, SUB, False, False)]], 26, lh=1.2, align=PP_ALIGN.CENTER)

# ---- parse ----
md = open(SRC, encoding="utf-8").read()
blocks = re.split(r"^## (P\d+.*)$", md, flags=re.M)[1:]
pages = []
for i in range(0, len(blocks), 2):
    hd, body = blocks[i], blocks[i + 1]
    m = re.match(r"P(\d+)(?:｜(.*))?", hd.strip())
    lines = [l.rstrip() for l in body.strip().split("\n") if l.strip() and l.strip() != "---"]
    pages.append({"no": int(m.group(1)), "label": (m.group(2) or "").strip(), "lines": lines})

prs = Presentation()
prs.slide_width, prs.slide_height = Emu(W * PX), Emu(H * PX)
blank = prs.slide_layouts[6]
chapter_no, chapter_name = 0, ""
report = []
OUTSIDE = ("自分を責めそうになったときのページ", "自分を見つめる問い", "選び直していく4つの段階", "おわりに", "個別相談のご案内")

for pg in pages:
    s = prs.slides.add_slide(blank)
    s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    label, lines, no = pg["label"], pg["lines"], pg["no"]
    mch = re.match(r"第(\d)章", label)
    if mch:
        chapter_no = int(mch.group(1))
    if label in OUTSIDE:
        chapter_no = 6

    heading = next((l for l in lines if re.fullmatch(r"\*\*[^*]+\*\*", l)), None)
    eng = next((l for l in lines if re.fullmatch(r"\*[^*]+\*", l)), None)
    rest = [l for l in lines if l not in (heading, eng)]
    heading_t = heading[2:-2] if heading else None
    eng_t = eng[1:-1] if eng else None

    # ---- 表紙 ----
    if no == 1:
        shape(s, MSO_SHAPE.RECTANGLE, 470, ML - 30, 12, 660, fill=NAVY)
        textbox(s, 480, [[(eng_t, SERIF, BLUE, False, True)]], 42, lh=1.3, left=ML + 20)
        textbox(s, 560, [[("自分の一番の", SERIF, HEAD, True, False)], [("味方になる", SERIF, HEAD, True, False)],
                         [("ハンドブック", SERIF, HEAD, True, False)]], 88, lh=1.4, left=ML + 20)
        tag(s, 1040, "誰かのための毎日から、自分のための人生へ", size=34, fill=HILITE, left=ML + 20)
        textbox(s, 1700, [[("Coa-Terasu　東山知帆里", SERIF, HEAD, False, False)]], 34, lh=1.4, left=ML + 20)
        continue

    # ---- 章のページ ----
    if mch:
        chapter_name = heading_t
        d = 170
        shape(s, MSO_SHAPE.OVAL, 520, (W - d) / 2, d, d, fill=CIRCLE)
        textbox(s, 520, [[(f"{chapter_no:02d}", SANS, WHITE, False, False)]], 64, lh=1.0, left=(W - d) / 2, width=d,
                align=PP_ALIGN.CENTER, height=d, anchor=MSO_ANCHOR.MIDDLE)
        textbox(s, 720, [[(f"第{chapter_no}章", SERIF, NAVY, True, False)]], 38, lh=1.3, align=PP_ALIGN.CENTER)
        t = wrap_heading(heading_t, 64, CW)
        n = nlines_exact(t, 64, CW)
        y = textbox(s, 800, [[(t, SERIF, HEAD, True, False)]], 64, lh=1.45, align=PP_ALIGN.CENTER, height=int(n * 64 * 1.45 + 10))
        y = textbox(s, y + 10, [[(eng_t, SERIF, BLUE, False, True)]], 38, lh=1.3, align=PP_ALIGN.CENTER)
        shape(s, MSO_SHAPE.RECTANGLE, y + 30, (W - 120) / 2, 120, 3, fill=BEIGE)
        lead = "\n".join(rest)
        textbox(s, y + 90, [[(lead, SANS, INK, False, False)]], 38, lh=1.8, align=PP_ALIGN.CENTER)
        page_no(s, no)
        report.append((no, y + 90 + est_lines(lead, 38) * 38 * 1.8))
        continue

    # ---- 通常ページ ----
    running = f"第{chapter_no}章　{chapter_name}" if 1 <= chapter_no <= 5 else ""
    if running:
        textbox(s, 110, [[(running, SANS, SUB, False, False)]], 26, lh=1.3)
    y = 190
    if label and heading_t:
        y = tag(s, y, label, size=30) + 30
    elif not heading_t:
        heading_t = label
    hsize = 50 if width_units(heading_t) <= 13 else 44
    y = heading_block(s, y, heading_t, hsize)
    if eng_t:
        y = textbox(s, y + 14, [[(eng_t, SERIF, BLUE, False, True)]], 34, lh=1.3, left=ML + 50)
    y += 70

    bsize = 36
    if "**その奥で**" in rest:
        k = rest.index("**その奥で**")
        before, after = rest[:k], rest[k + 1:]
    else:
        before, after = rest, None
    paras = [runs(l, SANS, INK, NAVY) for l in before]
    if paras:
        y = textbox(s, y, paras, bsize, lh=1.75, space_after=18)
    if after is not None:
        top = y + 30
        tag(s, top, "その奥で", size=32, fill=HILITE)
        inner = [runs(l, SANS, INK, NAVY) for l in after]
        n = sum(est_lines(l.replace("**", ""), bsize, CW - 80) for l in after)
        ch = int(60 + n * bsize * 1.75 + len(after) * 18 + 60)
        ctop = top + 90
        shape(s, MSO_SHAPE.ROUNDED_RECTANGLE, ctop, ML - 30, CW + 60, ch, fill=WHITE, line=BEIGE, line_w=3, radius=0.04)
        textbox(s, ctop + 45, inner, bsize, lh=1.75, left=ML + 20, width=CW - 80, space_after=18)
        y = ctop + ch
    page_no(s, no)
    report.append((no, y))

prs.save(OUT)
over = [(n, int(y)) for n, y in report if y > 1750]
print("pages:", len(pages), "overflow:", over)
