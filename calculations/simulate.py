#!/usr/bin/env python3
"""Time-domain run of the whole experiment (same physics as the simulator page), platform rig v8 (3 mm nozzle under the wheel, 20 cups, 10 mm hose):
the load starts at rest RUNUP below the start line, the stopwatch runs from the start line to the finish line,
then Equations 1-8 are evaluated from the 'measured' t and n, as you will in the lab."""
import math, json
import predict as PR

RUNUP = 0.70          # v8.1: start line 70 cm above the resting load: with the r 6 spool the wheel is at ~98 % speed there (timed P_out ~2 % low)

def run(d=PR.D_MM / 1000, m=None, pump="spec", build="typical", h=PR.H_LIFT_M, runup=RUNUP, dt=5e-5):
    q, tf = PR.BUILDS[build]; dmm = d * 1000
    Q, A, v, Pin = PR.jet(d, pump)
    if m is None: m = PR.best_point(Q, v, q, tf, dmm)["m"]
    r = PR.SPOOL_R_M; J = PR.I_ROTOR + m * r * r
    w = th = t = 0.0; y = -runup; t0 = th0 = None; Wt = Wf = 0.0
    while t < 120:
        Tt = PR.turbine_torque(w, Q, v, q, dmm); Tf = tf if w > 0 else 0.0
        a = (Tt - m * PR.G * r - Tf) / J
        w1 = max(0.0, w + a * dt); wm = 0.5 * (w + w1)
        Wt += Tt * wm * dt; Wf += Tf * wm * dt                      # turbine work, friction work (energy-closure check)
        w = w1; th += wm * dt; y += wm * r * dt; t += dt
        if t0 is None and y >= 0: t0, th0, w0 = t, th, w
        if t0 is not None and y >= h: break
        if w == 0 and t > 1: return dict(stall=True)
    if t0 is None or y < h: return dict(stall=True)   # never reached the finish line within 2 min
    T_meas = t - t0; n = (th - th0) / (2 * math.pi)
    closure = (Wt - Wf - (m * PR.G * (y + runup) + 0.5 * J * w * w)) / Wt     # turbine work = lift + friction + kinetic energy
    PA = m * PR.G * h / T_meas; Tq = m * PR.G * r; om = 2 * math.pi * n / T_meas; PB = Tq * om
    return dict(pump=pump, build=build, d_mm=dmm, Q_Lmin=Q * 6e4, mdot=PR.RHO * Q, A=A, v=v, Pin=Pin, m=m, h=h, t=T_meas, n=n,
                PA=PA, T=Tq, omega=om, rpm=om * 30 / math.pi, PB=PB, eta=PA / Pin, eta_sys=PA / PR.P_PUMP_W, spinup_s=t0,
                speed_at_start=w0 / w if w else 0, energy_closure=closure)

if __name__ == "__main__":
    res = []
    for pump in PR.PUMPS:
        for build in ("best", "typical", "poor"):
            r = run(pump=pump, build=build); res.append(r)
            if r.get("stall"): print(f"{pump:5s} {build:7s}: stalls"); continue
            print(f"{pump:5s} {build:7s}: Q {r['Q_Lmin']:.2f} L/min  v {r['v']:.2f} m/s  P_in {r['Pin']:.3f} W | m {1000*r['m']:.0f} g  "
                  f"t {r['t']:.2f} s over {r['h']} m  n {r['n']:.1f}  {r['rpm']:.0f} rpm | P_A {r['PA']:.4f} W  P_B {r['PB']:.4f} W  "
                  f"eta {100*r['eta']:.1f}%  eta_sys {100*r['eta_sys']:.2f}%  (run-up {r['spinup_s']:.1f} s, {100*r['speed_at_start']:.0f}% speed; "
                  f"energy closes to {100*abs(r['energy_closure']):.3f} %)")
    print("\nRun-up needed (spec pump, typical build, best load):")
    for ru in (0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.90):
        r = run(runup=ru); print(f"  run-up {ru*100:.0f} cm: t {r['t']:.2f} s  P_out {r['PA']:.4f} W  ({100*r['speed_at_start']:.0f}% speed at start line)")
    print("\nLoad sweep (spec pump, typical build) - test T6 does this for real:")
    sweep = []
    for g in range(10, 211, 10):
        r = run(m=g / 1000)
        if r.get("stall"): print(f"  {g:4d} g: stalls"); continue
        sweep.append((g, r["t"], r["PA"], r["eta"])); print(f"  {g:4d} g: t = {r['t']:5.2f} s   P_out = {r['PA']:.4f} W   eta = {100*r['eta']:.1f}%")
    json.dump(dict(runs=res, sweep=sweep, runup=RUNUP), open(__file__.replace("simulate.py", "simulation_results.json"), "w"), indent=1)
