# Sovol SV08 Gantry Rebuild & Titanium X-Beam Prep Guide

This workshop guide covers rebuilding your disassembled Sovol SV08 gantry using **stock idlers, belts, and rails** alongside your **$5\text{ mm} \times 40\text{ mm}$ dowel pins**, **`625-2RS` bearings**, and **`608-ZZ` bearings**. 

By building around the **2-piece split clamshell architecture** of the **Mad Mechatronic CoreXY Fix**, you eliminate the factory non-parallel belt cosine error immediately while setting up a **15-minute drop-in cradle** for the AliExpress **$425\text{ mm}$ CNC Lightened Titanium Square Tube ($20\times 20\times 1.0\text{ mm}$)** when it arrives.

---

## 1. Hardware Audit & Parts Bin Triage

Before starting your print plates, verify your fasteners and inspect your stock AB stepper motor shafts against the requirements below.

### A. Required Fasteners for the CoreXY Fix (Mad Mechatronic)
| Component | Qty | Source / Spec | Notes & Workarounds |
| :--- | :--- | :--- | :--- |
| **Precision Dowel Pins** | 4 | $5\text{ mm} \times 40\text{ mm}$ (In hand) | Replaces the short, loose factory pins that tilt under load. |
| **Stock Idler Pulleys** | 8 | Reused from stock XY joints | 2x toothed idlers (front inside) + 6x smooth idlers. |
| **M4 Heat-Set Inserts** | 6 | $\text{M4} \times 8\text{ mm}$ ($\varnothing 6\text{ mm}$ OD) | Installed into the bottom of the lower XY carriage halves **before annealing**. *Tip: You can salvage 4 of these by pushing them out of the stock plastic XY joints with a hot soldering iron or long M4 bolt.* |
| **Clamshell Clamping Bolts** | 6 | $\text{M4} \times 40\text{ mm}$ SHCS (Low-head preferred) | *Workaround if you only have stock $\text{M4} \times 35\text{ mm}$ bolts:* Open the included `.scad` file and reduce `topThickness` by $5\text{ mm}$ before exporting STLs, or deepen the top counterbores by $5\text{ mm}$ in your slicer using negative cylinder modifiers. |
| **Linear Rail & Extrusion Bolts** | All | Reused stock $\text{M3}$ and $\text{M4}$ screws | 8x $\text{M3}$ screws for Y-rail carriages; top $\text{M4}$ screws for the X-beam. |

---

### B. Important Check for Your `625-2RS` ($5\times 16\times 5\text{ mm}$) & `608-ZZ` ($8\times 22\times 7\text{ mm}$) Bearings

1. **`625-2RS` Bearings for AB Stepper Motor Support:**
   * **The Stock SV08 Shaft Caveat:** Standard OEM Sovol 42-48 AB stepper motors come with **press-fit 20T pulleys** mounted flush with the top tip of the $5\text{ mm}$ D-shaft (a $\sim 24\text{ mm}$ shaft on the right A-motor and a $\sim 31\text{ mm}$ shaft on the left B-motor).
   * **Pop the Seals Warning:** Because your bearings are **`625-2RS`** (contact rubber seals) rather than `625-ZZ` (non-contact metal shields), use a hobby knife tip to gently pop out the rubber seals, flush the heavy factory grease with isopropyl alcohol (IPA), and add 1 drop of light sewing-machine oil or Super Lube oil so they do not add parasitic drag to the AB steppers.

2. **`608-ZZ` Bearings ($8\times 22\times 7\text{ mm}$):**
   * While `608-ZZ` bearings are too large for $5\text{ mm}$ CoreXY idler pins, they are the exact size needed to print a **Twin-Bearing `608-ZZ` Low-Friction Spool Roller** for the SV08 side spool arm. Eliminating spool tug stops heavy or rough cardboard spools from pulling on the toolhead and inducing Z-banding artifacts.

---

### C. What If Your Stock Stepper Shafts Are Too Short? (Solutions vs. New Steppers)

Community over-the-top double-shear mounts (`Excit3D` `#1511426` and `Nadir` `#1319205`) are designed around aftermarket long-shaft motors ($\ge 35\text{ mm}$ shafts) where $4\text{--}5\text{ mm}$ of bare $5\text{ mm}$ shaft sticks out *above* the pulley. 

On stock Sovol SV08 motors, the press-fit pulley sits flush with the top of the shaft. Furthermore, **you cannot simply push the pulley $5\text{ mm}$ further down the shaft**, because doing so drops the pulley teeth below the horizontal plane of the CoreXY belts (and you cannot raise the stepper motor to compensate because its faceplate bolts flush against the underside of the rear gantry mount).

Here are your **four practical options**—three of which require **zero new stepper motors**:

| Option | Cost | Effort | How It Works & When to Choose It |
| :--- | :--- | :--- | :--- |
| **1. Skip Double-Shear for Today** | $\$0$ | Zero | **Recommended if you want a clean, zero-risk rebuild today.** At standard $110\text{--}115\text{ Hz}$ belt tension ($6\text{ mm}$ belts), the stock steppers work reliably without double-shear. Plus, top-mounted `Excit3D` brackets bolt over the top of the rear motor mount and are completely independent of the XY joints—you can bolt them on later in 5 minutes *without* disassembling the gantry or loosening the belts. |
| **2. "Choke-Up" Lower Bearing Support on the Left (B) Motor** | $\$0$ | Low | **Fixes $>90\%$ of stock shaft flex without needing extra shaft above the pulley.** See **Section 1.D** below for the complete step-by-step build and installation guide. |
| **3. Pull Pulley $3\text{ mm}$ Up + Coaxial Dowel Stub** | $\$0$ | Medium | Using [**Nadir's Printed Nema 17 Pulley Extractor (`#1409271`)**](https://www.printables.com/model/1409271-nema-17-pulley-extractor), pull the press-fit pulley off, press a $10\text{ mm}$-long piece of $5\text{ mm}$ dowel pin $3\text{ mm}$ into the top of the pulley bore, and press the pulley back onto the shaft to its original belt height (or shift the pulley up $2.5\text{ mm}$ if belt teeth engagement allows). The aluminum pulley hub locks the motor shaft and top dowel stub coaxially so the top `625-2RS` bearing in the `Excit3D` mount captures the stub. |
| **4. Upgrade to $35\text{ mm}$ Long-Shaft Steppers Later** | $\sim\$35\text{--}\$45$ | Drop-in later | Only needed if you plan to run high belt tensions ($130+\text{ Hz}$), $9\text{ mm}$ belts, or $35,000+\text{ mm/s}^2$ accelerations. Buy **2x LDO-42STH48-2504AH (S35)** or **LDO-42STH48-2804AC (S35)** steppers ($35\text{ mm}$ shaft) + **2x Gates 20T ($5\text{ mm}$ bore, $6\text{ mm}$ width) grub-screw pulleys**. |

---

### D. How to Do the "Choke-Up" Lower Bearing Mod on the Left (B) Motor

#### 1. Why Only the Left (B) Motor Needs It—and Why There Is Room Underneath
In a CoreXY belt path, each rear motor mount only houses **one** belt tier:
* **Right (A) Motor (Lower Belt Tier):** The 20T pulley sits right down against the plastic motor-mount deck ($2.5\text{--}3\text{ mm}$ above the motor boss). Its effective cantilever arm from the motor's internal front bearing ($z \approx -3\text{ mm}$) to the belt centerline ($z \approx +10\text{ mm}$) is only $L_A \approx 13\text{ mm}$. It barely flexes at all.
* **Left (B) Motor (Upper Belt Tier):** Because the Left motor still bolts underneath the rear frame at $z = 0\text{ mm}$ while its pulley has to reach the **upper belt tier** ($z \approx +26\text{ mm}$), its cantilever arm from the internal motor bearing is $L_B \approx 29\text{ mm}$. By the cantilever beam law ($\delta = \frac{F L^3}{3EI}$), the Left (B) motor shaft bends **$(29/13)^3 \approx 11\times$ more** than the Right (A) motor!
* **The Empty Lower Pocket:** Because the lower belt never enters the Left (B) rear motor mount, the entire vertical space between the plastic motor-mount floor ($z \approx 6\text{ mm}$) and the underside of the B-motor pulley ($z \approx 16\text{--}21\text{ mm}$) is **empty air around a bare $5\text{ mm}$ steel shaft**.
* **"Choking Up" on the Shaft:** Placing a `625-2RS` bearing ($5\text{ mm}$ ID $\times 16\text{ mm}$ OD $\times 5\text{ mm}$ thick) in a printed collar right underneath the B-motor pulley moves the upper radial support point from $z = -3\text{ mm}$ up to $z \approx +13.5\text{ mm}$ (or $+18.5\text{ mm}$ if the pulley is oriented hub-up), cutting the unsupported overhang from $29\text{ mm}$ down to $7.5\text{--}12.5\text{ mm}$ and eliminating **$91\%\text{ to }98\%$ of shaft deflection** while keeping the pulley at its exact factory belt height.

#### 2. Step-by-Step Build & Installation Procedure
Because the `625-2RS` bearing has a $5.0\text{ mm}$ inner bore and the 20T pulley has a $\sim 16\text{ mm}$ outer flange, you cannot slip the bearing *over* the pulley from above—you temporarily pull the B-motor pulley off, drop the bearing collar onto the bare shaft, and press the pulley right back flush with the shaft tip.

1. **Print the Pulley Puller First:**
   * Print [**Nadir's Nema 17 Pulley Extractor (`#1409271`)**](https://www.printables.com/model/1409271-nema-17-pulley-extractor) in PET-CF or PLA/PETG (**4 walls** at $0.6\text{ mm}$ line width, $35\%$ infill). It uses **1x $\text{M4}\times 40\text{ mm}$ bolt**, **1x $\text{M4}$ nut**, and **1x $\text{M4}$ washer**.
2. **Take Two Caliper Measurements Before Pulling the B-Motor Pulley:**
   * With the Left (B) motor still bolted to the rear mount (or removed with the mount), measure:
     * **$H_{\text{top}}$:** Distance from the flat motor faceplate (or plastic mount floor) to the **top face** of the pulley (confirm whether the pulley top sits dead flush with the tip of the $5\text{ mm}$ shaft).
     * **$H_{\text{gap}}$:** Clear vertical height from the plastic motor-mount floor (around the shaft hole) to the **bottom face** of the B-motor pulley hub (typically **$9.5\text{ to }11.0\text{ mm}$**).
3. **Create the "Choke-Up" Bearing Pillar (3 Minutes in CAD or Right Inside OrcaSlicer):**
   * You do not even need CAD software—you can build this right on the OrcaSlicer build plate using **Add Primitive**:
     * **Base Flange (Cube or Cylinder):** Create a **$38\text{ mm} \times 38\text{ mm} \times 3.5\text{ mm}$** base plate (or chamfered square) that sits flat on the floor of the Left rear motor mount pocket.
     * **Central Bearing Boss (Cylinder):** Add a coaxial **$\varnothing 21.0\text{ mm}$ cylinder** centered at $(0,0)$ with a total height of $H_{\text{pillar}} = H_{\text{gap}} - 0.5\text{ mm}$ (typically **$9.0\text{ to }10.0\text{ mm}$ tall** from the bottom of the base plate, leaving a $0.5\text{ mm}$ air gap below the pulley so the pulley hub only contacts the bearing inner race or an $\text{M5}$ shim washer, never the plastic).
     * **Shaft Through-Bore (Negative Cylinder):** Subtract a coaxial **$\varnothing 7.0\text{ mm}$ through-hole** all the way through the center so the $5\text{ mm}$ shaft and bearing inner race have total clearance.
     * **`625-2RS` Bearing Pocket (Negative Cylinder):** Subtract a coaxial **$\varnothing 16.05\text{ mm} \times 5.0\text{ mm}$ deep pocket** starting from the top face of the $\varnothing 21.0\text{ mm}$ boss.
     * **NEMA 17 Mounting Bolt Holes (Negative Cylinders):** Subtract **$\varnothing 3.5\text{ mm}$ through-holes** at the accessible NEMA 17 screw locations on a **$31.0\text{ mm} \times 31.0\text{ mm}$ square pattern** (coordinates $(\pm 15.5\text{ mm}, \pm 15.5\text{ mm})$ from the center axis; trim off any corner of the $38\text{ mm}$ base plate that touches the side wall of the rear plastic mount).
4. **Pull the Pulley, Install the Collar, and Re-Press:**
   * **Warm & Pull:** Warm the aluminum B-motor pulley to $\sim 80^\circ\text{C}$ for 30 seconds with a heat gun or hair dryer (aluminum expands $2\times$ faster than the steel shaft, halving the press-fit grip) and use the printed extractor to slide the pulley smoothly off the shaft.
   * **Seat the Bearing & Collar:** Press your de-sealed, lightly oiled `625-2RS` bearing into the top pocket of the printed Choke-Up Pillar. Back out the 2 or 3 accessible $\text{M3}$ motor-mount screws from the top of the Left rear mount floor, slide the pillar + `625-2RS` bearing down over the bare $5\text{ mm}$ shaft, and thread in $\text{M3}$ screws that are $4\text{ mm}$ longer than stock ($\text{M3}\times 16\text{ mm}$ or $\text{M3}\times 20\text{ mm}$) **finger-tight**.
   * **Bonus Option (Flip Pulley Hub-Up for Even Higher Support):** If your stock pulley has a smooth hub on one side, you can either press it back on in its stock orientation (resting a $0.5\text{ mm}$ $\text{M5}$ shim washer between the `625-2RS` inner race and the pulley hub), *or* press it on **hub-up** so the $8\text{ mm}$ toothed section stays at the exact upper-belt height ($z \approx 22\text{--}30\text{ mm}$) while allowing a $5\text{ mm}$ taller Choke-Up Pillar to support the shaft just $1\text{ mm}$ beneath the belt teeth!
   * **Critical Coaxial Self-Centering Step (Prevents 3-Bearing Binding):** Because the stepper motor already has two internal bearings, forcing a third bearing off-center by even $0.1\text{ mm}$ will cause cyclic shaft drag. With the pulley re-pressed to $H_{\text{top}}$ and the $\text{M3}$ collar screws still slightly loose in their $\varnothing 3.5\text{ mm}$ clearance holes, **spin the motor shaft several turns by hand** so the `625-2RS` bearing self-centers on the shaft's natural axis, then snug the $\text{M3}$ screws down in alternating steps.

---

## 2. Print Queue, $0.6\text{ mm}$ Nozzle Slicer Settings & PET-CF17 Annealing Strategy

### A. Parts to Print Now
1. **Primary Gantry Fix:** [**Sovol SV08 CoreXY Fix by Mad Mechatronic**](https://www.printables.com/model/1126481-sovol-sv08-corexy-fix) (Printables `#1126481`)
   * `Left_Lower_Carriage.stl` & `Right_Lower_Carriage.stl` (1x each)
   * `Left_Upper_Cover.stl` & `Right_Upper_Cover.stl` (1x each)
   * `Pulley_Spacers.stl` (Full set — the stepped inner ring must face the inner bearing race of the stock idlers!)
   * *Stock Carriage Belt Alignment:* Mad Mechatronic's default upstream STLs already shift the XY joint pulley offsets (`ofsRearLeftPulley = [0.2, -1.2]`, `ofsRearRightPulley = [-0.3, -1.55]`, `ofsFrontLeftPulley = [2.0, -2.9]`, `ofsFrontRightPulley = [2.0, -3.1]`) to align directly with the stock toolhead belt clamps (do *not* combine with `Laut Indah`'s `#1143921` offset clip).
   * *Minimalistic Dragon Burner Carriage Pairing:* If you are upgrading to Francois Rainville's [**SV08 Minimalistic Dragon Burner X-Carriage**](https://www.printables.com/model/1049547-sv08-minimalistic-dragonburner-x-carriage) (`#1049547` / `#1157742`, file: `xcarriage-sv08_dragonburner_carriage.stl`) for a Dragon Burner or Rapid Burner toolhead, the belts clamp flush to the MGN12H block face ($0.00\text{ mm}$ offset) rather than the $+1.4\text{--}1.6\text{ mm}$ stock plate standoff. You must follow **Method A** detailed below in this section to update the OpenSCAD offsets before printing!
2. **Assembly & Leveling Jigs:** [**Sovol SV08 Gantry Alignment Blocks (Manual QGL Fix)**](https://www.printables.com/model/1561563-sovol-sv08-gantry-alignment-blocks-manual-qgl-fix) (Printables `#1561563`)
   * Print **4x** of the $67\text{ mm}$ Z-alignment blocks (fast draft PLA/PETG is fine for these temporary setup blocks).
3. **MGN12 Rail Alignment Blocks (For Today & Future Titanium Tube Swap):**
   * Print **2x** standard $2020\text{ / MGN12}$ centering jigs (keeps the MGN12 rail dead-parallel to the $20\times 20\text{ mm}$ beam datum edge when transferring your rail to the Titanium tube later).
4. **Optional Double-Shear Stepper Mount:** [**Sovol SV08 Dual Shear Stepper Mounts by Excit3D - Talon**](https://www.printables.com/model/1511426-sovol-sv08-dual-shear-stepper-mounts) (Printables `#1511426`)
   * Only print today if you are using Option 3 above or already have $\ge 29\text{--}35\text{ mm}$ shaft steppers; otherwise, save this for when you swap steppers later (since it bolts onto the top of the rear motor mounts externally without touching the belt path).

---

#### Method A: Customizing the Mad Mechatronic `.scad` Offsets for the SV08 Minimalistic Dragon Burner X-Carriage (`xcarriage-sv08_dragonburner_carriage.stl`)

When pairing **Mad Mechatronic's Sovol SV08 CoreXY Fix (`#1126481`)** with **Francois Rainville's SV08 Minimalistic Dragon Burner X-Carriage (`#1049547` / `#1157742`, file: `xcarriage-sv08_dragonburner_carriage.stl`)**, you encounter a fundamental belt-plane discrepancy between Sovol's factory sheet-metal carriage and custom Voron-style toolhead mounts. 

**Method A** is the definitive, mathematically exact procedure to compensate the CoreXY belt geometry at the source using the parametric OpenSCAD file on macOS, printing with calibrated post-anneal Fiberon PET-CF17 shrinkage settings.

---

##### 1. Kinematic & Geometric Analysis: Why Unadjusted STLs Over-Correct in Y

```
        SOVOL FACTORY CARRIAGE vs. MINIMALISTIC DRAGON BURNER CARRIAGE
                          BELT RETENTION GEOMETRY (TOP VIEW)

  A. Stock Sovol Metal Carriage Plate:
     [ MGN12H Rail Block Face ]
              │ (Mating face @ Y = 0 mm reference)
     [ Sheet Metal Plate ] ──► Belt clamp standoff holds belt forward:
              :                ΔY_stock ≈ +1.4 mm to +1.6 mm forward of block face
              ▼
        [ Belt Back ]  ═══════ (Belt routed to Mad Mechatronic default idler offsets)

  B. Minimalistic Dragon Burner Carriage (`xcarriage-sv08_dragonburner_carriage.stl`):
     [ MGN12H Rail Block Face @ Y = 12.00 mm ]
     ║ │ (Zero Standoff: Belt backing clamped flush against rail block face)
     ║ └── [ Smooth Belt Back @ Y = 12.00 mm (Offset = 0.00 mm from block face) ]
     ║       [ GT2 Molded Teeth @ Y = 10.80 mm – 11.60 mm ]
     ║       [ Carriage Body (33.00 mm W x 12.00 mm D x 32.365 mm H) ]
     ▼
```

* **The Stock Sovol Metal Plate Baseline:**
  * Mad Mechatronic designed the default Y-offsets in the parametric OpenSCAD script (`ofsRearLeftPulley = [0.2, -1.2]`, `ofsRearRightPulley = [-0.3, -1.55]`, `ofsFrontLeftPulley = [2.0, -2.9]`, `ofsFrontRightPulley = [2.0, -3.1]`) specifically around the **stock Sovol sheet-metal X-carriage plate**.
  * On the stock plate, the bent sheet-metal anchor tabs hold the belts forward of the MGN12H linear block face by $\Delta Y_{\text{stock}} \approx 1.4\text{--}1.6\text{ mm}$ (nominally $1.4\text{ mm}$).
  * To make the belt runs parallel to the X-axis, Mad Mechatronic shifted the pulley positions forward in CAD (using negative Y offsets: $-1.2\text{ mm}$ to $-3.1\text{ mm}$) to compensate for this $+1.4\text{ mm}$ forward standoff.
* **The Minimalistic Dragon Burner X-Carriage Architecture:**
  * In contrast, Francois Rainville's `xcarriage-sv08_dragonburner_carriage.stl` ($33.00 \times 12.00 \times 32.365\text{ mm}$) mounts with its flat rear face ($Y = 12.00\text{ mm}$) bolted directly flush against the steel face of the MGN12H bearing block.
  * Inside its left and right vertical belt pockets, molded GT2 teeth face **rearward** between $Y = 10.80\text{ mm}$ and $11.60\text{ mm}$.
  * The smooth back of both the **Upper belt ($Z = +5.0\text{ mm}$)** and **Lower belt ($Z = -5.0\text{ mm}$)** pinches directly against the steel MGN12H block face at $Y = 12.00\text{ mm}$ ($0.00\text{ mm}$ backing offset).
* **The Consequence of Combining Unadjusted Models:**
  * If you print the default Mad Mechatronic STLs unadjusted, the idler pulleys remain shifted forward to match the missing $+1.4\text{ mm}$ stock plate standoff. Because the belts are clamped flush against the block face at $0.00\text{ mm}$, the default pulleys sit **too far forward by $\sim 1.4\text{--}1.6\text{ mm}$**, creating an **over-correction in Y** and pulling the belts at a diagonal angle across the X-beam stroke.
* **Why You Cannot Revert to Stock Sovol XY Joints:**
  * Reverting to factory Sovol molded XY joints is equally unacceptable: factory Sovol joints have a **$+2.0\text{ mm}$ Y-rail belt error** (belts run misaligned along the Y-axis rails, scrubbing idler flanges) and fail to correct the **$1.6\text{ mm}$ front-to-rear tier stagger** between the upper and lower belt layers.
* **The Sound Solution (Method A):**
  * Customizing Mad Mechatronic's `.scad` model preserves the critical $+2.0\text{ mm}$ Y-rail alignment and the $1.6\text{ mm}$ tier differential, while shifting all four pulley Y-coordinates rearward (in the $+Y$ CAD direction) by exactly `+ d_stock` to align with the $0.00\text{ mm}$ backing offset of `xcarriage-sv08_dragonburner_carriage.stl`.
* **Generalized Carriage Belt-Plane Formula:**
  * For builders using other custom toolhead carriages, the required Y-shift generalizes to:
    $$\Delta Y_{\text{compensation}} = d_{\text{stock}} - d_{\text{carriage}}$$
  * Because `xcarriage-sv08_dragonburner_carriage.stl` clamps the belt backing directly against the MGN12H block face ($d_{\text{carriage}} = 0.00\text{ mm}$), $\Delta Y_{\text{compensation}} = d_{\text{stock}} - 0.00 = +d_{\text{stock}}$ (a rearward shift of $+d_{\text{stock}}$).

---

##### 2. 60-Second Bench Caliper Measurement (Zero Gantry Reassembly Required)

You do not need to reassemble your gantry or estimate your belt offset. Measure $\Delta Y_{\text{stock}}$ (`d_stock`) directly on the removed stock Sovol carriage plate at your workbench:

1. **Workbench Setup:** Lay the removed stock metal carriage plate flat on the bench with the rear MGN12H mating surface accessible.
2. **Locate the Block Mating Datum:** Identify the flat rear surface of the plate that sits directly against the steel MGN12H linear carriage block.
3. **Seat a Belt Scrap:** Insert a short piece of GT2 belt into the stock sheet-metal belt clip slot in the exact orientation used by the factory.
4. **Take the Caliper Measurement:**
   * Using the depth probe or outside jaws of a digital caliper, measure the perpendicular distance from the flat rear MGN12H mating face to the **smooth rear backing of the belt**:
     $$\Delta Y_{\text{stock}} = d_{\text{stock}}$$
   * On stock SV08 plates, this measurement consistently falls between **$1.40\text{ mm}$ and $1.60\text{ mm}$** (nominally **$1.4\text{ mm}$**). The physical root cause is the nominal $1.5\text{ mm}$ thickness of Sovol's stamped sheet-metal plate acting as a mechanical standoff.
5. **Record the Exact Value:** Note your measured value as `d_stock` (for example, `d_stock = 1.4;`).
   * *Batch Tolerance Note:* Sovol SV08 production runs have slight stamping and bending variations. While $1.4\text{--}1.6\text{ mm}$ is typical, do not guess: use your exact measured caliper value in OpenSCAD to achieve true zero-skew belt parallelism across the entire $350\text{ mm}$ gantry span.

---

##### 3. macOS OpenSCAD Editing & STL Export Workflow

OpenSCAD compiles 3D geometry from human-readable code. Follow these steps on macOS to modify the pulley vectors and export customized STLs.

###### Step 1: Install OpenSCAD on macOS
Install via Homebrew in Terminal:
```bash
brew install --cask openscad
```
*(Alternatively, download the official macOS `.dmg` installer from [openscad.org](https://openscad.org) and move OpenSCAD into `/Applications`).*

###### Step 2: Open Mad Mechatronic's `.scad` File
1. Download the source `.scad` file from [Printables `#1126481`](https://www.printables.com/model/1126481-sovol-sv08-corexy-fix) (under *Files $\rightarrow$ Other Files*).
2. Launch OpenSCAD and open the downloaded `.scad` file.

###### Step 3: Update the Pulley Offset Vectors
Locate the pulley offset definitions near the top of the script. Add your measured `d_stock` variable and update all 4 pulley vectors by adding `+ d_stock` to each Y-coordinate:

```openscad
// ==============================================================================
// METHOD A: SV08 Minimalistic Dragon Burner X-Carriage Belt Compensation
// ==============================================================================
// Set d_stock to your bench caliper measurement (typically 1.4 to 1.6 mm).
// Adding d_stock shifts the pulleys rearward (+Y in CAD) to match the 0.00 mm belt backing
// offset of xcarriage-sv08_dragonburner_carriage.stl while preserving the 
// critical +2.0 mm X-offsets and 1.6 mm front-to-rear tier differential.

d_stock = 1.4; // Replace with your caliper measurement (mm) from stock plate MGN12H face to belt back

ofsRearLeftPulley   = [ 0.2, -1.20 + d_stock ]; // -> [ 0.2,  0.20]
ofsRearRightPulley  = [-0.3, -1.55 + d_stock ]; // -> [-0.3, -0.15]
ofsFrontLeftPulley  = [ 2.0, -2.90 + d_stock ]; // -> [ 2.0, -1.50]
ofsFrontRightPulley = [ 2.0, -3.10 + d_stock ]; // -> [ 2.0, -1.70]
```

* **Preserved Kinematics:** 
  * The X-offsets (`+0.2`, `-0.3`, `+2.0`, `+2.0`) are untouched, maintaining the $+2.0\text{ mm}$ correction that makes the belts run dead-parallel to the Y-rails.
  * The $1.6\text{ mm}$ tier differential between front and rear pulleys ($-2.90 - (-1.20) = -1.70\text{ mm}$; $-3.10 - (-1.55) = -1.55\text{ mm}$) is preserved identically.

###### Step 4: Optional `topThickness` Fastener Adjustment (M4x35 mm vs. M4x40 mm)
* Mad Mechatronic's standard clamshell joints are designed for **6x $\text{M4}\times 40\text{ mm}$ SHCS** bolts.
* If you want to reuse the factory Sovol **$\text{M4}\times 35\text{ mm}$** screws instead of sourcing new $\text{M4}\times 40\text{ mm}$ bolts, locate the `topThickness` parameter declaration in the `.scad` script:
  ```openscad
  // In Mad Mechatronic's .scad, locate the parameter declaration:
  // topThickness = 10; // (Default value)
  //
  // To reuse stock M4x35 mm bolts, subtract 5 mm directly on this assignment line:
  topThickness = 10 - 5; // or topThickness = 5; (reduces clamping stack from 40 mm to 35 mm)
  ```
* > [!WARNING] **OpenSCAD Variable Scoping Rule**
  > In OpenSCAD, variables are compile-time constants and cannot be re-assigned imperatively in the same scope. Do **not** append a self-referential line like `topThickness = topThickness - 5;`, which OpenSCAD flags as a recursive definition and evaluates to `undef`. Adjust the initial declaration line directly.
* If you have purchased the recommended Class 12.9 $\text{M4}\times 40\text{ mm}$ bolts (Section 1.A), leave `topThickness` at its default value.

###### Step 5: Render and Export Each STL
In OpenSCAD, each component must be isolated and exported individually:
1. **Part Selection:** Set the `part` selector variable (e.g., `part = 1;` through `part = 5;`) or uncomment the corresponding component module at the bottom of the script (`left_lower_carriage()`, `right_lower_carriage()`, `left_upper_cover()`, `right_upper_cover()`, or `pulley_spacers()`).
2. **Render (`F6` / `Fn + F6`):** Press **`F6`** (or **`Fn + F6`** on Mac keyboards without dedicated function keys, or click **Design $\rightarrow$ Render**). Wait for the CSG compilation engine to complete (status bar will display *Rendering finished*).
3. **Export as STL (`F7` / `Fn + F7`):** Press **`F7`** (or **`Fn + F7`**, or click **File $\rightarrow$ Export $\rightarrow$ Export as STL...**). Save the file under its exact filename.
4. Repeat this compile-and-export sequence for all 5 required parts:
   * `Left_Lower_Carriage.stl`
   * `Right_Lower_Carriage.stl`
   * `Left_Upper_Cover.stl`
   * `Right_Upper_Cover.stl`
   * `Pulley_Spacers.stl`

---

##### 4. Slicing, Annealing & Final Assembly Pipeline Integration

Once exported, send your customized STL files directly into the calibrated Fiberon PET-CF17 manufacturing pipeline detailed in Sections 2.B, 2.C, and 3:

1. **OrcaSlicer $0.6\text{ mm}$ Profile & Calibrated Shrinkage:**
   * Enter your calibrated **XY Shrinkage** value (**`99.50%` to `99.70%`**) obtained from the $100\text{ mm}$ calibration bar (Section 2.C Step 4) into OrcaSlicer *Filament Settings $\rightarrow$ Filament $\rightarrow$ Shrinkage*.
   * Slice with **4 wall loops** ($2.4\text{ mm}$ solid perimeter thickness), **$40\%$ cubic infill**, and **`Arachne` wall engine** with `Precise Z-Height` enabled (Section 2.B).
2. **Pre-Anneal M4 Heat-Set Insert Installation:**
   * Before placing the printed parts in the oven, install all 6x $\text{M4}\times 8\text{ mm}$ brass heat-set inserts into the Lower Carriages using a soldering iron at $265\text{--}275^\circ\text{C}$ (Section 3 Step 1). Installing inserts while the polymer is in its as-printed amorphous state ensures that the subsequent crystallization soak locks the semi-crystalline matrix onto the knurls without melt-quench amorphization.
3. **Two-Stage Low-Warp Annealing Schedule:**
   * Anneal the Upper Covers and Lower Carriages together flat on an aluminum plate: Stage 1 stress-relief at **$80^\circ\text{C}$ for 2 hours**, followed by Stage 2 crystallization soak at **$100^\circ\text{C}$ for 10–12 hours**, with gradual oven cooldown to $<40^\circ\text{C}$ (Section 3 Step 2).
4. **Post-Anneal $5.0\text{ mm}$ Coaxial Hand-Reaming:**
   * Bolt the annealed Upper Cover and Lower Carriage together using M4 screws and ream the $5.0\text{ mm}$ idler pin bores in a single coaxial pass using a $5.0\text{ mm}$ spiral hand reamer and tap wrench with a drop of IPA (Section 3 Step 3). This relieves circumferential hoop stresses, preventing boss cracking and guaranteeing free-spinning idler bearings under $115\text{ Hz}$ belt tension.

---

### B. Structural Print Settings for a $0.6\text{ mm}$ Nozzle (Fiberon PET-CF17)

A **$0.6\text{ mm}$ hardened steel / tungsten carbide nozzle** is actually the ideal size for 17% carbon-fiber filled PET-CF17: it eliminates fiber-bridging clogs, preserves longer chopped carbon fibers through the melt zone, and creates a wide $3:1$ bead aspect ratio ($0.60\text{ mm}$ wide $\times 0.20\text{ mm}$ tall) that drastically improves interlayer Z-bond strength and reduces void-driven Z-expansion during annealing.

Use these exact $0.6\text{ mm}$ nozzle adjustments in OrcaSlicer:

* **Layer Height & Precise Z-Height (Enable with two critical settings):**
  * **Layer Height:** **$0.20\text{ mm}$** AND set **First Layer Height = $0.20\text{ mm}$** (do *not* use a $0.24\text{ mm}$ first layer, which shifts every subsequent layer by $+0.04\text{ mm}$ off the model's $0.20\text{ mm}$ design grid).
  * **Precise Z-Height:** **`ON` (Enabled)**. Inside the Mad Mechatronic XY joints, the vertical stack-up of the two idler pulleys, the stepped `Pulley_Spacers.stl`, and the clamshell mating ledges determines the axial play of your bearings. Enabling `Precise Z-height` ensures that any horizontal bearing seat or spacer step that doesn't land on an exact $0.20\text{ mm}$ increment (especially after applying Z/XY shrinkage scaling) hits its exact CAD height rather than rounding up or down by half a layer and pinching the idlers when the $\text{M4}$ bolts are torqued.
  * **$0.6\text{ mm}$ Carbon-Fiber Safeguard for Precise Z-Height:** In OrcaSlicer's *Printer Settings $\rightarrow$ Extruder*, set **Min Layer Height = $0.14\text{ mm}$** (instead of the default $0.06\text{--}0.08\text{ mm}$). `Precise Z-height` works by adjusting the thickness of the top 3–5 layers beneath a flat surface bounded by your extruder's `Min Layer Height`. Capping the minimum layer at $0.14\text{ mm}$ prevents the slicer from generating ultra-thin $<0.10\text{ mm}$ micro-layers where chopped carbon fibers would drag or tear under a $0.6\text{ mm}$ nozzle.
* **Line Widths ($0.6\text{ mm}$ Nozzle Profile):**
  * **Default / Inner Wall / Sparse Infill:** **$0.60\text{ mm}\text{ to }0.62\text{ mm}$**
  * **Outer Wall:** **$0.58\text{ mm}\text{ to }0.60\text{ mm}$** (slightly tighter outer bead improves corner sharpness and bore accuracy)
  * **Top Surface:** **$0.50\text{ mm}$** (produces a tightly sealed, smooth top bearing seat for the idler spacers)
* **Wall Loops (Adjusted from 5 Down to 4):**
  * **4 wall loops** ($4 \times 0.60\text{ mm} = \mathbf{2.4\text{ mm}}$ solid perimeter wall thickness).
  * *Why 4 walls instead of 5:* With a $0.6\text{ mm}$ nozzle, 4 walls give you **$0.4\text{ mm}$ MORE solid radial wall thickness** around every $5\text{ mm}$ dowel bore and $\text{M4}$ insert boss than 5 walls on a $0.4\text{ mm}$ nozzle ($2.4\text{ mm}$ vs. $2.0\text{ mm}$), giving your hand reamer plenty of solid composite meat without overcrowding the thin bridge walls of the XY carriage.
* **Top & Bottom Shells:**
  * **5 top layers** and **5 bottom layers** ($1.0\text{ mm}$ solid top/bottom shell at $0.20\text{ mm}$ layer height).
* **Wall Generator & Small-Feature Check (Critical for `Pulley_Spacers.stl`):**
  * Set **Wall Generator** to **`Arachne`** with **Minimum Wall Width = `50%` ($0.30\text{ mm}$)** and **Filter Out Tiny Gaps = `0 mm`**.
  * *Why this matters with a $0.6\text{ mm}$ nozzle:* The `Pulley_Spacers.stl` washers have a very thin raised inner step ($\sim 1.0\text{--}1.2\text{ mm}$ wall thickness) that contacts the $\varnothing 5\text{ mm}$ bearing inner race. With the `Classic` wall engine, a $0.6\text{ mm}$ nozzle can skip or under-extrude that thin stepped ring. Always check your slicer preview on `Pulley_Spacers.stl` to verify the raised inner lip slices as 2 clean concentric loops.
* **Wall Ordering & Seam Settings (For Clean $5\text{ mm}$ Bores):**
  * **Wall Ordering:** **`Inner / Outer / Inner`** (or `Inner / Outer` with `Precise Wall` enabled).
  * **Seam Position:** **`Aligned` or `Back`** + enable **Scarf Joint Seam (`Contour and Hole`)** if available in your OrcaSlicer build. A $0.6\text{ mm}$ nozzle leaves a slightly more pronounced Z-seam ridge inside small $\varnothing 5.0\text{ mm}$ bores; scarfing the hole seam makes post-anneal hand-reaming much smoother and keeps the reamer from wandering.
* **Infill:** **$40\%$ Cubic or Gyroid** infill (with **Infill/Wall Overlap = `15%–20%`**).
* **Print Speed, Temperature & Cooling:**
  * **Nozzle Temp:** **$280\text{--}290^\circ\text{C}$** (bed at $80\text{--}90^\circ\text{C}$).
  * **Print Speed:** Slow outer walls to **$55\text{--}65\text{ mm/s}$** and inner walls/infill to **$70\text{--}80\text{ mm/s}$** (caps volumetric flow around $\sim 8\text{--}9.5\text{ mm}^3/\text{s}$ so the thicker $0.6\text{ mm}$ PET-CF17 bead reaches full core melt temperature without trapping shear stress).
  * **Part Cooling Fan:** **$0\%$ (OFF)** for the XY carriages and covers; allow up to **$15\text{--}20\%$ minimum layer time cooling** *only* when printing the tiny `Pulley_Spacers.stl` by themselves so their small top step does not smear.

---

### C. Should You Anneal PET-CF17? (Creep vs. Shrinkage Geometry Analysis)

**Yes—if your SV08 is enclosed, you SHOULD anneal PET-CF17.** Here is the engineering breakdown of why annealing is necessary and why its shrinkage will **not** ruin your belt geometry fix if done in the right order:

> ### 🛑 Critical Warning: Chamber Heater Operation Requires Annealed PET-CF17
> If your SV08 is equipped with the **Sovol SV08 Max Chamber Heater Module** and an acrylic enclosure operating at 55°C–65°C chamber temperatures:
> - **Unannealed Fiberon PET-CF17** has a Heat Deflection Temperature (HDT) of only $\approx 75^\circ\text{C}$. Under continuous static belt tension ($115\text{ Hz}$, $\approx 60\text{ N}$ tensile load), unannealed XY joint clamshells and idler mounts will suffer viscoelastic creep, leading to belt misalignment and gantry racking.
> - **Two-Stage Annealing** ($80^\circ\text{C} \rightarrow 100^\circ\text{C}$ with M4 inserts installed) increases HDT to $\approx 150^\circ\text{C}$, completely preventing thermal creep under high chamber temperatures.
> - Consult [`docs/enclosure_thermal_and_venting_analysis.md`](./enclosure_thermal_and_venting_analysis.md) for thermal equilibrium curves and component temperature limits.

1. **Why Unannealed PET-CF17 Creeps in an Enclosed Gantry:**
   * As printed, PET-CF17 is largely amorphous, with a glass transition temperature ($T_g$) of **$79.3^\circ\text{C}$** and an unannealed $1.8\text{ MPa}$ Heat Deflection Temperature (HDT) of **$\sim 71.8^\circ\text{C}$**.
   * At the top of an enclosed SV08 chamber printing ABS/ASA/PC, air temperatures hit $55\text{--}65^\circ\text{C}$ and stepper/radiant heat pushes the XY joints close to $65\text{--}70^\circ\text{C}$. Under constant $115\text{ Hz}$ belt tension ($\sim 56\text{ N}$ resultant vector force on each idler pin), an unannealed PET-CF part will undergo **in-situ cold crystallization and viscoelastic creep while under load**, permanently tilting the pins toward the belt pull.
   * Annealing transitions the PET matrix from amorphous to semi-crystalline, boosting the $0.45\text{ MPa}$ HDT to **$147.5^\circ\text{C}$** and the $1.8\text{ MPa}$ HDT to **$105^\circ\text{C}$**, cutting long-term creep deflection under load by more than $4\times$.

2. **Will $0.3\%\text{--}0.5\%$ Shrinkage Reintroduce Kinematic Belt Errors? (The Math):**
   * **No—for the belt path, $0.5\%$ shrinkage is negligible.** The distance from the Y-rail MGN12H carriage mounting datum to the idler dowel pins inside the Mad Mechatronic XY joint is only **$15\text{ mm}\text{ to }35\text{ mm}$**. Even an *uncompensated* $0.4\%$ shrinkage across a $30\text{ mm}$ internal span only shifts the pulley axis by:
     $$\Delta y = 30\text{ mm} \times 0.004 = 0.12\text{ mm}$$
     And if you apply a baseline shrinkage scale factor so your residual error is $\le 0.15\%$, the pulley offset shifts by just **$0.045\text{ mm}$ ($45\,\mu\text{m}$)**—which is **$40\times$ smaller** than the $1.5\text{--}2.9\text{ mm}$ factory Sovol error you are fixing!
   * **Where Shrinkage DOES Matter:** It matters across the **$50\text{ mm}$ bolt/pin span** between the Upper Cover and Lower Carriage, and on the **$20\text{ mm} \times 20\text{ mm}$ MGN12H carriage screw pattern**. If X-Y shrinks by $0.4\%\text{--}0.6\%$ uncompensated, a $50\text{ mm}$ pin-to-pin span shrinks by $0.25\text{ mm}$, which can make the Upper Cover bind on the $5\text{ mm}$ pins unless scaled and line-reamed.

3. **Why You Shouldn't Rely Blindly on a Single Datasheet Shrinkage Number:**
   * In Fiberon PET-CF17 extruded through a $0.6\text{ mm}$ nozzle at $0.20\text{ mm}$ layer height, roughly $85\text{--}90\%$ of the chopped carbon fibers align along the extrusion toolpath in X-Y. As a result, post-anneal shrinkage depends on your **wall count, infill percentage, and annealing temperature**:
     * **As-printed shrinkage:** Typically **$0.15\%\text{ to }0.20\%$ in X-Y** (so `99.80%` to `99.85%` in OrcaSlicer).
     * **Post-anneal dimensional change ($100^\circ\text{C}$ vs. $120^\circ\text{C}$):** At an aggressive $120^\circ\text{C}$ soak on low-infill cubes, X-Y can contract by up to $0.6\%\text{--}1.2\%$ while **Z grows by $+0.5\%\text{ to }+0.8\%$**. At Polymaker's **low-warpage $100^\circ\text{C}$ schedule** with 4 walls ($0.6\text{ mm}$ width) and $40\%$ cubic infill, total cumulative X-Y contraction is typically **$0.30\%\text{ to }0.50\%$** (OrcaSlicer XY shrinkage setting of **`99.50%` to `99.70%`**), while Z grows by only **$+0.20\%\text{ to }+0.40\%$**.

4. **Fast 1-Hour Post-Anneal Calibration Bar (Or Baseline Values):**
   * **If you want dead-on tolerances:** Print a simple **$100\text{ mm} \times 20\text{ mm} \times 10\text{ mm}$ L-bar** (or the [**XY/XYZ Shrinkage Calibration Cross `#1793066`**](https://www.printables.com/model/1793066-shrinkage-calibration-models) / **Vector3D Califlower**) using the *exact same $0.6\text{ mm}$ nozzle, $0.20\text{ mm}$ layer height, 4-wall, $40\%$ cubic infill settings*, and include two $5.0\text{ mm}$ vertical holes spaced $50.0\text{ mm}$ apart.
   * Measure $L_{\text{pre}}$ and $L_{\text{post}}$ after annealing. Enter your post-anneal percentage directly into OrcaSlicer's **Filament Shrinkage (XY)** field:
     $$\text{OrcaSlicer XY Shrinkage \%} = \left(\frac{L_{\text{post}}}{100\text{ mm}}\right) \times 100\%$$
   * *(Note: Leave Z-scale at $100\%$ or scale the object's Z to $99.7\%$ in the platter; slight $+0.25\%$ Z growth on the XY joints only adds $0.04\text{ mm}$ of extra vertical pulley clearance, which is harmless).*

---

## 3. Bench Prep, Pre-Anneal Heat-Set Inserts & Post-Anneal Hand-Reaming Protocol

### Step 1: Install the 6x M4 Heat-Set Inserts BEFORE Annealing (Preventing Melt-Quench Amorphization)
You must install your brass heat-set inserts **while the PET-CF17 part is still in its as-printed amorphous state, prior to annealing**:
* **Why Installing Inserts *After* Annealing Degrades PET-CF17:** Because PET has a melting point of $T_m \approx 255^\circ\text{C}$ and slow melt-crystallization kinetics, pressing a $290^\circ\text{C}$ soldering iron into an *already-annealed* part locally melts the semi-crystalline structure in the $0.5\text{--}1.0\text{ mm}$ load-bearing shear zone around the insert. When you withdraw the iron, the conductive brass and surrounding cool plastic rapidly **melt-quench** that thin boundary layer back into an **amorphous state** ($T_g \approx 79^\circ\text{C}$, HDT $\approx 72^\circ\text{C}$)—leaving the exact plastic gripping the knurls vulnerable to creep under $\text{M4}$ bolt tension!
* **Why Installing Inserts *Before* Annealing Is Superior:**
  1. **Crystallized Knurl Interface:** Pressing the 6x $\text{M4}\times 8\text{ mm}$ inserts in before annealing ($265\text{--}275^\circ\text{C}$ iron temperature, seated $0.2\text{ mm}$ below flush) allows the subsequent $100^\circ\text{C}$ annealing soak to **fully crystallize the reflowed polymer right against the brass knurls**, restoring the $105\text{--}147.5^\circ\text{C}$ HDT at the thread interface.
  2. **Radial Shrink-Lock & Stress Relief:** During annealing, internal bores in PET-CF17 contract slightly inward while the radial hoop stresses generated during insert pressing are thermally relaxed—shrink-locking the semi-crystalline composite matrix onto the brass knurls and eliminating delayed boss cracking.

### Step 2: Two-Stage Low-Warp Annealing Schedule (With Inserts Installed)
* **Keep Supports On:** Leave any breakaway/normal supports attached to the prints during annealing, with the 6x $\text{M4}$ brass inserts already pressed into the Lower Carriages.
* **Anneal Upper & Lower Halves Together:** Place all 4 XY joint pieces flat on a ceramic tile or aluminum plate inside a convection oven or filament annealer.
* **Stage 1 (Stress Relaxation below $T_g$):** Hold at **$80^\circ\text{C}$ for $2\text{ hours}$** (or let the prints rest at room temperature for $24\text{ hours}$). This relaxes internal printing stresses and the hoop stresses around the brass inserts *before* crossing $T_g$.
* **Stage 2 (Crystallization Soak):** Ramp to **$100^\circ\text{C}$ and hold for $10\text{ to }12\text{ hours}$** (Polymaker's low-deformation schedule).
* **Stage 3 (Slow Cool):** Turn the oven off and let the parts cool down to $<40^\circ\text{C}$ inside the closed oven before removing.

### Step 3: Post-Anneal $5.0\text{ mm}$ Hand-Reaming (Preventing Dowel Boss Cracking)
Unlike heat-set inserts (which use heat), hand-reaming is a **cold mechanical finishing step** performed **after annealing**:
* **Why Dowel Pins Crack Un-Reamed Carbon-Fiber Prints (Hoop Stress):** While Fiberon PET-CF17 is extraordinarily stiff ($E_{XY} \approx 5,481\text{ MPa}$), its **elongation at break is only $2.4\%$**. A $0.6\text{ mm}$ nozzle also exhibits slightly larger chordal polygonization inside small $\varnothing 5.0\text{ mm}$ holes, and annealing causes empty internal bores to shrink roughly **$2\times\text{ to }3\times$ more in percentage terms** than outer dimensions (a $5.0\text{ mm}$ hole typically closes down to $4.70\text{--}4.82\text{ mm}$ post-anneal). Forcing a $5.00\text{ mm}$ steel pin into a $4.80\text{ mm}$ bore creates a **$4.1\%$ circumferential hoop strain** ($\varepsilon_\theta = \Delta d / d$), exceeding PET-CF17's $2.4\%$ fracture strain and splitting the boss.
* **The Machinist's Trick: Coaxial "Line-Reaming" of Clamped Halves:**
  * Even with good shrinkage calibration, the Upper Cover and Lower Carriage have slightly different cross-sections and may differ in post-anneal pin pitch by $0.05\text{--}0.10\text{ mm}$.
  * **Bolt the annealed Upper Cover and Lower Carriage together** using the 3x $\text{M4}\times 40\text{ mm}$ clamshell bolts threaded into your crystallized $\text{M4}$ inserts (snug, with a spacer block or the end of the X-beam clamped in the saddle to hold them parallel).
  * Run your **$5.0\text{ mm}$ hand reamer** straight through the Upper Cover bore and into the Lower Carriage bore **in a single coaxial pass**. Because you printed 4 walls with a $0.6\text{ mm}$ nozzle ($2.4\text{ mm}$ solid wall thickness), the reamer will shave only the inner $0.10\text{--}0.15\text{ mm}$ of the inner loop, leaving over $2.2\text{ mm}$ of solid, uninterrupted carbon-fiber perimeter wall around every pin.
* **Critical Hand-Reaming Rules for Carbon-Fiber Composites:**
  * **By Hand Only (Tap Wrench):** Never chuck the reamer into a high-speed power drill. Friction heat locally softens the PET matrix and makes the bore oversize or grab. Turn slowly by hand using a T-handle tap wrench with a drop of **isopropyl alcohol (IPA) or soapy water** to keep the cut cool and flush carbon dust.
  * **Rotate Clockwise Both Going IN and Pulling OUT:** Never turn a reamer counter-clockwise (backward) when withdrawing it! Turning a fluted reamer backward drags cut carbon fibers under the relief lands, dulling the tool and scoring the bore. Always turn **clockwise** while feeding in *and* while pulling out.
  * **Differential Fit Trick (Slip Top / Snug Bottom):**
    * **Upper Cover:** Pass the full parallel cutting flutes of your $5.0\text{ mm}$ hand reamer completely through the Upper Cover alone so the pin has a **firm slip fit** (allows you to remove the top cover in the future without prying).
    * **Lower Carriage:** Because a hand reamer has a slight $1^\circ\text{--}2^\circ$ starting taper over its first $5\text{--}8\text{ mm}$, stop feeding into the Lower Carriage standoff just as the transition from taper to full diameter achieves a **snug thumb-press / light tap fit** ($0.00\text{ to }0.01\text{ mm}$ interference) on your $5\text{ mm}\times 40\text{ mm}$ pin.

### Step 4: Lock Down the X-Axis Linear Rail Carriage & Check Idler Spacers
* Place two zip-ties on the X-axis MGN12 rail on either side of the toolhead carriage so it cannot slide off the rail ends during handling.
* Organize your **2x Toothed Idlers** (front-inner) and **6x Smooth Idlers**, plus the **printed stepped spacers** (verify the raised inner lip of each spacer faces the bearing's inner race).

---

## 4. Step-by-Step Gantry Reassembly & Mechanical Squaring

### Step 1: Fully Release the Front Y-Belt Tensioners
1. On both front Y-belt tensioners, loosen the two locking screws on the side of each tensioner block.
2. Turn the front tensioning bolt (located between the belts) **clockwise** all the way in to compress the internal springs and give yourself maximum belt slack.

### Step 2: Mount the Lower XY Saddles to the Y-Rails
1. Cover your print bed with cardboard or a towel.
2. Place the **Left Lower Carriage** and **Right Lower Carriage** onto the left and right Y-axis MGN12H carriages.
3. Thread in the 4x stock $\text{M3}$ screws from underneath each Y-rail carriage, then back them off **$1/2$ turn** so the printed saddles can still self-align slightly during the squaring step.

### Step 3: Seat the X-Beam into the Clamshell Saddles
1. Lift your X-axis extrusion (with the toolhead zip-tied at the center) and rest its left and right ends directly on top of the lower XY saddles. *(Notice how much easier this is than the stock 1-piece joints—this is the exact cradle you will use to drop in the Titanium tube later!)*
2. Thread one $\text{M4}$ screw loosely through each end of the X-beam just to keep it from sliding off while you install the idlers.

### Step 4: Load the Idlers, Spacers & $5\text{ mm} \times 40\text{ mm}$ Pins
1. Press the $5\text{ mm} \times 40\text{ mm}$ dowel pins into the reamed lower carriage standoffs, threading the idlers and belts as each pin goes in:
   * **Critical Assembly Rule:** Never press or tap a $5\text{ mm}$ pin through an empty plastic bridge! Always hold the idler pulley + spacer inside the pocket *while* sliding the pin through so the steel pulley inner race supports the plastic boss.
   * **Pulley Orientation:** The **toothed idlers** go in the **front** positions; the **smooth idlers** go in the rear positions.
   * **Spacer Stack-Up:** Place the short printed stepped spacers on top of the upper pulleys with the **small stepped lip facing down** against the pulley's inner bearing race.

### Step 5: Route the Belts & Close the Clamshell Covers
1. Route the upper and lower CoreXY belts around the pulleys inside both XY joints (verify the upper belt and lower belt never cross tiers or rub flanges).
2. Remove the temporary X-beam screw, place the **Left and Right Upper Covers** over the $5\text{ mm} \times 40\text{ mm}$ dowel pins, and thread in all 6x $\text{M4}\times 40\text{ mm}$ clamshell bolts and the top X-beam mounting screws **finger-tight minus $1/2$ turn**. The assembly should still be able to pivot slightly in yaw ($\theta_z$) for squaring.
3. **Attach the Belt Ends to the Toolhead Carriage:**
   * **Stock Sovol Metal Plate:** Secure the belt ends into the stock sheet-metal belt clamp clips using the 2x $\text{M3}$ screws per side.
   * **Minimalistic Dragon Burner Carriage (`xcarriage-sv08_dragonburner_carriage.stl`):** The belts do *not* use external clip screws; their toothed sides seat into the carriage's molded internal GT2 teeth and are clamped directly against the steel MGN12H block face by torquing the 4x $\text{M3}\times 12\text{ mm}$ carriage mounting screws into the block (as detailed in Method A and [CAN Guide Section 4 Step 2](./sovol_sv08_rapido_x_ebb36_can_guide.md)).
   * **Note on Belt Length:** Because eliminating the $1.5\text{--}2.9\text{ mm}$ geometric offset slightly shortens the diagonal belt path, you will likely need to **shorten one or both belts by 1 tooth** ($2\text{ mm}$) at the toolhead clamp so the front tensioners do not bottom out.

### Step 6: The Mechanical Squaring Lock (Do Not Skip!)
Before tightening any carriage or X-beam screws:
1. Place your **4x $67\text{ mm}$ Z-Alignment Blocks** on the base extrusions under the 4 corners of the flying gantry and lower the gantry onto them to ensure the Z-plane is dead flat.
2. Push the entire X-axis beam **all the way to the rear** until both the Left and Right XY joints firmly contact the rear AB motor mounts simultaneously.
3. **Hold the X-beam pressed squarely against both rear motor mounts**, and tighten the 6x $\text{M4}\times 40\text{ mm}$ clamshell bolts, the X-beam top bolts, and the 8x underside $\text{M3}$ Y-carriage screws in a cross pattern.
4. Release the X-beam and check that both left and right sides still kiss the rear motor mounts at the exact same moment (within $<0.5\text{ mm}$). If one side rebounds leaving a gap, crack the top X-beam bolts loose $1/4$ turn, re-seat against the rear stops, and re-torque.

### Step 7: Equalize Belt Tension ($115\text{ Hz}$ Target)
1. Back the front tensioning screws out (**counter-clockwise**) in equal $1/2$-turn increments on both left and right tensioners (typically $3\text{ to }4$ full turns).
2. Move the toolhead to the center of the X-axis ($X = 175\text{ mm}$) and push the gantry forward so there is a clean **$150\text{ mm}$ belt span** between the XY joints and the rear AB motor mounts.
3. Pluck the upper and lower Y-belt spans using a phone spectrum analyzer app (such as *Spectroid* or *Gates Carbon Drive*):
   * Tune both belts to **$110\text{--}120\text{ Hz}$** (within $\pm 2\text{ Hz}$ of each other).
   * Check that moving the X-beam to the rear still contacts both motor mounts evenly, then lock the two side screws on each front tensioner.

---

## 5. Future Upgrade Guide: Swapping in the AliExpress $425\text{ mm}$ CNC Titanium X-Beam

The AliExpress **Sovol SV08 $425\text{ mm}$ CNC Lightened Titanium Tube** is a $20\times 20\times 1.0\text{ mm}$ Grade 5 Titanium ($\text{Ti-6Al-4V}$) hollow square beam weighing **$136.4\text{ g}$**—saving **$\sim 180\text{ g}$** over the stock aluminum profile while closely matching the thermal expansion of your steel MGN12 rail ($\alpha_{\text{Ti}} \approx 8.8\,\mu\text{m/m}\cdot\text{K}$ vs. $\alpha_{\text{Steel}} \approx 11.0\,\mu\text{m/m}\cdot\text{K}$).

Because you installed the **2-piece Mad Mechatronic XY joints**, you do **not** have to disassemble your Y-rails, Z-joints, or idler pins when the Titanium tube arrives.

### The 15-Minute Drop-In Swap Procedure
1. **Park & Slacken:** Center the toolhead, zip-tie the MGN12 carriage so it cannot slide off, and turn the front tensioner screws clockwise 3 turns to slacken the belts.
2. **Unbolt Only the Top X-Beam Fasteners:** Remove the top $\text{M4}$ screws securing the ends of the stock aluminum X-beam to the Mad Mechatronic XY joints, detach the toolhead from the MGN12 carriage (4x $\text{M3}$ screws), and lift the stock X-beam + MGN12 rail straight up off the printer.
3. **Transfer the MGN12 Linear Rail to the Titanium Tube (Zero-Bow Torque Sequence):**
   * Wipe the mounting face of the $425\text{ mm}$ Titanium tube and the back of your MGN12H rail with isopropyl alcohol so no metal swarf or grease sits between them.
   * **Anti-Galling Tip:** Titanium female threads can gall against dry stainless steel $\text{M3}$ screws. Apply a tiny dot of **Loctite 243 (blue)** to each $\text{M3}\times 6\text{ mm}$ (or $\text{M3}\times 8\text{ mm}$) rail screw—it acts as a thread lubricant during installation and prevents vibration loosening inside the $1.0\text{ mm}$ titanium wall.
   * Thread in all $\text{M3}$ rail screws loosely, snap your **2x Printed MGN12 Centering Jigs** over the rail and Titanium tube, and torque the **center screw first**, working alternately outward toward the left and right ends to **$1.0\text{--}1.2\text{ N}\cdot\text{m}$** (do not over-torque $1.0\text{ mm}$ wall threads).
4. **Drop In & Re-Square:**
   * Set the Titanium X-beam + MGN12 assembly back into the lower XY saddles.
   * Push the gantry against the rear AB motor stops, torque the top X-beam $\text{M4}$ mounting bolts, bolt the toolhead back onto the MGN12 carriage, and restore your front tensioners by turning them counter-clockwise the exact 3 turns you slackened them.

---

## 6. Post-Rebuild Klipper Verification Checklist

Once the gantry is reassembled today (and again after your future Titanium tube swap), run these checks in order:

1. **Right-Side X-Max & Homing Clearance Check:**
   * With steppers disabled (`M84`), slowly push the toolhead to $X_{\text{min}}$, $X_{\text{max}}$, $Y_{\text{min}}$, and $Y_{\text{max}}$ by hand.
   * Verify that the `CLEAN_NOZZLE` wipe macro position (default `X352` on stock configs) does not bottom out hard against the right XY joint cover; if it touches early, change the macro wipe coordinate to `X348`.
2. **Quad Gantry Level (`QUAD_GANTRY_LEVEL`):**
   * Home all axes (`G28`) and run `QUAD_GANTRY_LEVEL`. Because you started on the $67\text{ mm}$ mechanical alignment blocks, it should converge in 1 to 2 passes with $<0.01\text{ mm}$ tolerance.
3. **Input Shaper Re-Calibration (`SHAPER_CALIBRATE`):**
   * Run `SHAPER_CALIBRATE AXIS=X` and `SHAPER_CALIBRATE AXIS=Y`.
   * Inspect the generated PSD graphs: eliminating the loose idler pins and non-parallel belt binding typically cleans up the low-frequency parasitic side-lobes on the Y-axis, allowing a tighter shaper (`MZV` or `EI` instead of `2HUMP_EI`).
4. **Diagonal Skew Verification Print:**
   * Print a $150\text{ mm} \times 150\text{ mm}$ open calibration square and measure both outside dimensions ($X$ and $Y$) and both diagonals ($AC$ and $BD$) with calipers:
     $$\text{Skew Error} = |AC - BD|$$
   * With the Mad Mechatronic pulley offsets installed, non-linear corner shrinkage disappears and any remaining linear frame skew ($|AC - BD| > 0.15\text{ mm}$) can be dialed to zero using Klipper's `[skew_correction]`.