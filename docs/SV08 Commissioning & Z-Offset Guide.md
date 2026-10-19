# SV08 Commissioning & Z-Offset Guide: Mainline Klipper & RapidBurner Edition

> **Master Reference Notice:**  
> This guide has been updated for the **Sovol SV08 Mainline Klipper + RapidBurner v8 + Cartographer V4 + Armored Turtle AT_Brush** conversion. For the complete hardware wiring, MCU flashing, and cold check instructions, see:  
> [`docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md`](./sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md).

---

## 1. The Smart Filament System & Material Presets

The printer maintains persistent filament profiles across reboots via `config/saved_variables.cfg` and `config/smart_filament.cfg`.

### Material Presets & Temperature Lookups:
| Material | Load Temp (°C) | Print Temp (°C) | Cold Pull Temp (°C) |
| :--- | :--- | :--- | :--- |
| **PLA** | 210 | 210 | 90 |
| **PETG** | 240 | 240 | 130 |
| **ABS / ASA** | 260 | 260 | 150 |
| **Fiberon™ PET-CF** | 285 | 285 | 130 |
| **Fiberon™ PA612-CF** | 290 | 290 | 140 |
| **TPU** | 220 | 220 | 100 |
| **PC** | 280 | 280 | 150 |

### How to Use the Smart Macros:
* **Set Filament Profile:** In the console or KlipperScreen:
  ```gcode
  SET_FILAMENT_PROFILE MATERIAL=PET-CF TEMP=285
  ```
  The printer records the active material and target temperature in persistent memory.
* **Load / Unload Filament:** Simply run `LOAD_FILAMENT` or `UNLOAD_FILAMENT`. The printer automatically heats to the active material temperature.
* **Slicer Integration:** When printing from OrcaSlicer, `START_PRINT` automatically updates the active material profile from slicer metadata.

---

## 2. Machine Start G-Code (OrcaSlicer)

In the modernized Mainline Klipper architecture, `START_PRINT` executes as a **single, linear, synchronous sequence**. All operations—bed heating, sensorless homing, touch-prep nozzle scrubbing, Cartographer Touch Z-homing, Quad Gantry Leveling, adaptive bed meshing, final hotend heating at the brush, post-heat wiping, and adaptive line purging—are handled internally by the macro.

### Machine Start G-code (MANDATORY):
Replace your OrcaSlicer **Machine start G-code** entirely with this single line:

```gcode
START_PRINT EXTRUDER=[nozzle_temperature_initial_layer] BED=[bed_temperature_initial_layer_single] MATERIAL=[filament_type]
```

### Machine End G-code:
```gcode
END_PRINT
```

> **Warning:** Do NOT place manual `M109`, `M190`, `G28`, `CLEAN_NOZZLE`, or prime lines in your slicer start g-code. Redundant commands will cause duplicate heating cycles and interfere with Cartographer Touch calibration.

---

## 3. Dynamic Z-Offset & Cartographer Touch Calibration

With **Cartographer V4 Touch Mode**, manual baby-stepping and static slicer Z-offsets are **obsolete**:

* **How it Works:** During `START_PRINT`, the nozzle is cleaned across the `AT_Brush` pad at $150^\circ\text{C}$ (`MODE=touch_prep`) and physically taps the center of the bed to establish absolute zero ($Z=0.000$) dynamically for every print.
* **Slicer Z-Offset:** Must be set to **0.00 mm** in OrcaSlicer.
* **One-Time Calibration (`CARTOGRAPHER_TOUCH_CALIBRATE`):**  
  If first-layer squish needs re-zeroing:
  1. Ensure nozzle is clean and cold ($\le 150^\circ\text{C}$).
  2. Heat bed to $65^\circ\text{C}$.
  3. Execute in Klipper console:
     ```gcode
     CARTOGRAPHER_TOUCH_CALIBRATE
     SAVE_CONFIG
     ```

---

## 4. Hardware Maintenance & Safety Guardrails

* **Stock Z-Datum Removal:** The stock rear-right mechanical Z-datum pressure switch (pin `PE12`) and bed wiper must be completely removed from the printer. Cartographer Touch replaces this switch.
* **Armored Turtle `AT_Brush` Clearance:** The silicone wiper is mounted on the flying gantry rear extrusion at $Y=358\text{ mm}$. During wiping, toolhead travel is capped at **$X \le 348.0\text{ mm}$** to guarantee clearance from the right-side Mad Mechatronic monolith joint cover.
* **High-Flow Ooze Control:** The two-stage scrub routine heats to 75% of print temperature, cleans the nozzle while running dual 4010 blowers at 100% down to $\le 150^\circ\text{C}$, performs bare-metal wipes, and leaves the nozzle ready for touch probing without molten ooze.
* **3kg Spool Drag Prevention:** High-flow extrusion at $75\text{ mm}^3/\text{s}$ draws filament rapidly. Ensure the 3kg spool turns freely on low-friction bearings to avoid triggering the BTT SFS v2.0 filament motion sensor.