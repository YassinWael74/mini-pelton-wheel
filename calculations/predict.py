#!/usr/bin/env python3
"""Pump -> jet -> wheel -> lifted load predictions with Equations 1-8 (platform rig v8: brushless pump, 10 mm hose,
3 mm nozzle under the wheel, 20 small cups). Usage: python3 predict.py
Pump = AD20P-1230C brushless submersible (label: 12 V, 3.6 W, Qmax 240 L/h = 4 L/min, Hmax 300 cm, IP68). It sits on the
tank bottom as the TA's sheet says. The label gives only the two end points, so two curve shapes are shown:
"cautious" = straight line H = Hmax (1 - Q/Qmax); "label" = flat-topped H = Hmax (1 - (Q/Qmax)^2).
Every result here is a PREDICTION. The real factor q and the bearing friction are assumptions until you calibrate them
with the stall test (T4) and the spin-down test (T8): see calibrate_q() and friction_from_spindown() below."""
import json, math
import numpy as np

# ---- PUMP (AD20P-1230C label; edit if you measure your own) ---------------------------
Q_MAX_LPM = 4.0        # 240 L/h
H_MAX_M   = 3.0        # 300 cm
P_PUMP_W  = 3.6        # rated power printed on the label (Equation 8). Sellers list 3.6-4.8 W for this model: use the label of
                       # YOUR unit, or better, measure V x I with a multimeter while it runs (review m-3)
PUMPS = {"spec": (4.0, 3.0, "linear"), "label": (4.0, 3.0, "label"), "weak": (3.2, 2.5, "linear")}   # (Q_max L/min, H_max m, curve)
# ---- RIG ----------------------------------------------------------------------------
LIFT_M     = 0.046     # v8: nozzle exit 46 mm above the water (jet at the BOTTOM of the wheel, water 35 mm under the cup tips)
HOSE_L_M   = 0.4       # pump on the tank bottom -> barb at the bottom of the nozzle post
HOSE_ID_M  = 0.010     # 10 mm ID over the pump's 8 mm outlet (tape + zip tie; pressure is only ~0.13 bar)
K_FITTINGS = 1.5       # pump barbs + hose entry/exit
PUMP_OUT_ID_M = 0.0064 # pump outlet bore (seller data); the jump to the hose bore is a Borda-Carnot loss (review m-2)
NOZZLES_MM = [2.5, 3.0, 3.5, 4.0]   # the test nozzles; 3.0 (drilled) is the design size
D_MM = 3.0
RP_M, CUPS = 0.068, 20
SPOOL_R_M  = 0.006 + 0.00025       # v8.1: r_eff = spool core r 6 mm (sleeve on the 8 mm steel rod) + half the 0.5 mm string (use r_eff in Eq. 6)
H_LIFT_M   = 0.8                    # TA: h >= 0.5 m
Q_SMALL = 0.96         # v8: small printed cups lose ~4 % more (0.4 mm printed splitter edge = 3.3 % of B, thinner water film): ASSUMED
BUILDS = {b: (round(q * Q_SMALL, 3), tf) for b, (q, tf) in
          {"best": (0.70, 0.0002), "typical": (0.60, 0.0006), "poor": (0.45, 0.0012)}.items()}   # (real factor q, bearing friction N*m): ASSUMED
# q covers every loss the capture model leaves out (review M-2). ASSUMED shares of that (1 - q) loss, until T4/T5/T8 replace them:
Q_SPLIT = {"aim and spill at the cup edges": 0.25, "splash: spent water hitting the next cup, the disc and the wall": 0.30,
           "rough printed bowls (friction above the model's k = 0.9)": 0.20, "windage and water film drag on the wheel": 0.125,
           "jet spreading and notch losses": 0.125}
# bearing friction: two 608ZZ with the factory grease washed out = best; as bought, spun in = typical; stiff/new = poor
RHO, G, CD = 1000.0, 9.81, 0.95
_T = json.load(open(__file__.replace("predict.py", "eta_tables.json")))
LAM = np.arange(41) * _T["lam_step"]; I_ROTOR = _T["rotor_I"]
_DS = sorted(float(k) for k in _T["eta"]); _ETA = np.array([_T["eta"][f"{d:g}"] for d in _DS])

_ROWS = {}
def eta_model(lam, d_mm=D_MM):
    if not _DS[0] <= d_mm <= _DS[-1]:
        raise ValueError(f"no capture table for a {d_mm} mm jet (tables cover {_DS[0]}-{_DS[-1]} mm): add it in make_eta.py")
    row = _ROWS.get(d_mm)
    if row is None: row = _ROWS[d_mm] = np.array([np.interp(d_mm, _DS, _ETA[:, j]) for j in range(_ETA.shape[1])])
    return float(np.interp(lam, LAM, row))

def riser_loss(Q):
    """v8 nozzle post: hose -> 6.8 mm barb bore (sharp entry 0.23 + friction), 6.8 -> 8 mm 4.5-degree diffuser (0.2 x Borda), 8 mm bend R/d 1.5 (K 0.25),
    ~22 mm of 8 mm straight, in metres of water. (Name kept so older scripts still run.)"""
    v = lambda dm: Q / (math.pi * dm ** 2 / 4)
    return ((0.23 + 0.04 * 8 / 6.8 + 0.2 * (1 - (6.8 / 8) ** 2) ** 2) * v(0.0068) ** 2 + (0.25 + 0.035 * 22 / 8) * v(0.008) ** 2) / (2 * G)

def head_at_nozzle(Q, pump="spec", hose_id=HOSE_ID_M, hose_l=HOSE_L_M, lift=LIFT_M):
    qmax, hmax, curve = PUMPS[pump]; qmax /= 6e4
    vh = Q / (math.pi * hose_id ** 2 / 4)
    Re = max(vh * hose_id / 1e-6, 1.0); f = 64 / Re if Re < 2300 else 0.316 * Re ** -0.25
    Hp = hmax * (1 - (Q / qmax) ** 2) if curve == "label" else hmax * (1 - Q / qmax)
    vo = Q / (math.pi * PUMP_OUT_ID_M ** 2 / 4)
    k_exp = (1 - (PUMP_OUT_ID_M / hose_id) ** 2) ** 2 if hose_id > PUMP_OUT_ID_M else 0.0   # sudden expansion 6.4 mm -> hose
    return Hp - lift - (f * hose_l / hose_id + K_FITTINGS) * vh ** 2 / (2 * G) - k_exp * vo ** 2 / (2 * G) - riser_loss(Q)

def jet(d, pump="spec", **kw):
    """Operating point: nozzle law Q = Cd A sqrt(2 g H) meets the pump line (bisection). Returns Q, A, v, P_in (Eq. 2-4)."""
    A = math.pi * d ** 2 / 4; lo, hi = 0.0, PUMPS[pump][0] / 6e4
    for _ in range(80):
        Q = 0.5 * (lo + hi); H = head_at_nozzle(Q, pump, **kw)
        if H > 0 and CD * A * math.sqrt(2 * G * H) > Q: lo = Q
        else: hi = Q
    Q = 0.5 * (lo + hi); v = Q / A
    return Q, A, v, 0.5 * RHO * Q * v * v

_VW = {}
def v_at_wheel(v):
    """v8: the jet runs horizontally under the wheel and drops < 1 mm before the cups: it arrives at full speed."""
    return v

def turbine_torque(w, Q, v, q, d_mm=D_MM):
    """v = jet speed at the nozzle exit (Eq. 3); the wheel sees v_at_wheel(v)."""
    vw = v_at_wheel(v); lam = max(w * RP_M / vw, 1e-6)
    return q * eta_model(lam, d_mm) / lam * 0.5 * RHO * Q * vw * RP_M

def best_point(Q, v, q, tf, d_mm=D_MM):
    """Steady state at the load that gives the most lifting power."""
    ws = np.linspace(0.2, v / RP_M, 2000)
    P = np.array([(turbine_torque(w, Q, v, q, d_mm) - tf) * w for w in ws]); i = int(np.argmax(P))
    w = ws[i]; T = turbine_torque(w, Q, v, q, d_mm) - tf
    return dict(w=w, T=T, m=T / (G * SPOOL_R_M), P=P[i], lam=w * RP_M / v_at_wheel(v))

def losses(Q, v, q, tf, d_mm, w):
    """Where the jet power goes at speed w (W). The terms add up to P_in exactly (first-law check, review I-3)."""
    Pin = 0.5 * RHO * Q * v * v; vw = v_at_wheel(v); Pw = 0.5 * RHO * Q * vw * vw
    lam = w * RP_M / vw; eh = eta_model(lam, d_mm)
    out = {"leaving speed and cup friction (capture model)": Pw * (1 - eh)}
    if Pin - Pw > 1e-12: out["jet rise to the pitch line"] = Pin - Pw
    for k, f in Q_SPLIT.items(): out[k] = Pw * eh * (1 - q) * f
    out["bearing friction"] = tf * w; out["lifting the load (P_out)"] = Pw * eh * q - tf * w
    return out

def calibrate_q(m_stall_kg, Q, d_m, tf):
    """Test T4: the wheel just stalls with m_stall hanging. At u = 0 the turbine torque is q (eta/lam)_0 1/2 rho Q v_w Rp."""
    A = math.pi * d_m ** 2 / 4; v = Q / A; vw = v_at_wheel(v)
    lim0 = eta_model(LAM[1], d_m * 1000) / LAM[1]                 # (eta/lam) as lam -> 0 (3.66 for the 6 mm table)
    return (m_stall_kg * G * SPOOL_R_M + tf) / (lim0 * 0.5 * RHO * Q * vw * RP_M)

def friction_from_spindown(rpm0, t_stop_s, I=None):
    """Test T8: jet off, string off; the wheel coasts from rpm0 to rest in t_stop. Constant friction: Tf = I w0 / t."""
    return (I_ROTOR if I is None else I) * rpm0 * math.pi / 30 / t_stop_s

if __name__ == "__main__":
    print(f"AD20P-1230C: {Q_MAX_LPM} L/min open, {H_MAX_M} m max head, {P_PUMP_W} W | nozzle {LIFT_M*100:.0f} cm above water | "
          f"hose {HOSE_L_M} m x {HOSE_ID_M*1000:.0f} mm ID | h = {H_LIFT_M} m\n")
    out = {}
    print("Nozzle sweep (spec pump, typical build, v8 wheel; the test nozzles measure this for real):")
    for dm in np.arange(2.0, 4.01, 0.25):
        Q, A, v, Pin = jet(dm / 1000); bp = best_point(Q, v, *BUILDS["typical"], dm)
        print(f"  {dm:4.1f} mm: Q {Q*6e4:4.2f} L/min  v {v:4.2f} m/s  P_in {Pin:5.3f} W  -> P_out {bp['P']:5.3f} W  m {1000*bp['m']:4.0f} g")
    print()
    print(" pump   build     Q      v_jet head  P_in  |  eta   P_out  | best m   t(h)   n     rpm  u/v  | eta_sys")
    for p in PUMPS:
        Q, A, v, Pin = jet(D_MM / 1000, p); hd = "post"
        for b, (q, tf) in BUILDS.items():
            bp = best_point(Q, v, q, tf, D_MM)
            if bp["P"] <= 0: print(f"{p:6s} {b:8s} stalls"); continue
            t = H_LIFT_M / (bp["w"] * SPOOL_R_M); n = H_LIFT_M / (2 * math.pi * SPOOL_R_M)
            PA = bp["m"] * G * H_LIFT_M / t                                                  # Eq. 5
            L = losses(Q, v, q, tf, D_MM, bp["w"])
            assert abs(sum(L.values()) - Pin) < 1e-9 * max(Pin, 1) and abs(L["lifting the load (P_out)"] - PA) < 1e-6   # first law
            out[f"{p}_{b}"] = dict(Q_Lmin=Q * 6e4, v=v, head=hd, Pin=Pin, eta=PA / Pin, Pout=PA, m=bp["m"], t=t, n=n,
                                   rpm=bp["w"] * 30 / math.pi, lam=bp["lam"], eta_sys=PA / P_PUMP_W, losses=L)
            print(f"{p:6s} {b:8s} {Q*6e4:5.2f}  {v:5.2f}   {hd}   {Pin:5.3f} | {100*PA/Pin:4.1f}%  {PA:5.3f} | {1000*bp['m']:4.0f} g  {t:4.1f} s  {n:4.1f}  "
                  f"{bp['w']*30/math.pi:4.0f}  {bp['lam']:.2f} | {100*PA/P_PUMP_W:4.2f}%")
    etas = [r["eta"] for r in out.values()]; po = [r["Pout"] for r in out.values()]
    print(f"\nBand over pumps x builds: eta {100*min(etas):.0f}-{100*max(etas):.0f} %, P_out {min(po):.3f}-{max(po):.3f} W "
          f"(typical, spec pump: {100*out['spec_typical']['eta']:.0f} %, {out['spec_typical']['Pout']:.3f} W)")
    print("\nWhere the jet power goes (spec pump, typical build, best load):")
    for k, w in out["spec_typical"]["losses"].items():
        print(f"  {k:62s} {1000*w:6.1f} mW  {100*w/out['spec_typical']['Pin']:5.1f} %")
    Pe = P_PUMP_W; Pj = out["spec_typical"]["Pin"]
    print(f"  Whole chain: {Pe:.1f} W electric -> {Pj:.3f} W jet (pump, hose, lift) -> {out['spec_typical']['Pout']:.3f} W lifting. "
          f"All losses end as heat in the tank (about {3600*(Pe-out['spec_typical']['Pout'])/(4186*10):.2f} K per hour for 10 L)")
    print("\nHose (3 mm nozzle): ", end="")
    for hid in (0.006, 0.008, 0.010, 0.013):
        print(f"{hid*1000:.0f} mm ID -> P_in {jet(D_MM / 1000, hose_id=hid)[3]:.3f} W   ", end="")
    print()
    Q, A, v, Pin = jet(D_MM / 1000)
    q0, tf0 = BUILDS["typical"]; lim0 = eta_model(LAM[1]) / LAM[1]
    m_stall = (q0 * lim0 * 0.5 * RHO * Q * v_at_wheel(v) * RP_M - tf0) / (G * SPOOL_R_M)
    print(f"Calibration (T4/T8): the typical build stalls at {1000*m_stall:.0f} g; calibrate_q({m_stall:.3f} kg) -> q = "
          f"{calibrate_q(m_stall, Q, D_MM / 1000, tf0):.3f}; spin-down from 120 rpm stops in {I_ROTOR*120*math.pi/30/tf0:.1f} s at {1000*tf0:.1f} mN m")
    json.dump(out, open(__file__.replace("predict.py", "predictions.json"), "w"), indent=1)
