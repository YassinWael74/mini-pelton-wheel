#!/usr/bin/env python3
"""Drawing sheet, platform version v8.2 (steel shaft, printed pins): rig schematic, wheel front view, section along the shaft, water path + post lug."""
import math, numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Rectangle, Circle, Polygon, Arc
import nf_pelton as P, pf_parts as F, pf_build as B, jet_path as JP, predict as PR

INK, DIM, JET, WATER = "#1f2937", "#2563eb", "#0ea5e9", "#bfdbfe"
COL = dict(cups="#93c5fd", disc="#c4b5fd", spool="#fcd34d", rod="#9ca3af", screw="#111827", pins="#111827", platform="#cbd5e1",
           post="#fdba74", pclip="#fca5a5", brg="#64748b")

def sec(m, origin, normal, to2d):
    s = m.section(plane_origin=origin, plane_normal=normal)
    return None if s is None else s.to_2D(to_2D=to2d)[0]
def fill(ax, p2, fc, z=2, lw=0.6):
    if p2 is None: return
    for poly in p2.polygons_full:
        xs, ys = poly.exterior.xy; ax.fill(xs, ys, fc=fc, ec=INK, lw=lw, zorder=z)
        for h in poly.interiors:
            hx, hy = h.xy; ax.fill(hx, hy, fc="white", ec=INK, lw=lw, zorder=z + 0.1)
def dim(ax, p0, p1, txt, off=(0, 0), rot=0, fs=8):
    ax.add_patch(FancyArrowPatch(p0, p1, arrowstyle="<->", mutation_scale=7, color=DIM, lw=0.8, zorder=8))
    m = (np.array(p0) + np.array(p1)) / 2 + off
    ax.text(*m, txt, color=DIM, fontsize=fs, ha="center", va="center", rotation=rot, bbox=dict(fc="white", ec="none", pad=0.4), zorder=9)
def note(ax, xy, xytext, txt, c=DIM, fs=8):
    ax.annotate(txt, xy=xy, xytext=xytext, fontsize=fs, color=c, arrowprops=dict(arrowstyle="-", color=c, lw=0.7), zorder=10)

parts, info = P.build_assembly(d_jet=PR.D_MM)
M = {k: P.to_tm(parts[k]) for k in ("cups", "disc", "spool", "rod", "pins")}
cad = B.all_cad(); L = {n: (pn, loc) for n, pn, loc in B.placements()}
for key, inst in (("platform", "platform"), ("post", "nozzle_post"), ("pclip", "post_clip"), ("brg1", "bearing_1"), ("brg2", "bearing_2"),
                  ("scr1", "m3_hub"), ("scr2", "m3_spool")):
    pn, loc = L[inst]; M[key] = B.cq_to_tm(cad[pn].moved(loc), tol=0.03, ang=0.2)
S = P.shaft_layout(); RP = P.RP; rt = F.TIP_R; N = P.N_CUPS
V_JET = PR.jet(PR.D_MM / 1000)[2]; xe, ye = F.X_EXIT, F.JET_Y_EXIT
jx = np.linspace(xe, 30, 90); jy = JP.y_at(jx, V_JET)                         # the real (falling) jet

fig = plt.figure(figsize=(19, 15), dpi=120)
gs = fig.add_gridspec(2, 2, width_ratios=[1.05, 1.0], height_ratios=[1, 0.95])
fig.suptitle(f"MEP 213s mini Pelton turbine: platform version v8.2 (3 mm jet at the BOTTOM of the wheel, {N} cups B {P.CUP_B:g} mm, "
             "8 mm steel shaft, one-piece nozzle post, brushless pump)", x=0.01, ha="left", fontsize=14, weight="bold")

# 1. schematic ------------------------------------------------------------------------------------------
ax = fig.add_subplot(gs[0, 0]); ax.set_xlim(0, 100); ax.set_ylim(0, 80); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("1  Rig (schematic, not to scale)", loc="left", fontsize=11)
ax.add_patch(Rectangle((3, 4), 40, 15.5, fc="white", ec=INK, lw=1.2)); ax.add_patch(Rectangle((3, 4), 40, 12.5, fc=WATER, ec="none"))
ax.plot([3, 43], [16.5, 16.5], color="#1e3a8a", lw=0.8)
ax.text(30, 10, "water tank", ha="center", fontsize=7, color="#1e3a8a")
ax.add_patch(Rectangle((6, 5), 9, 5, fc="#1f2328", ec=INK)); ax.text(10.5, 7.5, "AD20P", ha="center", va="center", fontsize=5.8, color="white")
ax.text(16, 5.6, "brushless pump on the\ntank bottom (IP68)", fontsize=5.8)
ax.plot([10, 10, 12.4, 12.4], [10, 14, 16.5, 19.8], color="#3b6e8f", lw=2.8); ax.text(4.2, 13.6, "10 mm hose", fontsize=6.3)
cx, cy, R = 33, 37, 12.5
ax.add_patch(Circle((cx, cy), R * 60 / rt, fc=COL["disc"], ec=INK, lw=0.8))
for k in range(N):
    a = math.radians(-90 + 360 * k / N)
    ax.add_patch(Rectangle((cx + R * math.cos(a) - 0.9, cy + R * math.sin(a) - 0.9), 1.8, 1.8, fc=COL["cups"], ec=INK, lw=0.5))
# post: arm at y 32.6 -> down to the bend, leg to the right under the wheel, barb down
ax.add_patch(Rectangle((11.4, 22.4), 2.0, 11.6, fc=COL["post"], ec=INK, lw=0.8))
ax.add_patch(Rectangle((11.4, 22.4), 11.0, 2.0, fc=COL["post"], ec=INK, lw=0.8))
ax.add_patch(Rectangle((11.9, 19.8), 1.0, 2.6, fc=COL["post"], ec=INK, lw=0.6))
ax.annotate("", xy=(cx + 1.5, 23.6), xytext=(22.6, 23.4), arrowprops=dict(arrowstyle="-|>", color=JET, lw=1.8))
ax.text(0.8, 27.5, "one-piece nozzle post\n(hangs from the arm,\nfeeds the BOTTOM jet)", fontsize=6.6)
ax.add_patch(Arc((cx, cy), 2 * R - 6, 2 * R - 6, theta1=230, theta2=310, color=INK, lw=0.9))
ax.annotate("", xy=(cx + (R - 3) * math.cos(math.radians(318)), cy + (R - 3) * math.sin(math.radians(318))),
            xytext=(cx + (R - 3) * math.cos(math.radians(305)), cy + (R - 3) * math.sin(math.radians(305))), arrowprops=dict(arrowstyle="-|>", color=INK))
ax.text(cx, cy + R + 3, "wheel hangs in the air off the platform;\njet hits the BOTTOM, wheel turns anticlockwise", ha="center", fontsize=7)
dim(ax, (40.5, 16.5), (40.5, 23.4), "nozzle ≈ 4.6 cm\nabove the water", off=(5.8, 0), fs=6)
ax.add_patch(Rectangle((45, 31.5), 26, 2.2, fc=COL["platform"], ec=INK, lw=0.8))
ax.plot([12.4, 45], [32.6, 32.6], ls=(0, (4, 2)), color="#64748b", lw=1.2); ax.text(14.5, 30.2, "platform arm", fontsize=6.0, color="#475569")
ax.text(71.5, 31.8, "printed\nplatform", fontsize=6.3)
ax.add_patch(Rectangle((47, 33.7), 1.2, 14, fc=COL["platform"], ec=INK, lw=0.6)); ax.text(47.6, 49, "splash\nwall", ha="center", fontsize=6.2)
ax.plot([cx, 72], [cy, cy], color="#6b7280", lw=2)
for xb in (54, 66):
    ax.add_patch(Polygon([[xb - 3.5, 33.7], [xb + 3.5, 33.7], [xb + 2, cy - 1.5], [xb - 2, cy - 1.5]], fc=COL["platform"], ec=INK, lw=0.6))
    ax.add_patch(Circle((xb, cy), 2.2, fc=COL["brg"], ec=INK, lw=0.6))
ax.text(60, cy + 5, "snap-in 608 seats\n(part of the platform)", ha="center", fontsize=6.8)
ax.add_patch(Rectangle((58.6, cy - 1.6), 2.8, 3.2, fc=COL["spool"], ec=INK))
ax.add_patch(Rectangle((48, 29.3), 30, 2.2, fc="#d6b98c", ec=INK, lw=0.6))
for xl in (49, 75): ax.add_patch(Rectangle((xl, 4), 2, 25.3, fc="#d6b98c", ec=INK, lw=0.6))
ax.text(79, 20, "wooden frame\n(hole under spool;\nkeep it clear of the\narm's underside;\nlegs behind the tank)", fontsize=6.3)
ax.plot([60, 60], [cy - 1.6, 12], color=INK, lw=0.7)
ax.add_patch(Polygon([[57.5, 12], [62.5, 12], [61.8, 7], [58.2, 7]], fc="#e5e7eb", ec=INK)); ax.text(63.5, 8, "load m\n(cup + sand)", fontsize=6.8)
ax.plot([54, 90], [7.2, 7.2], ls=":", color="#6b7280", lw=0.7); ax.text(90.5, 6.7, "load starts here", fontsize=6.2)
for yl, t in ((12.5, "start line (70 cm up: run-up)"), (27, "finish line")):
    ax.plot([54, 90], [yl, yl], ls="--", color="#6b7280", lw=0.7); ax.text(90.5, yl - 0.5, t, fontsize=6.5)
dim(ax, (87, 12.5), (87, 27), "h = 0.8 m", off=(2.2, 0), rot=90, fs=6.5)
ax.text(1, 0.5, "Bought: AD20P-1230C pump + 12 V 1 A adapter, 10 mm hose, 2 × 608ZZ, 8 mm stainless rod (90 mm), 2 × M3x6 screws, "
        "tape, zip ties, super glue, string. Everything else, cup pins included, is printed.", fontsize=6.8)

# 2. front view ------------------------------------------------------------------------------------------
bx = fig.add_subplot(gs[0, 1]); zc = P.cup_params()["zc"]
T = lambda zz: np.array([[1, 0, 0, 0], [0, 1, 0, 0], [0, 0, 1, -zz], [0, 0, 0, 1]], float)
fill(bx, sec(M["cups"], [0, 0, zc], [0, 0, 1], T(zc)), COL["cups"], z=3)
fill(bx, sec(M["disc"], [0, 0, 1.0], [0, 0, 1], T(1.0)), COL["disc"], z=1)
bx.add_patch(Circle((0, 0), P.DISC_R, fc="#ede9fe", ec=INK, lw=0.8, zorder=0.5))
for (x, y) in P.pin_positions(): bx.add_patch(Circle((x, y), 0.9, fc=COL["pins"], ec=INK, lw=0.3, zorder=4))
bx.add_patch(Circle((0, 0), RP, fill=False, ls=(0, (8, 3, 2, 3)), lw=0.8, color="#6b7280", zorder=4))
fill(bx, sec(M["platform"], [0, 0, 0.0], [0, 0, 1], T(0.0)), COL["platform"], z=2)
fill(bx, sec(M["post"], [0, 0, 0.0], [0, 0, 1], T(0.0)), COL["post"], z=5)
fill(bx, sec(M["pclip"], [0, 0, 0.0], [0, 0, 1], T(0.0)), COL["pclip"], z=5)
m = jx < 12
bx.plot(jx[m], jy[m], color=JET, lw=2.4, zorder=6)
bx.add_patch(FancyArrowPatch((jx[m][-2], jy[m][-2]), (14, float(JP.y_at(14, V_JET))), arrowstyle="-|>", mutation_scale=13, color=JET, lw=2.4, zorder=6))
bx.plot(JP.ZONE, [-rt - 8, -rt - 8], color=JET, lw=4, alpha=0.35, zorder=4, solid_capstyle="butt")
bx.text(np.mean(JP.ZONE), -rt - 13, "impact zone: jet within ±1.5 mm of the pitch line", ha="center", fontsize=7, color="#0369a1")
bx.add_patch(Arc((0, 0), 2 * rt + 18, 2 * rt + 18, theta1=290, theta2=340, color=INK, lw=1, zorder=4))
bx.annotate("", xy=((rt + 9) * math.cos(math.radians(344)), (rt + 9) * math.sin(math.radians(344))),
            xytext=((rt + 9) * math.cos(math.radians(336)), (rt + 9) * math.sin(math.radians(336))), arrowprops=dict(arrowstyle="-|>", color=INK, lw=1))
bx.text(rt * 0.85, -rt * 0.98, "anticlockwise", fontsize=8)
dim(bx, (-rt, rt + 10), (rt, rt + 10), f"wheel Ø{2*rt:.0f}")
dim(bx, (-RP, 6), (RP, 6), f"PCD Ø{2*RP:.0f} (jet tangent at the bottom)", off=(0, 5))
note(bx, (F.XR, -50), (F.XR - 50, -20), "nozzle post: solid round post\nin the guide, hose on the barb\nat its foot")
note(bx, (F.X_EXIT - 4, F.JET_Y_EXIT + 3), (F.XR - 45, 40), f"{PR.D_MM:g} mm nozzle: printed {F.NOZZLE_PRINT_D:g},\ndrilled 2.5 / 3.0 / 3.5 (pump test picks)")
note(bx, (RP * math.cos(math.radians(140)), RP * math.sin(math.radians(140))), (-rt * 1.15, rt * 1.05),
     f"{N} cups @ {360/N:g}°: B {P.CUP_B:g} · T {P.CUP_T:g} mm · 169° turn", c=INK)
bx.set_aspect("equal"); bx.set_xlim(-rt * 1.75, rt * 1.25); bx.set_ylim(-rt * 1.45, rt * 1.3); bx.axis("off")
bx.set_title("2  Front view (from the bearing side), cut at the wheel's mid-plane (mm, to scale)", loc="left", fontsize=11)

# 3. section along the shaft --------------------------------------------------------------------------
cx3 = fig.add_subplot(gs[1, 0]); XC = 0.3
T3 = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, -XC], [0, 0, 0, 1]], float)
for k, c, z in (("platform", COL["platform"], 2), ("disc", COL["disc"], 3), ("cups", COL["cups"], 3), ("rod", COL["rod"], 5),
                ("spool", COL["spool"], 6), ("scr1", COL["screw"], 7), ("scr2", COL["screw"], 7), ("brg1", COL["brg"], 7), ("brg2", COL["brg"], 7)):
    fill(cx3, sec(M[k], [XC, 0, 0], [1, 0, 0], T3), c, z=z)
zw = (S["b1"][0] + S["b1"][1]) / 2
dim(cx3, (0, -45), (zw, -45), f"overhang {zw:.1f}", off=(0, -3.5), fs=7.5)
dim(cx3, (zw, -45), ((S["b2"][0] + S["b2"][1]) / 2, -45), f"bearings {S['b2'][0]-S['b1'][0]:.1f} apart", off=(0, -3.5), fs=7.5)
SL = P.spool_layout(); zc0 = SL["core"][0] + 4
dim(cx3, (zc0, 0), (zc0, P.SPOOL_R1), "r 6", off=(2.6, 0), fs=7)
dim(cx3, (S["end"] + 6, F.PLATE_TOP), (S["end"] + 6, 0), "30", off=(3, 0), fs=7)
note(cx3, (zc0 + 6, -5), (S["end"] + 2, 22), f"spool sleeve r 6, {SL['straight_core']:.0f} mm straight core:\nthe string winds in ONE layer;\nit drops through the plate slot")
note(cx3, (8, 0.0), (-46, 34), f"8 mm stainless rod, {P.ROD_L:g} mm (bought):\ncarries the wheel and the spool", c="#374151")
note(cx3, (P.HUB_SCREW_Z, 10.5), (-6, 48), "M3x6 lock screw in the hub", c="#b91c1c")
note(cx3, (SL["screw_z"], 10.5), (SL["screw_z"] + 6, 48), "M3x6 lock screw in the spool", c="#b91c1c")
note(cx3, (S["b1"][0] + 3, -9), (6, -62), "608 bearings snap into the platform's\nopen-top seats; Ø19 shoulders outside,\nthe spool's Ø10.5 ends hold the rod both ways")
cx3.add_patch(Rectangle((F.WALL_Z, F.PLATE_TOP), F.WALL_T, F.WALL_TOP - F.PLATE_TOP, fill=False, ls="--", ec="#64748b", lw=0.8, zorder=1))
note(cx3, (F.WALL_Z + 1, 70), (F.WALL_Z + 12, 88), f"splash wall (dashed: beyond this cut), {F.WALL_Z - P.cup_params()['zh']:.0f} mm from the cups")
cx3.set_aspect("equal"); cx3.set_xlim(-48, S["end"] + 30); cx3.set_ylim(-85, 100); cx3.axis("off")
cx3.set_title("3  Section along the shaft (mm, to scale)", loc="left", fontsize=11)

# 4. water path (cut at z = 0) and the anti-rotation lug (cut at x = post axis) ----------------------------
sub = gs[1, 1].subgridspec(1, 2, width_ratios=[1.45, 1.0], wspace=0.02)
dx = fig.add_subplot(sub[0, 0])
for k, c in (("platform", COL["platform"]), ("post", COL["post"]), ("pclip", COL["pclip"]), ("cups", COL["cups"])):
    fill(dx, sec(M[k], [0, 0, 0.0], [0, 0, 1], T(0.0)), c, z=3)
bc = (F.XR + F.POST_BEND_R, F.JET_Y_EXIT - F.POST_BEND_R)
dx.add_patch(FancyArrowPatch((F.XR, F.Y_BARB + 2), (F.XR, bc[1] - 1), arrowstyle="-|>", mutation_scale=12, color=JET, lw=1.6, zorder=6))
dx.add_patch(FancyArrowPatch((bc[0] + 2, F.JET_Y_EXIT), (F.X_EXIT - 8, F.JET_Y_EXIT), arrowstyle="-|>", mutation_scale=12, color=JET, lw=1.6, zorder=6))
dx.plot(jx[jx < -14], jy[jx < -14], color=JET, lw=2.2, zorder=6)
dx.plot([F.XR - 20, -14], [-RP, -RP], ls=":", color="#0369a1", lw=0.9, zorder=6)
dx.text(-15, -RP - 3.5, "pitch line y = -68", ha="right", fontsize=7, color="#0369a1")
note(dx, (F.XR - 3, F.Y_BARB + 6), (F.XR - 40, F.Y_BARB + 2), f"barb Ø11, bore {F.BARB_BORE:g}\n→ 4.5° diffuser → 8 mm", c=INK, fs=7)
note(dx, (bc[0] - 4, bc[1] + 8), (F.XR - 40, -60), f"bend R {F.POST_BEND_R:g} (R/d 1.5)", c=INK, fs=7)
note(dx, (F.X_EXIT - 4, F.JET_Y_EXIT + 3), (F.X_EXIT - 30, -45), f"25° cone, orifice printed {F.NOZZLE_PRINT_D:g}\nand drilled; land 3 mm", c=INK, fs=7)
note(dx, (F.FIN_X0 + 10, F.Y_BARB + 3), (F.FIN_X0 + 6, F.Y_BARB - 9), "5 mm fin + 45° saddle: print support\nthat stays (stiffens the leg)", c=INK, fs=7)
note(dx, (F.XR - 8, -20), (F.XR - 40, -28), "solid Ø17 post in the\n28 mm guide (0.15 mm gap)", c=INK, fs=7)
note(dx, (F.XR - 10, F.BOSS_TOP + 1), (F.XR - 40, 2), "2 mm post clip on the boss:\nthe post hangs on it", c=INK, fs=7)
dx.set_aspect("equal"); dx.set_xlim(F.XR - 45, -12); dx.set_ylim(F.Y_BARB - 16, 10); dx.axis("off")
dx.set_title("4  Water path, cut at z = 0 (mm)", loc="left", fontsize=11)

ex = fig.add_subplot(sub[0, 1])
T4 = np.array([[0, 0, 1, 0], [0, 1, 0, 0], [1, 0, 0, -F.XR], [0, 0, 0, 1]], float)
for k, c in (("platform", COL["platform"]), ("post", COL["post"]), ("pclip", COL["pclip"])):
    fill(ex, sec(M[k], [F.XR, 0, 0], [1, 0, 0], T4), c, z=3)
note(ex, (F.LUG_Z, F.PLATE_TOP - 3), (F.LUG_Z + 8, F.PLATE_TOP + 14), f"pin Ø{F.LUG_PIN_D:g} in a hole\ndrilled Ø{F.LUG_HOLE_D:g}:\nplay {math.degrees((F.LUG_HOLE_D-F.LUG_PIN_D)/2/F.LUG_Z):.2f}°", c=INK, fs=7)
note(ex, (F.LUG_Z - 6, F.SHOULDER_Y - 8), (F.LUG_Z + 4, -62), "lug: flat top stops the\npost going up; 45° underside\nprints without support", c=INK, fs=7)
note(ex, (F.TUBE_R + 0.3, -20), (F.LUG_Z - 4, -5), "post goes in\nFROM BELOW", c="#b91c1c", fs=7)
dim(ex, (0, F.SHOULDER_Y - 26), (F.LUG_Z, F.SHOULDER_Y - 26), f"{F.LUG_Z:g}", off=(0, -2.5), fs=7)
ex.set_aspect("equal"); ex.set_xlim(-14, F.LUG_END + 18); ex.set_ylim(F.Y_BARB - 16, 10); ex.axis("off")
ex.set_title("5  Lug + pin, cut at x = post axis", loc="left", fontsize=11)
plt.tight_layout(); plt.savefig("pf_drawing.png", facecolor="white"); print("ok")
