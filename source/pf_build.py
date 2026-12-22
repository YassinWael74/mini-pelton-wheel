#!/usr/bin/env python3
"""Build everything for the platform rig v8 (3 mm bottom jet, 20 small cups): STL (print pose), STEP (design frame),
assembly STEP + GLB. Wheel parts come from nf_pelton.py (STL) / nf_cad.py (STEP); platform, nozzle post, clip and test
nozzles from pf_parts.py. v8.1: 8 mm steel rod shaft (bought) with a printed spool sleeve and two M3 x 6 lock screws.
v8.2: printed cup pins (cup_pins_x24.stl) instead of filament pins."""
import os, re, shutil, numpy as np, trimesh
import cadquery as cq
from cadquery import Vector, Location
import nf_pelton as P, nf_cad as C, pf_parts as F

ROOT = os.path.dirname(os.path.abspath(__file__))
STL, STEP = os.path.join(ROOT, "stl"), os.path.join(ROOT, "step")
O, Z, X, Y = Vector(0, 0, 0), Vector(0, 0, 1), Vector(1, 0, 0), Vector(0, 1, 0)
COL = dict(C.COLORS, cup_pin=(0.15, 0.17, 0.2), platform=(0.72, 0.76, 0.82), post_clip=(0.9, 0.2, 0.2), nozzle_post=(0.98, 0.6, 0.3))
for _t in F.TEST_NOZZLES: COL[f"test_nozzle_{_t:.1f}mm".replace(".", "p")] = (0.16, 0.62, 0.56)
OLD = ("riser", "nozzle_head", "cup_pin.", "cup_pin_", "shaft_spool", "snap_clip")   # parts v8.1 no longer uses (printed shaft + its clip -> steel rod)

def cq_to_tm(s, tol=0.03, ang=0.15):
    """Whole-shape tessellation (shared edges mesh once, so the result is watertight in any pose)."""
    v, t = s.tessellate(tol, ang)
    m = trimesh.Trimesh(np.array([p.toTuple() for p in v]), np.array(t), process=True); m.merge_vertices(); return m

def placements():
    """(instance, part, Location) for the platform rig."""
    S = P.shaft_layout(); L = []
    for k in range(P.N_CUPS):
        L.append((f"cup_{k + 1:02d}", "pelton_cup", Location(O, Z, 360.0 * k / P.N_CUPS) * (Location() if P.ROTATION == "ccw" else Location(O, X, 180))))
    for k, (x, y) in enumerate(P.pin_positions()):
        L.append((f"pin_{k + 1:02d}", "cup_pin", Location(Vector(x, y, 0))))
    SL = P.spool_layout()
    L += [("wheel_disc", "wheel_disc", Location()), ("spool", "spool", Location()), ("steel_rod", "steel_rod", Location()),
          ("m3_hub", "m3_screw", Location(Vector(P.ROD_D / 2, 0, P.HUB_SCREW_Z))),
          ("m3_spool", "m3_screw", Location(Vector(P.ROD_D / 2, 0, SL["screw_z"]))),
          ("bearing_1", "bearing_608ZZ", Location(Vector(0, 0, S["b1"][0]))),
          ("bearing_2", "bearing_608ZZ", Location(Vector(0, 0, S["b2"][0]))),
          ("platform", "platform", Location()), ("nozzle_post", "nozzle_post", Location()),
          ("post_clip", "post_clip", Location(Vector(F.XR, F.post_clip_loc_y(), 0)))]
    return L

def all_cad():
    old = C.build_all()
    keep = {k: old[k] for k in ("pelton_cup", "wheel_disc", "spool", "steel_rod", "m3_screw", "aim_gauge", "bearing_608ZZ")}
    keep["cup_pin"] = old["cup_pin"]                                            # v8.2: printed pin
    keep.update(F.build_new_parts()); return keep

if __name__ == "__main__":
    for d in (STL, STEP): os.makedirs(d, exist_ok=True)
    parts = all_cad()
    # STL: rotor parts from the manifold build (nf_pelton), new parts from CadQuery
    cup, _ = P.build_cup()
    P.export(P.on_bed(cup.rotate([-90, 0, 0])), f"{STL}/pelton_cup.stl")
    P.export(P.on_bed(P.build_aim_gauge().rotate([90 if P.ROTATION == "ccw" else -90, 0, 0])), f"{STL}/aim_gauge.stl")   # plate on the bed
    P.export(P.on_bed(P.build_disc()), f"{STL}/wheel_disc.stl")
    P.export(P.on_bed(P.build_spool()[0]), f"{STL}/spool.stl")                 # upright, near (Ø10.5) end down
    P.export(P.build_pin_plate(), f"{STL}/cup_pins_x24.stl")                    # v8.2: 24 printed pins, lying flat
    for dd in (STL, STEP):
        for f in os.listdir(dd):
            if f.startswith(OLD) or f.startswith("test_nozzle"): os.remove(f"{dd}/{f}")   # v7 riser/heads/printed pins
    for n in ["platform", "nozzle_post", "post_clip"] + [k for k in parts if k.startswith("test_nozzle")]:
        cq_to_tm(F.print_pose(n, parts[n]), tol=0.02).export(f"{STL}/{n}.stl")
    # STEP per part (design frame)
    for n, s in parts.items():
        assert s.isValid(), n; cq.exporters.export(s, f"{STEP}/{n}.step")
    # assembly STEP + preview STL + GLB
    asm = cq.Assembly(name="MEP213s_Pelton_platform_rig")
    meshes = []
    for inst, pn, loc in placements():
        asm.add(parts[pn], name=inst, loc=loc, color=cq.Color(*COL.get(pn, (0.7, 0.7, 0.7))))
    f = f"{STEP}/MEP213s_Pelton_platform_assembly.step"; asm.save(f)
    s = open(f).read()
    for a, b in {"cup_01": "pelton_cup", "pin_01": "cup_pin", "bearing_1": "bearing_608ZZ"}.items():
        s = re.sub(rf"PRODUCT\('{a}','{a}'", f"PRODUCT('{b}','{b}'", s)
    open(f, "w").write(s)
    # GLB (one mesh per part, one node per instance) for the 3D viewer
    import build_glb as BG
    scene = trimesh.Scene(); done = set()
    for inst, pn, loc in placements():
        M = BG.mat4(loc)
        if pn not in done: scene.add_geometry(BG.tess(parts[pn]), geom_name=pn, node_name=inst, transform=M); done.add(pn)
        else: scene.graph.update(frame_from=scene.graph.base_frame, frame_to=inst, matrix=M, geometry=pn)
    os.makedirs(f"{ROOT}/viewer", exist_ok=True)
    open(f"{ROOT}/viewer/model.glb", "wb").write(scene.export(file_type="glb", include_normals=True))
    shutil.copy(f"{ROOT}/viewer/model.glb", f"{STEP}/MEP213s_Pelton_platform_assembly.glb")
    print("ok:", sorted(os.listdir(STL)))
