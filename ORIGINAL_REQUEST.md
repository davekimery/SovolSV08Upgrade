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

## Follow-up — 2026-09-07T23:43:03Z

This is a single self-contained upgrade; keep it small and focused.
Implement an interactive BambuLab-style filament loading confirmation workflow, physical 12864 LCD menu dynamic state handling, audible beeper feedback, and a comprehensive heated bed filament drying system for a Sovol SV08 3D printer running Klipper. All configurations must be applied to `config/` (preserving `originals/config/` untouched) on the current working branch `agent/filament-system`, and thoroughly validated with automated verification scripts.

Working directory: /Users/davekimery/Code/SovolSV08Upgrade
Integrity mode: development

## Requirements

### R1. Interactive BambuLab-Style Filament Loading Flow
- Upgrade `LOAD_FILAMENT` from a monolithic fire-and-forget sequence into an interactive confirmation state machine:
  - Macro variables: `variable_is_loading: False`, `variable_loading_status: ''`, `variable_target_temp: 210`, `variable_load_material: 'PLA'`, `variable_print_temp: 210`.
  - Step 1 (Heating): Audible confirmation beep (`BEEP COUNT=1 DUR=100`), heats nozzle to load temperature, and reports status (`M117 Heating to {load_temp}C...`).
  - Step 2 (At Temperature): When target temperature is reached, sound an audible double beep (`BEEP COUNT=2 DUR=150`), disable the BTT SFS 2.0 sensor (`SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0`), and automatically extrude initial 50mm (`G1 E50 F300`) to feed filament into the melt zone.
  - Step 3 (Interactive Prompt): Set `is_loading: True`, start a 5-minute safety timeout (`UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=300`), and present user with **Purge More (+25mm)** or **Done Loading** options across both physical LCD and Mainsail web UI.
  - Implement `PURGE_MORE`: extrudes 25mm (`G1 E25 F200`), beeps, resets safety timer, and refreshes prompt.
  - Implement `LOAD_DONE`: executes 2mm anti-ooze retraction (`G1 E-2 F1800`), re-enables BTT SFS 2.0 sensor, saves persistent profile via `SET_FILAMENT_PROFILE`, cancels safety timer, closes prompts, plays a 3-beep completion chime (`BEEP COUNT=3 DUR=120`), sets `is_loading: False`, and shuts off nozzle heater (`M104 S0` if not paused, or restores print temp if paused).
  - Implement `_LOAD_SAFETY_TIMEOUT` (`delayed_gcode`): after 300s of inactivity while loading, automatically shuts off heater (`M104 S0`), resets `is_loading: False`, re-enables sensor, and sounds a warning tone.
  - Implement native Moonraker action prompts (`action:prompt_begin`, `action:prompt_button`, `action:prompt_show`, `action:prompt_end`) for web UI users.

### R2. Physical 12864 LCD Screen Dynamic Workflow
- In `config/smart_filament.cfg`, configure menu items under `[menu __main __filament __load_group]` so selecting a material executes `{menu.back(force=True)}` rather than exiting to home, returning the user to the parent `Filament` menu.
- In `[menu __main __filament]`, add dynamic menu items that appear whenever `is_loading: True`:
  - Live status indicator: Displays dynamic progress `"Heating: %d/%dC"` while heating, and `"Push Filament!"` once target temperature is reached.
  - `> Purge More (+25mm)`: Executes `PURGE_MORE` and remains in the menu.
  - `> Done Loading`: Executes `LOAD_DONE` and cleanly closes the LCD menu via `{menu.exit(force=True)}` to return to the home status screen.

### R3. Bed Filament Drying System (`DRY_FILAMENT` / `STOP_DRYER`)
- Implement `DRY_FILAMENT [MATERIAL=<preset>] [BED_TEMP=<temp>] [HOURS=<hours>] [CHAMBER_FAN=<speed>]`:
  - Safely clamps bed temperature between 40°C and 100°C (SV08 bed hardware max is 105°C).
  - Material presets:
    - **PA612-CF**: 100°C for 10 hours
    - **PET-CF**: 100°C for 10 hours
    - **PC**: 100°C for 10 hours
    - **ABS**: 80°C for 8 hours
    - **PETG**: 65°C for 6 hours
    - **TPU**: 55°C for 6 hours
    - **PLA**: 50°C for 6 hours
  - Toolhead parking: If homed, moves toolhead high to $Z=250$ and back-center ($X=175, Y=340$) so the heated bed is completely clear for filament spools and drying enclosures.
  - Nozzle & fans: Nozzle heater turned off (`M104 S0`), part cooling fan off (`M107`), optional chamber exhaust fan (`fan3`) set via `CHAMBER_FAN` parameter (default 0 or user-specified).
  - Idle timeout override: Extends Klipper's 10-minute `[idle_timeout]` to `{drying_seconds + 1800}` to prevent Klipper from shutting off the bed during the drying cycle.
  - Countdown timer: Managed via `[delayed_gcode _BED_DRYER_TIMER]`.
  - Provide convenience macros: `DRY_PA612CF`, `DRY_PETCF`, `DRY_PC`, `DRY_ABS`, `DRY_PETG`, `DRY_PLA`, `DRY_TPU`.
- Implement `STOP_DRYER`:
  - Turns off bed heater (`M140 S0`) and chamber fan (`SET_FAN_SPEED FAN=fan3 SPEED=0`).
  - Restores stock idle timeout (`SET_IDLE_TIMEOUT TIMEOUT=600`).
  - Cancels `_BED_DRYER_TIMER`.
  - Sounds 3-beep chime and reports dryer stopped.
- Add physical LCD menu `[menu __main __filament __dryer]`:
  - Live drying status item.
  - `STOP DRYER` command (enabled when drying is active).
  - One-click preset buttons: `Dry PA612-CF (100C)`, `Dry PET-CF (100C)`, `Dry PC (100C)`, `Dry ABS (80C)`, `Dry PETG (65C)`, `Dry PLA (50C)`.

### R4. Configurable Beeper Feedback
- In `config/Macro.cfg`, update `[gcode_macro BEEP]` to support `DUR=<ms>` (default 100) and `COUNT=<times>` (default 1) using a Jinja loop with pauses between beeps.

### R5. Automated Sandbox Verification
- Update `verify_config.py` and `test_filament_logic.py` to:
  - Verify all Jinja2 syntax, `menu.back(force=True)`, and `menu.exit(force=True)` expressions.
  - Verify all new macros (`PURGE_MORE`, `LOAD_DONE`, `DRY_FILAMENT`, `STOP_DRYER`, etc.) are declared and valid.
  - Test state transitions for interactive loading and safety timeouts.
  - Test bed drying temperature lookups, parameter overrides, safe clamping (<= 100°C), and idle timeout calculations.
  - Ensure `originals/config/` remains 100% byte-identical to the baseline.

## Acceptance Criteria

### Interactive Loading & Beeper Feedback
- [ ] `BEEP` supports customizable `DUR` and `COUNT`.
- [ ] Selecting a load preset beeps on start, heats nozzle, and beeps twice when at temp.
- [ ] Motion sensor `btt_sfs` is disabled during extrusion and re-enabled when loading finishes.
- [ ] Initial 50mm extrudes, then system waits for user confirmation without cooling down immediately.
- [ ] `PURGE_MORE` extrudes 25mm and keeps nozzle at temperature.
- [ ] `LOAD_DONE` retracts 2mm, saves active profile to `saved_variables.cfg`, turns off heater, and chimes 3 times.
- [ ] `_LOAD_SAFETY_TIMEOUT` automatically turns off heater after 5 minutes of inactivity.
- [ ] Mainsail action prompts (`action:prompt_*`) render interactive buttons.

### 12864 LCD Screen Integration
- [ ] Preset selection returns to `[menu __main __filament]` via `menu.back(force=True)`.
- [ ] In `[menu __main __filament]`, dynamic status shows live temperature while heating and readiness indicator when hot.
- [ ] `> Purge More (+25mm)` and `> Done Loading` are dynamically enabled during loading.
- [ ] Clicking `> Done Loading` calls `LOAD_DONE` and exits to main screen via `menu.exit(force=True)`.

### Bed Filament Dryer
- [ ] `DRY_FILAMENT MATERIAL=PA612-CF` sets bed to 100°C for 10 hours.
- [ ] `DRY_FILAMENT MATERIAL=PET-CF` sets bed to 100°C for 10 hours.
- [ ] Temperature is clamped to safe limits (min 40°C, max 100°C).
- [ ] Toolhead parks high at Z=250, X=175, Y=340 if homed.
- [ ] Klipper's 10-minute idle timeout is overridden so bed does not cut heat prematurely.
- [ ] `STOP_DRYER` shuts off bed heat, restores 600s idle timeout, and cancels timer.
- [ ] Submenu `[menu __main __filament __dryer]` allows starting presets and stopping dryer from LCD.

### Verification & Safety
- [ ] `verify_config.py` passes 100% with 0 errors.
- [ ] `test_filament_logic.py` passes all unit tests.
- [ ] `originals/config/` remains 100% byte-identical.

