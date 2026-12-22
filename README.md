# Mini Pelton Wheel

**A 3D-printed water turbine, designed, built and tested: a small 12 V pump drives it, and it lifts a bucket of coins.**

![The test rig at the desk edge](renders/08_desk_rig.jpg)

A 2.5 mm water jet hits a 20-cup PETG wheel. The wheel turns a steel shaft, the shaft winds a string, and the string lifts Egyptian 1-pound coins off the floor. Timing the lift gives the output power.

**MEP 213s Thermal & Fluid Physics · Fall 2026 major task · Ain Shams University, Faculty of Engineering**

## Result

| | |
|---|---|
| Best run | 5 coins (46.9 g) lifted 0.30 m in 3.76 s |
| Output power | **36.7 mW** at about 122 rpm |
| Efficiency on the measured flow (74.4 L/h) | **20.0%** |
| Efficiency on the pump's rated flow (120 L/h) | 4.8% |

The two efficiencies use the same output. The pump delivers less through the nozzle than its label says, so we caught the jet for 30 s and weighed it (620 g) to get the real flow.

![Power in each test run](media/test_results.png)

| Run | Coins | Load (g) | Time (s) | Output (mW) | Note |
|---|---|---|---|---|---|
| 1 | 4 | 38.4 | 18.0 | 6.3 | First run |
| 2 | 5 | 46.9 | 6.00 | 23.0 | Before cleaning the bearings |
| **3** | **5** | **46.9** | **3.76** | **36.7** | Bearings cleaned and oiled |
| 4 | 6 | 55.4 | 5.20 | 31.4 | Bearings cleaned and oiled |

## The rig

![Wheel turning](media/spin.gif)

| | |
|---|---|
| ![Built rig](photos/rig_on_desk.jpg) | ![Built rig from above](photos/rig_top_view.jpg) |
| The built rig, string down to the bucket | Shaft, 608ZZ bearings and spool |
| ![Jet](renders/03_jet_closeup.jpg) | ![Cups](renders/04_cups.jpg) |
| The jet splitting in a cup (render) | Cup shape and pins (render) |

| Part | Detail |
|---|---|
| Wheel | 20 cups, 136 mm pitch circle, 158 mm overall |
| Nozzle | 2.5 mm, printed in one piece with its post |
| Shaft | 8 mm stainless rod on two 608ZZ bearings |
| Pump | R385 12 V diaphragm pump |
| Printing | PETG, about 28 h and 0.29 kg, no supports |
| Stand | 18 mm wood, hooked over the desk edge |

## Design choices that mattered

- **Small nozzle.** A small pump gives its best jet power through a small hole. Our calculations put the jet power about four times higher than with the original 6 mm nozzle.
- **Jet at the bottom of the wheel.** The water reaches the cups horizontally, at full speed.
- **Steel shaft.** A printed shaft had a safety factor of only 0.5 across its layers. The steel rod gives 13.
- **Clean bearings.** Cleaning and oiling them raised the output by 60% with the same load.

**Where the energy goes:** the cups move at about a fifth of the jet speed, and a Pelton wheel works best near half. The water therefore leaves with much of its energy, and friction and splash take the rest.

## Files

| Folder | Content |
|---|---|
| [cad/stl](cad/stl), [cad/step](cad/step) | Printable parts and the same parts as STEP |
| [cad/assemblies](cad/assemblies) | Turbine and full desk rig |
| [stand](stand) | Wooden stand: model and cut sheets |
| [drawings](drawings) | Turbine drawing and nozzle section |
| [calculations](calculations) | Prediction, simulation and validation scripts |
| [source](source) | Python scripts that generate the CAD, drawings and renders |
| [report](report) | [Final report](report/final_report.pdf) and test log |
| [docs](docs) | Design notes and assembly guide |

## Team

Yassin Wael Adel · [Adham Waleid Elgharabawy](https://github.com/Adham-Elgharabawy) · Seif Eldin Ashraf · Hamza Tamer Nazmy · Aly Mohamed Abdelhamid

We worked on the design, printing, build, tests and report together. Adham's copy of the project is [here](https://github.com/Adham-Elgharabawy/mini-pelton-wheel). Course professor: Prof. Hany El Sayed.
