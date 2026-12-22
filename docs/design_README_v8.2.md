# MEP 213s Mini Water Turbine: platform version v8.2

A **3 mm jet hits the bottom of a 20-cup Pelton wheel**, which turns **anticlockwise** seen from the bearing side.
- **Wheel:** 20 cups, each 12 mm wide, on a 136 mm pitch circle (wheel Ø158).
- **Shaft:** an 8 mm stainless steel rod running in two 608ZZ bearings that snap into a printed platform.
- **Spool:** a printed sleeve on the rod (r = 6 mm) lifts the load over h = 0.8 m.
- **Water:** the jet comes from a one-piece nozzle post that hangs from the platform's side arm. The pump hose pushes onto a barb at the post's foot.

`pf_drawing.png` has the rig, the front view, the shaft section, the water path and the post lug. `pf_preview.png` has renders and print poses.
Online:

## v8.2: printed cup pins (5 Dec 2026)
The 20 cup pins are now printed (`cup_pins_x24.stl`, one plate of 24, about 16 min) instead of cut from 1.75 mm filament. Cups and disc are unchanged; the pins fit the same 2.0 mm drilled holes.

| Choice | Why |
|---|---|
| Printed **lying flat** | The lines run along the pin, so the shear cuts across them (the strong way). Printed upright, a 2 mm pin would break along its layers. |
| **1.85 mm round with two flats** 1.6 mm apart (10 layers) | The round sides are printed in XY, which is accurate (0.075 mm gap in the 2.0 mm hole). The flats remove the overhang: no layer sticks out more than 0.165 mm past the one below. |
| **3.6 mm head** on one end | Only one end needs locking, and every pin goes in the same way. |
| **1.5 mm tail** + tapered tip | The tip finds the hole; one drop of super glue on the tail (or a melted head) stops the pin from walking out. |
| Strength | Double shear: safety factor ≈ 48 in use and 7.6 under a deliberate 10 N push (15 MPa allowable across the lines). |

1.75 mm filament pins still fit as a backup.

## v8.1: what the full audit found and fixed (4 Dec 2026)
| Finding | Fix |
|---|---|
| **The printed Ø8 shaft could snap.** A 1 kg (10 N) sideways push on a cup bends it at 16–19 MPa across its layers, against about 10 MPa that printed layers can safely take (safety factor 0.5). | **8 mm stainless linear rod** (Most Electronics, 160 EGP per metre, cut to 90 mm) replaces the printed shaft. The same push gives 16 MPa in steel: safety factor 13. The hub and a new printed spool sleeve each lock onto it with one M3×6 screw. The snap clip, keyway and key rib are gone. |
| **A cup could be pinned on backwards.** The pin hole was centred, so a reversed cup lined up perfectly. | The pin hole is now **0.8 mm off-centre** (disc holes too). A reversed cup's hole misses by 1.6 mm, so the pin won't go in. |
| **The aim check needed a cup removed,** which meant cutting a melted pin. | Check the aim on the **bare disc first**, before the cups go on (step 7 below). |
| **Spray went outside the tank.** Spent water leaves the cups sideways at about 0.4 m/s and lands up to about 5 cm either side of the wheel. On the bearing side it would hit the string. | Put the tank under the wheel with its back wall just in front of the string, and hang a **plastic splash sheet** from the plank's front edge into the tank. |
| **The rotor inertia was stale.** The CAD gives 3.17 × 10⁻⁴ kg·m², not 2.76 × 10⁻⁴. | Run-up raised to **70 cm** (the wheel is at about 95% speed at the start line). The spin-down prediction is now 6.6 s. |
| The spool core had to grow so its wall over the steel rod is 1.9 mm. | Spool r = 6 mm (r_eff 6.25 mm). Efficiency is unchanged. The best load is about 96 g and the lift takes about 4.1 s. |

**Checked and unchanged:**
- **Pump–nozzle match:** 2.8–3.0 mm is the best size; the test nozzles cover the pump's uncertainty.
- **Head budget:** the pump gives 1.46 m. The hose, outlet and post lose 0.075 m and the lift costs 0.046 m, leaving 1.33 m at the nozzle.
- **Jet:** a 3 mm jet at 4.9 m/s stays a solid rod for about 1 m, far beyond the 77 mm path.
- **Cups:** 20 cups is the capture model's optimum (18–24 cups are within 0.4 points; reach 1.08–1.10 within 0.7). B = 4d, the 169° turn and u/v = 0.475 are all right.
- **Bend and nozzle:** the R12 bend (R/d 1.5) is followed by a 7:1 contraction, a 25° cone and a short land.
- **Clearance:** the cups are 35 mm above the water.

## What changed in v8 (3 Dec 2026, after the TA freed the specs)
| Change | Why |
|---|---|
| **3 mm nozzle** (printed 2.3, drilled to 2.5/3.0/3.5 by the pump test) | The pump gives the most jet power near half flow and half head. Through 6 mm the jet got 0.095 W; through 3 mm it gets **0.41 W** (× 4.3). |
| **Jet at the bottom of the wheel** | The nozzle sits 4.6 cm above the water instead of 20 cm, and the horizontal jet reaches the cups at full speed. |
| **20 small cups** (B 12 = 4d, T 3.6, 169°, 0.3 mm splitter) | Classic Pelton proportions; no water slips between cups. |
| **One-piece nozzle post, fitted from below, with a lug pin** | No joint to leak or shift. Rotation play is 0.14°, which moves the jet 0.23 mm at the cups. |
| **Built not to break** | Every structural wall is at least 1.6 mm (4 lines); there are no supports and no overhang beyond 45°. Every part has a safety factor of 3 or more under a deliberate 10 N push (see below). |

## Predicted result (3 mm nozzle 4.6 cm above the water, 0.4 m of 10 mm hose, 70 cm run-up)
These are **predictions**. The range comes from the assumed losses (q = 0.43–0.67) and bearing friction (0.2–1.2 mN·m); T4 and T8 measure both.

| Cautious pump curve | Poor | **Typical** | Best |
|---|---|---|---|
| Jet: Q, v, P_in | 2.06 L/min, 4.86 m/s, 0.406 W | same | same |
| Best load | ≈ 64 g | **≈ 96 g** | ≈ 115 g |
| Timed lift over 0.8 m | ≈ 4.4 s | **≈ 4.1 s (≈ 300 rpm)** | ≈ 3.8 s |
| P_out (Eq. 5, timed) | ≈ 0.114 W | **≈ 0.186 W** | ≈ 0.235 W |
| Turbine efficiency (Eq. 7) | ≈ 28% | **≈ 46%** | ≈ 58% |
| System efficiency (Eq. 8, 3.6 W) | ≈ 3.2% | **≈ 5.2%** | ≈ 6.5% |

- **Stall and no-load speed (typical):** the wheel stalls at about 185 g and runs at about 530 rpm with no load.
- **Label curve:** if the pump follows its label's flat-topped curve, Q is 2.39 L/min, P_in 0.63 W and P_out ≈ 0.30 W (8.2% system efficiency).
- **Where the typical jet power goes:**

  | Share | Loss |
  |---|---|
  | 10.4% | leaving speed and cup friction |
  | 9.5% | aim and spill |
  | 11.4% | splash |
  | 7.6% | rough bowls |
  | 4.7% | windage |
  | 4.7% | jet spreading |
  | 4.8% | bearings |
  | 46.9% | lifting (steady state) |

## Pump test: pick the nozzle size before you drill the post (T0)
| Test nozzle (grooves) | Cautious curve: Q, v, P_in | Label curve | Weak pump |
|---|---|---|---|
| 2.5 mm (1) | 1.62 L/min, 5.48 m/s, 0.405 W | 0.616 W | 0.274 W |
| **3.0 mm (2)** | **2.06 L/min, 4.86 m/s, 0.406 W** | **0.631 W** | 0.265 W |
| 3.5 mm (3) | 2.45 L/min, 4.24 m/s, 0.367 W | 0.556 W | 0.230 W |
| 4.0 mm (4) | 2.76 L/min, 3.66 m/s, 0.308 W | 0.445 W | 0.186 W |

1. **Drill each test nozzle to its size.** Each prints 0.2 mm small.
2. **Push it onto the 0.4 m hose.** Hold the nozzle 4.6 cm above the water and point it into a jug.
3. **Collect for 30 s and weigh.** Do it three times.
4. **Work out the jet power:** Q = m/(ρt), v = Q/A, P = ½ρQv².
5. **Drill the post's orifice to the winner.** It will probably be 3.0 mm.

## Parts and print settings (PETG, 0.4 mm nozzle, no supports, STLs already in print pose)
| File | Qty | Settings | Time / filament each |
|---|---|---|---|
| platform.stl | 1 | Plate down, 0.2 mm, 5 walls, 40% gyroid | 9 h 56 min, 115 g |
| wheel_disc.stl | 1 | Disc down, 0.16 mm, 5 walls, 100% | 4 h 43 min, 59 g |
| pelton_cup.stl | 22 | Back down, 0.16 mm, 5 walls, 100%, all in one job (2 spare) | 18 min, 2.5 g |
| cup_pins_x24.stl | 1 plate (24 pins) | Lying flat as exported, 0.16 mm, 100%, **3 mm brim** (tiny parts). 20 for the cups, 1 for the aim gauge, 3 spare | 16 min, 1.4 g for all 24 |
| nozzle_post.stl | 1 | Upright on its barb, 5 mm brim, 0.16 mm, 5 walls, 100%. The fin and saddle under the leg stay on. The orifice prints at 2.3 mm: drill it after the pump test | 3 h 16 min, 35 g |
| test_nozzle_2p5 … 4p0 | 1 each | Upright, orifice up, 100% | 32 min, 3 g |
| spool.stl | 1 | Upright, small (Ø10.5) end down, 0.16 mm, 100% | 43 min, 5 g |
| aim_gauge.stl | 1 | Plate down, 100% | 26 min, 4 g |
| post_clip.stl | 2 | Flat, 100% | 3 min, 0.4 g |

**Total ≈ 28 h and ≈ 0.29 kg PETG** on a typical bed-slinger (PrusaSlicer estimates in `print_times.txt`); a fast CoreXY printer takes about half. For strong layers, print at 240–250 °C with the part fan at 30–50% and line width 0.42–0.45 mm. Switch off hole/XY compensation, because the holes are meant to be drilled.

**Buy or find:**
- 8 mm stainless linear rod, cut to 90 mm. Most Electronics sells 1 m for 160 EGP; cut it with a hacksaw and file the ends.
- 2 × M3×6 screws.
- 2 × 608ZZ bearings.
- AD20P-1230C pump and a 12 V adapter of at least 1 A.
- About 0.4 m of 10 mm hose.
- Super glue (gel) for the pin tails.
- Electrical tape and zip ties.
- 0.5 mm string, and a light cup with sand for the load.
- Wood for the frame.
- A plastic sheet for the splash guard.

**Tools:**
- Hacksaw and file.
- Drill bits 2.0 / 2.5 / 3.0 / 3.5 / 6.0 mm, turned by hand in a T-handle or locking pliers.
- Small screwdriver.
- Soldering iron or super glue.
- 400–800 grit paper.
- Kitchen scale reading to 1 g.
- A phone filming at 60 fps or more.

## Assembly (also step by step in the 3D viewer)
1. **Prepare and pump test.**
   - **Bowls:** sand them 400 → 800 grit, or brush in thin epoxy. Keep the splitter a knife edge.
   - **Bearings:** degrease both 608ZZ and give each one drop of light oil.
   - **Pump test and orifice:** do the pump test (T0), then drill the post's orifice by hand from the exit end, in steps.
2. **Fit the nozzle post from below.**
   1. Drill the hole next to the boss to 6.0 mm.
   2. Push the post up through the guide; its lug pin goes into the 6.0 mm hole at the same time.
   3. Lift it until the lug touches the plate (0.3 mm), then push the post clip into the groove on top of the boss from the outside. The post now hangs on the clip.
3. **Build the shaft.** Cut the rod to 90 mm and file both ends. Slide on bearing 1, the spool sleeve (small end first) and bearing 2.
4. **Snap the shaft into the platform.**
   1. Press both bearings into the open-top seats until they click.
   2. Let about 3 mm of rod stick out behind bearing 2.
   3. Push the spool against bearing 1 and tighten its M3×6 screw until snug.

   The spool's Ø10.5 ends now hold the rod both ways.
5. **Frame.**
   - Fix the platform to a plank through its 4 holes. The plank's front edge sits about 18 mm behind the wheel plane. Its end stops 10 mm from the post's centreline (x = −88 mm), so the post's lug hangs free under the arm.
   - The spool sits over a 25 × 35 mm hole in the plank, about 1.7 m above the floor.
   - **The legs stand behind the tank**, clear of the string.
6. **Tank, pump, hose.**
   - Put the tank under the wheel, with its back wall just in front of the string. Set the water 4.6 cm under the nozzle exit (3–4 cm under the lowest cup).
   - Tape a plastic sheet to the plank's front edge so it hangs into the tank, at least 1 cm from the cups.
   - Stand the pump on the tank bottom. Tape its 8 mm outlet up to fit the 10 mm hose, and run the hose straight up onto the post's barb (about 0.4 m). Zip-tie each joint. Red wire = +.
7. **Aim on the bare disc (T1).**
   1. Slide the disc (no cups yet) onto the rod until its spacer stops against bearing 1, and tighten the hub screw.
   2. Clip on the aim gauge with one printed pin (no glue) and turn it to the bottom.
   3. Run the pump. The jet must pass the slot: ±1.5 mm in height, ±0.3 mm sideways.

   **Off sideways:** file the 6.0 mm hole 0.2 mm wider on one side and tape the pin on the other. Every 0.1 mm the pin moves shifts the jet about 0.46 mm.

   **Off in height:** a strip of tape on one side of the post inside the guide tilts it.

   Then take the disc off again.
8. **Cups onto the disc.** Bowls face the jet, which runs left to right under the wheel seen from the bearing side. **A cup that's on backwards won't line up with its pin hole**: turn it round.
9. **Pin every cup.** Push a printed pin in from the front (the side without the hub), tip first, through cup, disc and cup until its head touches the cup (run a 2.0 mm drill through by hand first if it's tight). Put one drop of super glue where the tail comes out on the hub side, or melt the tail flat. Let the glue set, then tug each cup.
10. **Wheel onto the shaft.** Slide it through the splash-wall slot until the hub spacer stops against bearing 1, then tighten the hub screw. Flick the wheel: it should spin for several seconds.
11. **Watch the jet split.** Run the pump with the wheel held: equal spray must leave both sides of the bottom cup.
12. **String, load, lines.**
    - Tie the string through the small hole in the spool's boss. Wind ONE layer so the anticlockwise wheel lifts the load: the string hangs on the +x side of the spool, the side the jet runs toward.
    - Put the start line 70 cm above the resting load, and the finish line 0.8 m above the start line.

## Tests and calibration (enter T2, T3, T4 and T8 in the simulator's calibration panel)
| Test | Method | Use / pass |
|---|---|---|
| T0 Nozzle size | Test nozzles on the hose, weigh 30 s of water each | Drill the post to the size with the most ½ρQv² |
| T1 Aim | Aim gauge on the bare disc, at the bottom | Jet through the slot: ±1.5 mm of y = −68, ±0.3 mm sideways |
| T2 Flow | Weigh at least 1 kg of water, three times | Q = mass/(ρt); repeats within ±2% → Eq. 2 |
| T3 Bore | The drill you finished with (or a caliper) | The real d in Eq. 3; at 3 mm, ±0.1 mm changes P_in by ±13% |
| T4 Stall | Add sand until the wheel just stops; average several cup positions | Predicted ≈ 185 g at q = 0.58 → gives q |
| T5 No-load speed | Film the unloaded wheel | Predicted ≈ 530 rpm |
| T6 Load sweep | 50–150 g in 20 g steps, 3 runs each | Finds the real best load (predicted 90–105 g) |
| T7 Method A vs B | Count spool turns n from the video | Within 2% using r_eff = 6.25 mm |
| T8 Spin-down | Jet and string off, spin to ≈ 120 rpm, film the coast-down | Tf = Iω₀/t with I = 3.17 × 10⁻⁴ kg·m²; ≈ 6.6 s ↔ 0.6 mN·m |

**Timing:** the lift takes only about 4 s, so **time it from video** at 60 fps or more, with a ruler in frame. At 60 fps, ±1 frame is about 0.4%.

**Biggest error sources:** Q and d, since P_in ∝ Q³/d⁴. Weigh the water and use the true bore. For Eq. 8, measure V × I on the pump lead.

## Strength (`validate_pf.py`; PETG allowables 30 MPa along the lines, 10 MPa across layers; stainless 205 MPa)
| Load case | Stress | Safety factor |
|---|---|---|
| Steel shaft, 10 N axial push on a cup tip | 15.7 MPa | 13 |
| Wheel hub root, same push (across layers) | 1.4 MPa | 7.0 |
| Cup tab, 10 N push on a cup tip | 4.6 MPa | 6.5 |
| Cup tab in operation (stalled jet + centrifugal at 766 rpm) | — | 42 |
| Cup pin, printed (double shear, stalled jet + centrifugal) | 0.31 MPa | ≈ 48 |
| Cup pin, printed, if a 10 N push went all through it | 2.0 MPa | 7.6 |
| M3 lock screws vs the stall torque (28.7 mN·m, label pump) | 160 mN·m capacity when snug | 5.6 |
| Nozzle leg, 10 N at the tip | 1.4 MPa | 21 |
| Post at the guide exit, 10 N at the nozzle (across layers) | 1.6 MPa | 6.2 |
| Lug pin Ø5.9, 10 N sideways at the nozzle (across layers) | 3.1 MPa | 3.2 |
| Hose barb, 10 N sideways hose pull (across layers) | 1.4 MPa | 7.0 |
| Snap fits (bearing seats / post clip) | 1.37 / 0.72% strain | PETG yields at ~2.5% |

**Wall thickness** (rays cast through every STL; the bowl rims and splitter are sharp on purpose):

| Part | Thinnest 1% of the surface |
|---|---|
| Disc, platform | 2.4 mm |
| Aim gauge | 2.2 mm |
| Cups | 1.8 mm |
| Nozzle post | 1.7 mm |
| Test nozzles, clips | 1.6 mm |
| Cup pins (solid, 1.6 mm thick by design) | 1.0 mm (tip and head edge) |
| Spool | 1.2 mm |

The spool's 1.2 mm spots are its two Ø10.5 end rings: 1 mm long, squeezed only lengthwise against the bearing races, and backed by the steel rod. Their size is capped by the 608's 10.5 mm shoulder limit. Its core wall is 1.9 mm.

## Validation (`validate_pf.py` → `validation_log.txt`; `tests.py` 23 checks, all pass)
- **STLs:** all 11 are watertight, single-body and fit the bed. The only steep faces are 0.5–1 mm barb and groove ledges and the crowns of round internal channels.
- **Assembly:** no unintended overlaps. The rotating wheel clears the platform by 2.2 mm, the post by 4.9 mm and the post clip by 10.7 mm. The cups are 13 mm from the splash wall.
- **Jet path over the cups:** within 0.37 / 0.40 / 0.68 / 1.08 mm of the pitch line for the 2.5 / 3.0 / 3.5 / 4.0 mm nozzles (limit 1.5 mm).
- **Aim budget:** 0.23 mm sideways (pin play) and 0.99 mm in height (guide tilt), both worst case.
- **Spool:** 39.5 turns × 0.5 mm = 19.7 mm of the 25.8 mm straight core, so the string stays in one layer.
- **Shaft:** the rod needs 88 mm (disc face to 2 mm past bearing 2); 90 mm gives ±2 mm margin.

## Files
- **Parts:**
  - `pf_parts.py`: platform, nozzle post, post clip, test nozzles.
  - `nf_pelton.py` (STL) / `nf_cad.py` (STEP): cups, disc, spool, steel rod, aim gauge.
- **Build:** `pf_build.py` builds the STL, STEP, assembly STEP and GLB.
- **Models:**
  - `jet_path.py`: jet trajectory.
  - `predict.py`: pump, losses and calibration.
  - `simulate.py`: lift with run-up.
  - `jet_capture.py`, `make_eta.py`, `eta_tables.json`: the cup capture model.
- **Checks:** `validate_pf.py` + `thickness.py`, `tests.py`, `print_times.txt`.
- **Pictures:** `draw_pf.py`, `render_pf.py`.

`step/MEP213s_Pelton_platform_assembly.step` opens in Inventor as an assembly. Requirements are in `requirements.txt`; `predict.py`, `simulate.py`, `jet_path.py` and `tests.py` need only numpy.
