#!/usr/bin/env python3
"""Arabic wood cutting sheet for the v8.3 desk stand, dimensions in CENTIMETRES (for the carpenter).
Same geometry as cut_sheet.py (drawn in mm, labelled in cm). Views from ABOVE: page-up = the edge that sticks out past the
desk, page-right = the edge all positions are measured from. Fixes the cleat screws: they go DOWN through the base board."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.font_manager import FontProperties
from PIL import Image
import numpy as np, re

RED, BLUE, GREY, WOOD, INK = "#b03a2e", "#1f5fbf", "#555555", "#e9cfa6", "#1d1a16"
NOTO = "/usr/share/fonts/truetype/noto/NotoNaskhArabic-"
from matplotlib import font_manager as _fm
for _w in ("Regular", "Bold"): _fm.fontManager.addfont(NOTO + _w + ".ttf")
def fp(size, bold=False): return FontProperties(family=["Noto Naskh Arabic", "DejaVu Sans"], weight="bold" if bold else "normal", size=size)
AR = re.compile(r"[؀-ۿ]")
def ar(s): return s          # matplotlib >= 3.11 shapes Arabic and orders right-to-left text itself
def T(ax, x, y, s, size=9, bold=False, c=INK, **kw):
    if AR.search(s): return ax.text(x, y, ar(s), fontproperties=fp(size, bold), color=c, **kw)
    return ax.text(x, y, s, fontsize=size, fontweight="bold" if bold else "normal", color=c, **kw)
def cm(mm): return f"{mm / 10:g}"

def dim(ax, p0, p1, txt, side=0.0, fs=9.5, c=RED, rot=None):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color=c, lw=1, shrinkA=0, shrinkB=0))
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2; vert = abs(p1[0] - p0[0]) < 1e-6
    T(ax, mx + (side if vert else 0), my + (0 if vert else side), txt, size=fs, c=c, ha="center", va="center",
      rotation=(90 if vert else 0) if rot is None else rot, bbox=dict(fc="white", ec="none", pad=0.6))
def ext(ax, x0, y0, x1, y1): ax.plot([x0, x1], [y0, y1], color=RED, lw=0.5, ls=(0, (2, 2)))
def board(ax, w, h, title):
    ax.add_patch(Rectangle((0, 0), w, h, fc=WOOD, ec="#7a5a2e", lw=1.6))
    ax.set_title(ar(title), fontproperties=fp(13, True), loc="right", color=INK)
    ax.set_aspect("equal"); ax.axis("off")
def hole(ax, x, y, c="black", r=2.6):
    ax.add_patch(Circle((x, y), r, fc="white", ec=c, lw=1.3)); ax.plot([x - 4.5, x + 4.5], [y, y], color=c, lw=0.6); ax.plot([x, x], [y - 4.5, y + 4.5], color=c, lw=0.6)

fig = plt.figure(figsize=(16.5, 11.7))
fig.text(0.985, 0.978, ar("ستاند المكتب لتوربين بلتن الصغير — لوحة تقطيع الخشب"), fontproperties=fp(20, True), ha="right", va="center", color=INK)
fig.text(0.985, 0.948, ar("كل المقاسات بالسنتيمتر   •   سمك كل القطع 1.8 سم   •   الرسومات منظور من فوق"), fontproperties=fp(13), ha="right", va="center", color=RED)
fig.text(0.985, 0.922, ar("في كل الرسومات: فوق = الحرف الأمامي اللي بيطلع برّه حافة المكتب   •   يمين = الجنب اللي القياسات بتتاخد منه"),
         fontproperties=fp(11), ha="right", va="center", color=GREY)

# ------------------------------------------------------------------ 1 BASE BOARD (right half)
ax = fig.add_axes([0.545, 0.285, 0.45, 0.60]); board(ax, 300, 300, "1 - لوح القاعدة   عدد 1   30 × 30 سم")
hx0, hx1, hy0, hy1 = 300 - 185, 300 - 150, 300 - 88, 300 - 48
ax.add_patch(Rectangle((hx0, hy0), hx1 - hx0, hy1 - hy0, fc="white", ec="black", lw=1.4, hatch="xx"))
T(ax, (hx0 + hx1) / 2, (hy0 + hy1) / 2 - 12, "فتحة نافذة", size=8, bold=True, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.3))
dim(ax, (hx0, hy1 + 8), (hx1, hy1 + 8), "3.5", side=6); dim(ax, (hx1 + 8, hy0), (hx1 + 8, hy1), "4", side=7)
ext(ax, hx1, hy1, hx1, 330); ext(ax, 300, 300, 300, 330); dim(ax, (hx1, 326), (300, 326), "15 من اليمين", side=7)
ext(ax, hx1, hy1, 318, hy1); dim(ax, (312, hy1), (312, 300), "4.8", side=8)
hc, vc = (hx0 + hx1) / 2, (hy0 + hy1) / 2                               # centre of the string hole
ax.plot([hc - 7, hc + 7], [vc, vc], color=RED, lw=1.1); ax.plot([hc, hc], [vc - 7, vc + 7], color=RED, lw=1.1)
ext(ax, hc, vc + 7, hc, 349); ext(ax, 300, 330, 300, 349); dim(ax, (hc, 345), (300, 345), "16.75 من اليمين لمركز الفتحة", side=7)
ext(ax, hc + 7, vc, 336, vc); ext(ax, 300, 300, 336, 300); dim(ax, (330, vc), (330, 300), "6.8 للمركز", side=8)
for a, b in ((72, 90), (187, 205)):                                  # side boards: where they stand
    ax.add_patch(Rectangle((300 - b, 300 - 95), 18, 87, fc="none", ec=GREY, lw=1.3, ls="--"))
    for yy in (300 - 25, 300 - 75): hole(ax, 300 - (a + b) / 2, yy)
    T(ax, 300 - (a + b) / 2, 300 - 50, "لوح جانبي", size=7, c=GREY, ha="center", va="center", rotation=90, bbox=dict(fc=WOOD, ec="none", pad=0.2))
for x in (300 - 90, 300 - 205, 300 - 187): ext(ax, x, 300 - 95, x, 120)
ext(ax, 300, 0, 300, 120)
dim(ax, (300 - 90, 160), (300, 160), "9", side=7); dim(ax, (300 - 205, 145), (300 - 187, 145), "1.8", side=7)
dim(ax, (300 - 187, 128), (300, 128), "18.7", side=7)
ext(ax, 300 - 205, 300 - 95, -20, 300 - 95); ext(ax, 300 - 205, 300 - 8, -20, 300 - 8)
dim(ax, (-14, 300 - 95), (-14, 300 - 8), "8.7", side=-8); dim(ax, (-14, 300 - 8), (-14, 300), "0.8", side=-8)
ax.add_patch(Rectangle((0, 300 - 120), 300, 18, fc="none", ec=BLUE, lw=1.4, ls=":"))     # cleat under the board
for d in (40, 150, 260): hole(ax, 300 - d, 300 - 111, c=BLUE)
T(ax, 205, 300 - 111, "مكان العارضة من تحت (قطعة 2)", size=8.5, c=BLUE, ha="center", va="center", bbox=dict(fc=WOOD, ec="none", pad=0.3))
dim(ax, (-34, 300 - 120), (-34, 300), "12 (وش العارضة)", side=-9, c=BLUE)
dim(ax, (0, -14), (300, -14), "30", side=-8); dim(ax, (-54, 0), (-54, 300), "30", side=-8)
T(ax, 150, 357, "الحرف الأمامي (بيطلع برّه حافة المكتب)", size=10, bold=True, ha="center", va="bottom")
T(ax, 150, -30, "الحرف الخلفي (على المكتب، الحوض بيتحط هنا)", size=10, bold=True, ha="center", va="top")
T(ax, 346, 150, "اليمين", size=10, bold=True, ha="center", va="center", rotation=-90)
ax.set_xlim(-76, 356); ax.set_ylim(-52, 378)

# ------------------------------------------------------------------ 2 CLEAT (top left)
ax = fig.add_axes([0.03, 0.815, 0.36, 0.085]); board(ax, 300, 30, "2 - العارضة (المصد)   عدد 1   30 × 3 سم")
T(ax, 150, 15, "سادة — المسامير بتنزل فيها من فوق القاعدة (الدواير الزرقا)", size=8.5, c=GREY, ha="center", va="center")
dim(ax, (0, -9), (300, -9), "30", side=-7); dim(ax, (309, 0), (309, 30), "3", side=8)
ax.set_xlim(-10, 330); ax.set_ylim(-22, 34)

# ------------------------------------------------------------------ 3 SIDE BOARD
ax = fig.add_axes([0.405, 0.40, 0.13, 0.40]); board(ax, 87, 121, "3 - لوح جانبي   عدد 2\n12.1 × 8.7 سم")
dim(ax, (0, -9), (87, -9), "8.7", side=-7); dim(ax, (-9, 0), (-9, 121), "12.1", side=-8)
T(ax, 43.5, 60, "سادة\n(من غير ثقوب)", size=9, c=GREY, ha="center", va="center")
T(ax, 43.5, 125, "فوق: اللوح العلوي", size=8, c=GREY, ha="center", va="bottom")
ax.set_xlim(-25, 95); ax.set_ylim(-25, 150)

# ------------------------------------------------------------------ 4 PLANK (left middle)
ax = fig.add_axes([0.01, 0.40, 0.385, 0.355]); board(ax, 133, 94, "4 - اللوح العلوي   عدد 1   13.3 × 9.4 سم")
px0, px1, py0, py1 = 133 - 103, 133 - 76, 20.5, 54
ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, fc="white", ec="black", lw=1.4, hatch="xx"))
T(ax, (px0 + px1) / 2, (py0 + py1) / 2, "فتحة\nنافذة", size=8, bold=True, ha="center", va="center", bbox=dict(fc="white", ec="none", pad=0.3))
dim(ax, (px0, py1 + 6), (px1, py1 + 6), "2.7", side=5); dim(ax, (px0 - 6, py0), (px0 - 6, py1), "3.35", side=-6)
ext(ax, px1, py0, px1, -14); ext(ax, 133, 0, 133, -14); dim(ax, (px1, -10), (133, -10), "7.6", side=-5)
ext(ax, px0, py0, -12, py0); dim(ax, (-8, 0), (-8, py0), "2.05", side=-6)
for x in (133 - 8, 133 - 127):
    for y in (10, 71): hole(ax, x, y, c=RED, r=2.2)
ext(ax, 133 - 8, 71, 133 - 8, 104); ext(ax, 133 - 127, 71, 133 - 127, 112); ext(ax, 133, 94, 133, 112)
dim(ax, (133 - 8, 100), (133, 100), "0.8", side=5); dim(ax, (133 - 127, 108), (133, 108), "12.7", side=5)
ext(ax, 133, 10, 145, 10); ext(ax, 133, 71, 153, 71)
dim(ax, (141, 0), (141, 10), "1", side=6); dim(ax, (149, 0), (149, 71), "7.1", side=6)
for x in (133 - 9, 133 - 124):
    for y in (32, 52): hole(ax, x, y)
dim(ax, (0, -22), (133, -22), "13.3", side=-5); dim(ax, (-20, 0), (-20, 94), "9.4", side=-6)
T(ax, 66.5, -31, "الحرف الخلفي (ناحية المكتب)", size=9, bold=True, ha="center", va="top")
T(ax, 66.5, 118, "الحرف الأمامي", size=9, bold=True, ha="center", va="bottom")
T(ax, 162, 47, "اليمين", size=9, bold=True, ha="center", va="center", rotation=-90)
ax.set_xlim(-50, 172); ax.set_ylim(-47, 132)

# ------------------------------------------------------------------ cut list (left, under the plank)
ax = fig.add_axes([0.02, 0.235, 0.51, 0.145]); ax.axis("off")
rows = [["المقاس (سم)", "العدد", "القطعة", "رقم"],
        ["30 × 30 × 1.8  +  فتحة 3.5 × 4", "1", "لوح القاعدة", "1"],
        ["30 × 3 × 1.8", "1", "العارضة (المصد)", "2"],
        ["12.1 × 8.7 × 1.8", "2", "لوح جانبي", "3"],
        ["13.3 × 9.4 × 1.8  +  فتحة 2.7 × 3.35", "1", "اللوح العلوي", "4"]]
t = ax.table(cellText=[[ar(c) if AR.search(c) else c for c in r] for r in rows], loc="upper right", cellLoc="right", colWidths=[0.52, 0.1, 0.28, 0.1])
t.auto_set_font_size(False); t.scale(1, 1.75)
for (i, j), cell in t.get_celld().items():
    cell.get_text().set_fontproperties(fp(11.5, bold=(i == 0))); cell.set_edgecolor("#b9ad9a")
    if i == 0: cell.set_facecolor("#e9e2d6")
    if j in (1, 3): cell.get_text().set_horizontalalignment("center")

# ------------------------------------------------------------------ notes (right, under the base board)
notes = [("الخشب: أبلكاش أو MDF أو موسكي، سمك 1.8 سم. لو السمك أقل: خلّي ارتفاع اللوح الجانبي + سمك اللوح العلوي = 13.9 سم.", INK),
         ("المسامير: 11 مسمار خشب قلاووظ 4 مم × 3 سم (راس مسلوبة) + غرا خشب على كل وصلة.", INK),
         ("○ أسود = ثقب 4.5 مم نافذ + تخويش لراس المسمار. في الحرف اللي المسمار داخل فيه: ثقب 2.5 مم علشان الخشب ميتشقش.", INK),
         ("○ أزرق (في القاعدة) = 3 مسامير من فوق في العارضة: 4 و15 و26 سم من اليمين، و11.1 سم من الحرف الأمامي.", BLUE),
         ("○ أحمر (في اللوح العلوي) = 4 ثقوب 2.5 مم للقطعة البلاستيك (ممكن تتعلّم من القطعة نفسها وقت التركيب).", RED),
         ("ترتيب التركيب:", INK),
         ("1- العارضة تحت القاعدة، وشّها على بعد 12 سم من الحرف الأمامي (الخط الأزرق المنقّط).", INK),
         ("2- الألواح الجانبية واقفة على الخطوط المتقطعة: مسمارين لكل لوح من تحت القاعدة", INK),
         ("     مكان المسامير: 8.1 و19.6 سم من اليمين، و2.5 و7.5 سم من الحرف الأمامي.", INK),
         ("3- اللوح العلوي فوق الألواح الجانبية: 4 مسامير، 0.9 سم من كل طرف، و3.2 و5.2 سم من حرفه الخلفي.", INK)]
y = 0.262
for s, c in notes:
    bold = s.startswith("ترتيب")
    fig.text(0.985, y, ar(s), fontproperties=fp(11, bold), ha="right", va="top", color=c); y -= 0.0245

# ------------------------------------------------------------------ pictures (bottom left)
def crop(p):
    im = Image.open(p).convert("RGB"); a = np.asarray(im); m = (a < 245).any(2); ys, xs = np.where(m)
    return im.crop((max(xs.min() - 15, 0), max(ys.min() - 15, 0), xs.max() + 15, ys.max() + 15))
for k, (p, cap) in enumerate((("/tmp/wood_exp.png", "مفكوك (اتجاه المسامير)"), ("/tmp/wood_asm.png", "بعد التجميع"))):
    axi = fig.add_axes([0.02 + k * 0.26, 0.01, 0.25, 0.205]); axi.imshow(np.asarray(crop(p))); axi.axis("off")
    axi.set_title(ar(cap), fontproperties=fp(11, True), color=INK)
fig.savefig("desk_stand_cut_sheet_AR_cm.png", dpi=170); fig.savefig("desk_stand_cut_sheet_AR_cm.pdf")
print("ok")
