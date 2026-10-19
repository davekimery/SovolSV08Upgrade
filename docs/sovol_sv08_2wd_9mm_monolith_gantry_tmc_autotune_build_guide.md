# Sovol SV08 2WD 9mm Monolith Gantry & TMC Autotune Engineering Guide

This guide covers the mechanical, materials science, hardware sourcing, firmware steps, and practical return-on-investment (ROI) analysis required to evaluate and build a **2WD 9mm Monolith Gantry** on a **Sovol SV08** running mainline Klipper.

---

## 1. Kinematic Overview & Performance Targets

Every CoreXY gantry behaves as a dynamic mass-spring-damper system whose natural resonant frequency ($f_n$) is governed by drive stiffness ($k$) and effective moving mass ($m$):

$$f_n = \frac{1}{2\pi} \sqrt{\frac{k}{m}}$$

Because maximum recommended Input Shaper acceleration scales with the square of the natural frequency ($a_{\text{max}} \propto f_n^2 \propto \frac{k}{m}$), combining a lightweight toolhead (such as a **RapidBurner**, which cuts toolhead mass in half from $\sim 450\text{ g}$ stock down to $\sim 230\text{ g}$) with higher belt and idler stiffness yields multiplicative gains:

| Metric | Stock SV08 Gantry + Stock Toolhead ($\sim 910\text{ g}$ Y-Mass) | Stock SV08 Gantry + RapidBurner ($\sim 700\text{ g}$ Y-Mass) | Monolith 2WD 9mm + RapidBurner ($\sim 650\text{ g}$ Y-Mass) | Monolith AWD 9mm + RapidBurner ($\sim 650\text{ g}$ Y-Mass) |
|---|---|---|---|---|
| **Idler Pin Support** | Single-shear (cantilevered M5 bolts) | Single-shear (cantilevered M5 bolts) | Double-shear ($\text{D5}$ live shafts in $\text{F695-2RS}$) | Double-shear ($\text{D5}$ live shafts in $\text{F695-2RS}$) |
| **Belt Width & Path** | $6\text{ mm}$ GT2, crossed gantry | $6\text{ mm}$ GT2, crossed gantry | $9\text{ mm}$ Gates 2GT, stacked parallel | $9\text{ mm}$ Gates 2GT, halved free span |
| **Usable Build Area** | $350 \times 350\text{ mm}$ | $350 \times 350\text{ mm}$ | Full $350 \times 350\text{ mm}$ ($10\text{ mm}$ forward shift) | $\sim 350 \times 330\text{ mm}$ (front steppers intrude) |
| **Mainboard / Drivers** | Stock SV08 MCU ($2\times \text{TMC2209}$) | Stock SV08 MCU ($2\times \text{TMC2209}$) | Stock SV08 MCU (drop-in) | Secondary MCU / $48\text{V}$ $\text{TMC5160}$ |
| **Typical Y-Axis $f_n$** | $44 - 47\text{ Hz}$ | **$51 - 54\text{ Hz}$** | **$74 - 78\text{ Hz}$** | **$92 - 105+\text{ Hz}$** |
| **Max MZV Shaper Accel** | $\sim 5,000 - 5,500\text{ mm/s}^2$ | **$\sim 6,500 - 7,500\text{ mm/s}^2$** | **$\sim 14,500 - 16,000\text{ mm/s}^2$** | **$\sim 22,000 - 28,000+\text{ mm/s}^2$** |

---

## 2. Structural Material Selection & Polymer Physics

Choosing the right filament for a high-tension $9\text{ mm}$ belt gantry requires distinguishing between **amorphous polymers** (neat ABS/ASA, PETG-CF) and **semi-crystalline carbon-fiber composites** (annealed PET-CF, PA612-CF).

### 2.1 Why Annealed PET-CF Outperforms Neat ABS/ASA on Creep

1. **Amorphous Chain Slip in Neat ABS/ASA:**
   Neat ABS and ASA are $100\%$ amorphous thermoplastics with a glass transition temperature ($T_g$) around $95 - 105^\circ\text{C}$. They lack crystalline tie-points, relying strictly on chain entanglement and secondary van der Waals forces. Inside a $55 - 65^\circ\text{C}$ enclosed chamber under continuous $9\text{ mm}$ belt tension ($110 - 140\text{ Hz}$), neat ABS/ASA experiences gradual viscoelastic creep and stress relaxation.
2. **Crystalline Locking in Annealed PET-CF:**
   Polyethylene terephthalate (PET, distinct from glycol-modified PETG) is a semi-crystalline polyester ($T_g \approx 78^\circ\text{C}$, melting point $T_m \approx 245 - 255^\circ\text{C}$). Because rapid cooling on the print bed quenches PET in a mostly amorphous state, *as-printed* PET-CF softens near $70^\circ\text{C}$. However, thermally annealing the printed parts above the cold-crystallization threshold ($100 - 120^\circ\text{C}$ for $8 - 10\text{ hours}$) folds the polymer chains into rigid crystalline lamellae anchored around the $15 - 20\%$ chopped carbon fiber network.
3. **Low Moisture Sensitivity:**
   Unlike standard $\text{PA6-CF}$ (which absorbs up to $3.0 - 3.5\%$ water by weight, plasticizing the matrix and depressing $T_g$), **PET-CF** saturates at only $0.3 - 0.53\%$ moisture uptake. **PA612-CF** also substantially reduces moisture sensitivity compared to $\text{PA6}$ ($\sim 1.2 - 1.5\%$ saturation) thanks to its longer aliphatic chain segments reducing amide group concentration.

| Material & State | Morphology | Tensile Modulus XY ($\text{GPa}$) | HDT @ $1.8\text{ MPa}$ ($^\circ\text{C}$) | Moisture Saturation ($\%$) | Creep Resistance @ $65^\circ\text{C}$ | Z-Axis Elongation at Break ($\%$) |
|---|---|---|---|---|---|---|
| **Neat ABS / ASA** | Amorphous | $1.9 - 2.2\text{ GPa}$ | $85 - 98^\circ\text{C}$ | $0.3 - 0.4\%$ | Moderate (gradual relaxation) | $4.0 - 8.0\%$ (ductile) |
| **PET-CF (As-Printed)** | Mostly Amorphous | $4.2 - 5.0\text{ GPa}$ | $68 - 72^\circ\text{C}$ | $0.4 - 0.5\%$ | Poor above $65^\circ\text{C}$ | $1.2 - 1.8\%$ |
| **PET-CF (Annealed $120^\circ\text{C}$)** | Semi-Crystalline | **$5.5 - 8.0\text{ GPa}$** | **$105 - 150^\circ\text{C}$** | **$0.4 - 0.5\%$** | **Excellent (near-zero creep)** | **$0.8 - 1.2\%$ (low Z strain)** |
| **PA612-CF (Annealed / Cond.)** | Semi-Crystalline | $4.5 - 6.5\text{ GPa}$ | $115 - 135^\circ\text{C}$ | $1.2 - 1.5\%$ | Very Good | $2.0 - 3.5\%$ (tougher in Z) |

### 2.2 Engineering Around Composite Trade-Offs on Monolith Parts

Monolith CAD models are natively toleranced for the lower modulus ($E \approx 2.0\text{ GPa}$) and higher elongation of neat ABS. To use **Annealed PET-CF** successfully without cracking parts, account for two mechanical realities:

* **Hoop Stress & Z-Layer Delamination on Press-Fits:**
  Hoop stress around an interference-fit bearing or dowel pin scales linearly with elastic modulus ($\sigma = E \cdot \epsilon$). Because annealed PET-CF is $3\times\text{ to }4\times$ stiffer than ABS while having a low Z-axis elongation at break ($\sim 0.8\%$), hammering a $13\text{ mm}$ $\text{F695-2RS}$ bearing or a $5\text{ mm}$ dowel pin into an undersized bore can split the block along a layer line.
* **Anisotropic Cold-Crystallization Shrinkage:**
  During annealing, carbon fibers restrain shrinkage in the XY plane ($\sim 0.1 - 0.2\%$), whereas the unreinforced Z-axis contracts more ($\sim 0.4 - 0.8\%$).

### 2.3 Recommended Component-Specific Material Strategy

* **Primary Structural & Tension-Bearing Blocks (Annealed PET-CF):**
  Use **Annealed PET-CF** (e.g., Polymaker Fiberon PET-CF17, Bambu Lab PET-CF, or Siraya Tech Fibreheart PET-CF) for the **Rear Motor Mounts**, **XY Joints**, and **SV08 Z-Mounts**. These parts carry constant belt and frame loads and benefit maximally from a $6+\text{ GPa}$ modulus.
* **Pinch-Clamped & Flexure Parts (PA612-CF or Neat ABS/ASA):**
  Use **PA612-CF** (or neat ABS/ASA) for parts requiring intentional bolt-clamping deformation or thin snap features—specifically the **Front Tensioner Idler Shuttles**, **Belt Retaining Clips**, and **Toolhead Carriage Clamps**.

### 2.4 Step-by-Step PET-CF Printing, Annealing & Tolerance Protocol

1. **Filament Drying:** Dry PET-CF at $80 - 85^\circ\text{C}$ for at least $8\text{ hours}$ before printing. Moisture during extrusion causes hydrolytic chain scission, permanently degrading Z-layer strength.
2. **Slicer Settings (OrcaSlicer):**
   * **Nozzle:** $0.4\text{ mm}$, $0.6\text{ mm}$, or $0.8\text{ mm}$ hardened steel / tungsten carbide / SiC / BiMetal CHT.
   * **Nozzle Temp:** $290 - 300^\circ\text{C}$ (maximizes interlayer polymer diffusion).
   * **Bed Temp:** $80 - 100^\circ\text{C}$.
   * **Part Cooling Fan:** $0\%$ ($10 - 20\%$ only on steep overhangs/bridges) to maximize Z-bond strength.
   * **Walls / Top / Bottom / Infill:** $5\text{ walls}$ (with $0.4\text{ mm}$ nozzle) or $3\text{ walls}$ (with $0.8\text{ mm}$ nozzle), $5\text{ top/bottom shells}$, $40\%$ Cubic, Gyroid, or Cross-Hatch infill.
3. **Calibrating Post-Anneal Shrinkage & Bearing Clearance:**
   * Print a calibration cross/cauliflower and the **Monolith Bearing/Pin Test Block** first.
   * **Annealing Schedule:** Place parts in a convection oven (or blast filament dryer) on a flat aluminum or ceramic plate (packing complex cavities in fine silica sand or salt is optional but helps prevent sag while passing through $T_g$). Ramp to $110 - 120^\circ\text{C}$, hold for $8\text{ hours}$, then turn off the oven and allow parts to cool slowly to room temperature inside the closed chamber ($2 - 3\text{ hours}$) to prevent thermal warpage.
   * Measure the annealed calibration test and enter the XY and Z shrinkage factors into OrcaSlicer.
   * Adjust **`X-Y hole compensation`** in OrcaSlicer (typically $+0.02\text{ mm}$ to $+0.05\text{ mm}$ for PET-CF) so that $\text{F695-2RS}$ bearings push in smoothly with firm thumb pressure rather than a mallet.
   * **Pro Tip for $\text{D5}$ Pin Bores:** Run a **$5.0\text{ mm}$ H7 hand chucking reamer** through the stationary $\text{D5}$ pin anchor holes after annealing to clear seam ridges and eliminate hoop-stress splitting.

---

## 3. Hardware Bill of Materials (BOM) & Canadian Pricing ($ CAD)

All prices below are estimated in **Canadian Dollars ($ CAD)** as of late 2026 for shipping to Alberta, comparing **AliExpress** (FUSHI, POWGE, Mellow, Trianglelab—typically $10 - 16\text{ day}$ delivery) against **Amazon.ca / Canadian 3D Stores** (3D Printing Canada, West3D/Spartan3D—fast delivery).

> **Note on Pre-Packaged Kits:** On AliExpress, sellers such as *Funssor* and *Mellow* offer complete **Voron Monolith Gantry 2WD 9mm Hardware Kits** (including bearings, $\text{D5}$ pins, dehubbed pulleys, gates belts, and fasteners) for approximately **$\$95 - \$125\text{ CAD}$**. If purchasing a kit, you only need to add the SV08-specific $\text{M4}$ hex nuts and $\text{M4}\times 16\text{ mm}$ bolts listed in Section 3.2.

### 3.1 Motion Hardware (Belts, Pulleys, Bearings & Live-Shaft Pins)

| Item | Specification | Qty (2WD) | AliExpress ($ CAD) | Amazon.ca / CA Vendors ($ CAD) | Sourcing & Assembly Notes |
|---|---|---|---|---|---|
| **9mm GT2 Open Belt** | Genuine Gates PowerGrip $\text{2GT-9RF}$ or $9\text{ mm}$ EPDM | $4\text{ m}$ ($2 \times 2\text{ m}$) | $\$24.00 - \$32.00$ | $\$42.00 - \$52.00$ | SV08 $350\text{ mm}$ requires two $\sim 1.9\text{ m}$ runs. Buy genuine Gates (Trianglelab/POWGE/Mellow). |
| **Motor Drive Pulleys** | $20\text{T}$ GT2 for $9\text{ mm}$ belt, $5\text{ mm}$ bore, toothed | $2\text{ pcs}$ | $\$8.00 - \$12.00$ | $\$16.00 - \$22.00$ | Mounts on the rear AB stepper shafts. |
| **Live-Shaft Idler Pulleys** | $20\text{T}$ GT2 for $9\text{ mm}$ belt, $5\text{ mm}$ bore **dehubbed** (or live-shaft) | $4\text{ pcs}$ | $\$14.00 - \$20.00$ | $\$25.00 - \$32.00$ | Locked onto rotating $\text{D5}$ pins via $\text{M3}\times 2.5\text{ mm}$ grub screws. |
| **Flanged Ball Bearings** | **$\text{F695-2RS}$** ($5 \times 13 \times 4\text{ mm}$) ABEC-7/9 | $26\text{ pcs}$ *(buy $30\text{ pk}$)* | $\$18.00 - \$24.00$ | $\$38.00 - \$50.00$ | Supports all rotating $\text{D5}$ live shafts in double shear. FUSHI ABEC-7 recommended. |
| **Non-Flanged Bearings** | **$\text{695-2RS}$** ($5 \times 13 \times 4\text{ mm}$) | $6\text{ pcs}$ *(buy $10\text{ pk}$)* | $\$6.00 - \$9.00$ | $\$14.00 - \$18.00$ | Upper double-shear support for motor shafts and tensioners. |
| **Long Live-Shaft Pins** | **$\text{D5} \times 40\text{ mm}$** precision ground smooth dowel pins | $10\text{ pcs}$ | $\$6.00 - \$9.00$ | $\$15.00 - \$20.00$ | **Must be $40\text{ mm}$** for $9\text{ mm}$ belt stacks ($30\text{ mm}$ is for $6\text{ mm}$ belts). |
| **Short Live-Shaft Pins** | **$\text{D5} \times 25\text{ mm}$** precision ground smooth dowel pins | $2\text{ pcs}$ *(buy $5\text{ pk}$)* | $\$3.50 - \$5.00$ | $\$10.00 - \$14.00$ | **Must be $25\text{ mm}$** for $9\text{ mm}$ front tensioners. |
| **Short Grub Screws** | **$\text{M3} \times 2.5\text{ mm}$** cup-point set screws | $10\text{ pcs}$ *(buy $50\text{ pk}$)* | $\$3.00 - \$4.50$ | $\$9.00 - \$12.00$ | **Critical:** Longer grub screws protrude and shred the $9\text{ mm}$ belt backings. |
| **Inter-Pulley Springs** | $0.5\text{ mm}$ wire $\times 6\text{ mm}$ OD $\times 10\text{ mm}$ length springs | $4\text{ pcs}$ *(buy $10\text{ pk}$)* | $\$2.50 - \$4.00$ | $\$8.00 - \$11.00$ | Separates stacked pulleys on live shafts cleanly. |
| **5.0mm H7 Hand Reamer** | $5.0\text{ mm}$ H7 HSS chucking reamer *(Tool)* | $1\text{ pc}$ | $\$4.00 - \$6.00$ | $\$11.00 - \$15.00$ | Recommended when building with Annealed PET-CF. |

### 3.2 Fasteners, Precision Shims & SV08 Z-Mount Hardware

| Item | Specification | Qty Needed | AliExpress ($ CAD) | Amazon.ca ($ CAD) | Usage in SV08 Monolith Assembly |
|---|---|---|---|---|---|
| **M5 Thin Shims** | $5\text{ mm}$ ID $\times 8\text{ mm}$ OD $\times 0.5\text{ mm}$ thick | $14\text{ pcs}$ *(buy $50\text{ pk}$)* | $\$3.00 - \$4.50$ | $\$9.00 - \$12.00$ | Axial spacing between bearings and live-shaft pulleys. |
| **M5 Thick Shims** | $5\text{ mm}$ ID $\times 8\text{ mm}$ OD $\times 1.0\text{ mm}$ thick | $14\text{ pcs}$ *(buy $50\text{ pk}$)* | $\$3.50 - \$5.00$ | $\$9.00 - \$12.00$ | Stack height alignment for $9\text{ mm}$ belt path. |
| **M3 Washer Shims** | $3\text{ mm}$ ID $\times 7\text{ mm}$ OD $\times 0.5\text{ mm}$ thick | $24\text{ pcs}$ *(buy $50\text{ pk}$)* | $\$2.50 - \$4.00$ | $\$8.00 - \$10.00$ | Distributes bolt head load on printed composite blocks. |
| **M3 SHCS Assortment** | $\text{M3}\times 10$ ($4$), $\text{M3}\times 12$ ($4$), $\text{M3}\times 16$ ($4$), $\text{M3}\times 35$ ($18$), $\text{M3}\times 45$ ($4$) | $34\text{ pcs}$ total | $\$8.00 - \$12.00$ | $\$18.00 - \$24.00$ | Structural clamping bolts ($\text{M3}\times 45\text{ mm}$ required for $9\text{ mm}$ stacks). |
| **M3 BHCS Assortment** | $\text{M3}\times 6\text{ mm}$ ($14$), $\text{M3}\times 30\text{ mm}$ ($24$) | $38\text{ pcs}$ total | $\$5.00 - \$8.00$ | $\$12.00 - \$16.00$ | Rail mounting, belt clips, and secondary block clamping. |
| **M5 Fastener Pack** | $\text{M5}\times 40\text{ mm}$ SHCS ($10$), $\text{M5}\times 10\text{ mm}$ BHCS ($32$), $\text{M5}\times 16\text{ mm}$ BHCS ($10$) | $52\text{ pcs}$ total | $\$9.00 - \$14.00$ | $\$18.00 - \$25.00$ | Corner gantry anchoring and extrusion joints. |
| **M3 Roll-In T-Nuts** | $2020$ profile $\text{M3}$ spring roll-in T-nuts | $24\text{ pcs}$ | $\$5.00 - \$7.00$ | $\$12.00 - \$15.00$ | Mounts rotated $\text{MGN9H}$ Y-rails to inner face of SV08 Y-extrusions. |
| **SV08 Z-Mount Hardware** | **$\text{M4}$ Hex Nuts ($8\text{ pcs}$) + $\text{M4}\times 16\text{ mm}$ SHCS ($8\text{ pcs}$)** | $8\text{ sets}$ | $\$3.00 - \$4.00$ | $\$8.00 - \$10.00$ | Press-fits into bottom of SV08-specific Monolith Z-joint mounts. |

### 3.3 Filament & Optional Long-Shaft Stepper Upgrade

| Item | Specification | Qty | AliExpress ($ CAD) | Amazon.ca / CA Vendors ($ CAD) | Notes |
|---|---|---|---|---|---|
| **PET-CF Filament** | Polymaker Fiberon PET-CF17 or Siraya Tech Fibreheart PET-CF | $1\text{ kg}$ ($0.5\text{ kg}$ used) | $\$38.00 - \$48.00$ | $\$45.00 - \$58.00$ | Primary structural blocks (anneal at $110 - 120^\circ\text{C}$ for $8\text{ h}$). |
| **PA612-CF or ASA** | Polymaker Fiberon PA612-CF15 ($0.5\text{ kg}$) or ASA ($1\text{ kg}$) | $1\text{ spool}$ | $\$25.00 - \$45.00$ | $\$32.00 - \$54.00$ | Optional for pinch-clamped tensioners and carriage clips. |
| **Optional Long-Shaft AB Motors** | **$\text{LDO-42STH48-2504AH (S45R)}$** or $\text{2504AC (S35/S45)}$ | $2\text{ pcs}$ | $\$58.00 - \$72.00\text{ / pair}$ | $\$76.00 - \$88.00\text{ / pair}$ | Required only if you want upper $\text{695-2RS}$ motor shaft double-shear support. Stock SV08 motors work in single-shear. |

### 3.4 Total Estimated Project Cost ($ CAD)

* **AliExpress Sourcing (Motion + Fasteners + 1kg PET-CF):** $\approx \$155 - \$205\text{ CAD}$ *(or $\approx \$115 - \$155\text{ CAD}$ if you already own filament and M3/M5 fastener kits)*
* **Amazon.ca Rapid Sourcing (Motion + Fasteners + 1kg PET-CF):** $\approx \$295 - \$365\text{ CAD}$
* **Optional LDO Long-Shaft Steppers ($2\times \text{S45R}$):** $+\$60 - \$85\text{ CAD}$

---

## 4. Mechanical Preparation & SV08 Assembly Critical Checks

### 4.1 Dehubbing Pulleys & Building Live-Shaft Idlers
If you buy standard toothed $20\text{T}$ $9\text{ mm}$ pulleys rather than pre-dehubbed Monolith pulleys, the cylindrical boss containing the grub screw threads must be turned down or cut off so the total pulley height is $\sim 10.5 - 11.0\text{ mm}$, and a new $\text{M3}$ grub screw hole is tapped directly through the toothed belt track (between two teeth).
* Insert an **$\text{M3}\times 2.5\text{ mm}$ cup-point grub screw** with blue Loctite 243 into the toothed valley to lock the pulley onto the $\text{D5}\times 40\text{ mm}$ pin.
* Verify with calipers or a straightedge that the grub screw sits **completely recessed below the root of the pulley teeth** so it never contacts the belt teeth.

### 4.2 Rotating the SV08 Y-Axis Linear Rails $90^\circ$ Inward
On the stock SV08, the two $\text{MGN9H}$ Y-axis linear rails are bolted to the **bottom** face of the $2020$ Y-extrusions. The SV08 Monolith Gantry rotates both Y-rails $90^\circ$ so they mount to the **inner** face of the Y-extrusions (carriages facing toward the center of the bed):
1. Remove the stock Y-rails, clean the factory grease with isopropyl alcohol, and repack the $\text{MGN9H}$ carriages with **Mobilux EP1 / EP2** or **Super Lube 21030** grease.
2. Load $\text{M3}$ roll-in T-nuts into the inner slot of both $2020$ Y-extrusions and secure the rails using printed $\text{MGN9}$ centering guides and $\text{M3}\times 6\text{ mm}$ BHCS bolts.

### 4.3 Shifting the Gantry $10\text{ mm}$ Forward & SV08 Z-Mounts
Because Sovol spaced the four Z-belts wider than a standard Voron 2.4, use the **SV08-specific Monolith Z-Joints** (by *cryptopsy* / *Jackmiller*):
* Press the $8\times \text{M4}$ hex nuts into the hex pockets on the underside of the four printed Z-joint plates, and attach the SV08 Z-belt brackets using $\text{M4}\times 16\text{ mm}$ SHCS bolts.
* Mount the XY gantry assembly shifted **$10\text{ mm}$ forward** on the Z-joints so the rear AB motor mounts clear the rear Z-belts while preserving the full $350 \times 350\text{ mm}$ nozzle travel.

### 4.4 Belt Tensioning & De-Racking
1. Route both $9\text{ mm}$ Gates belts through the Monolith $9\text{ mm}$ X-carriage adapter. Ensure both belts are cut to the **exact same tooth count** before clamping.
2. With the X-beam pushed flush against the front idlers, tighten the left and right front tensioners equally in half-turn increments until the X-beam rests dead-parallel to the front frame extrusion with zero gap on either side.
3. Pluck the $150\text{ mm}$ Y-belt span and tune both belts to **$115 - 130\text{ Hz}$** using the Shake&Tune belt graph or a smartphone acoustic spectrum analyzer.

---

## 5. Mainline Klipper `klipper_tmc_autotune` Configuration

Once your gantry is assembled, configuring `klipper_tmc_autotune` tunes the Trinamic chopper timings (`tbl`, `toff`, `hstrt`, `hend`) and velocity thresholds to match your motor inductance and supply voltage.

### 5.1 SSH Installation & Moonraker Setup

1. SSH into your SV08 and run the official installer:
   ```bash
   wget -O - https://raw.githubusercontent.com/andrewmcgr/klipper_tmc_autotune/main/install.sh | bash
   ```
2. Add the update block to `moonraker.conf`:
   ```ini
   [update_manager klipper_tmc_autotune]
   type: git_repo
   channel: dev
   path: ~/klipper_tmc_autotune
   origin: https://github.com/andrewmcgr/klipper_tmc_autotune.git
   managed_services: klipper
   primary_branch: main
   install_script: install.sh
   ```

### 5.2 `printer.cfg` Motor Definitions

Add the following block to `printer.cfg` above the `SAVE_CONFIG` line:

```ini
#####################################################################
#   Klipper TMC Autotune Configuration (Sovol SV08)
#####################################################################

[autotune_tmc stepper_x]
# Use 'shengyang-42bygh2904-a-24nq1' for stock SV08 AB motors
# Or 'ldo-42sth48-2504ah' / 'ldo-42sth48-2504ac' if upgraded to LDO S45R
motor: shengyang-42bygh2904-a-24nq1
tuning_goal: performance
sg4_thrs: 75

[autotune_tmc stepper_y]
motor: shengyang-42bygh2904-a-24nq1
tuning_goal: performance
sg4_thrs: 75

[autotune_tmc stepper_z]
motor: shengyang-42bygh1603-a-20dnt
tuning_goal: silent

[autotune_tmc stepper_z1]
motor: shengyang-42bygh1603-a-20dnt
tuning_goal: silent

[autotune_tmc stepper_z2]
motor: shengyang-42bygh1603-a-20dnt
tuning_goal: silent

[autotune_tmc stepper_z3]
motor: shengyang-42bygh1603-a-20dnt
tuning_goal: silent

[autotune_tmc extruder]
motor: shengyang-36byg1510-1m-6qt
tuning_goal: performance
```

### 5.3 Sensorless Homing Calibration with Autotune

With `klipper_tmc_autotune` enabled on $\text{TMC2209}$ drivers, **your X and Y `homing_speed` must be numerically higher than `rotation_distance`** (set `homing_speed: 55` for a $40\text{ mm}$ pulley) so StallGuard4 generates sufficient back-EMF:

```ini
[stepper_x]
rotation_distance: 40
homing_speed: 55

[stepper_y]
rotation_distance: 40
homing_speed: 55
```

To dial in sensorless homing sensitivity live from the console without restarting Klipper:
```gcode
AUTOTUNE_TMC STEPPER=stepper_x SG4_THRS=80
AUTOTUNE_TMC STEPPER=stepper_y SG4_THRS=80
```
* **If the axis stops before reaching the rail end:** Decrease `sg4_thrs` by $5$ (e.g., to $70$).
* **If the axis grinds briefly at the endstop:** Increase `sg4_thrs` by $5$ (e.g., to $85$).
* Once satisfied, write the final `sg4_thrs` numbers into your `[autotune_tmc stepper_x]` and `[autotune_tmc stepper_y]` sections in `printer.cfg` and run `SAVE_CONFIG`.

---

## 6. Practical ROI Analysis at $75\text{ mm}^3/\text{s}$: Lightweight RapidBurner + Rapido X (Liber™) + $0.8\text{ mm}$ Bondtech CHT

To make an honest decision on whether to build the **2WD 9mm Monolith Gantry**, we have to account for **three** realities of how you print functional PET-CF / PETG-CF parts:
1. **$75\text{ mm}^3/\text{s}$ Sustained Volumetric Flow** via two-stage core splitting (Rapido X Liber™ internal fins + $0.8\text{ mm}$ Bondtech CHT).
2. **$\sim 50\%$ Toolhead Mass Reduction:** The stock SV08 toolhead weighs a hefty $\sim 450\text{ g}$, whereas your skeletonized **RapidBurner** setup weighs roughly **$225 - 240\text{ g}$**—shedding over **$210\text{ g}$** right off the X-carriage.
3. **High-Squish Wide Extrusions ($1.0 - 1.2\text{ mm}$ Widths):** With a $0.8\text{ mm}$ CHT nozzle, dropping layer height ($h$) for better Z-strength or overhangs usually pairs with *increasing* line width ($w$) to $1.0 - 1.2\text{ mm}$ ($125\% - 150\%$ of nozzle diameter) to maximize ironed contact pressure across the layer interface.

### 6.1 How the Lightweight RapidBurner Boosts Your Stock Gantry Right Now

Because the RapidBurner cuts toolhead mass in half, your **stock SV08 gantry** is already significantly faster than a factory SV08:

* **X-Axis Impact (Toolhead Only):** On the X-axis, the toolhead is $100\%$ of the moving mass. Cutting it from $\sim 450\text{ g}$ to $\sim 235\text{ g}$ increases your X-axis natural frequency ($f_{n,X} \propto 1/\sqrt{m}$) by nearly **$38\%$** (pushing $f_{n,X}$ from $\sim 58\text{ Hz}$ up to **$76 - 82\text{ Hz}$**, capable of **$14,000 - 17,000\text{ mm/s}^2$**).
* **Y-Axis Impact (Toolhead + X-Beam Assembly):** On the Y-axis, the total moving mass ($m_Y$) is the sum of the toolhead **plus** the $2020$ aluminum X-extrusion, steel $\text{MGN12H}$ rail, and XY joints ($\sim 465\text{ g}$ of crossbeam hardware):
  * **Stock Toolhead Total Y-Mass:** $450\text{ g} + 465\text{ g} = 915\text{ g}$ ($f_{n,Y} \approx 45\text{ Hz} \rightarrow \sim 5,000\text{ mm/s}^2$ MZV limit)
  * **RapidBurner Total Y-Mass:** $235\text{ g} + 465\text{ g} = 700\text{ g}$ (**$23.5\%$ total Y-mass reduction**)
  * Cutting total Y-axis moving mass by $23.5\%$ directly raises your **Stock Gantry's clean MZV Y-acceleration limit by $\sim 31\%$**, up to **$6,800 - 7,500\text{ mm/s}^2$** ($f_{n,Y} \approx 52 - 54\text{ Hz}$).
* **Monolith 2WD 9mm + RapidBurner Compounding:** That same $700\text{ g} \rightarrow 650\text{ g}$ low Y-mass also boosts the **Monolith 2WD 9mm Gantry** up to **$f_{n,Y} \approx 75 - 78\text{ Hz}$**, yielding a clean MZV acceleration ceiling of **$15,000\text{ mm/s}^2$**.

### 6.2 Extrusion Cross-Section Geometry & High-Squish Width Compensation

In OrcaSlicer, a printed bead is modeled as a stadium (oblong) cross-section with semicircular edges of diameter $h$:

$$A = w \cdot h - \left(1 - \frac{\pi}{4}\right) h^2 \approx (w - 0.215\,h) \cdot h$$

And your required linear toolhead speed ($v$) to hit $Q = 75\text{ mm}^3/\text{s}$ is simply $v = Q / A$.

When you drop layer height (say from $0.40\text{ mm}$ down to $0.25\text{ mm}$ or $0.30\text{ mm}$) to get a high-squish functional bead, widening the line from $0.85\text{ mm}$ out to **$1.05\text{ mm}$ or $1.20\text{ mm}$** recovers much—though not quite all—of the lost cross-sectional area:
* Notice in the formula above that $h$ is the multiplier on the entire width ($A \approx w \cdot h$). If you cut layer height in half (from $0.40\text{ mm}$ to $0.20\text{ mm}$), you would have to **double** your line width (to $\sim 1.60\text{ mm}$, which exceeds the flat ironing land of a standard $0.8\text{ mm}$ V6 nozzle tip) to keep the exact same cross-sectional area.
* Within practical $0.8\text{ mm}$ nozzle widths ($1.00 - 1.20\text{ mm}$), high-squish profiles land right around **$230 - 320\text{ mm/s}$** to sustain $75\text{ mm}^3/\text{s}$:

| $0.8\text{ mm}$ Extrusion Profile ($w \times h$) | Squish Ratio ($w / h$) | Cross-Section Area $A$ ($\text{mm}^2$) | Linear Speed for $75\text{ mm}^3/\text{s}$ | Accel + Decel Distance on Stock + RapidBurner ($7,000\text{ mm/s}^2$) | Accel + Decel Distance on Monolith 9mm + RapidBurner ($15,000\text{ mm/s}^2$) |
|---|---|---|---|---|
| **Ultra-Wide Thick ($1.05 \times 0.40\text{ mm}$)** | $2.6 : 1$ | $0.386\text{ mm}^2$ | **$194\text{ mm/s}$** | **$5.4\text{ mm}$** ($2.7\text{ mm}$ each way) | **$2.5\text{ mm}$** ($1.25\text{ mm}$ each way) |
| **Standard Thick ($0.85 \times 0.40\text{ mm}$)** | $2.1 : 1$ | $0.306\text{ mm}^2$ | **$245\text{ mm/s}$** | **$8.6\text{ mm}$** ($4.3\text{ mm}$ each way) | **$4.0\text{ mm}$** ($2.0\text{ mm}$ each way) |
| **High-Squish Structural ($1.15 \times 0.30\text{ mm}$)** | **$3.8 : 1$** | **$0.326\text{ mm}^2$** | **$230\text{ mm/s}$** | **$7.6\text{ mm}$** ($3.8\text{ mm}$ each way) | **$3.5\text{ mm}$** ($1.76\text{ mm}$ each way) |
| **High-Squish Fine Z ($1.10 \times 0.24\text{ mm}$)** | **$4.6 : 1$** | **$0.252\text{ mm}^2$** | **$298\text{ mm/s}$** | **$12.7\text{ mm}$** ($6.3\text{ mm}$ each way) | **$5.9\text{ mm}$** ($2.96\text{ mm}$ each way) |
| **Narrow Fine Overhang ($0.82 \times 0.24\text{ mm}$)** | $3.4 : 1$ | $0.184\text{ mm}^2$ | **$408\text{ mm/s}$** | **$23.8\text{ mm}$** ($11.9\text{ mm}$ each way) | **$11.1\text{ mm}$** ($5.55\text{ mm}$ each way) |

### 6.3 The Bottom-Line Verdict for High-Squish Functional Printing

Your intuition about high-squish line widths is spot on, and look at what it does to the numbers in the table above:

1. **High-Squish Widths ($1.05 - 1.20\text{ mm}$) Pull Your Speed Target Back Down to $195 - 300\text{ mm/s}$:**
   When you print a $0.30\text{ mm}$ layer with a $1.15\text{ mm}$ high-squish width (a $3.8:1$ width-to-height ratio, which is the gold standard for forcing viscous PET-CF beads together to maximize Z-layer strength), your cross-sectional area ($0.326\text{ mm}^2$) is actually **larger** than a standard $0.85 \times 0.40\text{ mm}$ bead ($0.306\text{ mm}^2$)! That means you hit your full **$75\text{ mm}^3/\text{s}$** flow limit at just **$230\text{ mm/s}$**.
2. **At $230 - 300\text{ mm/s}$, Stock Gantry + RapidBurner ($7,000\text{ mm/s}^2$) Already Does 90% of the Job:**
   To accelerate from $0$ to $230\text{ mm/s}$ at $7,000\text{ mm/s}^2$ takes only **$3.8\text{ mm}$** of travel ($7.6\text{ mm}$ total for full accel + decel). Even at a thinner $1.10 \times 0.24\text{ mm}$ profile ($298\text{ mm/s}$), it only takes **$6.3\text{ mm}$** to reach peak speed. On functional brackets, mounts, and enclosures, almost every perimeter and infill line is longer than $8 - 12\text{ mm}$—meaning **your current Stock Gantry + RapidBurner is already saturating your $75\text{ mm}^3/\text{s}$ hotend on high-squish profiles.**
3. **So Why Would You Still Build the Monolith Gantry?**
   Once you factor in both the **lightweight RapidBurner** and **wide $1.1\text{ mm}+$ high-squish extrusions**, the Monolith Gantry is **not** needed to unlock your $75\text{ mm}^3/\text{s}$ flow rate. You should only build the Monolith 2WD 9mm Gantry if:
   * You want to eliminate the **mechanical maintenance headaches** of the stock SV08 gantry (cantilevered single-shear idler bolts tilting over time, belt-tooth rubbing, and gantry de-racking).
   * You frequently print with a **$0.4\text{ mm}$ nozzle** at thin $0.16 - 0.20\text{ mm}$ layers where reaching high flow requires $500 - 800\text{ mm/s}$ speeds.
   * You want crisper $90^\circ$ corners at $75\text{ mm}^3/\text{s}$ by cutting the corner deceleration/acceleration window in half (reducing pressure-advance ooze from the long Rapido X + CHT melt zone).