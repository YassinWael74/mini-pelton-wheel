#!/usr/bin/env python3
"""Tessellate the exact CAD parts and write viewer/model.glb (one mesh per part, one node per instance)."""
import numpy as np, trimesh, os
import nf_cad as C

def tess(shape, tol=0.04, ang=0.18):
    V, F = [], []
    for face in shape.Faces():                  # per-face vertices -> sharp edges stay sharp, curved faces stay smooth
        v, t = face.tessellate(tol, ang)
        if not t: continue
        off = sum(len(x) for x in V); V.append(np.array([p.toTuple() for p in v])); F.append(np.array(t) + off)
    return trimesh.Trimesh(np.vstack(V), np.vstack(F), process=False)

def mat4(loc):
    t = loc.wrapped.Transformation(); M = np.eye(4)
    for i in range(3):
        for j in range(4): M[i, j] = t.Value(i + 1, j + 1)
    return M

if __name__ == "__main__":
    parts = C.build_all()
    scene = trimesh.Scene(); done = set(); tri = 0
    for inst, pn, loc in C.placements(parts):
        if pn not in done:
            m = tess(parts[pn]); tri += len(m.faces)
            scene.add_geometry(m, geom_name=pn, node_name=inst, transform=mat4(loc)); done.add(pn)
        else:
            scene.graph.update(frame_from=scene.graph.base_frame, frame_to=inst, matrix=mat4(loc), geometry=pn)
    os.makedirs("viewer", exist_ok=True)
    data = scene.export(file_type="glb", include_normals=True)
    open("viewer/model.glb", "wb").write(data)
    print("unique triangles", tri, "nodes", len(scene.graph.nodes_geometry), "size KB", len(data) // 1024)
