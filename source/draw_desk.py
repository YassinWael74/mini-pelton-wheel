#!/usr/bin/env python3
"""Drawing + 3D render of the v8.3 desk stand (desk_stand.py) with the real platform, post, wheel and the coin bucket."""
import math, numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
import nf_pelton as P, pf_parts as F, pf_build as B
import desk_stand as D
from render_vtk import render

M, info = P.build_assembly()
rotor = P.to_tm(P.union([M["cups"], M["disc"], M["spool"], M["rod"], M["pins"]]))
post = B.cq_to_tm(F.build_nozzle_post(), tol=0.05, ang=0.25)
plat = B.cq_to_tm(F.build_platform(), tol=0.05, ang=0.25)
S = D.stand_boxes()
bk, H = D.build_bucket(); bucket = P.to_tm(bk)
TOP_GAP = 60.0                                      # bucket at the top of its travel: ears 60 mm under the desk top (overrun room)
y_bk = D.DESK_Y - TOP_GAP - (H + D.BAIL_TOP)        # string ties to the handle's eye
bucket_at = bucket.copy(); bucket_at.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, [1, 0, 0]))   # z-up -> y-up
bucket_at.apply_translation([D.STRING_X, y_bk - bucket_at.bounds[0, 1], D.STRING_Z[0]])
pump = trimesh.creation.box(bounds=[[-119, D.TANK["y"][0] + 2, -20], [-77, D.TANK["y"][0] + 38, 20]])
pump_out = trimesh.creation.cylinder(radius=4.3, segment=[[-98, D.TANK["y"][0] + 38, 0], [-98, D.TANK["y"][0] + 52, 0]])
hose = trimesh.creation.cylinder(radius=6.5, segment=[[-98, D.TANK["y"][0] + 42, 0], [-98, post.bounds[0, 1] + 11, 0]])
string = trimesh.creation.cylinder(radius=0.6, segment=[[D.STRING_X, 0, D.STRING_Z[0]], [D.STRING_X, y_bk + H + D.EYE_Z_ABOVE_RIM, D.STRING_Z[0]]])

WOOD, WOOD2 = (0.85, 0.7, 0.5), (0.78, 0.6, 0.4)
# ---------------------------------------------------------------- 3D renders
tank_open = S["tank"].difference(trimesh.creation.box(bounds=[[-200, -400, -200], [200, 200, -100]]))   # front wall cut away for the picture
scene = [(plat, (0.72, 0.76, 0.82)), (post, (0.98, 0.6, 0.3)), (rotor, (0.4, 0.62, 0.95)), (S["plank"], WOOD), (S["base"], WOOD2), (S["cleat"], WOOD2),
         (S["cheeks"][0], WOOD), (S["cheeks"][1], WOOD), (tank_open, (0.85, 0.9, 0.95)), (S["water"], (0.45, 0.68, 0.95)), (S["desk"], (0.55, 0.55, 0.58)),
         (pump, (0.18, 0.2, 0.24)), (pump_out, (0.18, 0.2, 0.24)), (hose, (0.9, 0.9, 0.85)), (string, (0.1, 0.1, 0.1)), (bucket_at, (0.95, 0.75, 0.2))]
import os
if not os.path.exists("/tmp/desk_iso.png"): render(scene, "/tmp/desk_iso.png", (-0.75, 0.55, -1.0), up=(0, 1, 0), size=(1500, 1150), zoom=1.15, text="Desk stand: front-left view (tank front wall cut away)")
if not os.path.exists("/tmp/desk_back.png"): render(scene, "/tmp/desk_back.png", (1.0, 0.45, 0.9), up=(0, 1, 0), size=(1500, 1150), zoom=1.15, text="From behind: string drops past the desk edge")
if not os.path.exists("/tmp/bucket.png"): render([(bucket, (0.95, 0.75, 0.2))], "/tmp/bucket.png", (0.9, -1.1, 0.7), up=(0, 0, 1), size=(900, 900), zoom=1.0, text="coin_bucket.stl (print upright)")

# ---------------------------------------------------------------- 2D views
def sil(ax, m, ix, iy, fc, ec=None, z=1, alpha=1.0):
    v = m.vertices[:, [ix, iy]]; tri = v[m.faces]
    ax.add_collection(PolyCollection(tri, facecolors=fc, edgecolors=fc, linewidths=0.2, zorder=z, alpha=alpha))
def dim(ax, p0, p1, txt, off=(0, 0), fs=9, c="#b03a2e"):
    ax.annotate("", xy=p1, xytext=p0, arrowprops=dict(arrowstyle="<->", color=c, lw=1))
    ax.text((p0[0] + p1[0]) / 2 + off[0], (p0[1] + p1[1]) / 2 + off[1], txt, color=c, fontsize=fs, ha="center", va="center",
            bbox=dict(fc="white", ec="none", pad=0.6))

fig = plt.figure(figsize=(17, 11.5))
fig.suptitle("MEP 213s mini Pelton - v8.3 DESK STAND (wood) + coin bucket.  All dimensions in mm.", fontsize=14, fontweight="bold")
# side view: z horizontal (desk to the left), y up
ax = fig.add_axes([0.03, 0.08, 0.47, 0.84]); ax.set_title("Side view (looking along the wheel's plane; desk on the left)", fontsize=11)
for m, c, zo in ((S["desk"], "#9a9aa0", 0), (S["base"], "#c79a66", 2), (S["cleat"], "#b8895a", 2), (S["plank"], "#d9b07f", 2), (S["cheeks"][0], "#d9b07f", 2),
                 (S["tank"], "#c9d6e3", 3), (S["water"], "#78a8e6", 3), (plat, "#b9c0ca", 4), (post, "#f39c50", 5), (rotor, "#6f9be8", 6),
                 (pump, "#30343c", 4), (hose, "#ddd8c8", 4), (string, "#111111", 7), (bucket_at, "#f0bd38", 7)):
    sil(ax, m, 2, 1, c, z=zo)
ax.axhline(D.DESK_Y, color="#555", lw=0.6, ls=":"); ax.text(-330, D.DESK_Y + 4, "desk top", fontsize=9, color="#444")
ax.plot([0, 0], [D.DESK_Y - 30, D.DESK_Y - 330], color="#555", lw=0.8, ls="--"); ax.text(4, D.DESK_Y - 320, "desk front face", fontsize=8, rotation=90, color="#444")
dim(ax, (-180, D.DESK_Y - 45), (120, D.DESK_Y - 45), "base board 300", off=(0, -9))
dim(ax, (0, D.DESK_Y - 62), (120, D.DESK_Y - 62), "120 overhang", off=(80, 0))
dim(ax, (D.CHEEK_Z[0], D.Y_BASE_TOP), (D.CHEEK_Z[0], D.PLANK["y"][0]), "121", off=(-12, 0))
dim(ax, (D.CHEEK_Z[0], -120), (D.CHEEK_Z[1], -120), "side board 87", off=(0, 8))
dim(ax, (D.PLANK["z"][0], -36 + 50), (D.PLANK["z"][1], -36 + 50), "plank 94", off=(0, 8))
dim(ax, (-150, D.NOZZLE_Y), (-150, D.WATER_Y), "46", off=(-12, 0), c="#1f5fbf")
ax.text(-175, D.WATER_Y + 3, "water line", fontsize=8, color="#1f5fbf")
dim(ax, (-200, D.Y_BASE_TOP), (-200, 0), "193 desk -> shaft", off=(-22, 0), c="#555")
ax.annotate("cleat: push the board until\nthis touches the desk's front face", xy=(9, D.DESK_Y - 18), xytext=(60, D.DESK_Y - 150), fontsize=9,
            arrowprops=dict(arrowstyle="->", color="#333"))
ax.annotate("tank back wall touches\nthe side boards", xy=(D.TANK["z"][1], -100), xytext=(-150, 30), fontsize=9, arrowprops=dict(arrowstyle="->", color="#333"))
ax.annotate("string drops past the edge\n(43-55 mm behind the wheel)", xy=(D.STRING_Z[0], -230), xytext=(80, -150), fontsize=9, arrowprops=dict(arrowstyle="->", color="#333"))
ax.annotate("coin bucket at the TOP of its travel\n(>= 6 cm under the board: overrun)", xy=(D.STRING_Z[0] + 10, y_bk + 40), xytext=(75, y_bk - 40), fontsize=9,
            arrowprops=dict(arrowstyle="->", color="#333"))
ax.set_aspect("equal"); ax.set_xlim(-340, 230); ax.set_ylim(D.DESK_Y - 340, 130); ax.set_xlabel("z (mm)"); ax.grid(alpha=0.15)

# front view: x horizontal, y up (seen from the wheel side, desk behind)
ax2 = fig.add_axes([0.52, 0.47, 0.46, 0.45]); ax2.set_title("Front view (from the desk side, wheel in front)", fontsize=11)
for m, c, zo in ((S["base"], "#c79a66", 1), (S["cheeks"][0], "#d9b07f", 2), (S["cheeks"][1], "#d9b07f", 2), (S["plank"], "#d9b07f", 2), (plat, "#b9c0ca", 3),
                 (S["tank"], "#c9d6e3", 4), (S["water"], "#78a8e6", 4), (pump, "#30343c", 5), (hose, "#ddd8c8", 5), (post, "#f39c50", 6), (rotor, "#6f9be8", 6)):
    sil(ax2, m, 0, 1, c, z=zo, alpha=0.95 if m is not S["tank"] else 0.6)
dim(ax2, (-160, D.DESK_Y - 8), (140, D.DESK_Y - 8), "base board 300", off=(120, 0))
dim(ax2, (-88, -20), (45, -20), "plank 133", off=(0, 0))

dim(ax2, (-70, D.DESK_Y - 26), (27, D.DESK_Y - 26), "97 between side boards", off=(0, -8))
ax2.text(-20, -160, "tank: inside >= 220 long, 8-11.5 cm tall", ha="center", fontsize=9, color="#1f5fbf", zorder=9, bbox=dict(fc="white", ec="none", pad=0.6))
ax2.annotate("pump right under the post\n(hose ~5 cm)", xy=(-98, D.TANK["y"][0] + 20), xytext=(-260, -40), fontsize=9, arrowprops=dict(arrowstyle="->", color="#333"))
ax2.set_aspect("equal"); ax2.set_xlim(-280, 200); ax2.set_ylim(D.DESK_Y - 40, 100); ax2.grid(alpha=0.15); ax2.set_xlabel("x (mm)")

# cut list + test settings
ax3 = fig.add_axes([0.52, 0.03, 0.46, 0.40]); ax3.axis("off")
rows = [["Part", "Qty", "Size (mm)", "Notes"],
        ["Base board", "1", "300 x 300 x 18", "string hole 35 x 40: centre 7 right of the shaft, 52 behind the wheel"],
        ["Cleat", "1", "300 x 30 x 18", "under the base board; its face 120 from the overhanging edge"],
        ["Side boards", "2", "121 x 87 x 18", "97 apart (inside faces); front face 25 behind the wheel plane"],
        ["Plank", "1", "133 x 94 x 18", "hole 27 x 33.5 under the platform's string slot"],
        ["Screws", "~12", "4 x 30 wood", "4 through the platform holes into the side boards"],
        ["Tank", "1", "inside >= 220 x 90", "8-11.5 cm tall; back wall against the side boards"],
        ["Coin bucket", "1", "OD 28.8, 58 tall", "prints upright, 3.5 g lattice cage; holds 20 x 1-pound coins"]]
t = ax3.table(cellText=rows, loc="upper left", cellLoc="left", colWidths=[0.16, 0.06, 0.2, 0.58]); t.auto_set_font_size(False); t.set_fontsize(8.5); t.scale(1, 1.45)
for j in range(4): t[0, j].set_facecolor("#e9e2d6")
ax3.text(0, 0.18, "Wood thinner than 18 mm: keep side-board height + plank thickness = 139 mm (sets the wheel above the water).\n"
         "Test on a 72-76 cm desk: start line 25 cm above the resting bucket, finish 30 cm higher (lift h = 0.30 m).\n"
         "Best load ~11-12 coins (bucket 3.5 g + 8.5 g per bimetal 1-pound coin): ~1.8-2.0 s, ~0.16 W.",
         fontsize=9.5, va="top", transform=ax3.transAxes)
fig.savefig("desk_stand_drawing.png", dpi=130)

from PIL import Image
a, b, c = (Image.open(p).convert("RGB") for p in ("/tmp/desk_iso.png", "/tmp/desk_back.png", "/tmp/bucket.png"))
W = 2400; h1 = int(a.height * (W / 2) / a.width)
sheet = Image.new("RGB", (W, h1), "white"); sheet.paste(a.resize((W // 2, h1)), (0, 0)); sheet.paste(b.resize((W // 2, h1)), (W // 2, 0))
cw = 520; sheet.paste(c.resize((cw, cw)), (W - cw - 10, h1 - cw - 10))
sheet.save("desk_stand_preview.png"); print("ok", sheet.size)
