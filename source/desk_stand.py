#!/usr/bin/env python3
"""v8.3 desk rig: a wooden stand that puts the printed platform on a normal desk, plus a printed coin bucket for the load.

Assembly frame (same as everything else): shaft axis = z (bearing side +z), y up, wheel mid-plane z = 0.
The stand sits at the desk edge: the desk is on the -z side, its front edge at z = 0 (the cleat under the base board stops
against the desk's front face). The string drops past the edge to the floor, so the whole lift happens below the desk top.

Wood (any 18 mm plywood / MDF / pine; if your board is thinner, keep side-board height + plank thickness = 139 mm):
  base board   300 x 300 x 18   x -160..140, z -180..120, top at y = -175; string hole 35 x 40 (x -10..25, z 32..72)
  cleat        300 x 30 x 18    under the base board, z 0..18: its face (z = 0) butts against the desk's front face
  side boards  2 x (121 tall x 87 deep x 18)  x -88..-70 and 27..45, z 25..112
  plank        133 x 94 x 18    x -88..45, z 18..112, top at y = -36 (= platform plate bottom); hole 27 x 33.5 under the slot
Tank: any plastic box, inside >= 22 cm long (x), >= 9 cm wide (z), 8-11.5 cm tall; back wall against the side boards (z 25).
"""
import math, json, os
import numpy as np, trimesh
import nf_pelton as P
from manifold3d import Manifold

HERE = os.path.dirname(os.path.abspath(__file__))
T = 18.0
Y_PLATE_BOT = -36.0                       # platform plate bottom = plank top
PLANK = dict(x=(-88.0, 45.0), z=(18.0, 112.0), y=(Y_PLATE_BOT - T, Y_PLATE_BOT))
PLANK_HOLE = dict(x=(-12.0, 15.0), z=(38.5, 72.0))
CHEEK_Z = (25.0, 112.0)
CHEEKS_X = [(-88.0, -70.0), (27.0, 45.0)]
Y_BASE_TOP = -175.0                       # side boards 121 tall
CHEEK_H = PLANK["y"][0] - Y_BASE_TOP      # 121
BASE = dict(x=(-160.0, 140.0), z=(-180.0, 120.0), y=(Y_BASE_TOP - T, Y_BASE_TOP))
BASE_HOLE = dict(x=(-10.0, 25.0), z=(32.0, 72.0))
CLEAT = dict(x=BASE["x"], z=(0.0, T), y=(BASE["y"][0] - 30.0, BASE["y"][0]))
DESK_Y = BASE["y"][0]                     # desk top
TANK = dict(x=(-150.0, 110.0), z=(-130.0, 25.0), y=(Y_BASE_TOP, Y_BASE_TOP + 105.0), wall=2.0)
NOZZLE_Y, WATER_Y = -67.5, -113.5          # jet axis at the exit; water 46 mm under it
STRING_X, STRING_Z = 6.25, (43.0, 55.0)    # string leaves the core here; it walks ~0.5 mm per turn away from the boss

# ---------------------------------------------------------------- coin bucket (Egyptian 1 pound: 25.0-25.1 mm, 8.5 g)
# v8.3b LIGHT bucket: 1.2 mm (3-line) wall cut into a 45-degree diamond lattice (prints with no supports: every window edge
# is at 45 degrees), floor reduced to a 4 mm ledge the coins sit on. Coins can't fall out: windows are 8.5 mm across.
COIN_D, COIN_T, COIN_G = 25.1, 2.5, 8.5
B_ID, B_WALL = 26.4, 1.2                    # 0.65 mm radial clearance around a coin; 3-line wall
B_FLOOR, LEDGE_ID = 1.0, 18.4               # 1 mm floor (5 layers of 0.2), open in the middle: coins rest on a 4 mm ledge
B_N = 20                                    # holds 20 coins (the wheel nearly stalls at ~18)
B_DEPTH = B_N * COIN_T + 1.0                # 51 mm inside
TOP_BAND = 2.4                              # solid ring at the rim
N_WIN, STRUT = 8, 1.6                       # 8 diamond windows per row, 1.6 mm struts (4 lines measured across the strut)
EDGE = 1.5                                  # solid band above the floor

def build_bucket():
    ro, ri = B_ID / 2 + B_WALL, B_ID / 2
    H = B_FLOOR + B_DEPTH
    body = P.cyl_z(ro, 0, H, seg=128) - P.cyl_z(ri, B_FLOOR, H + 1, seg=128) - P.cyl_z(LEDGE_ID / 2, -1, B_FLOOR + 1, seg=96)
    rm = (ro + ri) / 2; pitch = 2 * math.pi * rm / N_WIN
    d = pitch - STRUT * math.sqrt(2)                       # window diagonal (horizontal = vertical)
    a = d / math.sqrt(2)                                   # side of the square before the 45-degree turn
    z_lo, z_hi = B_FLOOR + EDGE + d / 2, H - TOP_BAND - d / 2
    cutters = []; row = 0; z = z_lo
    while z <= z_hi + 1e-6:
        for k in range(N_WIN):
            th = (k + 0.5 * (row % 2)) * 360.0 / N_WIN
            c = Manifold.cube([a, 4 * B_WALL, a], center=True).rotate([0, 45, 0]).translate([0, rm, z]).rotate([0, 0, th])
            cutters.append(c)
        row += 1; z += pitch / 2
    body = body - P.union(cutters)
    return P.union([body, build_bail(H)]), H

# v8.3c: one handle (bail) over the top with ONE eye on the bucket's axis, so a single string ties on and the bucket hangs
# straight. Coins still go in from the top: slide each one flat under the handle (the window between the legs is 27.6 mm,
# the coin 25.1). Every member is >= 2.6 mm (6 lines of a 0.4 nozzle) x 4.0 mm; the roof is 45 degrees and the eye is a
# diamond, so it prints upright with the bucket, no supports.
BAIL_L, BAIL_W, BAIL_T = 8.0, 2.6, 4.0        # leg height above the rim, member width, thickness (across the handle)
BAIL_RI = 13.8                                 # legs' inner face: 0.6 mm out from the bore, still on the wall (13.2..14.4)
BAIL_RO = BAIL_RI + BAIL_W                     # 16.4: legs stick 2.0 mm out past the wall, carried by a 45-degree wedge
EYE_D, EYE_BLOCK_HW, EYE_ABOVE = 3.0, 3.5, 4.5 # diamond eye (corner to corner), half-width of the eye block, solid above it
BAIL_TH = 90.0 - 360.0 / N_WIN / 2             # handle plane over two opposite lattice struts (where the old ears were)
BAIL_TOP = BAIL_L + BAIL_RO + EYE_ABOVE        # 28.9 mm above the rim
EYE_Z_ABOVE_RIM = BAIL_L + BAIL_RO + 1.0       # eye centre, 25.4 mm above the rim

def build_bail(H):
    from manifold3d import CrossSection
    L, ri, ro, s2 = BAIL_L, BAIL_RI, BAIL_RO, BAIL_W * math.sqrt(2)
    arch = [(-ro, H), (-ri, H), (-ri, H + L + ro - s2 - ri), (0.0, H + L + ro - s2), (ri, H + L + ro - s2 - ri), (ri, H),
            (ro, H), (ro, H + L), (0.0, H + L + ro), (-ro, H + L)]
    yc = H + L + ro                                 # outer apex
    block = [(-EYE_BLOCK_HW, yc - 7.0), (EYE_BLOCK_HW, yc - 7.0), (EYE_BLOCK_HW, yc + EYE_ABOVE), (-EYE_BLOCK_HW, yc + EYE_ABOVE)]
    e, ez = EYE_D / 2, H + EYE_Z_ABOVE_RIM
    eye = [(0.0, ez - e), (e, ez), (0.0, ez + e), (-e, ez)]
    wedges = [[(sg * (ri + 0.4), H - 2.2), (sg * ro, H), (sg * (ri + 0.4), H)] for sg in (1, -1)]   # under the outer 2 mm of each leg
    ccw = lambda p: p if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(p, p[1:] + p[:1])) > 0 else p[::-1]
    cs = CrossSection([ccw(arch)]) + CrossSection([ccw(block)])
    for w in wedges: cs = cs + CrossSection([ccw(w)])
    cs = cs - CrossSection([ccw(eye)])
    m = Manifold.extrude(cs, BAIL_T).translate([0, 0, -BAIL_T / 2])          # (X, Y, Z) = (along handle, up, across)
    m = m.transform([[0, 0, 1, 0], [1, 0, 0, 0], [0, 1, 0, 0]])                # -> x = across, y = along handle, z = up
    return m.rotate([0, 0, BAIL_TH - 90])

def stand_boxes():
    """trimesh boxes (assembly frame) for the wood, tank, water, desk and floor, plus hole cut-outs."""
    def bx(x, y, z): return trimesh.creation.box(bounds=[[x[0], y[0], z[0]], [x[1], y[1], z[1]]])
    base = bx(BASE["x"], BASE["y"], BASE["z"]).difference(bx(BASE_HOLE["x"], (BASE["y"][0] - 1, BASE["y"][1] + 1), BASE_HOLE["z"]))
    plank = bx(PLANK["x"], PLANK["y"], PLANK["z"]).difference(bx(PLANK_HOLE["x"], (PLANK["y"][0] - 1, PLANK["y"][1] + 1), PLANK_HOLE["z"]))
    cheeks = [bx(cx, (Y_BASE_TOP, PLANK["y"][0]), CHEEK_Z) for cx in CHEEKS_X]
    cleat = bx(CLEAT["x"], CLEAT["y"], CLEAT["z"])
    w = TANK["wall"]
    outer = bx(TANK["x"], TANK["y"], TANK["z"]); inner = bx((TANK["x"][0] + w, TANK["x"][1] - w), (TANK["y"][0] + w, TANK["y"][1] + 1), (TANK["z"][0] + w, TANK["z"][1] - w))
    tank = outer.difference(inner)
    water = bx((TANK["x"][0] + w, TANK["x"][1] - w), (TANK["y"][0] + w, WATER_Y), (TANK["z"][0] + w, TANK["z"][1] - w))
    desk = bx((-260, 240), (DESK_Y - 30, DESK_Y), (-420, 0))
    return dict(base=base, plank=plank, cheeks=cheeks, cleat=cleat, tank=tank, water=water, desk=desk)

def clearances():
    """Check the stand against the real assembly (platform, post, wheel incl. cups, spool) and the string/bucket path."""
    import pf_parts as F
    import pf_build as B
    out = {}
    S = stand_boxes()
    M, info = P.build_assembly()
    rotor = P.to_tm(P.union([M["cups"], M["disc"], M["spool"], M["rod"], M["pins"]]))
    post = B.cq_to_tm(F.build_nozzle_post(), tol=0.05, ang=0.25)
    plat = B.cq_to_tm(F.build_platform(), tol=0.05, ang=0.25)
    rr = float(np.max(np.linalg.norm(rotor.vertices[:, :2], axis=1)))           # swept radius of the rotor
    # swept rotor envelope: max radius in 0.5 mm z-bins
    zv = rotor.vertices[:, 2]; rv = np.linalg.norm(rotor.vertices[:, :2], axis=1)
    bins = np.floor(zv / 0.5).astype(int); env = {}
    for k, r_ in zip(bins, rv): env[k] = max(env.get(k, 0.0), r_)
    def gap_to_box(bmin, bmax):
        corners = [(x, y) for x in (bmin[0], bmax[0]) for y in (bmin[1], bmax[1])]
        dmin = math.hypot(np.clip(0, bmin[0], bmax[0]), np.clip(0, bmin[1], bmax[1])); dmax = max(math.hypot(*c) for c in corners)
        g = 1e9
        for k, r_ in env.items():
            z0, z1 = k * 0.5, k * 0.5 + 0.5
            dz = max(bmin[2] - z1, z0 - bmax[2], 0.0)
            dr = dmin - r_ if r_ < dmin else (r_ - dmax if r_ > dmax else 0.0)
            g = min(g, math.hypot(dz, dr))
        return g
    for n, m in (("plank", S["plank"]), ("cheek_L", S["cheeks"][0]), ("cheek_R", S["cheeks"][1]), ("tank_back_wall", None), ("base", S["base"])):
        if m is None:
            bmin = np.array([TANK["x"][0], TANK["y"][0], TANK["z"][1] - TANK["wall"]]); bmax = np.array([TANK["x"][1], TANK["y"][1], TANK["z"][1]])
        else: bmin, bmax = m.bounds
        out[f"rotor_sweep_to_{n}_mm"] = round(gap_to_box(bmin, bmax), 1)
    for n, m in (("plank", S["plank"]), ("cheek_L", S["cheeks"][0]), ("cheek_R", S["cheeks"][1]), ("tank", S["tank"])):
        out[f"post_overlap_{n}_mm3"] = round(float(post.intersection(m).volume), 3)
    out["platform_overlap_wood_mm3"] = round(float(sum(plat.intersection(m).volume for m in [S["plank"]] + S["cheeks"])), 3)
    out["platform_on_plank_gap_mm"] = round(float(plat.bounds[0, 1] - PLANK["y"][1]), 2)
    out["lowest_cup_tip_y"] = round(float(-rr), 1); out["water_y"] = WATER_Y; out["tank_rim_y"] = TANK["y"][1]
    out["post_barb_bottom_y"] = round(float(post.bounds[0, 1]), 1)
    out["barb_above_water_mm"] = round(float(post.bounds[0, 1] - WATER_Y), 1)
    out["water_depth_mm"] = round(WATER_Y - (TANK["y"][0] + TANK["wall"]), 1)
    out["tank_rim_under_plank_mm"] = round(PLANK["y"][0] - TANK["y"][1], 1)
    ro = B_ID / 2 + B_WALL
    out["bucket_to_desk_face_mm"] = round(STRING_Z[0] - ro - 0.0, 1)
    out["bucket_to_cleat_z_mm"] = round(STRING_Z[0] - ro - CLEAT["z"][1], 1)
    out["string_to_base_hole_edges_mm"] = round(min(STRING_X - BASE_HOLE["x"][0], BASE_HOLE["x"][1] - STRING_X, STRING_Z[0] - BASE_HOLE["z"][0], BASE_HOLE["z"][1] - STRING_Z[1]), 1)
    out["string_to_plank_hole_edges_mm"] = round(min(STRING_X - PLANK_HOLE["x"][0], PLANK_HOLE["x"][1] - STRING_X, STRING_Z[0] - PLANK_HOLE["z"][0], PLANK_HOLE["z"][1] - STRING_Z[1]), 1)
    out["mount_screws_land_on_cheeks"] = all(any(cx[0] <= x <= cx[1] for cx in CHEEKS_X) and CHEEK_Z[0] <= z <= CHEEK_Z[1] for x, z in F.MOUNT_HOLES)
    out["spool_axis_above_desk_mm"] = round(0 - DESK_Y, 1)
    return out

if __name__ == "__main__":
    b, H = build_bucket()
    P.export(b, os.path.join(HERE, "stl", "coin_bucket.stl"))
    tm = P.to_tm(b); vol = tm.volume / 1000
    print(json.dumps(dict(bucket_height_mm=round(H + BAIL_TOP, 1), eye_above_rim_mm=round(EYE_Z_ABOVE_RIM, 1), bucket_od_mm=round(B_ID + 2 * B_WALL, 2), bucket_volume_cm3=round(vol, 2),
                          bucket_mass_g_PETG=round(vol * 1.27, 1), watertight=tm.is_watertight, bodies=len(tm.split())), indent=1))
    print(json.dumps(clearances(), indent=1))
