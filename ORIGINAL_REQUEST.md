# Original User Request

## Initial Request — 2026-09-07T19:38:33Z

This is a single self-contained upgrade; keep it small and focused.
Implement an intelligent, Bambu-style filament management system (preset loading, persistent material memory, cutter-less tip-shaping unload, deep-cleaning cold-pull cycle, and stock 12864 LCD menu integration) for a Sovol SV08 3D printer running Klipper. The updated configuration must be created in a new clean `config/` directory preserving `originals/config/` as an untouched hardware fallback, and all macros must be rigorously verified against the official Klipper reference.

Working directory: /Users/davekimery/Code/SovolSV08Upgrade
Integrity mode: development

## Requirements

### R1. Configuration Architecture & Directory Structure
- Create an updated, clean `config/` directory based on `originals/config/`, leaving `originals/config/` completely untouched as a pristine hardware rollback backup.
- Maintain full modularity and compatibility with Klipper configuration include patterns (`printer.cfg`, `Macro.cfg`, `saved_variables.cfg`, etc.). Package custom filament logic cleanly in `config/smart_filament.cfg` and include it in `printer.cfg`.
- Fix existing syntax bugs from stock SV08 configuration (e.g., incorrect `.enable` instead of `.enabled` for `filament_motion_sensor`).

### R2. Persistent Filament State & Memory
- Use Klipper's `[save_variables]` (`saved_variables.cfg`) to track both `active_filament_type` (e.g. PLA, PETG, ABS, PET-CF, PA612-CF, TPU, PC) and `active_filament_temp`.
- Provide `SET_FILAMENT_PROFILE [MATERIAL=<name>] [TEMP=<temp>]` helper macro to update memory and report status.
- Integrate memory updating into `START_PRINT` so print jobs automatically update the printer's active filament record based on slicer temperatures.
- Dynamically calculate `CLEAN_NOZZLE` scrub temperature based on 75% of the active filament temperature (clamped to a safe minimum of 200°C).

### R3. Smart Loading & Material Preset Library
- Implement a unified `LOAD_FILAMENT` macro supporting `MATERIAL` name lookup and direct `TEMP` override:
  - PLA: Load 210°C, Print 210°C, Cold Pull 90°C
  - PETG: Load 240°C, Print 240°C, Cold Pull 130°C
  - ABS / ASA: Load 260°C, Print 260°C, Cold Pull 150°C
  - Fiberon PET-CF: Load 300°C, Print 320°C, Cold Pull 130°C
  - Fiberon PA612-CF: Load 290°C, Print 290°C, Cold Pull 140°C
  - TPU: Load 220°C, Print 220°C, Cold Pull 100°C
  - PC: Load 280°C, Print 280°C, Cold Pull 150°C
- Expose individual preset helper macros (`LOAD_PLA`, `LOAD_PETG`, `LOAD_ABS`, `LOAD_PETCF`, `LOAD_PA612CF`, `LOAD_TPU`, `LOAD_PC`) for one-click Mainsail UI and LCD menu execution.
- Temporarily disable the BTT SFS 2.0 motion sensor (`SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0`) during extrusion to avoid false motion jam triggers, restoring it upon completion.

### R4. Cutter-less Unload & Cold-Pull Sequences
- Implement fast automated `UNLOAD_FILAMENT`: heats to active filament temp, purges 20mm forward, rapidly retracts 15mm into transition zone, dwells 4 seconds to solidify the tip into a clean plug without molten strings or bulbs, then smoothly retracts 80mm out past the extruder gears, and turns off nozzle heat.
- Implement deep-cleaning `COLD_PULL` / `UNLOAD_COLD_PULL`: heats to melt temp, purges 20mm, cools down (with part cooling fan assist) to the material-specific transition temperature (90°C PLA, 130°C PETG/PET-CF, 140°C PA612-CF, 150°C ABS/PC), then firmly retracts 100mm to extract the nozzle mold and clear debris.
- Ensure the BTT SFS 2.0 sensor is disabled during unloading to prevent false runout/jam pauses while filament exits the toolhead.

### R5. Stock 12864 LCD Menu System
- Add Klipper `[menu]` definitions for the stock 12864 LCD screen under a dedicated `__main __filament` menu:
  - Current filament status item displaying active material name and temp.
  - Submenu for Load Filament with options for all supported presets (PLA, PETG, ABS, PET-CF, PA612-CF, TPU, PC).
  - One-click Unload Filament (fast tip-shaping).
  - One-click Cold Pull Unload (deep cleaning).

### R6. Automated Sandbox Verification
- Provide a Python verification test script to dry-run and parse all `.cfg` files, checking:
  - Jinja2 template syntax validity.
  - Resolution of all macro variables and save_variables references.
  - Verification of Klipper configuration structure against Klipper config reference.
  - Safe temperature bounds within Trianglelab CHCB-SV08 hotend limits (min_extrude_temp 150°C, max_temp 350°C).

## Acceptance Criteria

### Configuration Safety & Directory Isolation
- [ ] `originals/config/` remains 100% byte-identical to original state.
- [ ] New `config/` directory contains complete, working configuration files for the SV08.
- [ ] Stock typos (`.enable` instead of `.enabled` on `btt_sfs`) corrected in `config/Macro.cfg`.

### Filament Loading & Presets
- [ ] `LOAD_FILAMENT` works with `MATERIAL=<preset>` and `TEMP=<temp>`.
- [ ] Individual macros (`LOAD_PLA`, `LOAD_PETG`, `LOAD_PETCF`, `LOAD_PA612CF`, `LOAD_ABS`, `LOAD_TPU`, `LOAD_PC`) execute correct temperatures and update memory.
- [ ] BTT SFS 2.0 motion sensor is safely silenced during loading and re-enabled when extrusion finishes.

### Filament Memory & Persistence
- [ ] `active_filament_type` and `active_filament_temp` are properly saved to `saved_variables.cfg`.
- [ ] `START_PRINT` updates active filament memory from slicer initial layer nozzle temp.
- [ ] `CLEAN_NOZZLE` dynamically calculates scrub temperature from active filament temperature.

### Unload & Cold Pull
- [ ] `UNLOAD_FILAMENT` uses active filament temperature, executes purge -> rapid tip break -> dwell -> gear exit retraction, and turns off heater when done.
- [ ] `COLD_PULL` heats, purges, cools to material transition temp, firmly retracts, and shuts off heater.
- [ ] BTT SFS 2.0 sensor is disabled during unloads so printer doesn't trigger a false runout/jam state.

### LCD Interface
- [ ] LCD menu contains active status, load options for all presets, fast unload, and cold pull.

### Verification
- [ ] Automated verification script executes in sandbox and reports 0 syntax, Jinja2, or configuration errors.
