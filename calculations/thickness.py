#!/usr/bin/env python3
"""Local wall thickness of a mesh: from points spread over the surface, cast a ray inward (against the surface normal)
and measure how far it travels through plastic. Knife edges (bowl rims, splitter tip) show up as thin on purpose.
Used by validate_pf.py. Run alone: python3 thickness.py stl/pelton_cup.stl"""
import sys, numpy as np, trimesh

def thickness(m, n=6000, seed=1):
    pts, fi = trimesh.sample.sample_surface_even(m, n, seed=seed)
    nrm = m.face_normals[fi]; org = pts - nrm * 1e-3
    loc, ri, _ = m.ray.intersects_location(org, -nrm, multiple_hits=True)
    t = np.full(len(pts), np.nan)
    if len(loc):
        d = np.linalg.norm(loc - org[ri], axis=1); ok = d > 1e-3
        for r, dd in zip(ri[ok], d[ok]):
            if np.isnan(t[r]) or dd < t[r]: t[r] = dd
    return pts, t

def near_sharp_edges(m, pts, ang_deg=40.0, dist=0.6):
    """Points closer than dist to a convex edge sharper than ang_deg (ridge tips, groove lips, clip ends, chamfer corners).
    A ray cast from there grazes the corner and reads 'thin' although the wall behind it is full; a real thin wall still
    shows, because most of its face lies further than dist from any edge."""
    from scipy.spatial import cKDTree
    sel = (m.face_adjacency_angles > np.radians(ang_deg)) & m.face_adjacency_convex
    e = m.face_adjacency_edges[sel]
    if not len(e): return np.zeros(len(pts), bool)
    a, b = m.vertices[e[:, 0]], m.vertices[e[:, 1]]
    k = np.maximum(1, np.ceil(np.linalg.norm(b - a, axis=1) / 0.15)).astype(int)
    smp = np.concatenate([a[i] + np.outer(np.linspace(0, 1, k[i] + 1), b[i] - a[i]) for i in range(len(a))])
    return cKDTree(smp).query(pts)[0] < dist

def summary(m, edge_ok=None, n=6000, skip_corners=True):
    """Share of the surface (by area) where the wall is under 1.2 / 1.6 / 2.0 mm, and the thinnest 1 % value.
    edge_ok(points) -> bool mask of points that are meant to be knife edges (excluded). skip_corners leaves out points
    within 0.6 mm of a sharp convex edge (see near_sharp_edges)."""
    pts, t = thickness(m, n)
    keep = ~np.isnan(t)
    if edge_ok is not None: keep &= ~edge_ok(pts)
    if skip_corners: keep &= ~near_sharp_edges(m, pts)
    tt = t[keep]
    return dict(p1=float(np.percentile(tt, 1)), under_1p2=float(np.mean(tt < 1.2)), under_1p6=float(np.mean(tt < 1.6)),
                under_1p9=float(np.mean(tt < 1.9)), under_2p0=float(np.mean(tt < 2.0)), n=int(keep.sum()))

if __name__ == "__main__":
    for f in sys.argv[1:]:
        print(f, {k: round(v, 3) if isinstance(v, float) else v for k, v in summary(trimesh.load(f)).items()})
