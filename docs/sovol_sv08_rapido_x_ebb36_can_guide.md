# Sovol SV08 Rapid Burner v8 Ultra-High-Flow Overhaul Guide

### 120W Phaetus Rapido X (Liber™ Module) + Mellow Orbiter 2.5 (LDO Motor) + BTT EBB36 CAN Gen2 + Cartographer V4 + Toolhead Neopixels

This engineering guide details the complete conversion of the Sovol SV08 toolhead to the ultra-lightweight **Rapid Burner v8 SV08 Hybrid** architecture equipped with the **Phaetus Rapido X** hotend, the **Mellow Orbiter 2.5** planetary dual-drive extruder, and integrated **3-LED RGBW toolhead illumination**. By pairing the Orbiter 2.5's **12 mm hardened steel dual-drive hobs** and high-efficiency **7.5:1 planetary gearbox** with the Rapido X's monolithic **Liber™ high-flow architecture**, this build eliminates filament stripping, lowers motor operating RPM to prevent back-EMF stalls, drops toolhead mass to ~245g, and unlocks sustained volumetric flow rates of **75 to 90+ mm³/s**. The toolhead is controlled over a high-power BTT EBB36 CAN Gen2 bus, illuminated with a 3-button Stealthburner RGBW harness, and leveled using a Cartographer V4 eddy-current probe for rapid bed meshes, QGL, and nozzle-tap Z-homing.

---

## 1. Canadian Bill of Materials (BoM) & Procurement

All prices are in **CAD** and reflect delivered domestic pricing within Canada or standard tracked direct import with no surprise brokerage fees.

### Core Hardware, Extrusion & Electronics

| Component | Canadian / Direct Source | Estimated Price (CAD) | Notes |
| :--- | :--- | :--- | :--- |
| **Phaetus Rapido X Hotend (120W, 24V)** | [3D Printing Canada](https://3dprintingcanada.com) / Spool3D / Phaetus Direct | $135.00 – $155.00 | Liber™ internal split melt core, 120W ceramic core, PT1000 sensor, 16 mm 4-bolt rigid cage. |
| **Mellow Orbiter 2.5 Extruder Kit** | Spool3D / West3D / Mellow (AliExpress) | $65.00 – $78.00 | Factory pre-assembled with **12 mm dual hobs**, 7.5:1 planetary gearbox, and tension lever. |
| **LDO 36mm High-Temp Stepper (`LDO-36STH20-1004AHG`)** | Included with Orbiter 2.5 | $0.00 *(Included)* | Pre-installed 10T pinion, Class H high-temperature windings (up to 130°C continuous ambient). |
| **BTT EBB36 CAN Gen2 (TMC2209)** | [Spool3D](https://spool3d.ca) / BTT AliExpress | $38.00 – $48.00 | Gen2 board (STM32G0B1 MCU + onboard LIS2DW accelerometer). Matches round 36 mm motor body. |
| **BTT U2C V2.1 USB-to-CAN Bridge** | [Spool3D](https://spool3d.ca) / Amazon.ca | $28.00 – $34.00 | Mounts in bottom electronics bay; bridges host USB to high-speed CAN bus. |
| **Cartographer V4 (AIO CAN / USB)** | Already Owned | $0.00 *(Owned)* | Handles Z-homing, QGL, eddy bed mesh scanning, Cartographer Touch, and ADXL345 input shaping. |
| **High-Flex 4-Conductor Umbilical Cable (3.0m)** | Spool3D / Mellow / West3D | $16.00 – $22.00 | **2× 18 AWG** (Power/GND for 120W load) + **2× 24 AWG Twisted Pair** (CAN_H / CAN_L). |
| **Stealthburner 3-LED RGBW Harness Kit** | Spool3D / 3D Printing Canada / Amazon.ca | $11.00 – $15.00 | Pre-soldered PTFE harness: 3× mini-button SK6812 RGBW PCBs (1 Logo + 2 Nozzle lights). |

### Fasteners, Cooling & Hardware

| Component | Source / Canadian Vendor | Estimated Price (CAD) | Notes |
| :--- | :--- | :--- | :--- |
| **24V 4010 Dual Ball-Bearing Blowers (2 pcs)** | Spool3D / Amazon.ca (GDSTIME) | $16.00 – $22.00 | Dual part-cooling blowers mounted inside Rapid Burner v8 cowl. |
| **24V 3010 Axial Heatsink Fan** | Included with Rapido X / Spool3D | $0.00 – $8.00 | High-static pressure heatsink fan (clips directly onto Rapido X heatsink). |
| **M3 Threaded Heat-Set Inserts (M3×4×5 mm, 20 pcs)** | Amazon.ca / Spool3D | $9.00 – $12.00 | Standard short Voron-spec brass heat-set inserts. |
| **Bondtech BiMetallic CHT Nozzle (0.8 mm V6)** | Spool3D / 3D Printing Canada | $28.00 – $34.00 | Direct V6 thread into Rapido X heater block. Hardened steel tip + 3-way copper core. |
| **Capricorn XS PTFE Tubing Snippet (1.75 mm)** | 3D Printing Canada / Spool3D | $6.00 – $8.00 | ~13.8 mm needed to bridge the Orbiter 2.5 output seat to the Rapido X heatsink entry. |
| **M2.5 & M3 Hex Fastener Kit** | Amazon.ca / Princess Auto / Spool3D | $12.00 – $16.00 | M2.5×8 mm (Rapido X mount), M3×8, M3×12, M3×16, M3×25 mm SHCS. |
| **Total Estimated Investment:** | | **~$356.00 – $425.00 CAD** | *(Cartographer V4 already on hand)* |

---

## 2. Toolhead Kinematics: Why the Orbiter 2.5 Solves the Flow Bottleneck

Switching to the **Orbiter 2.5** resolves the backpressure and motor starvation ceilings encountered with miniature BMG hobs:

```
       [ Stock SV08 Factory Carriage ] ────────► ~425g Total Mass (Heavy, slow, high inertia)
                             ▼
       [ DB + Sherpa Micro (8T)      ] ────────► ~210g Total Mass (515 RPM @ 75 mm³/s, tiny 7.3mm hobs)
                             ▼
       [ DB + Orbiter 2.5 + Rapido X ] ────────► ~248g Total Mass (374 RPM @ 75 mm³/s, 12mm dual hobs)
```

### Engineering Advantages of the Orbiter 2.5

1. **Large $12\text{ mm}$ Dual-Drive Hobs:** Standard mini-BMG hobs have a root diameter of only $\sim 7.3\text{ mm}$, concentrating push force into a narrow bite point that chews filament when backpressure spikes. The Orbiter 2.5's 12 mm hobs provide a **64% larger contact patch**, spreading clamping force and eliminating filament stripping up to 10 kg of thrust.
2. **Back-EMF RPM Reduction:** The $7.5:1$ planetary gearbox keeps motor speed low. At $75\text{ mm}^3/\text{s}$ ($v_{\text{filament}} \approx 31.2\text{ mm/s}$), the custom LDO pancake motor spins at **only 374 RPM** (compared to 515 RPM on an 8T Sherpa Micro). At 374 RPM, the motor operates in its peak torque plateau without back-EMF torque roll-off.
3. **Pre-Assembled Planetary Alignment:** Unlike kit extruders requiring manual shimming and backlash tuning between a spur pinion and POM gear, the Orbiter 2.5 features an enclosed, factory-lubricated planetary gearbox with zero backlash.
4. **Quick-Action Tension Lever:** Features a 3-position lever (Open, Soft/TPU, Hard/Rigid) allowing instant filament unloading and repeatable spring preload.

---

## 3. Printed Parts Repository & Slicing Specifications

All components **must** be printed in engineering thermoplastics to handle the radiant heat of the 120W ceramic core and high-speed chamber temperatures.

```
 ┌────────────────────────────────────────────────────────┐
 │ RECOMMENDED: Fiberon™ PET-CF17, PA-CF, ABS, ASA, PC-PBT│
 ├────────────────────────────────────────────────────────┤
 │ UNACCEPTABLE: Standard PLA, Unfilled PETG, TPU          │
 └────────────────────────────────────────────────────────┘
```

### Bambu Lab A1 Mini + Fiberon™ PET-CF17 Slicing & Engineering Guide

Printing the Rapid Burner v8 toolhead on a **Bambu Lab A1 Mini** using **Polymaker Fiberon™ PET-CF17** with a **0.6 mm hardened steel nozzle** is an ideal pairing. Unlike ABS/ASA (which requires a high-temperature heated chamber to prevent severe corner warping on an open-air bed slinger), PET-CF17 exhibits minimal thermal contraction during printing and lays down cleanly in ambient air. The 17% chopped carbon fiber reinforcement imparts exceptional stiffness, creep resistance, and dimensional stability.

#### 1. Why 0.6 mm Nozzle + Reduced Layer Height (0.16–0.18 mm) is the Optimal Strategy
* **Fiber Agglomeration Safety:** Chopped carbon fibers can intermittently bridge or accumulate behind standard 0.4 mm orifices. A 0.6 mm nozzle guarantees smooth, clog-free extrusion with fiber-filled materials.
* **Overcoming the "0.6 mm Detail Penalty":** Conventional profiles pair a 0.6 mm nozzle with coarse 0.28–0.32 mm layers. However, reducing layer height to **0.16 mm – 0.18 mm** preserves crisp overhangs, smooth aerodynamic airflow duct contours inside the cowl, and clean dimensional tolerances around M3 heat-set holes.
* **Superior Inter-Layer Shear Strength:** Layer adhesion in filled filaments is driven by contact surface area. A **0.62 mm line width at 0.16–0.18 mm layer height** achieves a high aspect ratio ($W/H \approx 3.5\text{ to }3.9$). This wide, flattened bead maximizes contact surface area and promotes planar alignment of the carbon fibers across each layer boundary, resulting in substantially higher tensile and Z-axis impact resistance.
* **Perimeter Optimization:** Standard Voron specifications mandate $\ge 1.6\text{ mm}$ solid perimeter walls. With a 0.6 mm nozzle, **3 wall loops** ($3 \times 0.62\text{ mm} \approx 1.86\text{ mm}$) comfortably exceeds this requirement while reducing print time compared to 4-5 loops on a 0.4 mm nozzle.
* **Arachne Wall Generator:** **Mandatory**. Enable the **Arachne** engine in Bambu Studio / OrcaSlicer. Arachne dynamically varies line width down to ~0.42 mm for thin internal duct vanes and delicate screw bosses, preventing missing perimeters or rounding of sharp features.

#### 2. Bambu Lab A1 Mini Slicer Profile (Bambu Studio / OrcaSlicer)

| Parameter | Recommended Setting | Rationale |
| :--- | :--- | :--- |
| **Nozzle Hardware** | **0.6 mm Hardened Steel Hotend** | **Mandatory.** Stock stainless steel hotends will wear out rapidly from 17% abrasive carbon fiber. |
| **Layer Height** | **0.18 mm** *(0.16 mm for hotend/extruder mounts)* | Sweet spot balancing fine Z-detail, smooth duct ceilings, and inter-layer contact area. |
| **First Layer Height** | **0.24 mm** | Accommodates bed texture variations and promotes initial adhesion. |
| **Line Widths** | Outer Wall: **0.60 mm**<br>Inner Wall / Infill: **0.62 – 0.65 mm** | Maximizes contact aspect ratio and fiber alignment. |
| **Wall Loops (Perimeters)** | **3 loops** | Yields ~1.86 mm solid wall thickness (exceeds Voron 1.6 mm requirement). |
| **Top / Bottom Solid Layers** | **5 Top / 5 Bottom** | Yields ~0.90 mm solid deck at 0.18 mm layer height. |
| **Sparse Infill** | **35% – 40% Gyroid** | Isotropic strength without crossing paths (prevents toolhead vibrations). |
| **Nozzle Temperature** | **285°C – 295°C** (First layer: 290°C) | Elevates melt fluidity and inter-layer polymer diffusion. |
| **Bed Temperature** | **75°C – 80°C** | A1 Mini bed limit is 80°C. 75°C provides solid adhesion for PET matrix. |
| **Build Plate & Prep** | **Textured PEI + Thin Glue Stick / Magigoo** | Critical release barrier: prevents PET from permanently bonding and damaging PEI coating. |
| **Part Cooling Fan** | **0% for layers 1–3; 15% – 25% max** | High cooling destroys layer adhesion in PET-CF. Keep fan as low as possible. |
| **Print Speeds** | Outer Wall: **45 – 60 mm/s**<br>Inner Wall: **80 – 100 mm/s**<br>Infill: **100 – 120 mm/s** | Moderate speeds ensure clean exterior finish and dimensional stability. |
| **X-Y Contour / Hole Compensation** | Hole: **+0.12 mm**<br>Contour: **0.00 mm** | Pre-compensates for transverse thermal shrinkage and heat-set insert hole contraction. |

#### 3. Support Tuning & Clean Separation Strategy (Preventing PET-CF Welding)

Carbon fiber filled filaments are notorious for fusing tenaciously to same-material supports because the 17% carbon fiber provides high thermal conductivity and a rough micro-texture that interlocks during extrusion at 285°C–295°C. To ensure supports release cleanly without gouging the toolhead:

##### Option A: Multi-Material Support Interface with AMS Lite (The Gold Standard)
If using the **AMS Lite**, take advantage of polymer chemical incompatibility:
* **Support Base:** Fiberon™ PET-CF17
* **Support Interface Material:** Standard **PLA** (or Bambu Support for PLA/PETG)
* **Top Z-Distance:** **0.00 mm** (True zero-gap interface!)
* **Top Interface Layers:** **2 to 3 layers** (solid interface)
* **Mechanism:** PLA and PET have fundamentally immiscible polymer chemistries; they do not cross-link or bond. A solid PLA interface allows printing 100% flat, injection-molded-quality overhang undersides that snap off cleanly by hand with zero residue.
* **Flushing Volume:** Set flushing volume between PET-CF and PLA to **$\ge 350\text{ mm}^3$** to ensure no PLA contaminates the structural PET-CF body.

##### Option B: Single-Material Support Tuning (PET-CF on PET-CF)
If printing without AMS Lite or using a single spool:
* **Support Type:** **Tree Slim / Tree Hybrid** (never use dense rectilinear base supports; tree branches localize contact points to tiny break-away tips).
* **Top Z-Distance:** **0.28 mm – 0.32 mm** *(Mandatory: standard 0.20 mm gaps will weld permanently with a 0.6 mm line width!)*
* **Bottom Z-Distance:** **0.28 mm**
* **Top Interface Layers:** **2 layers** with **Interface Pattern Spacing = 0.9 mm – 1.0 mm** (perforated grid, NOT solid). A perforated interface creates mechanical tear lines for clean peeling with needle-nose pliers.
* **XY Separation Distance:** **0.75 mm – 0.85 mm** (prevents support towers from fusing to vertical walls).
* **Support Interface Fan Speed:** In slicer filament settings, enable fan override to pulse the part cooling fan to **80% – 100% exclusively on the bridge/interface layer immediately above the support**. This rapidly quenches the underside bead before it can thermally melt into the support contact points.
* **Removal Timing:** **Always remove all support structures BEFORE annealing.** If parts are baked at 120°C with supports attached, the support boundary will cross-crystallize and become virtually unremovable.

#### 4. Thermal Annealing Protocol & Anisotropic Shrinkage Dynamics

##### Fiberon™ PET-CF17 Thermal Evolution: Why the Full 10-Hour Cycle Matters
Polymaker's technical specification prescribes **80°C for 2 hours (stress relief) followed by 120°C for 10 hours (crystallization)**. Here is why the extended duration and two-step ramp are critical:
* **As-Printed State (Amorphous):** In the as-printed state, the PET matrix is predominantly amorphous with a Heat Deflection Temperature (HDT) of only **$\sim 75^\circ\text{C} - 80^\circ\text{C}$**. Under the radiant thermal load of a 120W Phaetus Rapido X ceramic core inside an enclosed SV08 printing ABS (chamber temp $55^\circ\text{C} - 65^\circ\text{C}$), unannealed mounts will suffer heat creep and torque relaxation.
* **Step 1: 80°C Stress-Relief Dwell (2 Hours):** At $\sim 75^\circ\text{C}$ (the glass transition temperature $T_g$ of PET), frozen-in polymer extrusion stresses begin to relax. If heated directly to 120°C, the parts enter a rubbery state too quickly and distort under residual stress. The 2-hour dwell at 80°C relieves internal stress while initiating crystal nucleation at high viscosity, preventing geometric collapse.
* **Step 2: 120°C Secondary Crystallization (8 to 10 Hours):** Unlike fast-crystallizing polymers, PET requires sustained thermal energy to achieve maximum degree of crystallinity ($\sim 30\% - 35\%$). A short 1–2 hour bake only partially crystallizes the core. A full 8–10 hour soak at 120°C locks in the maximum achievable HDT of **up to $\sim 148^\circ\text{C} - 152^\circ\text{C}$** (at 0.45 MPa).
* **Step 3: Slow Furnace Cooling (Crucial):** Turn off the oven and allow parts to cool gradually inside over **3 to 4 hours** (ramp down $< 10^\circ\text{C}/\text{hr}$). Rapid cooling freezes in fresh thermal shock stresses.

##### Anisotropic Shrinkage Mechanics (XY vs. Z)
During crystallization, polymer chains pack tightly into crystalline lamellae, causing volumetric contraction. Because of the 17% chopped carbon fiber orientation, this shrinkage is heavily **anisotropic**:

$$\begin{aligned}
\text{Along Extrusion Path (XY Fiber Axis):} &\quad \mathbf{0.1\% \text{ to } 0.3\% \text{ shrinkage}} \\
\text{Transverse / Inter-Layer (Z-Axis):} &\quad \mathbf{0.8\% \text{ to } 1.4\% \text{ shrinkage}}
\end{aligned}$$

1. **Along the Extrusion Beads (XY Direction):** The rigid carbon fibers have near-zero thermal expansion and physically constrain the matrix from contracting along the toolpath. Hence, exterior dimensions in XY show virtually no shrinkage ($< 0.3\%$).
2. **Perpendicular to Beads & Across Layers (Z-Axis):** No fibers cross the inter-layer boundary, allowing the unconstrained PET matrix to contract significantly in Z.
3. **Impact on M3 Heat-Set Bores & Counterbores:**
   * Vertical holes contract inward in diameter by **$\sim 0.12\text{ mm} - 0.18\text{ mm}$**.
   * Horizontal holes become slightly ovalized due to differential Z-axis contraction.
4. **Slicer Pre-Compensation Rules:**
   * **XY Scale:** Keep at **`100.0%` to `100.1%`**.
   * **Z Scale:** Scale the model to **`101.0%` in Z** (e.g. for `Orbiter2_Hotend_Mount.stl`, `Orbiter2_Extruder_Mount.stl`, and `xcarriage-sv08_dragonburner_carriage.stl` to ensure vertical screw spacing remains perfectly aligned with the rail carriage).
   * **X-Y Hole Compensation:** Set to **`+0.12 mm`** in Bambu Studio / OrcaSlicer so M3 brass heat-set inserts drop in at the exact nominal Voron heat-stake depth.

##### The Powder-Bed / Salt-Bedding Technique (Zero-Deformation Annealing)
Thin-walled hollow parts—most notably the **main cooling cowl (`Cowl_NoProbe.stl`)** with its internal air duct channels and cantilevered 4010 blower horns—risk sagging under gravity when held at 120°C for 10 hours:
* **The Solution:** Submerge and pack the printed parts in **fine non-iodized powdered table salt** (or 00-grade micro silica casting sand) inside a metal bread pan or Pyrex dish.
* **Procedure:**
  1. Pour a 20 mm layer of fine salt into the bottom of the container.
  2. Place the part inside and pour salt over it, gently tapping and shaking the container so the fine powder flows into every internal duct channel, hollow void, and cantilever cavity.
  3. Tamp the salt down lightly until the part is completely encapsulated under 15 mm of packed salt.
  4. The salt behaves as a solid, continuous, heat-resistant support medium that supports all internal duct ceilings and overhangs isotropically throughout the 10-hour cycle at 120°C.
  5. After oven cooling, remove the part and rinse under warm tap water. The salt dissolves completely within minutes, leaving immaculate, mirror-smooth internal duct passages with 100% geometric fidelity!

#### 5. Component Support Matrix & Community Best Practices

A foundational tenet of the Voron Design and Rapid Burner v8 projects is **"Designed to print WITHOUT supports"**. Every official part is engineered with 45° overhang limits, teardrop holes, and sacrificial bridging membranes.

##### Component-by-Component Support Matrix

| Part File | Optimal Print Orientation | Support Required? | Community & Repository Insights |
| :--- | :--- | :--- | :--- |
| **`Cowl_NoProbe.stl`** | Face-Down (Voron logo flat on bed, exhaust horns pointing up) | **ABSOLUTELY NO SUPPORTS** | **#1 Beginner Failure Point:** Enabling global auto-supports generates support trees inside the serpentine 4010 blower duct channels. Because the ducts taper down to the nozzle, supports weld permanently and choke part cooling. The internal duct ceilings are angled at 45° to self-bridge cleanly. |
| **`Orbiter2_Hotend_Mount.stl`** | Flat on bottom heatsink collar flange | **NO SUPPORTS** | Rapid Burner v8 hotend mount with integrated Orbiter v2/2.5 upper mounting ears. Heatsink throat and 16 mm 4-hole pattern self-support via internal 45° chamfers. |
| **`Orbiter2_Extruder_Mount.stl`** | Flat on rear/mating face | **NO SUPPORTS** | Upper rear extruder bracket with captured M3 nut slot; employs **0.2 mm sacrificial bridging membranes** across screw counterbores. Pierce with a 2.5 mm hex key after printing. |
| **`[c]_Diffuser.stl`** | Flat on bed | **NO SUPPORTS** | 100% planar part. Print in clear PETG or transparent ABS. |
| **`Brace_Loop.stl` / `Brace_Straight.stl`** | Flat on bed | **NO SUPPORTS** | 100% planar lower rear fan horn brace. |
| **`NeoPixel_Mount.stl`** | Flat on bed | **NO SUPPORTS** | Rapid Burner v8 downward-angled LED pockets print cleanly without overhangs. |
| **`Old/NeoPixel_Soldering_Jig.stl`**| Flat on bed | **NO SUPPORTS** | Flat alignment fixture for soldering the 3-LED harness. |
| **`[o]_Carrier_Neopixel.stl`** | Flat on bed | **NO SUPPORTS** | Thin planar plate for the upper logo RGBW button LED. |
| **`Orbiter_v2_Carrier_RB_36.stl`**| Flat on bed | **NO SUPPORTS** | Official Chirpy2605 Rapid Burner (`_RB_36`) CAN board mount prints completely flat on its back face. |
| **`Orbiter_v2_Long_x2.stl`** | Flat on hexagonal side | **NO SUPPORTS** | Hexagonal profile allows printing flat on the bed so layer lines run along the standoff length for maximum shear strength. |
| **`gen2-short-cover-top-fixed.stl`** | Flat on top/outer face | **NO SUPPORTS** | Protective BTT EBB36 Gen2 shroud with top cable exit. |
| **`sv08-drag-chain-base-connector.stl`** | Flat on mounting base | **NO SUPPORTS** | Mounts to the rear gantry drag-chain anchor point. |
| **`umbilical-base-adapter.stl`** | Flat on base flange | **NO SUPPORTS** | Swivel adapter coupling the gantry base connector to the umbilical sleeve. |
| **`umbilical-base-sleeve.stl`** | Vertical on base flange (with 5 mm brim) | **NO SUPPORTS** | Tall curved umbilical guide sleeve; use a 5 mm outer brim to secure bed adhesion. |
| **`cable-cover.stl`** | Flat on bed | **NO SUPPORTS** | Snap-on wire channel cover. |
| **`Old/xcarriage-sv08_dragonburner_carriage.stl`** | Flat on MGN12 rail mating surface | **NO SUPPORTS** *(Optional: belt slot only)* | Uses standard Voron v0.2 carriage mount points shared by Rapid Burner v8. Belt clamping teeth and screw holes self-bridge. |
| **`Old/dragon_burner_carto_probe.stl`** | Flat on base plate (Z=0) | **OPTIONAL (Single Shelf Only)** | Small overhang at $Z \approx 12\text{ mm}$ to clear the rail carriage screw head. Bridges cleanly with bridge cooling, or use a tiny manual Tree support *exclusively* under the 12 mm shelf. |

##### Three Essential Community Slicing Rules for Rapid Burner v8
1. **Never Enable Global "Auto Generate Supports":** Always leave supports turned **OFF** globally in your slicer. If you want support on the single 12 mm Cartographer screw shelf, use **Manual / Paint-On Supports** with a brush. Global auto-supports will destroy the cowl's internal aerodynamics.
2. **The Sacrificial Bridging Layer:** In slicer layer previews, counterbored screw holes will appear "solid" or "blocked" by a single layer. This is not a CAD glitch; it is an intentional 0.2 mm membrane that gives the slicer a continuous ceiling to bridge over. Once printed, pop an M3 screw or Allen key through the hole to clear the membrane cleanly.
3. **Bridge Settings for 0.6 mm Nozzle:** Because a 0.6 mm nozzle extrudes a heavier molten bead, set your slicer's **Bridge Speed to 25 – 35 mm/s** and **Bridge Flow Ratio to 0.92 – 0.95**. This slightly stretches the molten bridge across open gaps, preventing drooping.

### Required STL Files & Component Repository

All official **Rapid Burner v8** core STLs, EBB36 Gen2 CAN board mount and protective cover, SV08 swivel umbilical support suite, SV08 rail interface carriage, and Cartographer probe mounts have been verified, downloaded, and staged in [`3D Files/`](../3D%20Files/) (with earlier-printed compatible carriage/probe parts in [`3D Files/Old/`](../3D%20Files/Old/)).

#### 1. Official Rapid Burner v8 Toolhead STLs (Chirpy2605 Upstream)
* **Upstream Repository:** [Chirpy2605 Voron / Rapid Burner v8 GitHub](https://github.com/chirpy2605/voron/tree/main/V0/Rapid_Burner) (`STLs/v0.2/`)
* **Why Rapid Burner v8 for the Phaetus Rapido X:** The Phaetus Rapido X has an overall length of **79.2 mm** ($arnothing 24 \times 79.2\text{ mm}$, matching the Rapido UHF form factor). Rapid Burner v8 stretches the cooling cowl to **76.0 mm** and shifts the hotend/extruder mounting datum **8.5 mm upward** relative to the standard Voron v0.2 X-carriage mounting holes. This ensures the dual 4010 part-cooling ducts aim directly below the Rapido X nozzle tip while keeping the nozzle at the **exact same Z-height** relative to the X-carriage (zero loss in X, Y, or Z build volume).
* **Staged in `3D Files/`:**
  * [`Orbiter2_Hotend_Mount.stl`](../3D%20Files/Orbiter2_Hotend_Mount.stl): **ACTIVE HOTEND MOUNT (`STLs/v0.2/Orbiter2_Hotend_Mount.stl`).** Engineered specifically for the Phaetus Rapido UHF / Rapido X 16 mm 4-bolt circle pattern on the lower collar while integrating the Orbiter v2.0 / v2.5 mounting ears on top. Accepts **four M3×4×5 mm brass heat-set inserts** (two on the front/sides for cowl fastening, two on the top ears for extruder fastening) and features a top bore/groove for an optional heatsink thermistor.
  * [`Orbiter2_Extruder_Mount.stl`](../3D%20Files/Orbiter2_Extruder_Mount.stl): **ACTIVE EXTRUDER REAR BRACKET (`STLs/v0.2/Orbiter2_Extruder_Mount.stl`).** Upper rear mounting plate for the Orbiter v2.0 / v2.5. Houses a captured **M3 square or hex nut** that receives the rear **M3×20 mm** rigidifying screw passing through the top of the X-carriage.
  * [`Cowl_NoProbe.stl`](../3D%20Files/Cowl_NoProbe.stl): Extended 76.0 mm Rapid Burner v8 main cooling cowl without front probe pocket (`STLs/v0.2/Cowl_NoProbe.stl`), enclosing dual 4010 part-cooling blowers and a screwless clip-in 3010 heatsink fan.
  * [`[c]_Diffuser.stl`](../3D%20Files/%5Bc%5D_Diffuser.stl): Front Voron logo diffuser (`STLs/v0.2/[c]_Diffuser.stl`). **Print in clear/natural transparent PETG or clear ABS**.
  * [`Brace_Loop.stl`](../3D%20Files/Brace_Loop.stl) or [`Brace_Straight.stl`](../3D%20Files/Brace_Straight.stl): Lower rear fan brace securing the dual 4010 blower duct horns together with two M3×6 mm BHCS. `Brace_Loop` includes a zip-tie anchor loop.
  * [`NeoPixel_Mount.stl`](../3D%20Files/NeoPixel_Mount.stl) & [`Old/NeoPixel_Soldering_Jig.stl`](../3D%20Files/Old/NeoPixel_Soldering_Jig.stl): Rapid Burner v8 angled downward nozzle LED carrier and assembly soldering jig.
  * [`[o]_Carrier_Neopixel.stl`](../3D%20Files/%5Bo%5D_Carrier_Neopixel.stl): Upper logo LED carrier board for a single Neopixel/SK6812 button PCB.
  * *(Note on Superseded Dragon Burner Files in [`3D Files/Old/`](../3D%20Files/Old/)):* Earlier short-body Dragon Burner files (`RapidoHF_Mount.stl`, `Dragon_Mount.stl`, `Orbiter2_Mount.stl`, `Orbiter_v2_Carrier_DB_36.stl`, and `ADXL_Mount_Front.stl`) are archived in `3D Files/Old/` and are not used in the Rapid Burner v8 build.

#### 2. Official EBB36 CAN Board Mount, Standoffs & Protective Cover
* **Upstream Repositories:**
  * [Chirpy2605 Voron / PCB Mounts GitHub](https://github.com/chirpy2605/voron/tree/main/general/PCB_Mounts)
  * [EBB36 Gen2 Toolhead Cover by lordofhyphens (Printables 1003534)](https://www.printables.com/model/1003534-ebb36-gen2-toolhead-cover)
* **Staged in `3D Files/`:**
  * [`Orbiter_v2_Carrier_RB_36.stl`](../3D%20Files/Orbiter_v2_Carrier_RB_36.stl): Official Chirpy2605 **Rapid Burner (`_RB_36`)** carrier bracket (87.1 mm length to match Rapid Burner's raised extruder position) designed for 36 mm round toolhead boards (BTT EBB36 Gen2) mounted behind the Orbiter v2/2.5 motor body. Includes a vertical umbilical strain-relief pillar for 1–2 zip-ties.
  * [`Orbiter_v2_Long_x2.stl`](../3D%20Files/Orbiter_v2_Long_x2.stl): Pair of 19.0 mm hexagonal motor standoffs positioned between the LDO 36 mm pancake stepper and `Orbiter_v2_Carrier_RB_36.stl`, maintaining a 1–2 mm thermal air gap behind the motor.
  * [`gen2-short-cover-top-fixed.stl`](../3D%20Files/gen2-short-cover-top-fixed.stl): Protective rear shroud for the BTT EBB36 Gen2 board with a fixed top umbilical exit.

#### 3. SV08 Swivel Umbilical Support & Cable Cover Suite
* **Model:** [SV08 Swivel Umbilical Support by Riston (Printables 9965815)](https://www.printables.com/model/9965815-sv08-swivel-umbilical-support)
* **Staged in `3D Files/`:**
  * [`sv08-drag-chain-base-connector.stl`](../3D%20Files/sv08-drag-chain-base-connector.stl): Bolts directly to the SV08 rear gantry drag-chain mounting point after removing the stock drag chain.
  * [`umbilical-base-adapter.stl`](../3D%20Files/umbilical-base-adapter.stl): Swivel pivot adapter that couples into the base connector, allowing the umbilical support to rotate freely across X/Y travel without twisting the cable.
  * [`umbilical-base-sleeve.stl`](../3D%20Files/umbilical-base-sleeve.stl): 90.4 mm tall curved support sleeve that guides the braided CAN umbilical + reverse Bowden tube into a sweeping overhead arch.
  * [`cable-cover.stl`](../3D%20Files/cable-cover.stl): Protective wire channel cover (46.9 mm tall).

#### 4. SV08 Gantry Carriage Interface
* **Model:** [SV08 Minimalistic Dragon Burner X-Carriage by Francois Rainville (Printables 1157742)](https://www.printables.com/model/1157742-sv08-minimalistic-dragonburner-x-carriage)
  * **File (Printed in Batch 1):** [`Old/xcarriage-sv08_dragonburner_carriage.stl`](../3D%20Files/Old/xcarriage-sv08_dragonburner_carriage.stl)
  * **100% Rapid Burner v8 Compatibility:** Both Dragon Burner v8 and Rapid Burner v8 share the identical **Voron v0.2 X-carriage mounting hole pattern**. This carriage is the **only** part that mounts directly to the Sovol SV08 MGN12H linear rail block.
  * **Mounting Orientation & Screw Path:**
    * **Rear Face ($Y = 12.0\text{ mm}$):** Seats perfectly flush against the steel face of the MGN12H linear rail bearing block.
    * **Front Face ($Y = 0.0\text{ mm}$):** Faces forward toward the Rapid Burner v8 toolhead.
    * **Fasteners to Rail Block:** Four **M3×12 mm SHCS** enter from the front through deep 6 mm counterbores at $X = \pm 10\text{ mm}, Z = \pm 10\text{ mm}$, passing through 3.3 mm through-holes to thread directly into the four tapped M3 holes of the steel MGN12H block.
  * **CoreXY Belt Retention Mechanics:**
    * Molded GT2 belt teeth ($2.0\text{ mm}$ pitch) are located inside the left and right vertical belt pockets between $Y = 10.8\text{ mm}$ and $11.6\text{ mm}$.
    * **The teeth face REARWARD toward the MGN12H bearing block.**
    * When CoreXY belts are seated in the pockets (toothed belt side engaging the printed teeth) and the carriage is screwed down onto the rail block, the steel block acts as the clamp backplate, rigidly trapping the belts in positive mechanical engagement.
    * > [!IMPORTANT] **CoreXY Belt Geometry Compensation (Method A)**
    * > Clamping the belt smooth backing directly against the MGN12H block face ($Y = 12.00\text{ mm}$) establishes a **$0.00\text{ mm}$ backing offset**, eliminating the $\sim 1.4\text{--}1.6\text{ mm}$ forward standoff of the stock Sovol sheet-metal plate.
    * > If pairing this carriage with **Mad Mechatronic's Sovol SV08 CoreXY Fix (`#1126481`)**, do **not** use the upstream pre-rendered STLs unadjusted (which will over-correct in Y). Apply **Method A** as documented in [`docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md`](./sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md): measure your stock plate offset `d_stock` ($1.4\text{--}1.6\text{ mm}$) with bench calipers, add `+ d_stock` to the four pulley Y-offsets (`ofsRearLeftPulley`, `ofsRearRightPulley`, `ofsFrontLeftPulley`, `ofsFrontRightPulley`) in OpenSCAD, and export custom STLs before printing in annealed Fiberon PET-CF17.
  * **Toolhead Fastening Interfaces:**
    * **2× Front M3 Heat-Set Inserts:** Melt two standard short M3 heat-set inserts into the front bores ($X = \pm 12.5\text{ mm}, Z = 5.0\text{ mm}$) to receive the two **M3×12 mm BHCS/SHCS** mounting bolts from the Rapid Burner v8 cowl (`Cowl_NoProbe.stl`).
    * **1× Rear Rigidifying Screw:** A 5th **M3×20 mm BHCS/SHCS** enters through the rear counterbore at the top center ($X = 0.0\text{ mm}, Z = 15.3\text{ mm}$) and threads forward into the captured **M3 square/hex nut** inside [`Orbiter2_Extruder_Mount.stl`](../3D%20Files/Orbiter2_Extruder_Mount.stl) to eliminate toolhead rocking.

#### 5. Cartographer V4 Eddy Probe Mount
* **Model:** [DragonBurner Cartographer/Beacon Probe Mount by HakunaMatata (Printables 809967)](https://www.printables.com/model/809967-dragonburner-cartographerbeacon-probe-mount)
  * **File (Printed in Batch 1):** [`Old/dragon_burner_carto_probe.stl`](../3D%20Files/Old/dragon_burner_carto_probe.stl)
  * **Rapid Burner v8 Height Compatibility:** Because Rapid Burner v8 shifts the hotend mount 8.5 mm upward relative to the X-carriage mounting holes to compensate for the 79.2 mm Rapido X length, the nozzle tip sits at the **exact same Z-datum** relative to the X-carriage as on a standard Dragon Burner. Thus, this mount maintains the exact same **2.5 mm – 3.0 mm coil-to-nozzle air gap**.
  * **Rear Tail Architecture:** Positions the Cartographer coil centered along the X-axis ($X\text{-offset} \approx 0.0\text{ mm}$) and **$27.8\text{ mm}$ directly behind the nozzle tip** ($Y\text{-offset} \approx +27.8\text{ mm}$).
  * **Screw Head Clearance:** Includes a molded relief shelf at $Z \approx 12\text{ mm}$ specifically contoured to clear the MGN12H carriage mounting screw heads.
  * **Mounting Attachment:** Attaches to the toolhead/carriage assembly using **two M3 screws** through the vertical mounting channels on the side wings ($X = 129.1\text{ mm}$ and $X = 170.9\text{ mm}$).
  * **Probe PCB Fastening:** The Cartographer V4 board slides into the lower horizontal mounting pocket and is secured with **two M2.5 screws** through its 10 mm spaced mounting holes ($X = 145\text{ mm}$ and $X = 155\text{ mm}$).

---

## 4. Mechanical Fabrication, LED Installation & Assembly

```
                    [ SV08 X-Carriage Linear Rail ]
                                   │
              ┌────────────────────┴────────────────────┐
              │     Rapid Burner v8 SV08 Gantry Mount   │
              └────────────────────┬────────────────────┘
                                   │
            ┌──────────────────────┼──────────────────────┐
            ▼                      ▼                      ▼
    [ BTT EBB36 Gen2 ]      [ Mellow Orbiter 2.5 ]   [ Cartographer V4 ]
    (Orbiter_v2_Carrier     [ + Orbiter2_Extruder ]  (Rear Tail Mount)
     _RB_36 + Gen2 Cover)   [   _Mount.stl        ]
                                   │
                                   │ (~13.8 mm Chamfered PTFE)
                                   ▼
                      [ Orbiter2_Hotend_Mount.stl ]
                                   │ (4× M2.5 Screws on 16mm BCD)
                                   ▼
                         [ Phaetus Rapido X ]
                       (Liber™ Monolithic Block)
                                   │
                     [ 0.8 mm BiMetallic CHT Nozzle ]
                                   │
            ┌──────────────────────┴──────────────────────┐
            ▼                                             ▼
    [ Logo RGBW LED (1) ]                      [ Dual Nozzle RGBW LEDs (2 & 3) ]
    (Behind [c]_Diffuser)                      (Angled Downward at Nozzle Tip)
```

### Step 1: Toolhead Tear-Down & Drag Chain Removal
1. Unplug the factory umbilical cable and unbolt the stock SV08 toolhead assembly from the MGN12H linear rail bearing block.
2. Remove the stock drag chain completely from both the X-carriage and the rear gantry mount.
3. Clean and lubricate the SV08 X-axis linear rail carriage using light synthetic machine oil (ISO VG 32 or Super Lube 51004).

### Step 2: SV08 MGN12H X-Carriage, CoreXY Belt Clamping & Heat-Set Inserts
1. **Heat-Set Insert Installation:**
   * Melt **two standard short M3 heat-set inserts (M3×4×5 mm)** into the two front bores on [`Old/xcarriage-sv08_dragonburner_carriage.stl`](../3D%20Files/Old/xcarriage-sv08_dragonburner_carriage.stl) located at $X = \pm 12.5\text{ mm}, Z = 5.0\text{ mm}$ using a soldering iron set to 240°C.
   * Ensure inserts seat completely flush with the front face ($Y = 0.0\text{ mm}$) to provide a clean, square mating deck for the toolhead.
2. **Carriage Orientation:**
   * The flat rear face ($Y = 12.0\text{ mm}$) seats directly flush against the steel face of the SV08 MGN12H linear rail bearing block.
   * The front face with deep 6 mm counterbores ($Y = 0.0\text{ mm}$) faces forward toward the user.
3. **CoreXY Belt Clamping:**
   * Slide the left and right CoreXY belts into their respective vertical slots on the carriage.
   * **Orient the belts so their toothed side meshes directly into the printed GT2 teeth inside the carriage pockets.** These molded teeth face **rearward toward the rail block**.
   * Pull the belts taut so their teeth seat firmly into positive engagement with the carriage teeth.
4. **Bolting to the Rail Block:**
   * Insert **four M3×12 mm SHCS** from the front through the four counterbores ($X = \pm 10\text{ mm}, Z = \pm 10\text{ mm}$).
   * Thread them directly into the four tapped M3 holes of the steel MGN12H block and tighten progressively in a cross pattern.
   * **Clamping Action:** When tightened down, the flat steel face of the MGN12H block acts as a continuous clamp plate against the back of the belts, trapping both CoreXY belts with zero slip.
   * **CoreXY Belt Alignment Check (Method A):** With the belt backs clamped at $Y = 12.00\text{ mm}$ ($0.00\text{ mm}$ backing offset against the MGN12H block face), verify your gantry XY joints were printed using **Method A** (`+ d_stock` OpenSCAD offset compensation) from Section 2.A of the [Gantry Rebuild & Titanium X-Beam Prep Guide](./sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md) so the CoreXY belt paths run 100% parallel to the X-axis and Y-rails with zero racking or flange rub.

### Step 3: Rapido X Hotend Mount Prep & Nozzle Seating
1. **Hotend Mount Heat-Set Inserts:**
   * Melt **four M3×4×5 mm brass heat-set inserts** into [`Orbiter2_Hotend_Mount.stl`](../3D%20Files/Orbiter2_Hotend_Mount.stl):
     * **2× front/side inserts** for securing `Cowl_NoProbe.stl`.
     * **2× top vertical inserts** (in the upper extruder mounting ears) for securing the Orbiter 2.5 and `Orbiter2_Extruder_Mount.stl`.
2. **Extruder Mount Nut Trap:**
   * Press **one M3 square nut** (or M3 hex nut) into the rear slot of [`Orbiter2_Extruder_Mount.stl`](../3D%20Files/Orbiter2_Extruder_Mount.stl) after clearing the 0.2 mm sacrificial bridging layer from its screw hole with a 2.5 mm hex key.
3. **Fasten Hotend:**
   * Seat the cylindrical heatsink throat of the Phaetus Rapido X into the bottom collar recess of `Orbiter2_Hotend_Mount.stl`. Fasten using **four M2.5×8 mm SHCS** through the 16 mm bolt circle pattern.
4. **Nozzle Seating:**
   * Thread the Bondtech 0.8 mm BiMetallic CHT nozzle directly into the Rapido X heater block. Hand-tighten cold to **2.5 N·m**. The monolithic titanium cage allows one-handed tightening without needing a second tool to counter-hold the block.

### Step 4: PTFE Bridge & Extruder Sub-Assembly
1. Measure the distance between the bottom exit guide of the Orbiter 2.5 and the internal stop of the Rapido X heatsink mounted in `Orbiter2_Hotend_Mount.stl` (typically **~13.8 mm**).
2. Cut a snippet of Capricorn XS tubing to length with square ends and chamfer both internal ends at a 60° angle.
3. Seat the PTFE tube inside the Rapido X heatsink, position [`Orbiter2_Extruder_Mount.stl`](../3D%20Files/Orbiter2_Extruder_Mount.stl) in place, and press the Orbiter 2.5 firmly on top.
4. Fasten the Orbiter 2.5 and `Orbiter2_Extruder_Mount.stl` down into the two top M3 heat-set inserts of `Orbiter2_Hotend_Mount.stl` using **two M3×18 mm or M3×20 mm BHCS/SHCS**.

### Step 5: Stealthburner 3-LED Harness Integration
The Stealthburner LED kit consists of **3 daisy-chained SK6812 RGBW mini button PCBs** wired in series with flexible PTFE wire:
* **LED 1 (First in chain):** Snaps into the upper logo carrier ([`[o]_Carrier_Neopixel.stl`](../3D%20Files/%5Bo%5D_Carrier_Neopixel.stl)) positioned directly behind the front Voron logo diffuser ([`[c]_Diffuser.stl`](../3D%20Files/%5Bc%5D_Diffuser.stl)).
* **LEDs 2 & 3 (Second and third in chain):** Seat into the left and right downward-facing nozzle pockets ([`NeoPixel_Mount.stl`](../3D%20Files/NeoPixel_Mount.stl), soldered with the aid of [`Old/NeoPixel_Soldering_Jig.stl`](../3D%20Files/Old/NeoPixel_Soldering_Jig.stl)), aiming illumination directly at the 0.8 mm CHT nozzle tip.
* **Routing:** Route the PTFE wiring harness through the internal wire management channel inside the Rapid Burner v8 cowl (`Cowl_NoProbe.stl`). Terminate the 3-pin connector (5V, Data In, GND) to plug into the EBB36 Gen2 `RGB` port.

### Step 6: Core Toolhead Assembly, Cowl, CAN Board & Swivel Umbilical Installation
1. **Cooling Fans & Cowl Assembly:**
   * Clip the 3010 axial heatsink fan (screwless attachment) and mount the two 24V 4010 part-cooling blowers into [`Cowl_NoProbe.stl`](../3D%20Files/Cowl_NoProbe.stl).
   * Slide the cowl over the hotend sub-assembly and secure the cowl to `Orbiter2_Hotend_Mount.stl` using **two M3×8 mm BHCS/SHCS**.
   * Fasten the lower rear fan horns together behind the hotend using [`Brace_Loop.stl`](../3D%20Files/Brace_Loop.stl) (or [`Brace_Straight.stl`](../3D%20Files/Brace_Straight.stl)) with **two M3×6 mm BHCS**.
2. **Toolhead to Carriage Mating:**
   * Align the assembled Rapid Burner v8 toolhead against the front of the installed X-carriage (`Old/xcarriage-sv08_dragonburner_carriage.stl`).
   * Pass **two M3×12 mm BHCS/SHCS** through the cowl mounting bores into the **two M3 heat-set inserts** on the front of the carriage ($X = \pm 12.5\text{ mm}, Z = 5.0\text{ mm}$).
   * Insert **one M3×20 mm BHCS/SHCS** from behind through the top-center counterbore of the carriage ($X = 0.0\text{ mm}, Z = 15.3\text{ mm}$) and thread it forward into the captured M3 nut inside `Orbiter2_Extruder_Mount.stl` to lock the upper toolhead completely rigid.
3. **EBB36 Gen2 CAN Board & Protective Cover:**
   * Fasten the BTT EBB36 Gen2 board to the rear of the LDO 36 mm motor using [`Orbiter_v2_Carrier_RB_36.stl`](../3D%20Files/Orbiter_v2_Carrier_RB_36.stl) and the two [`Orbiter_v2_Long_x2.stl`](../3D%20Files/Orbiter_v2_Long_x2.stl) hexagonal standoffs (use M3 BHCS screws with nylon washers under the screw heads on the PCB face).
   * Secure the CAN umbilical cable to the vertical strain-relief post on `Orbiter_v2_Carrier_RB_36.stl` using **two 2.5 mm zip-ties**, leaving a relaxed 15–20 mm service loop before the EBB36 power/CAN connector.
   * Fit the protective board shroud ([`gen2-short-cover-top-fixed.stl`](../3D%20Files/gen2-short-cover-top-fixed.stl)) and wire channel cover ([`cable-cover.stl`](../3D%20Files/cable-cover.stl)).
4. **SV08 Swivel Umbilical Support Installation:**
   * Bolt [`sv08-drag-chain-base-connector.stl`](../3D%20Files/sv08-drag-chain-base-connector.stl) to the rear gantry frame where the stock drag chain base was removed.
   * Fit [`umbilical-base-adapter.stl`](../3D%20Files/umbilical-base-adapter.stl) and [`umbilical-base-sleeve.stl`](../3D%20Files/umbilical-base-sleeve.stl) onto the base connector.
   * Route the braided-sleeved CAN umbilical cable alongside the reverse Bowden PTFE tube through `umbilical-base-sleeve.stl` so the PTFE tube acts as an elastic spine, maintaining a clean, self-supporting overhead arc to the toolhead across the full $350 \times 350 \times 345\text{ mm}$ travel envelope.

### Step 7: Cartographer V4 Rear Mount Installation & Air Gap Calibration

HakunaMatata's [`Old/dragon_burner_carto_probe.stl`](../3D%20Files/Old/dragon_burner_carto_probe.stl) is an integrated rear tail mount:

1. **Mount Attachment:**
   * The mount bridges over the rear of the toolhead with its $Z \approx 12\text{ mm}$ relief shelf clearing the MGN12H carriage screw heads.
   * Secure the mount against the carriage/toolhead wings using **two M3 screws** through the vertical side mounting channels ($X = 129.1\text{ mm}$ and $X = 170.9\text{ mm}$).
2. **Cartographer V4 PCB Fastening:**
   * Slide the Cartographer V4 PCB horizontally into the lower pocket with the sensor coil facing down toward the bed.
   * Secure the PCB using **two M2.5 screws** through the 10 mm spaced mounting holes ($X = 145\text{ mm}$ and $X = 155\text{ mm}$).
3. **Nominal Offsets:**
   * The coil is centered along the X-axis ($X\text{-offset} = 0.0\text{ mm}$) and positioned **$27.8\text{ mm}$ directly behind the nozzle tip** ($Y\text{-offset} = +27.8\text{ mm}$).
4. **Air Gap Calibration & Diagram:**

```
                      [ Rapid Burner v8 Front Face ]
                                    │
                 ┌──────────────────┴──────────────────┐
                 │                                     │
                 ▼                                     ▼
            [ CHT Nozzle Tip ]                [ Cartographer V4 Coil ]
                 │                                     │
                 │                                     │
   ══════════════╪═════════════════════════════════════╪═══════════════════
                 │ ◄── 0.0 mm (Z=0 Bed Contact)        │
                 │                                     │ ◄── 2.5 mm to 3.0 mm Air Gap
   ════════════════════════════════════════════════════╧═══════════════════ [ Bed Surface ]
```

1. **Air Gap Window:** The bottom flat face of the Cartographer coil **must sit 2.5 mm to 3.0 mm higher than the nozzle tip** (target: **2.7 mm**).
   * $< 2.0\text{ mm}$: The probe risks colliding with warping prints or bed clips.
   * $> 3.5\text{ mm}$: The eddy-current magnetic field weakens, increasing scan noise.
2. **Clearance Check:** Lower the toolhead until the nozzle grips a sheet of paper on the bed. Slide a **2.5 mm or 3.0 mm hex key** underneath the Cartographer coil. It should pass through with slight sliding resistance.

---

## 5. High-Power Electrical & Dual-CAN Architecture

> ### ⚠️ Chamber Heating vs. Toolhead Electrical Domain Separation
> The Sovol SV08 toolhead operates over a dedicated CAN umbilical (`can0` via BTT U2C V2.1) powering the 120W Phaetus Rapido X heater (5.0A at 24V DC).
> The **Sovol SV08 Max Chamber Heater Module** operates on an entirely distinct power domain (110V/220V Mains AC switched via a DC-AC Solid State Relay).
> - **Toolhead Fans:** `[fan]` (native part cooling on `can0:PA0`) and `[heater_fan hotend_fan]` (3010 heatsink fan on `can0:PA1`).
> - **Chamber Fans:** `[fan_generic fan3]` (chassis rear exhaust on SV08 mainboard pin `PA2`) and `[fan_generic chamber_filter]` (internal recirculating 5015 fan).
> For complete wiring schematics, grounding protocols, and SSR pinouts, consult [`docs/sovol_sv08_max_chamber_heater_wiring_guide.md`](./sovol_sv08_max_chamber_heater_wiring_guide.md).

The Rapido X features a **120W** ceramic core. At 24V, this draws a continuous current load of **5.0A**:

$$I = \frac{P}{V} = \frac{120\text{ W}}{24\text{ V}} = 5.00\text{ A}$$

```
 ┌──────────────────────┐
 │    BTT U2C V2.1      │
 │ (Electronics Bay)    │
 ├──────────────────────┤
 │ 24V IN   [+] ────────┼────── 18 AWG ─────────────────────────────┬─► EBB36 24V IN
 │ GND      [-] ────────┼────── 18 AWG ───────────────────────────┬─┼─► EBB36 GND
 │ CAN_H    [H] ────────┼── 24 AWG Twisted Pair ───────────────┬──┼─┼─► EBB36 CAN_H
 │ CAN_L    [L] ────────┼── 24 AWG Twisted Pair ─────────────┬─┼──┼─┼─► EBB36 CAN_L
 └──────────────────────┘                                    │ │  │ │
                                                             │ │  │ │
                                   ┌─────────────────────────┼─┼──┴─┘
                                   │                         │ │
                                   ▼                         ▼ ▼
                      ┌────────────────────────┐      ┌────────────────────────┐
                      │    Cartographer V4     │      │     BTT EBB36 Gen2     │
                      │       (CAN Mode)       │      │       (Toolhead)       │
                      ├────────────────────────┤      ├────────────────────────┤
                      │ CAN_H / CAN_L (Twisted)│      │ 120W Heater (HOTEND0)  │
                      │ 5V/24V Power & GND     │      │ PT1000 Sensor (TH0)    │
                      │ Onboard ADXL345 (SPI)  │      │ LDO 36mm Motor         │
                      │ Eddy Current Coil      │      │ Dual 4010 + 3010 Fans  │
                      └────────────────────────┘      │ 3-LED RGBW Port (PD3)  │
                                                      └────────────────────────┘
```

### Wiring Safeguards for 5.0A Load & Neopixels
1. **Ferrule Termination:** The 5.0A draw is at the continuous limit for standard screw terminals. Strip 7 mm of insulation and crimp insulated bootlace ferrules onto every stranded power conductor. **Never insert bare or solder-tinned wires into the EBB36 terminals.**
2. **Wire Gauge:** Umbilical power and ground lines **must be 18 AWG** high-strand silicone wire.
3. **RGBW 5V Power Draw:** The 3 SK6812 mini button LEDs draw ~180 mA total at 100% white illumination. The EBB36 Gen2 onboard 5V regulator is rated for up to 1.5A peak, easily handling the 3 LEDs alongside the logic chips without voltage dips.
4. **LDO Stepper Motor Pinout:** The Orbiter 2.5 LDO motor harness is pre-crimped for standard JST-XH. Verify phase continuity across pins 1 & 4 (Phase A) and pins 2 & 3 (Phase B).
5. **Bus Termination & Cold Multimeter Verification:**
   The CAN bus forms a linear transmission line from the electronics bay to the toolhead:
   - **BTT U2C V2.1 (Bus Start):** 120Ω termination jumper **INSTALLED**.
   - **BTT EBB36 Gen2 (Middle Node):** 120Ω termination jumper **REMOVED (OPEN)**.
   - **Cartographer V4 (Bus End):** 120Ω termination jumper / switch **CLOSED**.
   - **Cold Verification:** With printer power strictly OFF, measure DC resistance across `CAN_H` and `CAN_L`. The reading must be **$60\ \Omega \pm 3\ \Omega$**. If the multimeter reads $40\ \Omega$, the EBB36 jumper was mistakenly installed and must be removed.
   *(For full multimeter safety checks, refer to `docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md`).*

---

## 6. Firmware Configuration (Klipper)

Update your `printer.cfg` with the following configuration sections.

### Step 1: Toolhead Microcontrollers & Sensors

> Chamber heating definitions and carbon filtration macros are isolated in a dedicated modular configuration file `config/chamber_heater.cfg` included via `[include chamber_heater.cfg]` in `config/printer.cfg`.

```ini
# BTT EBB36 Toolhead MCU
[mcu can0]
canbus_uuid: <INSERT_EBB36_UUID_HERE>

# Cartographer V4 Probe MCU
[mcu scanner]
canbus_uuid: <INSERT_CARTOGRAPHER_UUID_HERE>

[temperature_sensor Toolhead_MCU]
sensor_type: temperature_mcu
sensor_mcu: can0
min_temp: 0
max_temp: 100

[temperature_sensor Cartographer_MCU]
sensor_type: temperature_mcu
sensor_mcu: scanner
min_temp: 0
max_temp: 105
```

### Step 2: Extruder Definition (Orbiter 2.5 + Rapido X)

```ini
[extruder]
step_pin: can0:PD0
dir_pin: !can0:PD1        # Invert direction (!) for Orbiter 2.5 planetary gearing
enable_pin: !can0:PD2
microsteps: 16
full_steps_per_rotation: 200

# Calibrated baseline for Orbiter 2.0 / 2.5 (7.5:1 Planetary with 12mm hobs):
rotation_distance: 4.637

nozzle_diameter: 0.800   # Matched to Bondtech BiMetallic CHT
filament_diameter: 1.750

# 120W Rapido X Heater & PT1000 Sensor
heater_pin: can0:PB13
# Cap at 0.95 to protect EBB36 toolboard thermals while delivering ~114W effective:
max_power: 0.95
sensor_type: PT1000
sensor_pin: can0:PA3
pullup_resistor: 2200

smooth_time: 0.5
min_temp: 10
max_temp: 360            # Rapido X rated for up to 360°C continuous operation
min_extrude_temp: 170
max_extrude_cross_section: 50.0
max_extrude_only_distance: 500.0
max_extrude_only_velocity: 120.0

[tmc2209 extruder]
uart_pin: can0:PA15
interpolate: false
# 0.700A RMS provides optimal torque and cool running with LDO-36STH20-1004AHG:
run_current: 0.700
sense_resistor: 0.110
stealthchop_threshold: 0
```

### Step 3: Stealthburner 3-LED RGBW Illumination (Rapid Burner v8)

```ini
[neopixel toolhead_leds]
pin: can0:PD3
chain_count: 3
color_order: GRBW
initial_RED: 0.0
initial_GREEN: 0.0
initial_BLUE: 0.0
initial_WHITE: 0.8

# Macro presets for Logo and Nozzle lighting control:
[gcode_macro STATUS_OFF]
gcode:
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=0

[gcode_macro STATUS_READY]
gcode:
    # Logo white, Nozzles bright white
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=0.5 INDEX=1 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=1.0 INDEX=2 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=1.0 INDEX=3 TRANSMIT=1

[gcode_macro STATUS_HEATING]
gcode:
    # Logo pulsing red/orange, Nozzles dimmed
    SET_LED LED=toolhead_leds RED=1.0 GREEN=0.18 BLUE=0 WHITE=0 INDEX=1 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0.2 GREEN=0 BLUE=0 WHITE=0.2 INDEX=2 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0.2 GREEN=0 BLUE=0 WHITE=0.2 INDEX=3 TRANSMIT=1

[gcode_macro STATUS_PRINTING]
gcode:
    # Logo subtle blue/cyan, Nozzles 100% crisp white for print monitoring
    SET_LED LED=toolhead_leds RED=0 GREEN=0.4 BLUE=0.8 WHITE=0 INDEX=1 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=1.0 INDEX=2 TRANSMIT=0
    SET_LED LED=toolhead_leds RED=0 GREEN=0 BLUE=0 WHITE=1.0 INDEX=3 TRANSMIT=1
```

### Step 4: Cooling Fans

```ini
# Dual 4010 Part Cooling Blowers (Rapid Burner v8 Cowl)
[fan]
pin: can0:PA0
kick_start_time: 0.100
cycle_time: 0.010

# Rapido X 3010 Heatsink Fan
[heater_fan hotend_fan]
pin: can0:PA1
max_power: 1.0
kick_start_time: 0.100
heater: extruder
heater_temp: 50.0
```

### Step 5: Cartographer V4 Kinematics, QGL & Bed Mesh

```ini
[scanner]
mcu: scanner
x_offset: 0.0
y_offset: 27.8        # HakunaMatata rear tail mount: coil sits 27.8 mm behind nozzle
backlash_comp: 0.005
sensor: cartographer
sensor_alt: carto
mesh_runs: 2
mode: touch
scanner_touch_max_temp: 150

[bed_mesh]
zero_reference_position: 175, 175    # Center of SV08 350x350 bed
speed: 350
horizontal_move_z: 3
mesh_min: 25, 25
mesh_max: 325, 315                   # Y clamped to 315 to keep gantry <= 342.8mm (clear of brush)
probe_count: 25, 25
algorithm: bicubic
bicubic_tension: 0.4
adaptive_margin: 5

[quad_gantry_level]
gantry_corners:
   -60,-10
   410,420
points:
   50,25
   50,275
   300,275
   300,25
speed: 350
horizontal_move_z: 5
retries: 5
retry_tolerance: 0.0075
max_adjust: 10

# NOTE: Do NOT add [safe_z_home]. Homing is handled by [homing_override] in printer.cfg
# to coordinate StallGuard4 sensorless homing and Cartographer Touch.
```

### Step 6: Dual Accelerometers & Input Shaper Setup

The RapidBurner + EBB36 + Cartographer stack features dual accelerometers:

```ini
# Primary: Cartographer V4 onboard ADXL345 (SPI1)
[adxl345]
cs_pin: scanner:PA3
spi_bus: spi1

# Secondary: BTT EBB36 Gen2 onboard LIS2DW (Software SPI)
[lis2dw]
cs_pin: can0:PB12
spi_software_sclk_pin: can0:PB10
spi_software_mosi_pin: can0:PB11
spi_software_miso_pin: can0:PB2

[resonance_tester]
accel_chip: adxl345
probe_points:
    175, 175, 20
```

*Calibration Macros:* Use `SHAPER_CALIBRATE_XY CHIP=adxl345` for automated X/Y tuning, or `MEASURE_GANTRY_RESONANCE` for raw CSV export.

### Step 7: Z-Limit Adjustment

```ini
[stepper_z]
position_max: 338.0      # Only 7 mm reduction vs stock 345 mm
position_min: -5.0
endstop_pin: probe:z_virtual_endstop
```

---

## 7. Performance Calibration & Flow Rate Maximization

### Tuning the 120W Heater
Run PID calibration with part-cooling fans running at 30%:

```bash
PID_CALIBRATE HEATER=extruder TARGET=250
SAVE_CONFIG
```

### Calibrating Orbiter 2.5 Rotation Distance
1. Mark filament 120 mm above the Orbiter 2.5 intake.
2. Heat the hotend to 230°C and extrude 100 mm at 60 mm/min:
   ```bash
   G1 E100 F60
   ```
3. Measure remaining distance ($L_{\text{remain}}$). Actual extruded distance is $L_{\text{actual}} = 120 - L_{\text{remain}}$.
4. Calculate new `rotation_distance`:
   $$\text{rotation\_distance}_{\text{new}} = 4.637 \cdot \frac{L_{\text{actual}}}{100}$$

### Cartographer V4 Calibration Sequence

1. **Eddy Frequency Response Curve:**
   ```bash
   CARTOGRAPHER_CALIBRATE
   ```
   Perform manual paper test (`TESTZ`), then run `ACCEPT` and `SAVE_CONFIG`.

2. **Z-Drive Backlash Estimation:**
   ```bash
   CARTOGRAPHER_ESTIMATE_BACKLASH
   ```

3. **Touch Mode Threshold Calibration:**
   Ensure nozzle is clean and cold ($\le 150^\circ\text{C}$):
   ```bash
   CARTOGRAPHER_TOUCH_CALIBRATE
   SAVE_CONFIG
   ```

4. **High-Speed Eddy Bed Mesh Scan:**
   ```bash
   BED_MESH_CALIBRATE METHOD=scan
   ```

*(For full step-by-step commissioning and first print procedures, see `docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md`).*

### Slicer Configuration (OrcaSlicer)

Baseline settings for the Rapido X + Orbiter 2.5 + 0.8 mm Bondtech CHT nozzle:

| Parameter | Recommended Value | Notes |
| :--- | :--- | :--- |
| **Max Volumetric Speed (High-Speed PLA)** | **75 – 85 mm³/s** | 12 mm hobs prevent slipping under backpressure. |
| **Max Volumetric Speed (ABS / ASA)** | **70 – 80 mm³/s** | High melt rates sustained under elevated chamber temps. |
| **Retraction Distance** | 0.40 – 0.60 mm | Direct-drive short filament path with planetary response. |
| **Retraction Speed** | 45 mm/s | High-speed retraction without gear backlash. |
| **Pressure Advance (ABS)** | ~0.016 – 0.022 s | Low backpressure due to 0.8 mm CHT core geometry. |

### Real-World Speed Ceiling with 0.8 mm CHT

With an 0.8 mm nozzle at a **$0.40\text{ mm}$ layer height** and **$0.88\text{ mm}$ line width**:

$$v = \frac{Q}{h \cdot w} = \frac{75\text{ mm}^3/\text{s}}{0.40\text{ mm} \times 0.88\text{ mm}} \approx 213\text{ mm/s}$$

At **75 mm³/s**, you can sustain **over 210 mm/s continuous extrusion on large structural parts**, emptying a 1 kg filament spool in roughly 3.5 hours with zero risk of extruder skipping or filament grinding.