#!/usr/bin/env python3
"""Regression tests for the models (review I-6). Run: python3 tests.py   (about 1 minute; needs only numpy)
Each test prints PASS/FAIL; the exit code is the number of failures."""
import math, json, sys
import numpy as np
import predict as PR, simulate as SIM, jet_path as JP, jet_capture as JC

fails = 0
def check(name, ok, detail=""):
    global fails
    fails += 0 if ok else 1
    print(f"{'PASS' if ok else 'FAIL'}  {name}" + (f"  ({detail})" if detail else ""))

T = json.load(open("eta_tables.json"))
lam = np.arange(41) * T["lam_step"]

# 1. capture efficiency never beats the ideal (Euler) limit 2 lam (1 - lam)(1 + k cos beta). The jet has a width, so each
#    jet line sees its own lam_o = lam (1 + o), o = offset / Rp within +-d/(2 Rp): the bound is the best line's limit.
k, beta = 0.9, math.radians(180 - 169.0)
def euler(l, d):
    o = np.linspace(-d / (2 * T["Rp_mm"]), d / (2 * T["Rp_mm"]), 41); lo = np.outer(l, 1 + o)
    return np.max(2 * lo * (1 - lo) * (1 + k * math.cos(beta)), axis=1)
worst = max(float(np.max(np.array(row) - euler(lam, float(d)))) for d, row in T["eta"].items())
check("eta_hyd <= Euler limit (line by line) for every table row", worst <= 1e-6, f"worst margin {worst:.2e}")
check("peak eta_hyd below the ideal 0.5 (1 + k cos beta)", max(max(r) for r in T["eta"].values()) < 0.5 * (1 + k * math.cos(beta)))

# 2. the tables regenerate identically (spot points, full resolution)
pts = [("3", 19), ("3", 8), ("2", 12), ("4", 18)]
err = max(abs(JC.eta(T["z"], T["reach"], lam[i], float(d) / T["Rp_mm"], n=160) - T["eta"][d][i]) for d, i in pts)
check("eta tables regenerate (spot check)", err < 1e-5, f"max diff {err:.1e}")

# 3. operating point: nozzle law meets the pump line
for p in PR.PUMPS:
    Q, A, v, Pin = PR.jet(PR.D_MM / 1000, p); H = PR.head_at_nozzle(Q, p); res = abs(Q / (PR.CD * A) - math.sqrt(2 * PR.G * H)) ** 2 / (2 * PR.G)
    check(f"operating-point residual ({p} pump)", res < 1e-6, f"{res:.1e} m")

# 4. first law: the named losses add up to P_in and leave P_out
Q, A, v, Pin = PR.jet(PR.D_MM / 1000); q, tf = PR.BUILDS["typical"]; bp = PR.best_point(Q, v, q, tf)
L = PR.losses(Q, v, q, tf, PR.D_MM, bp["w"])
check("loss breakdown sums to P_in", abs(sum(L.values()) - Pin) < 1e-12, f"{sum(L.values()):.6f} vs {Pin:.6f} W")
check("loss breakdown leaves P_out", abs(L["lifting the load (P_out)"] - bp["P"]) < 1e-9)

# 5. simulation: energy closes and the timed run agrees with the steady-state prediction
r = SIM.run()
check("simulate: turbine work = lift + friction + kinetic energy", abs(r["energy_closure"]) < 1e-3, f"{100*r['energy_closure']:.4f} %")
t_pred = PR.H_LIFT_M / (bp["w"] * PR.SPOOL_R_M)
# v8.1: the 70 cm run-up reaches ~98 % speed, so the timed lift runs ~2 % slow by design
check("simulate vs steady state: lift time (within 3 %)", abs(r["t"] / t_pred - 1) < 0.03, f"{r['t']:.2f} s vs {t_pred:.2f} s")
check("Method A = Method B with r_eff (Eq. 5 vs 6)", abs(r["PA"] / r["PB"] - 1) < 0.01, f"{r['PA']:.4f} vs {r['PB']:.4f} W")

# 6. calibration helpers invert the model
lim0 = PR.eta_model(PR.LAM[1]) / PR.LAM[1]
m_stall = (q * lim0 * 0.5 * PR.RHO * Q * PR.v_at_wheel(v) * PR.RP_M - tf) / (PR.G * PR.SPOOL_R_M)
check("calibrate_q recovers q from the stall load", abs(PR.calibrate_q(m_stall, Q, PR.D_MM / 1000, tf) - q) < 1e-9)
t_stop = PR.I_ROTOR * 120 * math.pi / 30 / tf
check("friction_from_spindown recovers Tf", abs(PR.friction_from_spindown(120, t_stop) - tf) < 1e-12, f"{t_stop:.1f} s from 120 rpm")
sd = SIM.run(m=1e-6)        # sanity: a near-zero load runs close to the runaway speed
check("no-load run is near runaway (u/v > 0.6)", sd["omega"] * PR.RP_M / PR.v_at_wheel(v) > 0.6, f"u/v {sd['omega']*PR.RP_M/PR.v_at_wheel(v):.2f}")

# 7. jet path (v8 bottom jet): every drill size the pump test can pick keeps the jet on the pitch line (T1: 1.5 mm)
for dmm in (2.5, 3.0, 3.5):
    for p in ("spec", "label"):
        vv = PR.jet(dmm / 1000, p)[2]; e = JP.deviation(vv)[0]
        check(f"{dmm} mm nozzle, {p} pump ({vv:.2f} m/s): jet within 1.5 mm of y = -68", e <= 1.5, f"worst {e:.2f} mm")
lo, hi = JP.band()
check("T1 speed band covers every predicted jet (2.5-3.5 mm, all pumps)",
      all(lo <= PR.jet(dmm / 1000, p)[2] <= hi for dmm in (2.5, 3.0, 3.5) for p in PR.PUMPS), f"band {lo:.2f}-{hi:.2f} m/s")
try:
    import nf_pelton as P
    rim = P.cup_params()["r_in"]
    check("jet stays clear of the bowls' inner rim (r_in + d/2) for every pump",
          all(JP.deviation(PR.jet(PR.D_MM / 1000, p)[2])[2] <= -(rim + PR.D_MM / 2) for p in PR.PUMPS), f"rim {rim:.1f} mm")
except ImportError:
    print("SKIP  rim check (nf_pelton needs manifold3d)")

# 8. spool (review M-1): one layer of string for the whole run
try:
    import nf_pelton as P
    core = P.spool_layout()["straight_core"]; need = 0.5 * (PR.H_LIFT_M + SIM.RUNUP + 0.05) / (2 * math.pi * PR.SPOOL_R_M)
    check("spool core holds the string in one layer", need <= core, f"needs {need:.1f} mm of {core:.1f} mm")
except ImportError:
    print("SKIP  spool check (nf_pelton needs manifold3d)")

print(f"\n{fails} failure(s)")
sys.exit(fails)
