"""Validate the platform rig v8: printability of every STL, wall thickness, assembly interference, rotating sweep,
snap strains, strength (operating loads and a 10 N handling push), jet aim budget."""
import glob, os, math, json
import numpy as np, trimesh
from collections import Counter
from manifold3d import Manifold, Mesh
import nf_pelton as P, pf_parts as F, pf_build as B

def nm_edges(m): return sum(1 for v in Counter(map(tuple, m.edges_sorted)).values() if v != 2)
def walls(m, n=8000):
    pts, fid = trimesh.sample.sample_surface_even(m, n, seed=0)
    nrm = m.face_normals[fid]; o = pts - nrm * 1e-4
    loc, ir, it = m.ray.intersects_location(o, -nrm, multiple_hits=False)
    t = np.full(len(pts), np.nan); d = np.linalg.norm(loc - o[ir], axis=1)
    opp = np.einsum("ij,ij->i", nrm[ir], m.face_normals[it]) < -0.5
    t[ir[opp]] = d[opp]; return t
def overhang(m):
    """Faces steeper than ~46 deg (45-deg chamfers pass). 'free' = nothing printed within 10 mm below the face; the rest are
    ceilings of round channels (8 mm and smaller), which bridge without support."""
    zmin = m.bounds[0][2]
    k = (m.face_normals[:, 2] < -0.72) & (m.triangles_center[:, 2] > zmin + 0.05)
    idx = np.where(k)[0]; free = np.ones(len(idx), bool)
    if len(idx):
        org = m.triangles_center[idx] - np.array([0, 0, 1e-3])
        loc, ri, _ = m.ray.intersects_location(org, np.tile([0, 0, -1.0], (len(idx), 1)), multiple_hits=False)
        if len(loc): free[ri[(org[ri, 2] - loc[:, 2]) < 10.0]] = False
    return (round(100 * m.area_faces[k].sum() / m.area, 2), round(float(m.area_faces[k].sum()), 1),
            round(float(m.area_faces[idx[free]].sum()), 1))

def layer_step(m, lh=0.16, first=0.2):
    """Largest distance any layer sticks out past the layer below (mm). Under half a 0.42 line (0.21) prints without support."""
    from shapely.ops import unary_union
    zs = [first / 2] + list(np.arange(first + lh / 2, m.bounds[1, 2], lh))
    secs = m.section_multiplane(plane_origin=[0, 0, 0], plane_normal=[0, 0, 1], heights=zs)
    P_ = [unary_union(q.polygons_full) if q is not None else None for q in secs]; worst = 0.0
    for a, b in zip(P_[:-1], P_[1:]):
        if a is None or b is None: continue
        for d in np.arange(0.0, 1.0, 0.005):
            if b.difference(a.buffer(d)).area < 1e-5: worst = max(worst, d); break
    return round(float(worst), 3)

BODIES = {"cup_pins_x24.stl": 24}                                    # one plate of separate pins
rows = []
for f in sorted(glob.glob("stl/*.stl")):
    m = trimesh.load(f); t = walls(m); ok = ~np.isnan(t)
    oh = overhang(m)
    r = dict(part=os.path.basename(f), watertight=bool(m.is_watertight), nonmanifold=nm_edges(m), bodies=len(m.split(only_watertight=False)),
             size=[round(float(x), 1) for x in m.extents], fits_bed=bool(all(m.extents <= 180)),
             overhang_pct=oh[0], overhang_mm2=oh[1], overhang_free_mm2=oh[2])
    if oh[2] > 0: r["max_layer_step_mm (OK under 0.21)"] = layer_step(m)   # info (post: leg underside over its fin; test nozzles: grooves)
    rows.append(r)
    ok = r["watertight"] and r["nonmanifold"] == 0 and r["bodies"] == BODIES.get(r["part"], 1) and r["fits_bed"]
    if r["part"] == "cup_pins_x24.stl": ok = ok and r["max_layer_step_mm (OK under 0.21)"] <= 0.21   # v8.2 pins: must print bare
    print(("OK " if ok else "!! ") + json.dumps(r))

# ---------------- assembly
parts = B.all_cad()
def to_mf(s):
    tm = B.cq_to_tm(s, tol=0.03, ang=0.2)
    return Manifold(Mesh(vert_properties=np.asarray(tm.vertices, np.float32), tri_verts=np.asarray(tm.faces, np.uint32)))
inst = {}
for name, pn, loc in B.placements():
    if pn in ("pelton_cup", "filament_pin", "cup_pin", "wheel_disc", "spool", "steel_rod"): continue
    inst[name] = to_mf(parts[pn].moved(loc))
union = lambda ks: Manifold.batch_boolean([inst[k] for k in ks], OpType_add)
from manifold3d import OpType; OpType_add = OpType.Add
MP, _ = P.build_assembly(d_jet=3.0)                     # rotor parts: the manifold geometry the STLs come from
G = dict(cups=MP["cups"], pins=MP["pins"], disc=MP["disc"], spool=MP["spool"], rod=MP["rod"], m3_hub=inst["m3_hub"],
         m3_spool=inst["m3_spool"], bearing_1=inst["bearing_1"], bearing_2=inst["bearing_2"], platform=inst["platform"],
         post=inst["nozzle_post"], post_clip=inst["post_clip"])
A = {}
intended = {("post", "post_clip"): "post clip grips its groove",
            ("rod", "bearing_1"): "bearing bore sits on the rod (tessellation contact)", ("rod", "bearing_2"): "bearing bore sits on the rod (tessellation contact)",
            ("disc", "m3_hub"): "M3 screw cuts its thread in the 2.6 mm pilot", ("spool", "m3_spool"): "M3 screw cuts its thread in the 2.6 mm pilot",
            ("rod", "m3_hub"): "screw tip presses the rod (contact)", ("rod", "m3_spool"): "screw tip presses the rod (contact)"}
names = list(G)
for i, a in enumerate(names):
    for b in names[i + 1:]:
        v = (G[a] ^ G[b]).volume()
        if v > 1e-3: A[f"overlap_{a}_{b}_mm3"] = f"{v:.3f}" + (f" (intended: {intended[(a, b)]})" if (a, b) in intended else "")
A["unintended_overlaps"] = [k for k, v in A.items() if k.startswith("overlap") and "intended" not in v]
# rotating sweep vs everything static
rot = ["cups", "disc", "spool", "rod", "pins", "m3_hub", "m3_spool"]; stat = ["platform", "post", "post_clip"]
def vol_pts(m, n):
    g = m.to_mesh(); tm = trimesh.Trimesh(np.asarray(g.vert_properties)[:, :3], np.asarray(g.tri_verts)); lo, hi = tm.bounds
    p = np.random.default_rng(1).uniform(lo, hi, size=(n, 3)); return p[tm.contains(p)]
rp = np.vstack([vol_pts(G[k], 90000) for k in rot]); rr, zz = np.hypot(rp[:, 0], rp[:, 1]), rp[:, 2]
zb = np.arange(zz.min() - 1, zz.max() + 1, 0.5); rmax = np.full(len(zb), -1.0); rmin = np.full(len(zb), 1e9)
idx = np.digitize(zz, zb)
for i in np.unique(idx):
    s_ = idx == i; rmax[i - 1] = max(rmax[i - 1], rr[s_].max()); rmin[i - 1] = min(rmin[i - 1], rr[s_].min())
for k in stat:
    sp = vol_pts(G[k], 150000); sr, sz = np.hypot(sp[:, 0], sp[:, 1]), sp[:, 2]
    j = np.clip(np.digitize(sz, zb) - 1, 0, len(zb) - 1); inside = (sz >= zb[0]) & (sz <= zb[-1])
    gap = sr - rmax[j]
    A[f"sweep_hits_{k}"] = int((inside & (sr <= rmax[j] + 0.3) & (sr >= rmin[j] - 0.3)).sum())
    A[f"sweep_clearance_{k}_mm"] = round(float(np.min(np.where(inside & (sr > rmax[j]), gap, 99))), 2)
# clearances and jet geometry
p = P.cup_params()
A["cup_side_to_splash_wall_mm"] = round(F.WALL_Z - p["zh"], 2)
A["cup_tip_radius_mm"] = round(F.TIP_R, 1)
A["nozzle_exit_xy_mm"] = [F.X_EXIT, F.JET_Y_EXIT]
A["nozzle_tip_body_to_cup_tip_circle_mm"] = round(math.hypot(F.X_EXIT, F.JET_Y_EXIT) - F.TIP_R_N - F.TIP_R, 2)
A["nozzle_exit_to_cups_along_jet_mm"] = round(-math.sqrt(F.TIP_R ** 2 - F.JET_Y_EXIT ** 2) - F.X_EXIT, 1)
import jet_path as JP, predict as PR, simulate as SIM
for dmm in PR.NOZZLES_MM:
    Qd, _, vd, _ = PR.jet(dmm / 1000)
    A[f"jet_{dmm}mm_{vd:.2f}m_s_error_over_cups_mm (T1 limit 1.5)"] = round(JP.deviation(vd)[0], 2)
# aim error budget of the post (worst case)
lug_clr = (F.LUG_HOLE_D - F.LUG_PIN_D) / 2
th = lug_clr / F.LUG_Z
lever = (F.X_EXIT - F.XR) + (np.mean(JP.ZONE) - F.X_EXIT)
A["post_rotation_play_deg (lug pin)"] = round(math.degrees(th), 2)
A["jet_sideways_error_at_cups_mm (worst; aim gauge checks +-0.3, tape on the pin adjusts)"] = round(th * lever, 2)
tilt = 2 * F.HOLE_CLR / (F.BOSS_TOP - (F.PLATE_TOP - F.PLATE_T))
A["post_tilt_in_guide_deg (worst)"] = round(math.degrees(math.atan(tilt)), 2)
A["jet_height_error_at_cups_mm (worst; T1 limit 1.5)"] = round(tilt * lever, 2)
# spool capacity: the whole string run must lie in ONE layer on the straight core
SL = P.spool_layout(); d_str = 0.5
turns = (PR.H_LIFT_M + SIM.RUNUP + 0.05) / (2 * math.pi * PR.SPOOL_R_M)
A["spool_straight_core_mm"] = round(SL["straight_core"], 1); A["spool_turns_needed (h + run-up + 5 cm)"] = round(turns, 1)
A["spool_width_needed_0.5mm_string_mm"] = round(turns * d_str, 1); A["spool_single_layer_ok"] = bool(turns * d_str <= SL["straight_core"])
A["spool_core_wall_over_rod_mm"] = round(P.SPOOL_R1 - P.BORE_D / 2, 2)
A["rod_length_needed_mm (disc front face to 2 mm past bearing 2)"] = round(P.shaft_layout()["b2"][1] + 2 + P.DISC_T / 2, 1)
A["hub_to_wall_slot_mm"] = round(F.WALL_SLOT_HW - P.HUB_D / 2, 2)
A[f"string_x_in_slot (ccw wheel: x = +{1000 * PR.SPOOL_R_M:.2f})"] = F.STRING_SLOT[0][0] < 1000 * PR.SPOOL_R_M < F.STRING_SLOT[0][1]
# snap fits (curved-beam estimates)
def ring_strain(delta, w, R): return 100 * delta * w / (3 * math.pi * R ** 2)
half = math.radians(F.MOUTH_DEG / 2); chord = 2 * F.SEAT_R * math.sin(half)
arc = math.radians(45 + (90 - F.MOUTH_DEG / 2)); Lfree = (F.SEAT_R + F.ARM_T / 2) * arc; dlt = (P.BRG_OD - chord) / 2
A["bearing_seat_mouth_mm"] = round(chord, 2); A["bearing_seat_wrap_deg"] = 360 - F.MOUTH_DEG
A["bearing_seat_snap_strain_pct"] = round(100 * 3 * F.ARM_T * dlt / (2 * Lfree ** 2), 2)
A["post_clip_strain_pct"] = round(ring_strain(2 * F.GROOVE_R - F.RCLIP_GAP, (F.RCLIP_OD - F.RCLIP_ID) / 2, (F.RCLIP_OD + F.RCLIP_ID) / 4), 2)
A["PETG_yield_strain_pct"] = "~2.5"
# ---------------- strength (worst pump = label curve; PETG design allowables: 30 MPa along the lines, 10 MPa across layers)
ST = {}
SIG_IN, SIG_Z = 30.0, 10.0
Ql, _, vl, _ = PR.jet(PR.D_MM / 1000, "label")
F_jet = PR.RHO * Ql * vl * 2.0                                      # stalled cup turning the jet back 180 deg (upper bound)
run = SIM.run(m=1e-6, pump="label", build="best"); w_run = 1.2 * run["omega"]   # runaway speed + 20 %
cup_tm = P.to_tm(P.build_cup()[0]); m_cup = cup_tm.volume * 1.27e-6     # kg, solid PETG
F_cen = m_cup * w_run ** 2 * P.cup_params()["Rc"] / 1000
ST["jet_force_on_one_cup_N (stalled, label pump)"] = round(F_jet, 3)
ST["runaway_rpm (+20 %)"] = round(w_run * 30 / math.pi)
ST["cup_mass_g"] = round(1000 * m_cup, 2)
ST["centrifugal_force_per_cup_N"] = round(F_cen, 3)
# v8.2 printed pin: 1.85 mm round with flats 1.6 mm apart, printed lying flat -> the shear planes cut across the lines.
r_p, h_p = P.PPIN_D / 2, P.PPIN_H / 2
th_p = 2 * math.acos(h_p / r_p); A_pin = math.pi * r_p ** 2 - 2 * (r_p ** 2 / 2) * (th_p - math.sin(th_p))
TAU_PIN = 0.5 * SIG_IN                                               # shear allowable across the lines: half of 30 MPa
tau_pin = (F_jet + F_cen) / (2 * A_pin)
ST["pin_area_mm2 (printed, 1.85 mm with flats)"] = round(A_pin, 3)
ST["pin_shear_MPa (printed pin, double shear, stalled jet + centrifugal)"] = round(tau_pin, 3)
ST["pin_safety_factor (15 MPa across the lines)"] = round(TAU_PIN / tau_pin)
tau_poke = 10.0 / (2 * A_pin)                                        # if the whole 10 N push went through the pin
ST["pin_shear_MPa (10 N push, all through the pin)"] = round(tau_poke, 2); ST["pin_safety_factor_10N (15 MPa)"] = round(TAU_PIN / tau_poke, 1)
ST["pin_fit_mm (radial gap in the 2.0 mm drilled hole)"] = round((P.PIN_D - P.PPIN_D) / 2, 3)
jaw = P.DISC_T / 2 + P.SLOT_CLEAR / 2 + P.TAB_JAW; t_tab = P.CUP_T + P.WALL + P.TAB_BACK
I_jaws = 2 * P.TAB_JAW * t_tab ** 3 / 12                            # bending about the radial-axial plane (tangential load)
POKE = 10.0                                                          # a deliberate 10 N finger push on a cup tip
lever_tab = (P.cup_params()["r_out"] + P.WALL) - P.DISC_R
sig_tab = POKE * lever_tab * (t_tab / 2) / I_jaws
ST["tab_bending_MPa (10 N push on a cup tip, at the disc rim)"] = round(sig_tab, 2)
ST["tab_safety_factor (stress runs along the lines: 30 MPa)"] = round(SIG_IN / sig_tab, 1)
ST["tab_safety_factor_in_operation"] = round(SIG_IN / ((F_jet + F_cen) * lever_tab * (t_tab / 2) / I_jaws))
ST["disc_tear_out_MPa (4 mm ligament, 3.2 mm disc)"] = round((F_jet + F_cen) / (2 * (P.DISC_R - P.PIN_R - P.PIN_D / 2) * P.DISC_T), 3)
I_leg = math.pi * ((2 * F.LEG_R) ** 4 - F.POST_BORE ** 4) / 64
sig_leg = POKE * (F.X_EXIT - (F.XR + F.POST_BEND_R)) * F.LEG_R / I_leg
ST["nozzle_leg_bending_MPa (10 N push at the tip; also braced by the fin)"] = round(sig_leg, 2)
ST["nozzle_leg_safety_factor (along the lines)"] = round(SIG_IN / sig_leg, 1)
I_post = math.pi * (2 * F.TUBE_R) ** 4 / 64
sig_post = POKE * ((F.PLATE_TOP - F.PLATE_T) - F.JET_Y_EXIT + (F.X_EXIT - F.XR)) * F.TUBE_R / I_post   # at the guide exit, both levers summed
ST["post_bending_MPa (10 N push at the nozzle, across layers)"] = round(sig_post, 2)
ST["post_safety_factor (across layers: 10 MPa)"] = round(SIG_Z / sig_post, 1)
F_lug = POKE * (F.X_EXIT - F.XR) / F.LUG_Z                       # 10 N sideways push at the nozzle tip, all taken by the lug pin
lev_pin = (F.PLATE_TOP - F.PLATE_T - F.SHOULDER_Y) + (F.PIN_TOP - 0.6 - (F.PLATE_TOP - F.PLATE_T)) / 2
sig_pin = 32 * F_lug * lev_pin / (math.pi * F.LUG_PIN_D ** 3)
ST["lug_pin_force_N (10 N sideways push at the tip)"] = round(F_lug, 1)
ST["lug_pin_bending_MPa (across layers)"] = round(sig_pin, 2); ST["lug_pin_safety_factor (10 MPa)"] = round(SIG_Z / sig_pin, 1)
Wb = math.pi * (F.BARB_SHANK ** 4 - F.BARB_BORE ** 4) / (32 * F.BARB_SHANK)      # barb root, at the ridge valleys
sig_barb = POKE * F.BARB_LEN / Wb
ST["barb_bending_MPa (10 N sideways hose pull, across layers)"] = round(sig_barb, 2); ST["barb_safety_factor (10 MPa)"] = round(SIG_Z / sig_barb, 1)
# shaft: 8 mm stainless rod (v8.1). Worst handling case: 10 N pushed axially on a cup tip = a bending moment F * r_tip
# carried by the rod from the disc to bearing 1; the old printed shaft took 16-19 MPa across its layers here (SF 0.5).
r_tip = P.cup_params()["r_out"] + P.WALL; Sx = P.shaft_layout()
z_b1, z_b2 = sum(Sx["b1"]) / 2, sum(Sx["b2"]) / 2
M_ax = POKE * r_tip; M_rad = POKE * z_b1; W_rod = math.pi * P.ROD_D ** 3 / 32
ST["rod_bending_MPa (10 N axial push on a cup tip)"] = round(M_ax / W_rod, 1)
ST["rod_safety_factor (stainless, 205 MPa yield)"] = round(205 / (M_ax / W_rod), 1)
ST["rod_bending_MPa (10 N radial push on a cup tip)"] = round(M_rad / W_rod, 1)
ST["bearing_seat_reaction_N (10 N axial push)"] = round(M_ax / (z_b2 - z_b1), 1)
W_hub = math.pi * (P.HUB_D ** 4 - P.BORE_D ** 4) / (32 * P.HUB_D)
ST["hub_root_bending_MPa (10 N axial push, across layers)"] = round(M_ax / W_hub, 2); ST["hub_safety_factor (10 MPa)"] = round(SIG_Z / (M_ax / W_hub), 1)
T_stall = PR.RHO * Ql * vl * (1 - 0.9 * math.cos(math.radians(P.DEFLECTION))) * P.RP / 1000   # N m, jet held still (label pump)
T_screw = 2 * 0.2 * 100.0 * P.ROD_D / 2 / 1000                    # N m: snug M3 (100 N), friction at the tip and the opposite bore wall
ST["stall_torque_mNm (label pump)"] = round(1000 * T_stall, 1)
ST["M3_lock_screw_torque_capacity_mNm (snug, 100 N)"] = round(1000 * T_screw); ST["lock_screw_safety_factor"] = round(T_screw / T_stall, 1)
ST["jet_reaction_N"] = round(PR.RHO * Ql * vl, 3)
A["strength"] = ST
# ---------------- wall thickness (ray-cast through every STL; cup knife edges at the face plane are left out on purpose, and
# points within 0.6 mm of a sharp convex corner, where the ray grazes the corner, are skipped: see thickness.near_sharp_edges)
import thickness as TK
WT = {}
for f in sorted(glob.glob("stl/*.stl")):
    m = trimesh.load(f); n = os.path.basename(f)[:-4]
    edge = None
    if n in ("pelton_cup",):
        zface = m.bounds[1][2]
        edge = lambda pts, zf=zface: pts[:, 2] > zf - 0.7            # bowl rims and splitter tip (top of the print)
    r = TK.summary(m, edge_ok=edge, n=5000)
    WT[n] = dict(thinnest_1pct_mm=round(r["p1"], 2), share_under_1p6mm=round(r["under_1p6"], 3), share_under_1p9mm=round(r["under_1p9"], 3))
A["wall_thickness"] = WT
# hydraulic losses in the post at the design flow
Q = PR.jet(PR.D_MM / 1000)[0]; A["design_flow_L_min"] = round(Q * 6e4, 2)
A["post_loss_m"] = round(PR.riser_loss(Q), 4)
A["bend_R_over_d"] = round(F.POST_BEND_R / F.POST_BORE, 2)
print(json.dumps(A, indent=1))
json.dump(dict(parts=rows, assembly=A), open("validation.json", "w"), indent=1)
