#!/usr/bin/env python3
"""Wood cutting sheet for the v8.3 desk stand (all pieces 18 mm thick). Views are from ABOVE; page-up = the overhang edge."""
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from PIL import Image
import numpy as np

RED, BLUE, GREY, WOOD = "#b03a2e", "#1f5fbf", "#555555", "#e9cfa6"

def dim(ax, p0, p1, txt, side=0.0, fs=9, c=RED, rot=None):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color=c, lw=1, shrinkA=0, shrinkB=0))
    mx, my = (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2
    vert = abs(p1[0] - p0[0]) < 1e-6
    ax.text(mx + (side if vert else 0), my + (0 if vert else side), txt, color=c, fontsize=fs, ha="center", va="center",
            rotation=(90 if vert else 0) if rot is None else rot, bbox=dict(fc="white", ec="none", pad=0.5))

def ext(ax, x0, y0, x1, y1):
    ax.plot([x0, x1], [y0, y1], color=RED, lw=0.5, ls=(0, (2, 2)))

def board(ax, w, h, title):
    ax.add_patch(Rectangle((0, 0), w, h, fc=WOOD, ec="#7a5a2e", lw=1.6))
    ax.set_title(title, fontsize=12, fontweight="bold", loc="left")
    ax.set_aspect("equal"); ax.axis("off")

def pilot(ax, x, y, label=None):
    ax.add_patch(Circle((x, y), 2.5, fc="white", ec="black", lw=1)); ax.plot([x - 4, x + 4], [y, y], "k", lw=0.5); ax.plot([x, x], [y - 4, y + 4], "k", lw=0.5)

fig = plt.figure(figsize=(16.5, 11.7))
fig.suptitle("MEP 213s mini Pelton: DESK STAND - WOOD CUTTING SHEET    (all pieces 18 mm thick, dimensions in mm)", fontsize=15, fontweight="bold", y=0.985)

# ------------------------------------------------------------------ 1 BASE BOARD (top view; up = overhang edge, right = post side)
ax = fig.add_axes([0.01, 0.33, 0.44, 0.61]); board(ax, 300, 300, "1  BASE BOARD  x1   300 x 300 x 18")
# string hole: 150..185 from the post-side (right) edge -> page x = 300-185 .. 300-150 ; 48..88 from the overhang (top) edge
hx0, hx1, hy0, hy1 = 300 - 185, 300 - 150, 300 - 88, 300 - 48
ax.add_patch(Rectangle((hx0, hy0), hx1 - hx0, hy1 - hy0, fc="white", ec="black", lw=1.4, hatch="xx"))
ax.text((hx0 + hx1) / 2, (hy0 + hy1) / 2, "CUT\nTHROUGH", ha="center", va="center", fontsize=8, fontweight="bold")
dim(ax, (hx0, hy1 + 8), (hx1, hy1 + 8), "35", side=6); dim(ax, (hx1 + 8, hy0), (hx1 + 8, hy1), "40", side=7)
ext(ax, hx1, hy1, hx1, 330); ext(ax, 300, 300, 300, 330); dim(ax, (hx1, 326), (300, 326), "150 from the post side", side=7)
ext(ax, hx1, hy1, 318, hy1); dim(ax, (312, hy1), (312, 300), "48", side=8)
# side boards (outline only: where they stand) 72..90 and 187..205 from the post side; 8..95 from the overhang edge
for a, b in ((72, 90), (187, 205)):
    ax.add_patch(Rectangle((300 - b, 300 - 95), 18, 87, fc="none", ec=GREY, lw=1.2, ls="--"))
    for yy in (300 - 25, 300 - 75): pilot(ax, 300 - (a + b) / 2, yy)
ax.text(300 - 81, 300 - 52, "side\nboard", ha="center", va="center", fontsize=7, color=GREY, rotation=90)
ax.text(300 - 196, 300 - 52, "side\nboard", ha="center", va="center", fontsize=7, color=GREY, rotation=90)
dim(ax, (300 - 90, 300 - 105), (300, 300 - 105), "90", side=-7)
dim(ax, (300 - 205, 300 - 120), (300 - 187, 300 - 120), "18", side=-7)
dim(ax, (300 - 187, 300 - 136), (300, 300 - 136), "187", side=-7)
dim(ax, (-14, 300 - 95), (-14, 300 - 8), "87", side=-8); dim(ax, (-14, 300 - 8), (-14, 300), "8", side=-8)
# cleat (underside): 102..120 from the overhang edge
ax.add_patch(Rectangle((0, 300 - 120), 300, 18, fc="none", ec=BLUE, lw=1.4, ls=":"))
ax.text(150, 300 - 111, "CLEAT under the board (piece 2)", ha="center", va="center", fontsize=8, color=BLUE)
dim(ax, (-30, 300 - 120), (-30, 300), "120 (cleat face)", side=-9, c=BLUE)
dim(ax, (0, -14), (300, -14), "300", side=-8); dim(ax, (-48, 0), (-48, 300), "300", side=-8)
ax.text(150, 307, "OVERHANG EDGE (sticks out past the desk)", ha="center", fontsize=9, fontweight="bold", va="bottom")
ax.text(150, -30, "DESK SIDE (tank sits here)", ha="center", fontsize=9, fontweight="bold", va="top")
ax.text(316, 150, "POST SIDE", rotation=-90, ha="center", va="center", fontsize=9, fontweight="bold")
ax.text(62, 24, "o = 2.5 mm pilot hole: screw up\ninto the side board from below", fontsize=8, va="bottom")
ax.set_xlim(-70, 345); ax.set_ylim(-48, 345)

# ------------------------------------------------------------------ 2 CLEAT
ax = fig.add_axes([0.47, 0.83, 0.33, 0.11]); board(ax, 300, 30, "2  CLEAT  x1   300 x 30 x 18")
for x in (40, 150, 260): pilot(ax, x, 15)
dim(ax, (0, -9), (300, -9), "300", side=-7); dim(ax, (309, 0), (309, 30), "30", side=8)
ax.set_xlim(-10, 330); ax.set_ylim(-22, 34)

# ------------------------------------------------------------------ 3 SIDE BOARDS
ax = fig.add_axes([0.47, 0.42, 0.14, 0.38]); board(ax, 87, 121, "3  SIDE BOARD  x2\n121 x 87 x 18")
dim(ax, (0, -9), (87, -9), "87", side=-7); dim(ax, (-9, 0), (-9, 121), "121", side=-8)
ax.text(43.5, 60, "plain\n(no holes)", ha="center", va="center", fontsize=8, color=GREY)
ax.text(43.5, 126, "top: plank sits here", ha="center", fontsize=7, color=GREY, va="bottom")
ax.set_xlim(-25, 95); ax.set_ylim(-25, 150)

# ------------------------------------------------------------------ 4 PLANK (top view; up = overhang side, right = post side)
ax = fig.add_axes([0.62, 0.42, 0.37, 0.38]); board(ax, 133, 94, "4  PLANK  x1   133 x 94 x 18")
# hole: 76..103 from the post end, 20.5..54 from the front (wheel-side) edge
px0, px1, py0, py1 = 133 - 103, 133 - 76, 20.5, 54
ax.add_patch(Rectangle((px0, py0), px1 - px0, py1 - py0, fc="white", ec="black", lw=1.4, hatch="xx"))
ax.text((px0 + px1) / 2, (py0 + py1) / 2, "CUT\nTHROUGH", ha="center", va="center", fontsize=7, fontweight="bold")
dim(ax, (px0, py1 + 6), (px1, py1 + 6), "27", side=5); dim(ax, (px0 - 6, py0), (px0 - 6, py1), "33.5", side=-6)
ext(ax, px1, py0, px1, -14); ext(ax, 133, 0, 133, -14); dim(ax, (px1, -10), (133, -10), "76", side=-5)
ext(ax, px0, py0, -12, py0); dim(ax, (-8, 0), (-8, py0), "20.5", side=-6)
# platform screw holes (x 8 and 127 from the post end; 10 and 71 from the front edge)
for x in (133 - 8, 133 - 127):
    for y in (10, 71): ax.add_patch(Circle((x, y), 2.25, fc="white", ec=RED, lw=1.2))
dim(ax, (133 - 8, 100), (133, 100), "8", side=5); dim(ax, (133 - 127, 108), (133, 108), "127", side=5)
dim(ax, (141, 0), (141, 10), "10", side=6); dim(ax, (149, 0), (149, 71), "71", side=6)
# plank-to-side-board screws (x 9 and 124 from the post end; 32 and 52 from the front edge)
for x in (133 - 9, 133 - 124):
    for y in (32, 52): pilot(ax, x, y)
dim(ax, (0, -22), (133, -22), "133", side=-5); dim(ax, (-20, 0), (-20, 94), "94", side=-6)
ax.text(66.5, -31, "FRONT EDGE (wheel side)", ha="center", fontsize=8, fontweight="bold", va="top")
ax.text(160, 47, "POST SIDE", rotation=-90, ha="center", va="center", fontsize=8, fontweight="bold")
ax.set_xlim(-50, 170); ax.set_ylim(-45, 125)

# ------------------------------------------------------------------ cut list + assembly notes + picture
ax = fig.add_axes([0.47, 0.03, 0.30, 0.36]); ax.axis("off")
rows = [["#", "Piece", "Qty", "Size (mm)"], ["1", "Base board", "1", "300 x 300 x 18 + hole 35 x 40"], ["2", "Cleat", "1", "300 x 30 x 18"],
        ["3", "Side board", "2", "121 x 87 x 18"], ["4", "Plank", "1", "133 x 94 x 18 + hole 27 x 33.5"]]
t = ax.table(cellText=rows, loc="upper left", cellLoc="left", colWidths=[0.07, 0.25, 0.09, 0.57]); t.auto_set_font_size(False); t.set_fontsize(9.5); t.scale(1, 1.6)
for j in range(4): t[0, j].set_facecolor("#e9e2d6")
ax.text(0, 0.53, "Wood: plywood, MDF or pine, 18 mm. Thinner? Keep\nside-board height + plank thickness = 139 mm.\n\n"
        "Plank: red o = the platform's 4 screw holes (mark them\nthrough the printed platform); black o = screws into\nthe side boards.\n\nAssembly order (wood screws 4 x 30, a little glue):\n"
        " 1. Cleat under the base board, its face 120 mm from\n    the overhang edge (dotted blue line).\n"
        " 2. Side boards on the dashed outlines, screwed\n    up from under the base board.\n"
        " 3. Plank on top of the side boards (black o).\n"
        " 4. Printed platform on the plank: 4 screws through\n    its holes go down into the side boards (red o).",
        fontsize=9, va="top", transform=ax.transAxes)
try:
    im = Image.open("/tmp/desk_iso.png").convert("RGB"); w, h = im.size; im = im.crop((int(w * 0.08), int(h * 0.12), int(w * 0.92), int(h * 0.92)))
    axi = fig.add_axes([0.77, 0.04, 0.22, 0.33]); axi.imshow(np.asarray(im)); axi.axis("off"); axi.set_title("assembled (tank front cut away)", fontsize=8)
except Exception as e: print("no picture", e)
fig.savefig("desk_stand_cut_sheet.png", dpi=150); print("ok")
