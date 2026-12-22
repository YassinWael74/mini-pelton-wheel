#!/usr/bin/env python3
"""Final desk-rig assembly as one glTF: the printed rig (viewer/model.glb) + wood stand, tank, water, R385 pump (approx.),
coin bucket with 5 coins at its resting position, desk and a ruler with the start/finish marks. Units mm, assembly frame."""
import json, math, numpy as np, trimesh
from trimesh.transformations import rotation_matrix as R, translation_matrix as T
import nf_pelton as P, desk_stand as D

sc = trimesh.load("viewer/model.glb")
def add(mesh, name):
    sc.add_geometry(mesh, node_name=name, geom_name=name)

S = D.stand_boxes()
add(S["base"], "wood_base"); add(S["cleat"], "wood_cleat"); add(S["plank"], "wood_plank")
add(S["cheeks"][0], "wood_side_L"); add(S["cheeks"][1], "wood_side_R")
add(S["tank"], "tank"); add(S["water"], "water")

# desk: top slab + two legs (74 cm desk), floor at y = DESK_Y - 740
DESK_H = 740.0; FLOOR = D.DESK_Y - DESK_H
box = lambda x, y, z: trimesh.creation.box(bounds=[[x[0], y[0], z[0]], [x[1], y[1], z[1]]])
add(box((-700, 420), (D.DESK_Y - 25, D.DESK_Y), (-650, 0)), "desk_top")
for i, x in enumerate((-680, 360)): add(box((x, x + 40), (FLOOR, D.DESK_Y - 25), (-60, -20)), f"desk_leg_{i+1}")

# R385 pump (approximate): lying on the desk beside the base board, axis along x; inlet barb axial (+x), outlet barb up
py, pz = D.DESK_Y + 18.0, -40.0
motor = trimesh.creation.cylinder(radius=14.0, segment=[[-262, py, pz], [-218, py, pz]], sections=48)
head = trimesh.creation.cylinder(radius=18.0, segment=[[-218, py, pz], [-190, py, pz]], sections=48)
inlet = trimesh.creation.cylinder(radius=4.0, segment=[[-190, py, pz], [-176, py, pz]], sections=24)
outlet = trimesh.creation.cylinder(radius=4.0, segment=[[-204, py + 17, pz], [-204, py + 31, pz]], sections=24)
ears = box((-222, -218), (py - 24, py + 24), (pz - 4, pz + 4))
tabs = [box((-264, -262), (py - 3, py + 3), (pz + s * 6 - 1.5, pz + s * 6 + 1.5)) for s in (-1, 1)]
add(trimesh.util.concatenate([motor, ears] + tabs), "pump_motor"); add(trimesh.util.concatenate([head, inlet, outlet]), "pump_head")

# coin bucket at rest: bottom 10 mm above the floor, under the string
bk, H = D.build_bucket(); bucket = P.to_tm(bk)
bucket.apply_transform(R(-math.pi / 2, [1, 0, 0])); bucket.apply_translation([D.STRING_X, FLOOR + 10 - bucket.bounds[0, 1], D.STRING_Z[0]])
add(bucket, "coin_bucket")
y0 = FLOOR + 10 + D.B_FLOOR
for k in range(5):
    ring = trimesh.creation.annulus(r_min=9.0, r_max=12.55, height=2.0, sections=64); ctr = trimesh.creation.cylinder(radius=9.0, height=2.0, sections=48)
    for m in (ring, ctr): m.apply_transform(R(-math.pi / 2, [1, 0, 0])); m.apply_translation([D.STRING_X, y0 + 1.0 + 2.1 * k, D.STRING_Z[0]])
    add(ring, f"coin_ring_{k+1}"); add(ctr, f"coin_centre_{k+1}")

# ruler stick on the floor behind the string with the start / finish marks (bucket bottom crosses them)
add(box((40, 52), (FLOOR, D.DESK_Y - 40), (88, 100)), "ruler")
for nm, yy in (("mark_start", FLOOR + 10 + 250), ("mark_finish", FLOOR + 10 + 550)):
    add(box((20, 60), (yy - 1.5, yy + 1.5), (86, 102)), nm)

meta = dict(FLOOR=FLOOR, DESK_Y=D.DESK_Y, STRING=[D.STRING_X, D.STRING_Z[0]], BUCKET_REST=FLOOR + 10, BUCKET_H=H + D.BAIL_TOP,
            START=FLOOR + 10 + 250, FINISH=FLOOR + 10 + 550, PUMP=[py, pz], WATER_Y=D.WATER_Y, NOZZLE=[-52.0, -67.5])
out = sc.export(file_type="gltf", embed_buffers=True)
data = out["model.gltf"] if isinstance(out, dict) else out
j = json.loads(data); j.setdefault("extras", {})["rig"] = meta
json.dump(j, open("viewer_desk/model.json", "w"), separators=(",", ":"))
sc.export("viewer_desk/desk_rig.glb")
print(json.dumps(meta), len(sc.graph.nodes_geometry), "nodes")
