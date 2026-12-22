#!/usr/bin/env python3
"""
MEP 213s mini water turbine (Pelton wheel), v8: the ROTOR parts and shared geometry.

Rig: brushless pump -> 10 mm hose -> nozzle post -> 3 mm jet at the BOTTOM of the wheel (moving +x, wheel turns
anticlockwise seen from the bearing side) -> 8 mm steel shaft in two 608 bearings -> spool r = 6 mm -> lifts the load.

Parts made here (no supports, exported in print orientation):
  wheel_disc.stl        Ø120 ribbed disc + hub (bore for the 8 mm steel rod, one M3 x 6 screw locks it)   (disc down)
  pelton_cup.stl  x20   slides onto the disc rim, locked by a printed pin (v8.2); the pin hole is 0.8 mm off-centre
                        so a cup put on backwards cannot be pinned                                         (back down)
  spool.stl             sleeve between the bearings on the steel rod: spool core r = 6 mm, the steps that locate the
                        rod against both inner races, an M3 x 6 lock screw and the string hole                (upright)
  cup_pins_x24.stl      24 printed pins (v8.2), lying flat: 1.85 mm with flats, 3.6 mm head, glue on the tail
  aim_gauge.stl         clips on the disc like a cup: the jet must pass its slot (r = 68 +-1.5 mm, +-0.3 mm sideways)
Bought: 8 mm stainless linear rod cut to 90 mm, 2 x M3 x 6 screws (they cut their own thread in the printed pilots).
Legacy builders kept for the archived v3 fountain rig only (NOT printed): build_block, build_nozzle, build_holder,
build_shaft (printed shaft), build_clip (its snap clip).
Cup count, reach and size are MODEL-OPTIMISED with jet_capture.py (not yet measured). Units mm. Run: python3 nf_pelton.py
"""
import math, os, json
import numpy as np, trimesh
from manifold3d import Manifold, CrossSection, OpType

# =============================================================================
# PARAMETERS
# =============================================================================
N_CUPS, RP, REACH = 20, 68.0, 1.10          # v8: 3 mm jet. 20 cups (model flat for 16-24, empirical rule z >= 17), cup tip 2.27 d beyond the pitch circle
JET_MAX = 4.0                                 # largest jet the cups take (test nozzles 2.5-4 mm; 3 mm supplied)
ROTATION = "ccw"                              # v8: jet at the BOTTOM moving +x -> wheel turns counter-clockwise seen from +z (bearing side)
CUP_B, CUP_T, DEFLECTION, RIDGE, WALL = 12.0, 3.6, 169.0, 0.3, 2.0   # v8, 3 mm jet: B = 4 d, T = 1.2 d; splitter tip 0.3 mm; every wall 2.0 mm (5 lines of 0.4)
NOTCH_W, NOTCH_D, CORNER_R = 4.6, 2.0, 2.0    # notch 1.5 d (takes up to a 3.5 mm jet)
# disc + cup clip
DISC_R, DISC_T = 60.0, 3.2
RIB_W, RIB_H, RIB_R_OUT = 2.4, 3.0, 45.0
TAB_L, TAB_JAW, SLOT_CLEAR = 10.0, 2.5, 0.2
TAB_BACK = 1.4                                 # cup body and tab 1.4 mm thicker behind the bowl, so the pin hole has 2.5 mm walls
PIN_D, PIN_R = 2.0, 55.0                      # v8: pin hole 2.0 mm (drill it), radius; the pin is 1.75 mm filament
PIN_OFFSET = 0.8                               # v8.1: pin 0.8 mm off the tab centre -> a reversed cup's hole misses by 1.6 mm (can't be pinned)
PIN_T = (CUP_T + WALL + TAB_BACK) / 2 + PIN_OFFSET
PIN_SHANK, PIN_HEAD_D, PIN_HEAD_T = 1.75, 3.0, 0.8   # 1.75 mm filament pin; ends melted into small heads
# v8.2: PRINTED cup pin (PETG), printed lying flat so its lines run along the pin and the shear cuts across them.
# Round 1.85 mm with flats top and bottom (1.6 mm = 10 layers of 0.16): the round sides are printed in XY (accurate),
# the flats keep it free of overhangs. Head (3.6 mm, flat-bottomed) on the front face; the tail sticks out 1.5 mm past
# the far jaw for one drop of glue (or a melted head), and narrows to 1.3 mm over its last 0.8 mm (in plan, so the
# taper adds no overhang) so it finds the hole.
PPIN_D, PPIN_H = 1.85, 1.60
PPIN_HEAD_D, PPIN_HEAD_T = 3.6, 1.0
PPIN_TAIL, PPIN_TIP, PPIN_TIP_D = 1.5, 0.8, 1.3
PPIN_GAP = 0.02                                  # model only: head face 0.02 mm off the jaw (they touch in reality)
N_PINS_PRINT = 24                                # 20 cups + 1 for the aim gauge + 3 spares
# hub / shaft / key (DIN 6885 2x2 for Ø8: shaft keyway 1.2 deep; key rib built into the hub)
SHAFT_D, HUB_CLEAR = 8.0, 0.2
KW_W, KW_T1 = 2.1, 1.2                        # shaft keyway width, depth
RIB_KEY_W, RIB_KEY_H = 1.9, 1.0               # key rib inside the hub bore
HUB_D, HUB_L = 18.0, 22.0                     # hub boss on the bearing side of the disc
SPACER_D, SPACER_L = 10.5, 2.0                # presses the inner race only (608 shaft abutment max 10.5 mm, NSK)
# snap clip (replaces the end screw)
GROOVE_D, GROOVE_W = 6.6, 2.1                 # v8: 2.0 mm clip (was 1.2) for handling strength
CLIP_T, CLIP_OD, CLIP_ID, CLIP_GAP = 2.0, 13.0, 6.4, 5.8      # ~1.2 % strain to snap on
# spool (TA: r ~ 5 mm) + bearings
SPOOL_R, SPOOL_L, SPOOL_FLANGE_D, SPOOL_FLANGE_T = 5.0, 31.0, 22.0, 2.0   # legacy printed shaft (build_shaft); also sets the bearing positions
# v8.1 steel shaft: 8 mm stainless linear rod (h6) through both 608s; the hub and the spool lock on with one M3 x 6 each
ROD_D, ROD_L = 8.0, 90.0                      # cut 90 mm (+-2 is fine)
BORE_D = 8.15                                 # printed bores on the rod (print ~8.0-8.05: snug slide)
M3_PILOT = 2.6                                # M3 x 6 cuts its own thread in PETG (prints ~2.45)
SPOOL_R1 = 6.0                                # v8.1 spool core r 6 (r_eff 6.25 with 0.5 mm string): 1.9 mm wall over the rod
SPOOL_BOSS_D = 18.0                           # near flange + lock-screw boss; far flange the same diameter
HUB_SCREW_Z = DISC_T / 2 + 6.0                # hub lock screw height above the disc (clear of the ribs, before the wall slot)
STEP_D, STEP_L = 10.5, 3.0                    # <= 10.5 so it never rubs the bearing shields
STRING_HOLE = 1.5
BRG_OD, BRG_W, BRG_FIT, SHOULDER_D, SHOULDER_W = 22.0, 7.0, 0.1, 19.0, 2.0
BLOCK_RING_D, SHAFT_H, FOOT_W = 30.0, 30.0, 48.0
ZIP_W, ZIP_L = 2.8, 5.5                       # zip-tie slots (for 2.5 x 100+ mm ties)
FOOT_EXT = 5.0                                # foot runs 5 mm further toward the spool (14 mm deep)
# nozzle
NOZZLES = [6.0, 6.5, 7.0, 8.0]                # legacy v3 barb nozzles (build_nozzle); the platform rig uses pf_parts heads
BARB_OD, BARB_SHANK, BARB_LEN, NOZ_BORE = 13.5, 12.0, 14.0, 9.0
NOZ_BODY_D, NOZ_BODY_L, CONE_INCLUDED = 18.0, 22.0, 25.0
HOLDER_H, HOLDER_WALL, HOLDER_OPEN_DEG, HOLDER_GRIP = 12.0, 3.2, 120.0, 0.2   # ID = body - grip
HOLDER_ARM_W, HOLDER_PLATE_Z, HOLDER_PLATE_T = 10.0, 23.0, 4.0                # plate face 23 mm beside the wheel plane
BED = (180.0, 180.0, 180.0)
SEG, SEG_ELL = 128, 96
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")

# =============================================================================
ADD = OpType.Add
def box(x0, x1, y0, y1, z0, z1): return Manifold.cube([x1 - x0, y1 - y0, z1 - z0]).translate([x0, y0, z0])
def cyl_z(r, z0, z1, x=0.0, y=0.0, seg=SEG): return Manifold.cylinder(z1 - z0, r, r, seg).translate([x, y, z0])
def cyl_y(r, y0, y1, x=0.0, z=0.0, seg=SEG): return Manifold.cylinder(y1 - y0, r, r, seg).rotate([-90, 0, 0]).translate([x, y0, z])
def cyl_x(r, x0, x1, y=0.0, z=0.0, seg=SEG): return Manifold.cylinder(x1 - x0, r, r, seg).rotate([0, 90, 0]).translate([x0, y, z])
def union(ms): return Manifold.batch_boolean(ms, ADD)
def ellipsoid(rx, ry, rz, c): return Manifold.sphere(1.0, SEG_ELL).scale([rx, ry, rz]).translate(c)
def to_tm(m):
    g = m.to_mesh(); return trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts), process=True)
def on_bed(m):
    b = m.bounding_box(); return m.translate([-(b[0] + b[3]) / 2, -(b[1] + b[4]) / 2, -b[2]])

# =============================================================================
# CUP (local: x radial, y tangential, z axial; disc mid-plane z = 0). Opening at y = 0 faces -y.
# =============================================================================
def cup_params():
    beta = math.radians(180 - DEFLECTION)
    r_in = RP - (JET_MAX / 2 + 1.0); r_out = REACH * RP + NOTCH_D; L = r_out - r_in
    K = (CUP_B / 4) / (CUP_T * math.tan(beta)); ct = 1 / (K - 1); th = math.acos(ct)
    a = CUP_T / (1 - ct); b = (CUP_B / 4) / math.sin(th); c = (L / 2) / math.sin(th)
    return dict(r_in=r_in, r_out=r_out, L=L, Rc=(r_in + r_out) / 2, a=a, b=b, c=c, t0=-a * ct,
                zc=CUP_B / 4 + RIDGE / 2, zh=CUP_B / 2 + RIDGE / 2 + WALL, theta=math.degrees(th))

def build_cup():
    p = cup_params(); Rc, a, b, c, t0, zc, zh = p["Rc"], p["a"], p["b"], p["c"], p["t0"], p["zc"], p["zh"]
    back = CUP_T + WALL + TAB_BACK; x0, x1 = p["r_in"] - WALL, p["r_out"] + WALL        # v8: 3.4 mm behind the bowl, flush with the tab (prints flat)
    cs = CrossSection.square([x1 - x0 - 2 * CORNER_R, 2 * zh - 2 * CORNER_R]).translate([x0 + CORNER_R, -zh + CORNER_R]) \
         .offset(CORNER_R, 0, circular_segments=48)
    block = Manifold.extrude(cs, back).rotate([90, 0, 0]).translate([0, back, 0])
    cavity = (ellipsoid(c, a, b, [Rc, t0, zc]) + ellipsoid(c, a, b, [Rc, t0, -zc])) ^ box(Rc - 60, Rc + 60, -0.5, 60, -60, 60)
    notch = box(p["r_out"] - NOTCH_D, x1 + 2, -1, back + 2, -NOTCH_W / 2, NOTCH_W / 2)
    jaw = DISC_T / 2 + SLOT_CLEAR / 2 + TAB_JAW
    tab = box(DISC_R - TAB_L, x0 + 1.0, 0, back, -jaw, jaw)
    slot = box(DISC_R - TAB_L - 1, DISC_R + 1, -1, back + 1, -(DISC_T + SLOT_CLEAR) / 2, (DISC_T + SLOT_CLEAR) / 2) \
           ^ cyl_z(DISC_R + 0.15, -5, 5, seg=720)                 # seat is an arc concentric with the disc rim
    pin = cyl_z(PIN_D / 2, -jaw - 1, jaw + 1, PIN_R, PIN_T, 32)
    return (block + tab) - cavity - notch - slot - pin, p

def build_aim_gauge(d_jet=3.0):
    jaw = DISC_T / 2 + SLOT_CLEAR / 2 + TAB_JAW
    plate = box(DISC_R - TAB_L, RP + 14, 0, 3.0, -16, 16)
    tab = box(DISC_R - TAB_L, DISC_R + 2, 0, 10.0, -jaw, jaw)
    slot = box(DISC_R - TAB_L - 1, DISC_R + 1, -1, 11, -(DISC_T + SLOT_CLEAR) / 2, (DISC_T + SLOT_CLEAR) / 2) ^ cyl_z(DISC_R + 0.15, -5, 5, seg=720)
    hr = d_jet / 2 + 0.3                                                    # v8: slot passes the jet only if its centre is within
    hole = union([cyl_y(hr, -1, 4, RP - 1.5, 0.0, 64), cyl_y(hr, -1, 4, RP + 1.5, 0.0, 64), box(RP - 1.5, RP + 1.5, -1, 4, -hr, hr)])   # +-1.5 mm radially, +-0.3 mm sideways
    pin = cyl_z(PIN_D / 2, -jaw - 1, jaw + 1, PIN_R, PIN_T, 32)
    g = (plate + tab) - slot - hole - pin
    return g if ROTATION == "ccw" else g.mirror([0, 1, 0])                # same hand as the mounted cups

# =============================================================================
# WHEEL DISC with built-in keyed hub (disc mid-plane z = 0; hub on +z, toward the bearings)
# =============================================================================
def pin_positions():
    """Pin hole centres in the wheel frame. ccw: cups as built (local +y -> +e_t); cw: mirrored cups."""
    pts, sgn = [], (1 if ROTATION == "ccw" else -1)
    for k in range(N_CUPS):
        a = 2 * math.pi * k / N_CUPS
        er = np.array([math.cos(a), math.sin(a)]); et = np.array([-math.sin(a), math.cos(a)])
        pts.append(PIN_R * er + sgn * PIN_T * et)
    return pts

def build_disc():
    z0 = -DISC_T / 2
    disc = cyl_z(DISC_R, z0, DISC_T / 2)
    hub = cyl_z(HUB_D / 2, z0, DISC_T / 2 + HUB_L)
    spacer = cyl_z(SPACER_D / 2, DISC_T / 2 + HUB_L - 0.5, DISC_T / 2 + HUB_L + SPACER_L)
    ribs = [box(HUB_D / 2 - 1, RIB_R_OUT, -RIB_W / 2, RIB_W / 2, DISC_T / 2 - 0.5, DISC_T / 2 + RIB_H)
            .rotate([0, 0, 15 + 30 * k]) for k in range(12)]
    rim = cyl_z(RIB_R_OUT + 1.2, DISC_T / 2 - 0.5, DISC_T / 2 + RIB_H) - cyl_z(RIB_R_OUT - 1.2, 0, 50)   # stiff ring
    d = union([disc, hub, spacer, rim] + ribs)
    bore = cyl_z(BORE_D / 2, -50, 50)                                            # v8.1: on the 8 mm steel rod
    pins = [cyl_z(PIN_D / 2, -10, 10, x, y, 32) for (x, y) in pin_positions()]
    screw = cyl_x(M3_PILOT / 2, 0.0, HUB_D / 2 + 1, z=HUB_SCREW_Z, seg=24)           # radial M3 x 6 lock screw (+x)
    return d - union([bore, screw] + pins)

# =============================================================================
# SHAFT with spool (axis z; wheel end at -z). Keyway at +y under the hub; snap-clip groove at the end.
# =============================================================================
def shaft_layout():
    disc_front = -DISC_T / 2
    g = (disc_front - GROOVE_W, disc_front)              # clip groove right against the disc face
    front = g[0] - 2.0
    hub_end = DISC_T / 2 + HUB_L + SPACER_L
    b1 = (hub_end, hub_end + BRG_W)
    sh1 = (b1[0] - SHOULDER_W, b1[0])
    cone1 = (SPOOL_FLANGE_D - STEP_D) / 2
    s1 = (b1[1], b1[1] + 0.75 + cone1); f1 = (s1[1], s1[1] + SPOOL_FLANGE_T)
    core = (f1[1], f1[1] + SPOOL_L); f2 = (core[1], core[1] + SPOOL_FLANGE_T)
    s2 = (f2[1], f2[1] + STEP_L); b2 = (s2[1], s2[1] + BRG_W); sh2 = (b2[1], b2[1] + SHOULDER_W)
    return dict(front=front, groove=g, hub_end=hub_end, b1=b1, sh1=sh1, s1=s1, f1=f1, core=core, f2=f2,
                s2=s2, b2=b2, sh2=sh2, end=b2[1] + 1.0, straight_core=SPOOL_L - (SPOOL_FLANGE_D / 2 - SPOOL_R))

def build_shaft():
    S = shaft_layout()
    rf, rs, rc = SPOOL_FLANGE_D / 2, STEP_D / 2, SPOOL_R
    c1 = Manifold.cylinder(rf - rs, rs, rf, SEG).translate([0, 0, S["f1"][0] - (rf - rs)])
    c2 = Manifold.cylinder(rf - rc, rc, rf, SEG).translate([0, 0, S["f2"][0] - (rf - rc)])
    sh = union([cyl_z(SHAFT_D / 2, S["front"], S["end"]), cyl_z(rs, *S["s1"]), c1, cyl_z(rf, *S["f1"]),
                cyl_z(rc, S["core"][0] - 0.1, S["core"][1] + 0.1), c2, cyl_z(rf, *S["f2"]), cyl_z(rs, *S["s2"])])
    groove = cyl_z(5, *S["groove"]) - cyl_z(GROOVE_D / 2, S["groove"][0] - 1, S["groove"][1] + 1)
    kw = box(SHAFT_D / 2 - KW_T1, SHAFT_D / 2 + 1, -KW_W / 2, KW_W / 2, S["front"] - 1, S["hub_end"] + 0.5).rotate([0, 0, 90])
    string = cyl_x(STRING_HOLE / 2, -10, 10, z=S["core"][0] + 2.5, seg=24)
    return sh - groove - kw - string, S

def spool_layout():
    """z-stations of the v8.1 spool sleeve between the inner races (bearing positions from shaft_layout)."""
    S = shaft_layout(); z0, z1 = S["b1"][1] + 0.1, S["b2"][0] - 0.1
    rb, rs = SPOOL_BOSS_D / 2, STEP_D / 2
    a = z0 + 1.0; b = a + (rb - rs); c = b + 5.0                     # step, 45-degree cone, near boss (lock screw)
    f = z1 - 1.0 - (rb - rs) - 1.0                                   # far flange top
    e = f - (rb - SPOOL_R1)                                          # far flange 45-degree underside starts
    return dict(z0=z0, z1=z1, step=a, cone=b, boss=c, core=(c, e), far=f, screw_z=(b + c) / 2, straight_core=e - c)

def build_spool():
    """v8.1 spool sleeve (axis z, printed upright near end down). Ends at Ø10.5 press on the inner races only."""
    L = spool_layout(); rb, rs, rc = SPOOL_BOSS_D / 2, STEP_D / 2, SPOOL_R1
    prof = [(BORE_D / 2, L["z0"]), (rs, L["z0"]), (rs, L["step"]), (rb, L["cone"]), (rb, L["boss"]), (rc, L["boss"]),
            (rc, L["core"][1]), (rb, L["far"]), (rb, L["far"] + 1.0), (rs, L["far"] + 1.0 + (rb - rs)), (rs, L["z1"]),
            (BORE_D / 2, L["z1"])]
    sl = Manifold.revolve(CrossSection([prof]), SEG)          # revolve the (r, z) profile about the z axis
    screw = cyl_x(M3_PILOT / 2, 0.0, rb + 1, z=L["screw_z"], seg=24)                 # radial M3 pilot (+x)
    string = cyl_z(0.8, L["z0"] - 1, L["boss"] + 1, 0.0, (rc + rb) / 2, 24)        # Ø1.6 string hole through the near boss (+y)
    return sl - screw - string, L

def build_rod():
    S = shaft_layout(); z0 = -DISC_T / 2
    return cyl_z(ROD_D / 2, z0, z0 + ROD_L), (z0, z0 + ROD_L)

def build_clip():
    ring = cyl_z(CLIP_OD / 2, 0, CLIP_T) - cyl_z(CLIP_ID / 2, -1, CLIP_T + 1)
    gap = box(-CLIP_GAP / 2, CLIP_GAP / 2, 0, 20, -1, CLIP_T + 1)
    ear = box(-2.5, 2.5, -CLIP_OD / 2 - 3, -CLIP_OD / 2 + 1, 0, CLIP_T)            # pull tab
    return (ring - gap) + ear

# =============================================================================
# ONE-PIECE BEARING BLOCK (608). Shoulder on the outer face, seat open toward the spool.
# Local frame: shaft along z, block occupies z in [0, SHOULDER_W + BRG_W], shoulder at z in [0, SHOULDER_W].
# =============================================================================
def build_block():
    h = SHOULDER_W + BRG_W
    ring = cyl_z(BLOCK_RING_D / 2, 0, h)
    web = box(-BLOCK_RING_D / 2 + 3, BLOCK_RING_D / 2 - 3, -SHAFT_H, 0, 0, h)
    foot = box(-FOOT_W / 2, FOOT_W / 2, -SHAFT_H, -SHAFT_H + 10, 0, h + FOOT_EXT)
    m = union([ring, web, foot])
    cuts = [cyl_z((BRG_OD + BRG_FIT) / 2, SHOULDER_W, h + 1), cyl_z(SHOULDER_D / 2, -1, h + 1)]
    for x in (-FOOT_W / 2 + 5, FOOT_W / 2 - 5 - ZIP_W):                             # zip-tie slots
        cuts.append(box(x, x + ZIP_W, -SHAFT_H - 1, -SHAFT_H + 11, (h + FOOT_EXT - ZIP_L) / 2, (h + FOOT_EXT + ZIP_L) / 2))
    return m - union(cuts)

# =============================================================================
# NOZZLE + snap-in holder
# =============================================================================
def build_nozzle(d):
    rb, rs, rB = BARB_OD / 2, BARB_SHANK / 2, NOZ_BORE / 2
    half = math.radians(CONE_INCLUDED / 2)
    u0 = BARB_LEN + 1.0; u_end = u0 + (NOZ_BODY_D / 2 - rs) + NOZ_BODY_L; tip_r = d / 2 + 2.0
    outer = [(rs - 0.2, 0.0), (rb, BARB_LEN / 3 - 0.01), (rs, BARB_LEN / 3), (rb, 2 * BARB_LEN / 3 - 0.01),
             (rs, 2 * BARB_LEN / 3), (rb, BARB_LEN - 0.01), (rs, BARB_LEN), (rs, u0),
             (NOZ_BODY_D / 2, u0 + (NOZ_BODY_D / 2 - rs)), (NOZ_BODY_D / 2, u_end - 6.0), (tip_r, u_end)]
    uc = u_end - d - (rB - d / 2) / math.tan(half)
    inner = [(d / 2, u_end), (d / 2, u_end - d), (rB, uc), (rB, 0.0)]
    noz = Manifold.revolve(CrossSection([outer + inner]), SEG)
    bb = noz.bounding_box()
    if (bb[5] - bb[2]) < (bb[3] - bb[0]): noz = noz.rotate([90, 0, 0])
    return on_bed(noz)

def build_holder():
    """Snap-in C-clip for the nozzle on a side arm. Profile is drawn in (X = -z_asm, Y = y_asm - RP) and extruded
    along the jet axis, so it prints flat with the clip axis vertical. The arm reaches past the cups (|z| > 17.3) to a
    plate that is zip-tied / glued to a wooden post beside the wheel - nothing sits under the jet, inside the wheel sweep."""
    ri = (NOZ_BODY_D - HOLDER_GRIP) / 2; ro = ri + HOLDER_WALL
    ring = cyl_z(ro, 0, HOLDER_H) - cyl_z(ri, -1, HOLDER_H + 1)
    half = math.radians(HOLDER_OPEN_DEG / 2)
    opening = Manifold.extrude(CrossSection([[(0, 0), (40 * math.sin(half), 40 * math.cos(half)),
                                              (-40 * math.sin(half), 40 * math.cos(half))]]), HOLDER_H + 2).translate([0, 0, -1])
    z0, z1 = HOLDER_PLATE_Z, HOLDER_PLATE_Z + HOLDER_PLATE_T
    arm = box(-z0 - 0.5, -ri - 1.0, -HOLDER_ARM_W / 2, HOLDER_ARM_W / 2, 0, HOLDER_H)
    plate = box(-z1, -z0, -18, 16, 0, HOLDER_H)
    m = union([ring - opening, arm, plate]) - cyl_z(ri, -1, HOLDER_H + 1)
    for y in (-15.5, 10.5):                                                      # zip-tie slots through the plate
        m = m - box(-z1 - 1, -z0 + 1, y, y + ZIP_W, (HOLDER_H - ZIP_L) / 2, (HOLDER_H + ZIP_L) / 2)
    return m

# =============================================================================
# ASSEMBLY (wheel plane z = 0, shaft along +z, bearing side +z; v8 jet at the BOTTOM moving +x -> anticlockwise from +z)
# =============================================================================
def build_assembly(d_jet=6.5):
    cup, p = build_cup()
    cup_m = cup if ROTATION == "ccw" else cup.mirror([0, 1, 0])
    cups = union([cup_m.rotate([0, 0, 360.0 * k / N_CUPS]) for k in range(N_CUPS)])
    disc = build_disc()
    S = shaft_layout(); spool, SL = build_spool(); rod, rz = build_rod()
    blk = build_block()
    b1 = blk.translate([0, 0, S["sh1"][0]])                                   # shoulder on the wheel side
    b2 = blk.mirror([0, 0, 1]).translate([0, 0, S["sh2"][1]])                 # shoulder on the far side
    r_tip = p["r_out"] + WALL
    x_exit = -math.sqrt(r_tip ** 2 - RP ** 2) - 10.0
    noz = build_nozzle(d_jet).rotate([0, 90, 0]); nb = noz.bounding_box()
    noz = noz.translate([x_exit - nb[3], RP - (nb[1] + nb[4]) / 2, -(nb[2] + nb[5]) / 2])
    holder = build_holder().rotate([0, 90, 0]).translate([x_exit - 7 - HOLDER_H, RP, 0])   # on the straight body
    pins = union([build_pin_asm().translate([x, y, 0]) for (x, y) in pin_positions()])
    return dict(cups=cups, disc=disc, spool=spool, rod=rod, block1=b1, block2=b2, nozzle=noz, holder=holder,
                pins=pins), dict(p, r_tip=r_tip, x_exit=x_exit, S=S, SL=SL, rod_z=rz)

def pin_len():
    jaw = DISC_T / 2 + SLOT_CLEAR / 2 + TAB_JAW
    return jaw, 2 * jaw + 0.6                                  # shank runs through both jaws + 0.6 mm to glue/melt

def build_filament_pin_asm():
    """v8/v8.1 cup pin (kept as the backup): a 1.75 mm filament piece, both ends melted into small heads."""
    jaw, L = pin_len(); z0 = -jaw
    shank = cyl_z(PIN_SHANK / 2, z0 - 0.01, jaw + 0.01, 0, 0, 24)
    heads = [cyl_z(PIN_HEAD_D / 2, z0 - PIN_HEAD_T, z0, 0, 0, 24), cyl_z(PIN_HEAD_D / 2, jaw, jaw + PIN_HEAD_T, 0, 0, 24)]
    return union([shank] + heads)

def ppin_dims():
    jaw = DISC_T / 2 + SLOT_CLEAR / 2 + TAB_JAW
    return jaw, 2 * jaw + PPIN_TAIL                                # grip 8.4 mm + 1.5 mm tail = 9.9 mm shank

def build_ppin_local():
    """v8.2 printed pin along +z: head z = -HEAD_T..0 (its inner face at z = 0), shank z = 0..L; flats at x = +-PPIN_H/2
    (the head is flat only on x = -PPIN_H/2, which is the bed)."""
    jaw, L = ppin_dims(); r, rt, h = PPIN_D / 2, PPIN_TIP_D / 2, PPIN_H / 2
    taper = Manifold.batch_hull([box(-1, 1, -r, r, L - PPIN_TIP - 0.001, L - PPIN_TIP), box(-1, 1, -rt, rt, L - 0.001, L)])
    shank = cyl_z(r, -0.01, L, seg=64) ^ box(-h, h, -5, 5, -1, L + 1) ^ (box(-1, 1, -5, 5, -1, L - PPIN_TIP) + taper)   # tip narrows in plan only
    head = cyl_z(PPIN_HEAD_D / 2, -PPIN_HEAD_T, 0.0, seg=64) ^ box(-h, 5, -5, 5, -5, 5)
    return shank + head

def build_pin_asm():
    """v8.2 cup pin in the wheel frame: pushed in from the FRONT (-z, the side without the hub); head on the front jaw,
    tail 1.5 mm out of the back jaw (hub side) for a drop of glue."""
    jaw, L = ppin_dims(); return build_ppin_local().translate([0, 0, -jaw - PPIN_GAP])

def build_pin():
    """Print pose: lying flat (axis along x), the flat side on the bed."""
    return on_bed(build_ppin_local().rotate([0, -90, 0]))

def build_pin_plate(n=N_PINS_PRINT, cols=6, dy=5.5, dx=13.5):
    """n printed pins in print pose, in rows (one STL, one print job)."""
    pin = build_pin(); out = []
    for k in range(n):
        out.append(pin.translate([(k // cols) * dx, (k % cols) * dy, 0]))
    return on_bed(union(out))

def export(m, path):
    tm = to_tm(m); tm.export(path); return tm

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    cup, p = build_cup()
    export(on_bed(cup.rotate([-90, 0, 0])), f"{OUT}/pelton_cup.stl")
    export(on_bed(build_aim_gauge().rotate([-90, 0, 0])), f"{OUT}/aim_gauge.stl")
    export(on_bed(build_disc()), f"{OUT}/wheel_disc.stl")
    shaft, S = build_shaft()
    export(on_bed(shaft), f"{OUT}/shaft_spool.stl")
    export(build_clip(), f"{OUT}/snap_clip.stl")
    export(on_bed(build_block()), f"{OUT}/bearing_block.stl")
    for d in NOZZLES:
        export(build_nozzle(d), f"{OUT}/nozzle_{d:g}mm.stl")
    export(on_bed(build_holder()), f"{OUT}/nozzle_holder.stl")
    parts, info = build_assembly()
    export(union(list(parts.values())), f"{OUT}/_assembly_preview_NOT_FOR_PRINT.stl")
    summ = dict(cups=N_CUPS, PCD=2 * RP, wheel_OD=round(2 * info["r_tip"], 1), disc_D=2 * DISC_R,
                spool_r=SPOOL_R, shaft_len=round(S["end"] - S["front"], 1), bearing_spacing=round(S["b2"][0] - S["b1"][0], 1),
                wheel_overhang=round((S["b1"][0] + S["b1"][1]) / 2, 1),
                holder_plate=f"x {info['x_exit'] - 7 - HOLDER_H:.0f}..{info['x_exit'] - 7:.0f}, y {RP - 18:.0f}..{RP + 16:.0f}, face at z = +{HOLDER_PLATE_Z + HOLDER_PLATE_T:.0f}",
                fasteners="none: 2 x 608ZZ, 12 filament pins (1.75 mm x 9 mm), zip ties")
    json.dump(summ, open(f"{OUT}/summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
