#!/usr/bin/env python3
"""
Exact-solid (B-rep) rebuild of the fastener-free rig with CadQuery, for Inventor / SolidWorks / Fusion / FreeCAD.
Same parameters as nf_pelton.py (imported), same geometry - but true cylinders, cones and ellipsoids instead of
triangles, so faces are clean, measurable and editable after import.

Writes  step/<part>.step   (each part in its design frame: wheel plane z = 0, shaft along +z, jet on top moving +x)
        step/MEP213s_Pelton_assembly.step   (all parts placed, with names + colours; opens in Inventor as an .iam)
Run: python3 nf_cad.py
"""
import math, os
import cadquery as cq
from cadquery import Vector, Location
from OCP.gp import gp_GTrsf, gp_Mat, gp_XYZ
from OCP.BRepBuilderAPI import BRepBuilderAPI_GTransform
import nf_pelton as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "step")
O, Z, X, Y = Vector(0, 0, 0), Vector(0, 0, 1), Vector(1, 0, 0), Vector(0, 1, 0)

def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))
def cyl_z(r, z0, z1, x=0.0, y=0.0): return cq.Solid.makeCylinder(r, z1 - z0, Vector(x, y, z0), Z)
def cyl_y(r, y0, y1, x=0.0, z=0.0): return cq.Solid.makeCylinder(r, y1 - y0, Vector(x, y0, z), Y)
def cyl_x(r, x0, x1, y=0.0, z=0.0): return cq.Solid.makeCylinder(r, x1 - x0, Vector(x0, y, z), X)
def cone_z(r0, r1, z0, z1): return cq.Solid.makeCone(r0, r1, z1 - z0, Vector(0, 0, z0), Z)
def rotz(s, deg): return s.rotate(O, Z, deg)
def fuse(*ss):
    out = ss[0]
    for s in ss[1:]: out = out.fuse(s)
    return out.clean()
def cut(a, *ss):
    for s in ss: a = a.cut(s)
    return a.clean()
def ellipsoid(rx, ry, rz, c):
    g = gp_GTrsf(); g.SetVectorialPart(gp_Mat(rx, 0, 0, 0, ry, 0, 0, 0, rz)); g.SetTranslationPart(gp_XYZ(*c))
    return cq.Shape.cast(BRepBuilderAPI_GTransform(cq.Solid.makeSphere(1.0, angleDegrees1=-90, angleDegrees2=90).wrapped, g, True).Shape())
def prism_xy(pts, z0, z1): return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0).val()

# ---------------------------------------------------------------- cup (local frame, as nf_pelton.build_cup)
def cad_cup():
    p = P.cup_params(); Rc, a, b, c, t0, zc, zh = p["Rc"], p["a"], p["b"], p["c"], p["t0"], p["zc"], p["zh"]
    back = P.CUP_T + P.WALL + P.TAB_BACK; x0, x1 = p["r_in"] - P.WALL, p["r_out"] + P.WALL
    block = cq.Workplane().add(box(x0, x1, 0, back, -zh, zh)).edges("|Y").fillet(P.CORNER_R).val()
    cav = fuse(ellipsoid(c, a, b, (Rc, t0, zc)), ellipsoid(c, a, b, (Rc, t0, -zc))).intersect(box(Rc - 60, Rc + 60, -0.5, 60, -60, 60))
    notch = box(p["r_out"] - P.NOTCH_D, x1 + 2, -1, back + 2, -P.NOTCH_W / 2, P.NOTCH_W / 2)
    jaw = P.DISC_T / 2 + P.SLOT_CLEAR / 2 + P.TAB_JAW
    tab = box(P.DISC_R - P.TAB_L, x0 + 1.0, 0, back, -jaw, jaw)
    hs = (P.DISC_T + P.SLOT_CLEAR) / 2
    slot = box(P.DISC_R - P.TAB_L - 1, P.DISC_R + 1, -1, back + 1, -hs, hs).intersect(cyl_z(P.DISC_R + 0.15, -5, 5))
    pin = cyl_z(P.PIN_D / 2, -jaw - 1, jaw + 1, P.PIN_R, P.PIN_T)
    return cut(fuse(block, tab), cav, notch, slot, pin)

def cad_aim_gauge(d_jet=3.0):
    jaw = P.DISC_T / 2 + P.SLOT_CLEAR / 2 + P.TAB_JAW; hs = (P.DISC_T + P.SLOT_CLEAR) / 2
    plate = box(P.DISC_R - P.TAB_L, P.RP + 14, 0, 3.0, -16, 16)
    tab = box(P.DISC_R - P.TAB_L, P.DISC_R + 2, 0, 10.0, -jaw, jaw)
    slot = box(P.DISC_R - P.TAB_L - 1, P.DISC_R + 1, -1, 11, -hs, hs).intersect(cyl_z(P.DISC_R + 0.15, -5, 5))
    hr = d_jet / 2 + 0.3                                                    # slot: jet centre within +-1.5 mm radially, +-0.3 mm sideways
    hole = fuse(cyl_y(hr, -1, 4, P.RP - 1.5, 0.0), cyl_y(hr, -1, 4, P.RP + 1.5, 0.0), box(P.RP - 1.5, P.RP + 1.5, -1, 4, -hr, hr))
    pin = cyl_z(P.PIN_D / 2, -jaw - 1, jaw + 1, P.PIN_R, P.PIN_T)
    g = cut(fuse(plate, tab), slot, hole, pin)
    return g if P.ROTATION == "ccw" else g.mirror("XZ")

# ---------------------------------------------------------------- disc with hub, spacer, ribs, key rib
def cad_disc():
    z0 = -P.DISC_T / 2; top = P.DISC_T / 2
    parts = [cyl_z(P.DISC_R, z0, top), cyl_z(P.HUB_D / 2, z0, top + P.HUB_L),
             cyl_z(P.SPACER_D / 2, top + P.HUB_L - 0.5, top + P.HUB_L + P.SPACER_L),
             cut(cyl_z(P.RIB_R_OUT + 1.2, top - 0.5, top + P.RIB_H), cyl_z(P.RIB_R_OUT - 1.2, 0, 50))]
    parts += [rotz(box(P.HUB_D / 2 - 1, P.RIB_R_OUT, -P.RIB_W / 2, P.RIB_W / 2, top - 0.5, top + P.RIB_H), 15 + 30 * k) for k in range(12)]
    d = fuse(*parts)
    holes = [cyl_z(P.BORE_D / 2, -50, 50), cyl_x(P.M3_PILOT / 2, 0.0, P.HUB_D / 2 + 1, z=P.HUB_SCREW_Z)] + \
            [cyl_z(P.PIN_D / 2, -10, 10, x, y) for (x, y) in P.pin_positions()]
    return cut(d, *holes)                                     # v8.1: bore for the 8 mm steel rod + M3 x 6 lock screw (no key)

# ---------------------------------------------------------------- v8.1 spool sleeve + steel rod
def cad_spool():
    L = P.spool_layout(); rb, rs, rc = P.SPOOL_BOSS_D / 2, P.STEP_D / 2, P.SPOOL_R1
    prof = [(P.BORE_D / 2, L["z0"]), (rs, L["z0"]), (rs, L["step"]), (rb, L["cone"]), (rb, L["boss"]), (rc, L["boss"]),
            (rc, L["core"][1]), (rb, L["far"]), (rb, L["far"] + 1.0), (rs, L["far"] + 1.0 + (rb - rs)), (rs, L["z1"]),
            (P.BORE_D / 2, L["z1"])]
    sl = cq.Workplane("XZ").polyline(prof).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return cut(sl, cyl_x(P.M3_PILOT / 2, 0.0, rb + 1, z=L["screw_z"]), cyl_z(0.8, L["z0"] - 1, L["boss"] + 1, 0.0, (rc + rb) / 2))

def cad_rod():
    z0 = -P.DISC_T / 2
    return cyl_z(P.ROD_D / 2, z0, z0 + P.ROD_L)

# ---------------------------------------------------------------- shaft + spool
def cad_shaft():
    S = P.shaft_layout(); rf, rs, rc = P.SPOOL_FLANGE_D / 2, P.STEP_D / 2, P.SPOOL_R
    sh = fuse(cyl_z(P.SHAFT_D / 2, S["front"], S["end"]), cyl_z(rs, *S["s1"]), cone_z(rs, rf, S["f1"][0] - (rf - rs), S["f1"][0]),
              cyl_z(rf, *S["f1"]), cyl_z(rc, S["core"][0] - 0.1, S["core"][1] + 0.1), cone_z(rc, rf, S["f2"][0] - (rf - rc), S["f2"][0]),
              cyl_z(rf, *S["f2"]), cyl_z(rs, *S["s2"]))
    groove = cut(cyl_z(5, *S["groove"]), cyl_z(P.GROOVE_D / 2, S["groove"][0] - 1, S["groove"][1] + 1))
    kw = rotz(box(P.SHAFT_D / 2 - P.KW_T1, P.SHAFT_D / 2 + 1, -P.KW_W / 2, P.KW_W / 2, S["front"] - 1, S["hub_end"] + 0.5), 90)
    string = cyl_x(P.STRING_HOLE / 2, -10, 10, z=S["core"][0] + 2.5)
    return cut(sh, groove, kw, string)

def cad_clip():
    ring = cut(cyl_z(P.CLIP_OD / 2, 0, P.CLIP_T), cyl_z(P.CLIP_ID / 2, -1, P.CLIP_T + 1))
    gap = box(-P.CLIP_GAP / 2, P.CLIP_GAP / 2, 0, 20, -1, P.CLIP_T + 1)
    ear = box(-2.5, 2.5, -P.CLIP_OD / 2 - 3, -P.CLIP_OD / 2 + 1, 0, P.CLIP_T)
    return fuse(cut(ring, gap), ear)

def cad_block():
    h = P.SHOULDER_W + P.BRG_W
    m = fuse(cyl_z(P.BLOCK_RING_D / 2, 0, h), box(-P.BLOCK_RING_D / 2 + 3, P.BLOCK_RING_D / 2 - 3, -P.SHAFT_H, 0, 0, h),
             box(-P.FOOT_W / 2, P.FOOT_W / 2, -P.SHAFT_H, -P.SHAFT_H + 10, 0, h + P.FOOT_EXT))
    cuts = [cyl_z((P.BRG_OD + P.BRG_FIT) / 2, P.SHOULDER_W, h + 1), cyl_z(P.SHOULDER_D / 2, -1, h + 1)]
    for x in (-P.FOOT_W / 2 + 5, P.FOOT_W / 2 - 5 - P.ZIP_W):
        cuts.append(box(x, x + P.ZIP_W, -P.SHAFT_H - 1, -P.SHAFT_H + 11, (h + P.FOOT_EXT - P.ZIP_L) / 2, (h + P.FOOT_EXT + P.ZIP_L) / 2))
    return cut(m, *cuts)

def cad_nozzle(d):
    rb, rs, rB = P.BARB_OD / 2, P.BARB_SHANK / 2, P.NOZ_BORE / 2
    half = math.radians(P.CONE_INCLUDED / 2); L = P.BARB_LEN
    u0 = L + 1.0; u_end = u0 + (P.NOZ_BODY_D / 2 - rs) + P.NOZ_BODY_L; tip_r = d / 2 + 2.0
    outer = [(rs - 0.2, 0.0), (rb, L / 3 - 0.01), (rs, L / 3), (rb, 2 * L / 3 - 0.01), (rs, 2 * L / 3), (rb, L - 0.01), (rs, L),
             (rs, u0), (P.NOZ_BODY_D / 2, u0 + (P.NOZ_BODY_D / 2 - rs)), (P.NOZ_BODY_D / 2, u_end - 6.0), (tip_r, u_end)]
    uc = u_end - d - (rB - d / 2) / math.tan(half)
    inner = [(d / 2, u_end), (d / 2, u_end - d), (rB, uc), (rB, 0.0)]
    return cq.Workplane("XZ").polyline(outer + inner).close().revolve(360, (0, 0, 0), (0, 1, 0)).val().clean()

def cad_holder():
    ri = (P.NOZ_BODY_D - P.HOLDER_GRIP) / 2; ro = ri + P.HOLDER_WALL; H = P.HOLDER_H
    half = math.radians(P.HOLDER_OPEN_DEG / 2)
    ring = cut(cyl_z(ro, 0, H), cyl_z(ri, -1, H + 1))
    opening = prism_xy([(0, 0), (40 * math.sin(half), 40 * math.cos(half)), (-40 * math.sin(half), 40 * math.cos(half))], -1, H + 1)
    z0, z1 = P.HOLDER_PLATE_Z, P.HOLDER_PLATE_Z + P.HOLDER_PLATE_T
    m = fuse(cut(ring, opening), box(-z0 - 0.5, -ri - 1.0, -P.HOLDER_ARM_W / 2, P.HOLDER_ARM_W / 2, 0, H), box(-z1, -z0, -18, 16, 0, H))
    m = cut(m, cyl_z(ri, -1, H + 1))
    for y in (-15.5, 10.5):
        m = cut(m, box(-z1 - 1, -z0 + 1, y, y + P.ZIP_W, (H - P.ZIP_L) / 2, (H + P.ZIP_L) / 2))
    return m

def cad_pin():
    """v8 cup pin (same as nf_pelton.build_pin_asm): 1.75 mm filament, both ends melted into small heads."""
    jaw, L = P.pin_len(); z0 = -jaw
    return fuse(cyl_z(P.PIN_SHANK / 2, z0 - 0.01, jaw + 0.01), cyl_z(P.PIN_HEAD_D / 2, z0 - P.PIN_HEAD_T, z0),
                cyl_z(P.PIN_HEAD_D / 2, jaw, jaw + P.PIN_HEAD_T))
def cad_printed_pin():
    """v8.2 printed cup pin in the wheel frame (same as nf_pelton.build_pin_asm): head on the front jaw (-z), flats at x = +-h."""
    jaw, L = P.ppin_dims(); r, h = P.PPIN_D / 2, P.PPIN_H / 2; z0 = -jaw - P.PPIN_GAP
    a, b, rt = z0 + L - P.PPIN_TIP, z0 + L, P.PPIN_TIP_D / 2
    plan = cq.Workplane("YZ").polyline([(-5, z0 - 1), (5, z0 - 1), (5, a), (r, a), (rt, b), (-rt, b), (-r, a), (-5, a)]).close().extrude(2, both=True).val()
    shank = cyl_z(r, z0, b).intersect(box(-h, h, -5, 5, z0 - 1, b + 1)).intersect(plan)          # tip narrows in plan only
    head = cyl_z(P.PPIN_HEAD_D / 2, z0 - P.PPIN_HEAD_T, z0).intersect(box(-h, 5, -5, 5, z0 - 5, z0 + 5))
    return fuse(shank, head)

def cad_m3x6():
    """Bought M3 x 6 pan-head screw, simplified, along +x with its tip at x = 0 (placed by pf_build)."""
    return fuse(cyl_x(1.5, 0.0, 6.0), cyl_x(2.75, 6.0, 7.8))

def cad_bearing_608():
    """Bought part, simplified: outer ring, inner ring, shield."""
    return fuse(cut(cyl_z(11, 0, 7), cyl_z(9.5, -1, 8)), cut(cyl_z(6, 0, 7), cyl_z(4, -1, 8)), cut(cyl_z(9.6, 0.4, 6.6), cyl_z(5.9, 0, 7)))

# ---------------------------------------------------------------- assembly
COLORS = dict(pelton_cup=(0.35, 0.6, 0.95), wheel_disc=(0.66, 0.56, 0.96), shaft_spool=(0.98, 0.78, 0.22), snap_clip=(0.9, 0.2, 0.2),
              spool=(0.98, 0.78, 0.22), steel_rod=(0.78, 0.8, 0.84), m3_screw=(0.2, 0.2, 0.22),
              bearing_block=(0.72, 0.76, 0.82), **{"nozzle_6.5mm": (0.98, 0.6, 0.3)}, nozzle_holder=(0.4, 0.85, 0.6),
              filament_pin=(0.12, 0.12, 0.12), bearing_608ZZ=(0.45, 0.48, 0.52), aim_gauge=(0.4, 0.85, 0.6))

def build_all():
    return dict(pelton_cup=cad_cup(), wheel_disc=cad_disc(), shaft_spool=cad_shaft(), snap_clip=cad_clip(),
                spool=cad_spool(), steel_rod=cad_rod(), m3_screw=cad_m3x6(),
                bearing_block=cad_block(), **{f"nozzle_{d:g}mm": cad_nozzle(d) for d in P.NOZZLES},
                nozzle_holder=cad_holder(), aim_gauge=cad_aim_gauge(), filament_pin=cad_pin(), cup_pin=cad_printed_pin(), bearing_608ZZ=cad_bearing_608())

def placements(parts):
    """(instance name, part name, Location) - rigid moves only, so Inventor gets real instances of one part."""
    S = P.shaft_layout(); info = P.cup_params(); r_tip = info["r_out"] + P.WALL
    x_exit = -math.sqrt(r_tip ** 2 - P.RP ** 2) - 10.0
    L = []
    for k in range(P.N_CUPS):    # mounted cup = cup mirrored in y = cup turned 180 deg about x (the cup is symmetric in z)
        L.append((f"cup_{k + 1:02d}", "pelton_cup", Location(O, Z, 30.0 * k) * Location(O, X, 180)))
    for k, (x, y) in enumerate(P.pin_positions()):
        L.append((f"pin_{k + 1:02d}", "filament_pin", Location(Vector(x, y, 0))))
    L += [("wheel_disc", "wheel_disc", Location()), ("shaft_spool", "shaft_spool", Location()),
          ("snap_clip", "snap_clip", Location(Vector(0, 0, S["groove"][0] + (P.GROOVE_W - P.CLIP_T) / 2))),
          ("bearing_block_1", "bearing_block", Location(Vector(0, 0, S["sh1"][0]))),
          ("bearing_block_2", "bearing_block", Location(Vector(0, 0, S["sh2"][1])) * Location(O, Y, 180)),
          ("bearing_1", "bearing_608ZZ", Location(Vector(0, 0, S["b1"][0]))),
          ("bearing_2", "bearing_608ZZ", Location(Vector(0, 0, S["b2"][0])))]
    noz_len = P.BARB_LEN + 1.0 + (P.NOZ_BODY_D / 2 - P.BARB_SHANK / 2) + P.NOZ_BODY_L
    L.append(("nozzle_6.5mm", "nozzle_6.5mm", Location(Vector(x_exit - noz_len, P.RP, 0)) * Location(O, Y, 90)))
    L.append(("nozzle_holder", "nozzle_holder", Location(Vector(x_exit - 7 - P.HOLDER_H, P.RP, 0)) * Location(O, Y, 90)))
    return L

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    parts = build_all()
    for n, s in parts.items():
        assert s.isValid(), n
        cq.exporters.export(s, f"{OUT}/{n}.step")
        print(f"{n:16s} solids={len(s.Solids())} vol={s.Volume():9.1f} mm3  valid={s.isValid()}")
    asm = cq.Assembly(name="MEP213s_Pelton_no_fasteners")
    for inst, pn, loc in placements(parts):
        asm.add(parts[pn], name=inst, loc=loc, color=cq.Color(*COLORS.get(pn, (0.7, 0.7, 0.7))))
    f = f"{OUT}/MEP213s_Pelton_assembly.step"; asm.save(f)
    import re                                   # shared part definitions take the part name (Inventor: pelton_cup.ipt)
    s = open(f).read()
    for a, b in {"cup_01": "pelton_cup", "pin_01": "filament_pin", "bearing_1": "bearing_608ZZ", "bearing_block_1": "bearing_block"}.items():
        s = re.sub(rf"PRODUCT\('{a}','{a}'", f"PRODUCT('{b}','{b}'", s)
    open(f, "w").write(s)
    print("assembly instances:", len(asm.children))
