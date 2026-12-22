#!/usr/bin/env python3
"""Hydraulic efficiency eta(u/v) of the wheel (v8: 20 cups, reach 1.10, pitch radius 68 mm) for several jet diameters,
plus the rotor inertia computed from the CAD (review m-6). Writes eta_tables.json. Run: python3 make_eta.py  (about 3 min)"""
import json, math, numpy as np
import jet_capture as J
import nf_pelton as NP

RP = 68.0
DS = [2.0, 2.5, 3.0, 3.5, 4.0]                 # v8: the test-nozzle range (the small cups take jets up to 4 mm)
Z_CUPS, REACH = NP.N_CUPS, NP.REACH
LAM = np.arange(41) * 0.025
RHO_PETG = 1.27e-6        # kg/mm^3, printed solid (upper bound: lower infill only shortens the run-up)
RHO_STEEL = 7.85e-6

def eta_row(d, n=160): return [round(J.eta(Z_CUPS, REACH, l, d / RP, n=n), 5) for l in LAM]

def rotor_inertia():
    """I_zz about the shaft axis (kg m^2): cups, pins, disc, spool (PETG) and the steel rod from the CAD meshes + the 608 inner rings."""
    import nf_pelton as P
    asm, _ = P.build_assembly(d_jet=3.0)
    I = 0.0
    for k, rho in (("cups", RHO_PETG), ("pins", RHO_PETG), ("disc", RHO_PETG), ("spool", RHO_PETG), ("rod", RHO_STEEL)):
        mm = P.to_tm(asm[k]); mm.density = rho
        c = mm.center_mass; I += mm.moment_inertia[2, 2] + mm.mass * (c[0] ** 2 + c[1] ** 2)
    r1, r2, w = 4.0, 6.05, 7.0                                     # 608 inner ring (approx.)
    mr = RHO_STEEL * math.pi * (r2 ** 2 - r1 ** 2) * w; I += 2 * 0.5 * mr * (r1 ** 2 + r2 ** 2)
    return I * 1e-6

if __name__ == "__main__":
    I = rotor_inertia(); print(f"rotor I = {I:.4e} kg m^2")
    tab = {f"{d:g}": eta_row(d) for d in DS}
    json.dump(dict(lam_step=0.025, rotor_I=I, z=Z_CUPS, reach=REACH, Rp_mm=RP, eta=tab,
                   rotor_note="v8.1 wheel from CAD: 20 cups B12/T3.6, 20 filament pins, disc, spool sleeve r 6 (solid PETG 1.27 g/cm3), 8 mm steel rod 90 mm + 608 inner rings"),
              open("eta_tables.json", "w"), indent=0)
    for d in DS:
        e = np.array(tab[f"{d:g}"]); i = int(e.argmax()); print(f"d {d:4.1f} mm: peak {100*e[i]:.2f}% at u/v {LAM[i]:.3f}")
