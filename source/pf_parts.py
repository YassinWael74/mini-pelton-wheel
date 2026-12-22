#!/usr/bin/env python3
"""
MEP 213s mini Pelton turbine - PLATFORM version v8 (best-efficiency redesign after the TA freed the specs): 3 mm jet at the
BOTTOM of the wheel, 20 small cups (B 12 mm), one-piece nozzle post, everything printable without supports.

New parts (exact CadQuery solids -> STEP for Inventor + STL for printing):
  platform.stl       one print: base plate, two snap-in 608 bearing seats, splash wall, string slot, guide boss on a side arm,
                     6.0 mm hole for the post's anti-rotation pin.
  nozzle_post.stl    one print, upright on its barb: hose barb -> 8 mm bore -> R12 bend -> horizontal leg -> 25-degree cone ->
                     orifice printed 2.3 mm and drilled to 2.5 / 3.0 / 3.5 mm. Goes into the guide from below; a lug under the
                     plate puts its 5.9 mm pin up into the plate hole; a 5 mm fin + 45-degree saddle carry the leg in the print.
  post_clip.stl      2 mm snap clip on top of the boss; the post hangs on it.
  test_nozzle_*.stl  2.5 / 3.0 / 3.5 / 4.0 mm push-on nozzles for the pump test (pick the size before drilling the post).
From nf_pelton.py: 20 cups, wheel disc + hub, shaft + spool (25 mm straight core), snap clip, aim gauge (3 mm slot).
Cup pins are 1.75 mm filament (two melted heads).

Assembly frame (mm): shaft axis = z (bearing side +z), y up, jet at the BOTTOM moving +x (wheel turns CCW seen from +z),
wheel mid-plane z = 0.
"""
import math, os
import cadquery as cq
from cadquery import Vector
import nf_pelton as P

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
O, Z, X, Y = Vector(0, 0, 0), Vector(0, 0, 1), Vector(1, 0, 0), Vector(0, 1, 0)

# ---------------------------------------------------------------- parameters
S = P.shaft_layout()
TIP_R = P.cup_params()["r_out"] + P.WALL                  # 78.8 cup tip radius (v8 small cups)
# platform
PLATE_T, PLATE_TOP = 6.0, -P.SHAFT_H                       # plate y -36..-30 (shaft 30 mm above the plate)
MAIN_X, MAIN_Z = (-112.0, 45.0), (21.3, 95.0)              # main plate (under the bearings); v8: arm 16 mm closer to the smaller wheel
ARM_X, ARM_Z = (-112.0, -84.0), (-14.0, 21.3)              # side arm that carries the nozzle post
SEAT_R = (P.BRG_OD + P.BRG_FIT) / 2                        # 11.05
ARM_T = 3.0                                                # flexible C-seat wall
RING_R = SEAT_R + ARM_T                                    # 14.05
MOUTH_DEG = 140.0                                          # opening at the top of each C-seat
AX_PLAY = 0.1                                              # axial play per bearing seat
T1 = (S["sh1"][0], S["b1"][1] + AX_PLAY)                   # tower 1 z-range (shoulder on the wheel side)
T2 = (S["b2"][0] - AX_PLAY, S["sh2"][1])                   # tower 2 z-range (shoulder on the far side)
WALL_Z, WALL_T, WALL_TOP, WALL_X = 21.3, 2.4, 95.0, (-62.0, 45.0)   # catches the spray from the top cups; 6.0 mm from the cup faces (review m-12)
WALL_SLOT_HW, WALL_SLOT_Y0 = 11.5, -12.0                   # hub (r 9) passes through; open to the top
STRING_SLOT = ((-12.0, 15.0), (38.5, 72.0))                # x, z: under the whole 25 mm spool core; v8 string hangs at x = +5.25 (ccw wheel)
MOUNT_HOLES = [(-80, 28), (39, 28), (-80, 89), (39, 89)]   # x, z: wood screws or zip ties
MOUNT_D = 4.5
# nozzle post (v8): an L-shaped one-piece post carrying a BOTTOM jet. It goes into the guide FROM BELOW (the jet leg can't pass
# the hole), a lug under the plate puts a 5.9 mm pin up into a drilled 6.0 mm hole (fine anti-rotation), and the post clip
# snaps into a groove on top of the boss and carries the post's weight.
XR = -98.0                                                 # post axis x (z = 0): 6.6 mm outside the wheel at the boss top
BOSS_R, BOSS_TOP = 13.0, -8.0                              # guide boss on the arm (28 mm of guide with the plate)
TUBE_R, HOLE_CLR = 8.5, 0.15
ENTRY_CH = 0.6                                             # 45-degree lead-in at the bottom of the guide hole and the pin hole
RCLIP_T, RCLIP_OD, RCLIP_ID, RCLIP_GAP = 2.0, 22.0, 14.8, 13.4   # post clip (sits on the boss top)
GROOVE = (BOSS_TOP - 0.1, BOSS_TOP + RCLIP_T)              # clip groove: the post hangs on the clip; lift it 0.3 mm to fit the clip
GROOVE_R = 7.5
POST_TOP = GROOVE[1] + 2.0                                 # 2 mm land above the groove
SHOULDER_Y = PLATE_TOP - PLATE_T - 0.3                     # lug top face: 0.3 mm under the plate (stops the post going up)
LUG_Z, LUG_T = 20.0, 11.0                                  # lug: pin 20 mm from the post axis (+z, under the arm), 11 mm wide
LUG_PIN_D, LUG_HOLE_D = 5.9, 6.0                           # printed pin / plate hole drilled 6.0 -> rotation play 0.14 deg
LUG_END, LUG_T_END = LUG_Z + 5.0, 4.0                      # lug runs 5 mm past the pin axis, 4 mm thick at its end, 45-degree underside
PIN_TOP = PLATE_TOP - 0.5                                  # pin stops 0.5 mm under the plate top (5.5 mm in the hole)
BARB_OD, BARB_SHANK, BARB_LEN, BARB_BORE = 11.0, 10.0, 11.0, 6.8     # barb for the 10 mm ID hose: 1.6 mm wall (4 lines) at the ridge roots,
                                                                     # then a 4.5-degree diffuser to the 8 mm bore (a 6.0 bore costs 1.5 % power for +10 % bending strength)
JET_Y_EXIT = -P.RP + 0.5                                   # -67.5: jet axis at the exit; it sags ~0.5-1 mm onto y = -68 over the cups
X_EXIT = -52.0                                             # nozzle exit: tip body 3.5 mm outside the cup-tip circle (78.8), 11 mm before the cups
POST_BORE, LEG_R, POST_BEND_R = 8.0, 7.0, 12.0             # 8 mm water bore (0.7 m/s at 2 L/min), 3 mm walls, bend R/d 1.5
LAND = 3.0                                                 # straight land at the exit (1 d)
NOZZLE_D = 3.0                                             # v8: finished orifice (drilled); the pump test may pick 2.5 or 3.5
NOZZLE_PRINT_D = 2.3                                       # printed small on purpose: drill to 2.5, 3.0 or 3.5 as the pump test says
TIP_R_N = 3.75                                             # tip body radius: 2 mm wall even after drilling to 3.5
DRILL_ALLOW = 0.2                                          # test nozzles: printed d - 0.2, drilled to d
Y_BARB = JET_Y_EXIT - POST_BEND_R - 4.0 - BARB_LEN         # -94.5: barb tip = print bed
FIN_HW, FIN_X0 = 2.5, XR + 10.0                            # print-support fin under the leg: 5 mm thick, starts clear of the hose
TEST_NOZZLES = [2.5, 3.0, 3.5, 4.0]

# ---------------------------------------------------------------- helpers
def box(x0, x1, y0, y1, z0, z1): return cq.Solid.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))
def cyl(r, p0, d, h): return cq.Solid.makeCylinder(r, h, Vector(*p0), d)
def cyl_z(r, z0, z1, x=0.0, y=0.0): return cyl(r, (x, y, z0), Z, z1 - z0)
def cyl_y(r, y0, y1, x=0.0, z=0.0): return cyl(r, (x, y0, z), Y, y1 - y0)
def cyl_x(r, x0, x1, y=0.0, z=0.0): return cyl(r, (x0, y, z), X, x1 - x0)
def cone_y(r0, r1, y0, y1, x=0.0, z=0.0): return cq.Solid.makeCone(r0, r1, y1 - y0, Vector(x, y0, z), Y)
def cone_x(r0, r1, x0, x1, y=0.0, z=0.0): return cq.Solid.makeCone(r0, r1, x1 - x0, Vector(x0, y, z), X)
def fuse(*ss):
    out = ss[0]
    for s in ss[1:]: out = out.fuse(s)
    return out.clean()
def cut(a, *ss):
    for s in ss: a = a.cut(s)
    return a.clean()
def prism_xy(pts, z0, z1): return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0).val()
def prism_xz(pts, y0, y1):
    """Polygon given in (x, z), extruded along +y from y0 to y1."""
    w = cq.Workplane("XZ").workplane(offset=-y0).polyline([(x, z) for x, z in pts]).close().extrude(-(y1 - y0)).val()
    return w
def prism_yz_x(pts, x0, x1):
    """Polygon given in (z, y), extruded along +x from x0 to x1."""
    return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([(y, z) for z, y in pts]).close().extrude(x1 - x0).val()

def revolve_y(profile, x=0.0, z=0.0):
    """Profile of (r, y) points revolved about a vertical axis through (x, z)."""
    s = cq.Workplane("XY").polyline(profile).close().revolve(360, (0, 0, 0), (0, 1, 0)).val()
    return s.rotate(O, Y, 135).translate(Vector(x, 0, z))      # seam away from the key rib (+x) and notch (-x)

# ---------------------------------------------------------------- platform
def c_seat(z0, z1, shoulder_at_low_z):
    """Snap-in 608 seat: ring + 45-degree web down to the plate, bearing seat, Ø19 shoulder, open mouth on top."""
    t = RING_R / math.sqrt(2)                                     # 45-degree tangent point
    w0 = -PLATE_TOP                                               # 45-degree sides reach the plate at x = +-30
    web = prism_xy([(-w0, PLATE_TOP - 0.01), (w0, PLATE_TOP - 0.01), (t, -t), (-t, -t)], z0, z1)
    body = fuse(web, cyl_z(RING_R, z0, z1))
    if shoulder_at_low_z: seat = cyl_z(SEAT_R, z0 + P.SHOULDER_W, z1 + 1)
    else:                 seat = cyl_z(SEAT_R, z0 - 1, z1 - P.SHOULDER_W)
    half = math.radians(MOUTH_DEG / 2)
    mouth = prism_xy([(0, 0), (60 * math.sin(half), 60 * math.cos(half)), (60, 60), (-60, 60), (-60 * math.sin(half), 60 * math.cos(half))], z0 - 1, z1 + 1)
    return cut(body, seat, cyl_z(P.SHOULDER_D / 2, z0 - 1, z1 + 1), mouth)

def build_platform():
    y0, y1 = PLATE_TOP - PLATE_T, PLATE_TOP
    plate = fuse(box(MAIN_X[0], MAIN_X[1], y0, y1, MAIN_Z[0], MAIN_Z[1]), box(ARM_X[0], ARM_X[1], y0, y1, ARM_Z[0], ARM_Z[1] + 1))
    plate = cq.Workplane().add(plate).edges("|Y").fillet(4.0).val()
    wall = box(WALL_X[0], WALL_X[1], y1 - 0.01, WALL_TOP, WALL_Z, WALL_Z + WALL_T)
    wall = cut(wall, box(-WALL_SLOT_HW, WALL_SLOT_HW, WALL_SLOT_Y0, WALL_TOP + 1, WALL_Z - 1, WALL_Z + WALL_T + 1),
               cyl_z(WALL_SLOT_HW, WALL_Z - 1, WALL_Z + WALL_T + 1, 0, WALL_SLOT_Y0))
    rib = box(ARM_X[0] + 4, MAIN_X[0] + 60, y1 - 0.01, y1 + 6, MAIN_Z[0] + 2.0, MAIN_Z[0] + 6.0)   # stiffening rib along the arm root
    boss = cyl_y(BOSS_R, y1 - 0.01, BOSS_TOP, XR, 0.0)
    m = fuse(plate, wall, rib, boss, c_seat(*T1, True), c_seat(*T2, False))
    hole_r, pin_r = TUBE_R + HOLE_CLR, LUG_HOLE_D / 2
    cuts = [cyl_y(hole_r, y0 - 1, BOSS_TOP + 1, XR, 0.0),
            cone_y(hole_r + ENTRY_CH, hole_r, y0 - 0.01, y0 + ENTRY_CH, XR, 0.0),          # lead-in: the post comes up from below
            cyl_y(pin_r, y0 - 1, y1 + 1, XR, LUG_Z), cone_y(pin_r + ENTRY_CH, pin_r, y0 - 0.01, y0 + ENTRY_CH, XR, LUG_Z),
            box(STRING_SLOT[0][0], STRING_SLOT[0][1], y0 - 1, y1 + 1, STRING_SLOT[1][0], STRING_SLOT[1][1])]
    cuts += [cyl_y(MOUNT_D / 2, y0 - 1, y1 + 7, x, z) for x, z in MOUNT_HOLES]
    return cut(m, *cuts)

def build_post_clip():
    ring = cut(cyl_y(RCLIP_OD / 2, 0, RCLIP_T), cyl_y(RCLIP_ID / 2, -1, RCLIP_T + 1))
    gap = box(0, 20, -1, RCLIP_T + 1, -RCLIP_GAP / 2, RCLIP_GAP / 2)               # opening toward +x
    ear = box(-RCLIP_OD / 2 - 3, -RCLIP_OD / 2 + 1, 0, RCLIP_T, -3.0, 3.0)
    return fuse(cut(ring, gap), ear)

# ---------------------------------------------------------------- nozzle post (v8): bottom jet, one piece, printed upright
def post_profile_upper(y_start):
    """(r, y) profile of the round post from y_start up: tube through the guide, clip groove above the boss, 2 mm land with a
    0.8 mm lead-in chamfer (it enters the guide first)."""
    g0, g1 = GROOVE; y0 = y_start - (TUBE_R - LEG_R)                          # 45-degree step out from the r 7 barb section
    return [(0.0, y0), (LEG_R, y0), (TUBE_R, y_start), (TUBE_R, g0), (GROOVE_R, g0), (GROOVE_R, g1), (TUBE_R, g1),
            (TUBE_R, POST_TOP - 0.8), (TUBE_R - 0.8, POST_TOP), (0.0, POST_TOP)]

def post_saddle(x0, x1, r0, r1):
    """Support under the leg/cone from the print bed (y = Y_BARB) up to the 45-degree tangent line of a tube whose radius
    goes r0 -> r1 between x0 and x1; 5 mm fin + 45-degree saddle, so nothing overhangs more than 45 degrees."""
    def prof(r):
        t = r / math.sqrt(2); ys = JET_Y_EXIT - t - (t - FIN_HW)
        return [(-FIN_HW, Y_BARB), (FIN_HW, Y_BARB), (FIN_HW, ys), (t, JET_Y_EXIT - t + 0.3), (-t, JET_Y_EXIT - t + 0.3), (-FIN_HW, ys)]
    if abs(r0 - r1) < 1e-9:
        return cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([(y, z) for z, y in prof(r0)]).close().extrude(x1 - x0).val()
    w0 = cq.Workplane("YZ", origin=(x0, 0, 0)).polyline([(y, z) for z, y in prof(r0)]).close()
    w1 = w0.workplane(offset=x1 - x0).polyline([(y, z) for z, y in prof(r1)]).close()
    return w1.loft(combine=True).val()

def build_nozzle_post(d_print=None):
    dp = NOZZLE_PRINT_D if d_print is None else d_print
    half = math.radians(P.CONE_INCLUDED / 2)
    cone_len = (POST_BORE - dp) / 2 / math.tan(half)
    x_land0 = X_EXIT - LAND; x_cone0 = x_land0 - cone_len
    bend_c = (XR + POST_BEND_R, JET_Y_EXIT - POST_BEND_R)
    yb, L = Y_BARB, BARB_LEN; rb, rs = BARB_OD / 2, BARB_SHANK / 2
    # outside
    upper = revolve_y(post_profile_upper(bend_c[1]), XR, 0.0)            # solid round post from the bend to the top
    barb = revolve_y([(0.0, yb), (rs - 0.1, yb), (rb, yb + L / 3 - 0.01), (rs, yb + L / 3), (rb, yb + 2 * L / 3 - 0.01), (rs, yb + 2 * L / 3),
                      (rb, yb + L - 0.01), (rs, yb + L), (LEG_R, yb + L + (LEG_R - rs)), (LEG_R, bend_c[1] + 0.01), (0.0, bend_c[1] + 0.01)], XR, 0.0)
    path = cq.Workplane("XY").moveTo(XR, bend_c[1]).threePointArc(
        (bend_c[0] - POST_BEND_R * math.cos(math.radians(45)), bend_c[1] + POST_BEND_R * math.sin(math.radians(45))), (bend_c[0], JET_Y_EXIT))
    bend = cq.Workplane("XZ", origin=(XR, bend_c[1], 0)).circle(LEG_R).sweep(path).val()
    leg = cyl_x(LEG_R, bend_c[0] - 0.01, x_cone0, JET_Y_EXIT)
    cone = cone_x(LEG_R, TIP_R_N, x_cone0, X_EXIT, JET_Y_EXIT)
    hw = LEG_R / math.sqrt(2)                                                 # web under the bend as wide as its 45-degree points
    corner = prism_xy([(XR + 4.0, bend_c[1] - 3.0), (XR + 4.0, JET_Y_EXIT - 2.0), (bend_c[0] + 4.0, JET_Y_EXIT - 2.0)], -hw, hw)
    saddle = fuse(post_saddle(FIN_X0, x_cone0, LEG_R, LEG_R), post_saddle(x_cone0, X_EXIT, LEG_R, TIP_R_N))
    # anti-rotation lug under the plate: flat top (the shoulder), 45-degree underside, pin pointing up into the plate
    yb_end = SHOULDER_Y - LUG_T_END
    lug = prism_yz_x([(-2.0, SHOULDER_Y), (LUG_END, SHOULDER_Y), (LUG_END, yb_end), (-2.0, yb_end - (LUG_END + 2.0))],
                     XR - LUG_T / 2, XR + LUG_T / 2)
    pin = fuse(cyl_y(LUG_PIN_D / 2, SHOULDER_Y - 0.01, PIN_TOP - 0.6, XR, LUG_Z),
               cone_y(LUG_PIN_D / 2, LUG_PIN_D / 2 - 0.6, PIN_TOP - 0.61, PIN_TOP, XR, LUG_Z))
    body = fuse(upper, barb, bend, leg, cone, corner, saddle, lug, pin)
    # water path
    hb = POST_BORE / 2
    bore_path = cq.Workplane("XY").moveTo(XR, bend_c[1] - 0.01).threePointArc(
        (bend_c[0] - POST_BEND_R * math.cos(math.radians(45)), bend_c[1] + POST_BEND_R * math.sin(math.radians(45))), (bend_c[0], JET_Y_EXIT))
    y_dif = yb + 2 * L / 3                                                   # diffuser starts under the last ridge
    bore = [cyl_y(BARB_BORE / 2, yb - 1, y_dif + 0.01, XR, 0.0),
            cone_y(BARB_BORE / 2, hb, y_dif, bend_c[1] + 0.02, XR, 0.0),
            cq.Workplane("XZ", origin=(XR, bend_c[1] - 0.01, 0)).circle(hb).sweep(bore_path).val(),
            cyl_x(hb, bend_c[0] - 0.01, x_cone0 + 0.01, JET_Y_EXIT),
            cone_x(hb, dp / 2, x_cone0, x_land0, JET_Y_EXIT), cyl_x(dp / 2, x_land0 - 0.01, X_EXIT + 1.0, JET_Y_EXIT)]
    return cut(body, *bore)

def build_test_nozzle(d):
    """Test nozzle for the pump test: barb for the 10 mm hose, 25-degree cone, orifice printed d - 0.2 and drilled to d.
    n grooves on the body = size number (1 = 2.5, 2 = 3.0, 3 = 3.5, 4 = 4.0 mm). Printed upright, orifice up."""
    dp = d - DRILL_ALLOW; half = math.radians(P.CONE_INCLUDED / 2)
    rb, rs, L = BARB_OD / 2, BARB_SHANK / 2, BARB_LEN
    body0, body1 = L + 1.0, L + 9.0
    cone_len_out = (LEG_R - (d / 2 + 2.0)) / math.tan(math.radians(20))
    tip = body1 + max(cone_len_out, (POST_BORE - dp) / 2 / math.tan(half) + d) + 0.5
    outer = [(0.0, 0.0), (rs - 0.1, 0.0), (rb, L / 3 - 0.01), (rs, L / 3), (rb, 2 * L / 3 - 0.01), (rs, 2 * L / 3), (rb, L - 0.01), (rs, L),
             (LEG_R, body0), (LEG_R, body1), (d / 2 + 2.0, tip), (0.0, tip)]
    s = revolve_y(outer)
    cone_len = (POST_BORE - dp) / 2 / math.tan(half)
    y_dif = 2 * L / 3; y_8 = y_dif + (POST_BORE - BARB_BORE) / 2 / math.tan(math.radians(4.5))
    holes = [cyl_y(BARB_BORE / 2, -1, y_dif + 0.01, 0, 0), cone_y(BARB_BORE / 2, POST_BORE / 2, y_dif, y_8),
             cyl_y(POST_BORE / 2, y_8 - 0.01, tip - d - cone_len + 0.01), cone_y(POST_BORE / 2, dp / 2, tip - d - cone_len, tip - d),
             cyl_y(dp / 2, tip - d - 0.01, tip + 1)]
    n = int(round((d - 2.0) / 0.5))
    grooves = [cut(cyl_y(LEG_R + 1, body0 + 1.5 + 1.7 * k, body0 + 2.3 + 1.7 * k), cyl_y(LEG_R - 0.5, body0 + 1.0 + 1.7 * k, body0 + 2.8 + 1.7 * k))
               for k in range(n)]
    return cut(s, *holes, *grooves)

# ---------------------------------------------------------------- print orientations
def print_pose(name, s):
    """Rotate/translate a part from the assembly frame to its print pose (z up, on the bed, centred)."""
    if name in ("platform", "post_clip", "nozzle_post") or name.startswith("test_nozzle"): s = s.rotate(O, X, 90)   # asm y -> print z
    bb = s.BoundingBox()
    return s.translate(Vector(-(bb.xmin + bb.xmax) / 2, -(bb.ymin + bb.ymax) / 2, -bb.zmin))

def build_new_parts():
    d = dict(platform=build_platform(), nozzle_post=build_nozzle_post(), post_clip=build_post_clip())
    for t in TEST_NOZZLES: d[f"test_nozzle_{t:.1f}mm".replace(".", "p")] = build_test_nozzle(t)
    return d

def post_clip_loc_y(): return BOSS_TOP                    # the clip sits on the boss top; the post hangs on it

if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for n, s in build_new_parts().items():
        assert s.isValid(), n
        print(f"{n:22s} solids={len(s.Solids())} vol={s.Volume():9.1f}  bbox={[round(v,1) for v in (s.BoundingBox().xlen, s.BoundingBox().ylen, s.BoundingBox().zlen)]}")
