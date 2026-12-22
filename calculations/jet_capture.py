"""Jet-capture + impact-angle model (work = force x cup velocity; friction is NOT counted as work) for a few-cup impulse wheel, with a FINITE jet width.
The round jet is split into parallel lines; each line (offset delta from the jet axis,
at distance Rp+delta from the wheel axis) is caught by a cup only while the cup's radial
line crosses it inside the cup's effective outer radius Ra. Energy per particle from
velocity triangles at the true impact angle (cup friction k, exit angle beta).
Weights: chord length of the round jet at each offset."""
import math, numpy as np

def _line(z, rho, lam, k, beta, n):
    """One jet line at unit distance from the axis; rho = Ra / line distance; lam = u/v on this line."""
    if rho <= 1.0:
        return 0.0
    phim = math.acos(1.0 / rho); D = 2 * math.pi / z; xs = math.tan(phim)
    tot = 0.0
    ts = np.linspace(0, 2 * xs, 1500)
    for j in range(n):
        phase = j / n * D; best = None
        for kk in range(-2, z + 2):
            ph = phase - kk * D + lam * ts
            ok = np.abs(ph) <= phim
            if not ok.any(): continue
            f = (-xs + ts) - np.tan(np.clip(ph, -1.5, 1.5))
            idx = np.where(ok[1:] & (f[:-1] < 0) & (f[1:] >= 0))[0]
            if len(idx) and (best is None or ts[idx[0] + 1] < best[0]):
                best = (ts[idx[0] + 1], ph[idx[0] + 1])
        if best is None: continue
        phi = best[1]
        ea = np.array([math.cos(phi), math.sin(phi), 0]); ep = np.array([-math.sin(phi), math.cos(phi), 0])
        Vb = lam / math.cos(phi) * ea; w1 = np.array([1.0, 0, 0]) - Vb
        wa, wp = w1 @ ea, w1 @ ep
        w2 = k * wa * (-math.cos(beta) * ea + math.sin(beta) * np.array([0, 0, 1])) + wp * ep
        c2 = Vb + w2
        tot += 2.0 * (np.array([1.0, 0, 0]) - c2) @ Vb      # work on the cup = momentum change . cup velocity (per 1/2 v^2)
    return tot / n

def eta(z, reach, lam, d_over_Rp, k=0.9, deflection=169.0, nlines=7, n=160):
    """Hydraulic efficiency (fraction). reach = Ra/Rp, lam = u/v at the pitch circle."""
    beta = math.radians(180 - deflection)
    offs = np.linspace(-0.5, 0.5, nlines + 2)[1:-1] * d_over_Rp      # offsets in units of Rp
    w = np.sqrt(np.maximum(0.25 * d_over_Rp ** 2 - offs ** 2, 0)); w /= w.sum()
    return float(sum(wi * _line(z, reach / (1 + o), lam * (1 + o), k, beta, n) for o, wi in zip(offs, w)))

if __name__ == "__main__":
    import sys
    dR = 8.0 / 68.0
    print(f"jet d/Rp = {dR:.3f}  (8 mm jet, 136 mm pitch circle)")
    for z in (8, 10, 12):
        best = (0,)
        for reach in np.arange(1.15, 1.46, 0.05):
            for lam in (0.36, 0.40, 0.44):
                e = eta(z, reach, lam, dR, n=90)
                if e > best[0]: best = (e, reach, lam)
        e = eta(z, best[1], best[2], dR, n=240)
        print(f"cups={z:2d}: best reach {best[1]:.2f}  u/v {best[2]:.2f}  eta_hyd {100*e:.1f}%")
