#!/usr/bin/env python3
"""Free-jet path for the v8 BOTTOM jet: horizontal nozzle under the wheel, jet moving +x along y = -68 (pitch line).
Gravity pulls the jet down, i.e. AWAY from the shaft, so the exit sits 0.5 mm above the pitch line.
y(x) = y0 - g L^2 / (2 v^2),  L = x - x0  (mm, m/s; drag over 0.1 m is negligible).
Over the impact zone the jet centre must stay within 1.5 mm of y = -68 (test T1). Run: python3 jet_path.py"""
import math
import numpy as np

G_MM = 9810.0
RP = 68.0
X0, Y0 = -52.0, -67.5               # nozzle exit (pf_parts.X_EXIT, JET_Y_EXIT)
RA = 74.8                           # effective cup reach radius (REACH 1.10 x 68)
_S = math.sqrt(RA ** 2 - RP ** 2)   # where the cups first meet the jet line
ZONE = (-0.78 * _S, 0.44 * _S)      # impact zone, same proportions as the capture model shows for this wheel
TOL = 1.5

def y_at(x, v, x0=X0, y0=Y0):
    L = np.asarray(x, float) - x0; vm = v * 1000.0
    return y0 - G_MM * L ** 2 / (2 * vm ** 2)

def deviation(v, x0=X0, y0=Y0):
    xs = np.linspace(*ZONE, 111); y = y_at(xs, v, x0, y0)
    return float(np.max(np.abs(y + RP))), float(y.min()), float(y.max())

def band(tol=TOL):
    vs = np.arange(2.0, 8.01, 0.01); ok = [v for v in vs if deviation(v)[0] <= tol]
    return (min(ok), max(ok)) if ok else None

if __name__ == "__main__":
    print(f"Exit ({X0}, {Y0}) mm, impact zone x {ZONE[0]:.1f} to {ZONE[1]:.1f} mm, target y = -{RP} +-{TOL} mm")
    for v in (3.67, 4.25, 4.87, 5.64, 6.06):
        d, lo, hi = deviation(v); print(f"  jet {v:.2f} m/s: centre y {lo:.2f} to {hi:.2f} mm, worst error {d:.2f} mm")
    b = band(); print(f"  within {TOL} mm for jets from {b[0]:.2f} to {b[1]:.2f} m/s (every test nozzle)")
