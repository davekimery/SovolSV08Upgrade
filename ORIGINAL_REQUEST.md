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



## Follow-up — 2026-10-18T21:05:03Z

Consolidate the `Rapidburner` and `SovolSV08Upgrade` repositories into `/Users/davekimery/Code/SovolSV08Upgrade` and migrate the Sovol SV08 Klipper firmware configuration, macro suite, and engineering documentation from the stock Sovol Klipper fork to **Mainline Klipper**. Align all configurations, macros, and verification test suites with the upgraded hardware: **RapidBurner v8 toolhead** (120W Phaetus Rapido X PT1000, Mellow Orbiter 2.5 with LDO-36STH20-1004AHG, 0.8mm Bondtech BiMetallic CHT nozzle, BTT EBB36 CAN Gen2 via BTT U2C V2.1, 3-LED Stealthburner RGBW), **Cartographer V4** eddy-current probe (Survey/Touch mode), **Mad Mechatronic 2-piece CoreXY gantry rebuild** with **`klipper_tmc_autotune`**, the **Armored Turtle (`AT_Brush`) rear-right gantry-mounted silicone nozzle brush**, and the **BTT HDMI5 V1.2** KlipperScreen touchscreen display (including HDMI audio chime support).

Working directory: `/Users/davekimery/Code/SovolSV08Upgrade`
Integrity mode: development

## Verification Resources

- Existing automated verification harness: `/Users/davekimery/Code/SovolSV08Upgrade/verify_config.py` and `/Users/davekimery/Code/SovolSV08Upgrade/test_filament_logic.py`
- Source hardware & engineering specs:
  - `/Users/davekimery/Code/Rapidburner/Docs/sovol_sv08_rapido_x_ebb36_can_guide.md`
  - `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md`
  - `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_2wd_9mm_monolith_gantry_tmc_autotune_build_guide.md`
  - `/Users/davekimery/Code/SovolSV08Upgrade/ORIGINAL_REQUEST.md`
- Pristine baseline backup (must never be modified): `/Users/davekimery/Code/SovolSV08Upgrade/originals/config/`

## Requirements

### R1. Repository Consolidation & Multi-Agent Git Branch Workflow
- Work on the active isolated git branch `agent/mainline-rapidburner-sync` in `/Users/davekimery/Code/SovolSV08Upgrade` (which has already been branched from `agent/resume-first-layer`). Do NOT switch to or modify `main` during subagent execution.
- Consolidate all files from `/Users/davekimery/Code/Rapidburner` (`Docs/sovol_sv08_rapido_x_ebb36_can_guide.md`, `3D Files/`, and `Orca/`) into `/Users/davekimery/Code/SovolSV08Upgrade` (`docs/`, `3d_files/rapidburner/`, and `orca/`).
- Keep `/Users/davekimery/Code/SovolSV08Upgrade/originals/config/` 100% byte-identical to its SHA-256 baseline.

### R2. Mainline Klipper Hardware & Cartographer V4 Migration (`config/printer.cfg` & `config/moonraker.conf`)
- Remove stock Sovol fork proprietary sections and deprecations from `config/printer.cfg`:
  - Remove `[mcu extra_mcu]`, stock inductive `[probe]`, `[probe_pressure]` (`^!PE12`), and `[z_offset_calibration]`.
  - Replace deprecated `max_accel_to_decel: 10000` in `[printer]` with `minimum_cruise_ratio: 0.5`.
- Add Dual-CAN toolhead & probe MCU definitions (connected via **BTT U2C V2.1**):
  - `[mcu can0]` (BTT EBB36 CAN Gen2 in CAN mode) and `[mcu scanner]` (Cartographer V4 CAN mode) with temperature sensors `[temperature_sensor Toolhead_MCU]` and `[temperature_sensor Cartographer_MCU]`.
- Update `[extruder]` and `[tmc2209 extruder]` on `can0` for the **Mellow Orbiter 2.5 + 120W Phaetus Rapido X + 0.8mm CHT nozzle**:
  - `step_pin: can0:PD0`, `dir_pin: !can0:PD1`, `enable_pin: !can0:PD2`, `rotation_distance: 4.637`, `nozzle_diameter: 0.800`, `heater_pin: can0:PB13`, `max_power: 0.95`, `sensor_type: PT1000`, `sensor_pin: can0:PA3`, `pullup_resistor: 2200`, `min_temp: 10`, `max_temp: 360`, `min_extrude_temp: 170`, `max_extrude_cross_section: 50.0`, `max_extrude_only_distance: 500.0`, `max_extrude_only_velocity: 120.0`.
  - `[tmc2209 extruder]`: `uart_pin: can0:PA15`, `interpolate: false`, `run_current: 0.700`, `sense_resistor: 0.110`, `stealthchop_threshold: 0`.
- Configure **Cartographer V4 (`[scanner]`)**, `[bed_mesh]`, `[quad_gantry_level]`, and `[stepper_z]`:
  - `[scanner]`: `mcu: scanner`, `x_offset: 0.0`, `y_offset: 27.8`, `backlash_comp: 0.005`, `sensor: cartographer`, `sensor_alt: carto`, `mesh_runs: 2`, `mode: touch`, `scanner_touch_max_temp: 150`.
  - `[stepper_z]`: `endstop_pin: probe:z_virtual_endstop`, `homing_retract_dist: 0` (mandatory for Cartographer), `position_max: 338.0`, `position_min: -5.0`.
  - `[bed_mesh]`: `zero_reference_position: 175, 175`, `speed: 350`, `horizontal_move_z: 3`, `mesh_min: 25, 25`, `mesh_max: 325, 315`, `probe_count: 25, 25`, `algorithm: bicubic`.
  - `[quad_gantry_level]`: `points` updated for the `(0, +27.8)` rear Cartographer mount (`50,25`, `50,275`, `300,275`, `300,25`), `speed: 350`, `horizontal_move_z: 5`, `retries: 5`, `retry_tolerance: 0.0075`, `max_adjust: 10`.
- Configure **Dual Accelerometers** for Input Shaper:
  - `[adxl345]` on `scanner:PA3` (`spi_bus: spi1`) and `[lis2dw]` on `can0:PB12` (`spi_software_sclk_pin: can0:PB10`, `spi_software_mosi_pin: can0:PB11`, `spi_software_miso_pin: can0:PB2`), with `[resonance_tester]` using `accel_chip: adxl345` at `175, 175, 20` (`min_freq: 5`, `max_freq: 133`).
- Add Moonraker `[update_manager]` blocks in `config/moonraker.conf` for `klipper_tmc_autotune`, `cartographer` (`cartographer-klipper`), and `KlipperScreen`.

### R3. `klipper_tmc_autotune` & Sensorless Homing Alignment
- Add `[autotune_tmc]` blocks in `config/printer.cfg` for all 7 steppers:
  - `stepper_x` and `stepper_y`: `motor: shengyang-42bygh2904-a-24nq1`, `tuning_goal: performance`, `sg4_thrs: 75` (with comments documenting drop-in switch to `ldo-42sth48-2504ah` / `2504ac`).
  - `stepper_z`, `stepper_z1`, `stepper_z2`, `stepper_z3`: `motor: shengyang-42bygh1603-a-20dnt`, `tuning_goal: silent`.
  - `extruder`: `motor: ldo-36sth20-1004ahg`, `tuning_goal: performance`.
- Update `[stepper_x]` and `[stepper_y]` `homing_speed: 55` (must exceed `rotation_distance: 40` for StallGuard4 back-EMF with `klipper_tmc_autotune`).
- Add a convenience macro `TUNE_SENSORLESS_HOMING [AXIS=X|Y] [SG4_THRS=<val>]` wrapping `AUTOTUNE_TMC` for live StallGuard4 tuning.

### R4. Rear-Right Z-Datum Removal & Armored Turtle `AT_Brush` Two-Stage Smart Scrub
- Implement a dedicated, configurable `[_BRUSH_VARS]` variable macro (`variable_brush_x_start: 315`, `variable_brush_x_end: 348`, `variable_brush_y: 358`, `variable_brush_y_depth: 3`, `variable_brush_strokes: 6`, `variable_brush_speed: 18000`, `variable_touch_max_temp: 150`) and an interactive `CALIBRATE_BRUSH_POS` helper macro that reports or saves current toolhead XY coordinates for the brush.
- Upgrade `CLEAN_NOZZLE` (and alias `AFC_BRUSH`) for the **gantry-mounted** Armored Turtle `AT_Brush` with Bambu A1-style silicone wiper pad:
  - Because the brush is mounted on the flying gantry 2020 extrusion, `CLEAN_NOZZLE` must **never** lower Z to the bed (`Z0.2` / `Z0.3` removed); it only requires X and Y to be homed (`xy` in `printer.toolhead.homed_axes`, or homes XY if not homed) and wipes at the current gantry Z plane (lifting Z slightly first only if Z is homed and $< 5\text{ mm}$).
  - Cap right-side X travel at `X348` (instead of stock `X352`) to prevent contacting the Mad Mechatronic right XY joint cover.
  - Support three operating modes via `MODE=<full|touch_prep|wipe_only>`:
    1. `MODE=touch_prep` (used before `CARTOGRAPHER_TOUCH`): Heats nozzle to dynamic 75% scrub temp (clamped `[200, 350]°C`) at the brush entrance, scrubs across the silicone pad while blasting part cooling (`M106 S255`) and cooling down to $150^\circ\text{C}$, performs final bare-metal wipes at $150^\circ\text{C}$, and turns off the fan (`M107`) leaving the nozzle at $\le 150^\circ\text{C}$ ready for Cartographer Touch.
    2. `MODE=wipe_only` (used after final heating in `START_PRINT`): Immediately performs fast multi-axis XY wipes across the silicone pad at current temperature without changing heater targets.
    3. `MODE=full` (default for manual calls): Performs dynamic 75% hot scrub, cools to $150^\circ\text{C}$ with final wipes, and turns off heater (`M104 S0`) if idle.

### R5. Macro Modernization Suite & BTT HDMI5 V1.2 Display/Audio Integration (`config/Macro.cfg`, `config/smart_filament.cfg`, `config/plr.cfg`, `config/KlipperScreen.conf`, `config/lcd_12864.cfg`)
- **BTT HDMI5 V1.2 (`config/KlipperScreen.conf`), HDMI Audio Chimes & Modular Stock 12864 Display (`config/lcd_12864.cfg`):**
  - Create a complete `config/KlipperScreen.conf` configured for the **BTT HDMI5 V1.2** touchscreen with preheat presets (`PLA`, `PETG`, `ABS`, `PET-CF`, `PA612-CF`, `PC`, `TPU`) and custom menu entries for the Smart Filament suite (`LOAD_*`, `PURGE_MORE`, `LOAD_DONE`, `UNLOAD_FILAMENT`, `COLD_PULL`, `DRY_FILAMENT`, `STOP_DRYER`), `CLEAN_NOZZLE` (`AT_Brush`), `CARTOGRAPHER_TOUCH`, and `RESUME_FIRST_LAYER`.
  - Upgrade `[gcode_macro BEEP]` with dual-path audio output: it continues toggling `SET_PIN PIN=beeper` (`EXP1_1`) for backward/test compatibility AND triggers `[gcode_shell_command hdmi_beep]` (ALSA HDMI audio chime, controllable via `variable_hdmi_audio_beep: True` in `_global_var`) so removing the stock 12864 screen still routes audible chimes directly over HDMI to the BTT HDMI5 V1.2 speaker/audio output.
  - Extract the stock 12864 `[display]` and `[neopixel Screen_Colour]` sections into `config/lcd_12864.cfg` (included in `printer.cfg` so all existing 12864 menu tests pass, and easily disabled with a single comment when removing the physical 12864 screen).
- **Synchronous `START_PRINT` + Adaptive `LINE_PURGE`:**
  - Replace Sovol's recursive `_print_start_wait` delayed_gcode loop with a clean, linear, synchronous `START_PRINT` sequence (`G28` $\rightarrow$ `CLEAN_NOZZLE MODE=touch_prep` $\rightarrow$ `QUAD_GANTRY_LEVEL` $\rightarrow$ `BED_MESH_CALIBRATE ADAPTIVE=1` $\rightarrow$ `CARTOGRAPHER_TOUCH` at $\le 150^\circ\text{C}$ $\rightarrow$ `M109` at brush $\rightarrow$ `CLEAN_NOZZLE MODE=wipe_only` $\rightarrow$ `LINE_PURGE`).
- **Native `[fan]` & Stealthburner 3-LED RGBW Status Integration:**
  - Replace Sovol's `[fan_generic fan0]` and `[fan_generic fan1]` with native `[fan]` (`pin: can0:PA0`).
  - Update `M106`, `M107`, `PAUSE`, `RESUME`, `RESUME_FIRST_LAYER`, and `_RECOVERY_LAYER_WATCHDOG` to read/control `printer.fan.speed` (via `M106_BASE` / `M107_BASE`) for `P0`/default part cooling while preserving `SET_FAN_SPEED FAN=fan3` for `M106 P3` chamber exhaust.
  - Define Stealthburner 3-LED RGBW status macros (`STATUS_OFF`, `STATUS_READY`, `STATUS_BUSY`, `STATUS_HEATING`, `STATUS_HOMING`, `STATUS_CLEANING`, `STATUS_LEVELING`, `STATUS_MESHING`, `STATUS_CALIBRATING_Z`, `STATUS_PRINTING`) and trigger them across print, homing, leveling, scrubbing, loading, and drying flows.
- **Input Shaper & Resonance Calibration Macros:**
  - Add `SHAPER_CALIBRATE_XY` and `MEASURE_GANTRY_RESONANCE` macros supporting both the primary Cartographer `adxl345` and secondary EBB36 `lis2dw`.
- **Orbiter 2.5 + Rapido X Filament Tuning & Safe PLR Toggle:**
  - Update `config/smart_filament.cfg` for the Rapido X + Orbiter 2.5 ($360^\circ\text{C}$ hardware max, $170^\circ\text{C}$ min extrude temp, updated 90mm gear-exit retract distance for the 79.2mm Rapido X melt path).
  - In `config/plr.cfg`, guard shell commands behind a configurable `variable_plr_enabled: False` flag on `_global_var` so missing `/home/sovol/plr.sh` scripts on Mainline Klipper never throw errors.

### R6. Comprehensive Master Flashing (macOS), Hardware & Commissioning Guide (`docs/`)
- Create a unified master guide `docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md` (and update `docs/SV08 Commissioning & Z-Offset Guide.md` and `docs/sovol_sv08_rapido_x_ebb36_can_guide.md`) covering all manual physical and flashing steps:
  1. **macOS Host eMMC Flashing to Mainline Klipper:** Step-by-step instructions for flashing the SV08 eMMC module (or microSD) directly on a **Mac** using **BalenaEtcher** (no Windows PC needed), configuring Wi-Fi prior to first boot, and SSHing in from macOS Terminal.
  2. **Flashing Every MCU Board (Mainboard STM32F103, BTT U2C V2.1, BTT EBB36 Gen2 STM32G0B1, and Cartographer V4):** Exact `make menuconfig`, Katapult, `dfu-util`, and `canbus_query.py` commands executed over SSH on the SV08 host (or via `brew install dfu-util` on macOS).
  3. **BTT U2C V2.1 vs. EBB36 Gen2 Companion Breakout Board:** Clear explanation and wiring diagram showing why the **BTT U2C V2.1** is used in CAN mode (1 Mbps differential CAN bus daisy-chaining EBB36 Gen2 + Cartographer V4 with full EMI immunity against the 5.0A/120W Rapido X heater) and why the EBB36 Gen2's passive USB companion board is left unused.
  4. **BTT HDMI5 V1.2 Installation, HDMI Audio Configuration & Stock 12864 Screen Removal:** How to physically remove the stock 12864 screen to mount the BTT HDMI5 V1.2, how the dual-path `BEEP` macro routes audio over HDMI (`hdmi_beep`) in addition to `EXP1_1`, and how to install KlipperScreen via KIAUH.
  5. **Stock Rear-Right Z-Datum Pad (`PE12`) Removal & Armored Turtle `AT_Brush` Calibration:** How to unbolt the stock rear-right bed wiper/pressure switch so it never collides with the gantry-mounted `AT_Brush` at $Z=0$, and how to run `CALIBRATE_BRUSH_POS` to set `[_BRUSH_VARS]`.
  6. **`klipper_tmc_autotune`, Sensorless Homing (`SG4_THRS`), Cartographer Touch & OrcaSlicer Setup:** Complete post-flash commissioning sequence.

### R7. Guardrails, Safety & Verification Suite Updates
- Strictly obey all workspace security rules: never touch files outside `/Users/davekimery/Code/SovolSV08Upgrade` and `/Users/davekimery/Code/Rapidburner`, never run destructive commands, and halt/summarize if any bug-fix loop exceeds 5 attempts.
- Update `verify_config.py` and `test_filament_logic.py` to programmatically validate all new sections, `KlipperScreen.conf`, `lcd_12864.cfg`, macros, Jinja2 templates, temperature limits, fan logic, brush routines, and `originals/config/` SHA-256 immutability.

## Acceptance Criteria

### Repository & Git Hygiene
- [ ] `originals/config/` passes 100% SHA-256 byte-identity verification.
- [ ] `Rapidburner` docs, STLs, and OrcaSlicer files are consolidated into `/Users/davekimery/Code/SovolSV08Upgrade`.
- [ ] Work is cleanly committed on `agent/mainline-rapidburner-sync` ready for final merge to `main`.

### Mainline Klipper, Cartographer V4, `klipper_tmc_autotune` & BTT HDMI5 V1.2
- [ ] Stock Sovol proprietary sections (`[mcu extra_mcu]`, `[probe]`, `[probe_pressure]`, `[z_offset_calibration]`, `max_accel_to_decel`, `fan_generic fan0`, `fan_generic fan1`) are completely removed from `config/printer.cfg`.
- [ ] `[mcu can0]`, `[mcu scanner]`, `[scanner]` (Cartographer V4 with `y_offset: 27.8`, `mode: touch`), `[extruder]` (Orbiter 2.5 `rotation_distance: 4.637`, Rapido X PT1000 `max_temp: 360`, `nozzle_diameter: 0.800`), `[fan]`, `[heater_fan hotend_fan]`, `[neopixel toolhead_leds]`, `[adxl345]`, and `[lis2dw]` are properly configured in `config/printer.cfg`.
- [ ] `[autotune_tmc]` is configured for `stepper_x`, `stepper_y`, `stepper_z`, `stepper_z1`, `stepper_z2`, `stepper_z3`, and `extruder`, with X/Y `homing_speed: 55` and Moonraker update blocks in `config/moonraker.conf`.
- [ ] `config/KlipperScreen.conf` (for the BTT HDMI5 V1.2), HDMI audio support in `BEEP` (`hdmi_beep`), and modular `config/lcd_12864.cfg` are present and validated.

### Armored Turtle `AT_Brush`, Modernized Macros & Mac Flashing Documentation
- [ ] `CLEAN_NOZZLE` (and `AFC_BRUSH` alias) uses `[_BRUSH_VARS]` (`X <= 348`), operates at gantry height without lowering Z to `Z0.2`/`Z0.3`, and supports `MODE=touch_prep`, `MODE=wipe_only`, and `MODE=full`.
- [ ] `START_PRINT` executes synchronously (no `_print_start_wait` recursion) with the two-stage `AT_Brush` smart scrub, `QUAD_GANTRY_LEVEL`, `BED_MESH_CALIBRATE ADAPTIVE=1`, `CARTOGRAPHER_TOUCH` at $\le 150^\circ\text{C}$, final heating, post-heat wipe, and `LINE_PURGE`.
- [ ] `M106`, `M107`, `PAUSE`, `RESUME`, and `RESUME_FIRST_LAYER` use native `[fan]` (`printer.fan.speed` / `M106_BASE`) while preserving `fan3` exhaust control and recovery-layer fan interception.
- [ ] `docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md` thoroughly documents macOS eMMC flashing, flashing the SV08 mainboard / BTT U2C V2.1 / BTT EBB36 Gen2 / Cartographer V4, BTT U2C V2.1 vs. EBB36 Gen2 adapter selection, BTT HDMI5 V1.2 setup + HDMI audio & stock 12864 removal, and removing the stock rear-right Z-datum pad + calibrating the `AT_Brush`.

### Automated Verification
- [ ] `python3 verify_config.py` exits with code 0 and 0 errors.
- [ ] `python3 test_filament_logic.py` exits with code 0 and 100% passing unit tests.


## Follow-up — 2026-10-19T16:20:53Z

This is a single self-contained fix; keep it small and focused. Update `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md` (and cross-reference in `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_rapido_x_ebb36_can_guide.md` and `/Users/davekimery/Code/SovolSV08Upgrade/verify_config.py`) to document **Method A** for compensating the CoreXY belt geometry when pairing **Mad Mechatronic's Sovol SV08 CoreXY Fix (`#1126481`)** with **Francois Rainville's SV08 Minimalistic Dragon Burner X-Carriage (`#1049547` / `xcarriage-sv08_dragonburner_carriage.stl`)**, including the complete bench caliper measurement, OpenSCAD (`.scad`) parameter editing and STL export workflow on macOS, and printing with calibrated post-anneal Fiberon PET-CF17 shrinkage settings.

Working directory: `/Users/davekimery/Code/SovolSV08Upgrade`
Integrity mode: development

## Verification Resources

- Automated verification suites: `/Users/davekimery/Code/SovolSV08Upgrade/verify_config.py` and `/Users/davekimery/Code/SovolSV08Upgrade/test_filament_logic.py`
- Target guides:
  - `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md`
  - `/Users/davekimery/Code/SovolSV08Upgrade/docs/sovol_sv08_rapido_x_ebb36_can_guide.md`
- Pristine baseline backup (must never be modified): `/Users/davekimery/Code/SovolSV08Upgrade/originals/config/`

## Requirements

### R1. Update `docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md` (and Cross-Reference in `docs/sovol_sv08_rapido_x_ebb36_can_guide.md`) for Method A
- In Section 2.A of `docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md`, add a comprehensive subsection detailing **Method A: Customizing the Mad Mechatronic `.scad` Offsets for the SV08 Minimalistic Dragon Burner X-Carriage (`xcarriage-sv08_dragonburner_carriage.stl`)**:
  1. **Geometric Explanation:** Explain why the default Mad Mechatronic `.scad` Y-offsets (`ofsRearLeftPulley = [0.2, -1.2]`, `ofsRearRightPulley = [-0.3, -1.55]`, `ofsFrontLeftPulley = [2.0, -2.9]`, `ofsFrontRightPulley = [2.0, -3.1]`) were designed around the stock Sovol metal X-carriage plate (which holds the belts $\Delta Y_{\text{stock}} \approx 1.4\text{–}1.6\text{ mm}$ forward of the MGN12H face), whereas `xcarriage-sv08_dragonburner_carriage.stl` ($33.00 \times 12.00 \times 32.365\text{ mm}$) pinches the smooth backing of both the Upper belt ($Z = +5.0\text{ mm}$) and Lower belt ($Z = -5.0\text{ mm}$) directly against the steel MGN12H block face at $Y = 12.00\text{ mm}$ ($0.00\text{ mm}$ backing offset, GT2 teeth at $Y = 10.80\text{–}11.60\text{ mm}$). Explain why combining both unadjusted would over-correct in $Y$, while using stock XY joints would leave the $+2.0\text{ mm}$ Y-rail belt error and the $1.6\text{ mm}$ Upper-vs-Lower tier stagger uncorrected.
  2. **60-Second Bench Caliper Measurement (No Gantry Reassembly Required):** Step-by-step instructions to measure $\Delta Y_{\text{stock}}$ (`d_stock`, typically $1.4\text{–}1.6\text{ mm}$) on the removed stock Sovol X-carriage plate on the workbench (from its flat rear MGN12H mating face to the back of the belt in the stock clip).
  3. **macOS OpenSCAD Editing & STL Export Workflow:**
     - Installing OpenSCAD on macOS (`brew install --cask openscad` or `openscad.org`) and opening Mad Mechatronic's `.scad` file from Printables `#1126481`.
     - Updating the 4 pulley offset vectors by adding `+ d_stock` to each Y-offset while preserving the X-offsets and the $1.6\text{ mm}$ front-to-rear tier differential:
       ```openscad
       d_stock = 1.4; // Replace with your caliper measurement (mm) from stock plate MGN12H face to belt back
       ofsRearLeftPulley   = [ 0.2, -1.20 + d_stock ]; // -> [ 0.2,  0.20]
       ofsRearRightPulley  = [-0.3, -1.55 + d_stock ]; // -> [-0.3, -0.15]
       ofsFrontLeftPulley  = [ 2.0, -2.90 + d_stock ]; // -> [ 2.0, -1.50]
       ofsFrontRightPulley = [ 2.0, -3.10 + d_stock ]; // -> [ 2.0, -1.70]
       ```
     - Mention the optional `topThickness` adjustment ($-5\text{ mm}$) in the `.scad` file if reusing stock $\text{M4}\times 35\text{ mm}$ bolts instead of $\text{M4}\times 40\text{ mm}$ bolts.
     - Step-by-step instructions to render (`F6` / `Design -> Render`) and export (`F7` / `File -> Export -> Export as STL...`) each of the parts (`Left_Lower_Carriage.stl`, `Right_Lower_Carriage.stl`, `Left_Upper_Cover.stl`, `Right_Upper_Cover.stl`, and `Pulley_Spacers.stl`).
     - Connecting the exported `.stl` files directly into the OrcaSlicer `0.6 mm` nozzle + **calibrated post-anneal Fiberon PET-CF17 shrinkage compensation** (`99.50%–99.70%` XY shrinkage from the 100 mm calibration bar, pre-anneal M4 heat-set insert installation, two-stage $80^\circ\text{C} \rightarrow 100^\circ\text{C}$ annealing, and post-anneal $5.0\text{ mm}$ coaxial hand-reaming).
- Add a concise cross-reference callout in `docs/sovol_sv08_rapido_x_ebb36_can_guide.md` (under Section 3.4 "SV08 Gantry Carriage Interface" / Section 4 Step 2) pointing to Method A in `docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md`.

### R2. Guardrails & Automated Verification (`verify_config.py` & `test_filament_logic.py`)
- Work on the isolated git branch `agent/xy-joint-scad-method-a` in `/Users/davekimery/Code/SovolSV08Upgrade` (do NOT switch to `main`).
- Use native file editing tools (`view_file`, `replace_file_content`, `write_to_file`) for all file edits; restrict `run_command` to `git` and running `python3 verify_config.py` and `python3 test_filament_logic.py`.
- Expand `verify_config.py` to assert that `docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md` contains the Method A OpenSCAD workflow (`ofsRearLeftPulley`, `ofsFrontLeftPulley`, `d_stock`, `xcarriage-sv08_dragonburner_carriage.stl`, OpenSCAD `F6`/`F7` export, and PET-CF17 shrinkage calibration).
- Keep `originals/config/` 100% byte-identical.

## Acceptance Criteria

### Documentation & Verification
- [ ] `docs/sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md` thoroughly documents Method A (bench caliper measurement of `d_stock`, OpenSCAD `.scad` offset math for `xcarriage-sv08_dragonburner_carriage.stl`, rendering/exporting `.stl` files, and printing with calibrated annealed PET-CF17 shrinkage settings).
- [ ] `docs/sovol_sv08_rapido_x_ebb36_can_guide.md` includes a cross-reference to Method A for the Minimalistic Dragon Burner X-Carriage belt plane.
- [ ] `originals/config/` passes 100% SHA-256 byte-identity check.
- [ ] `python3 verify_config.py` exits with code 0 and 0 errors.
- [ ] `python3 test_filament_logic.py` exits with code 0 and 100% passing unit tests.
