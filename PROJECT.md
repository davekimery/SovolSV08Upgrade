# Project: Sovol SV08 Mainline Klipper Migration & Rapidburner Consolidation

## Architecture
- **Host System**: Sovol SV08 Mainboard host (or eMMC running Mainline Debian/Armbian Klipper) + macOS flashing workstation.
- **CAN Bus Topology**:
  - Host USB $\rightarrow$ **BigTreeTech U2C V2.1** (USB-to-CAN bridge running CandleLight firmware at 1 Mbps with 120Ω onboard termination).
  - High-speed differential CAN bus daisy-chain:
    1. **BTT EBB36 CAN Gen2** (`can0`, STM32G0B1) controlling Orbiter 2.5 extruder, 120W Phaetus Rapido X PT1000 hotend, dual 4010 part cooling blowers (native `[fan]`), 3010 heatsink fan, LIS2DW accelerometer, and 3-LED Stealthburner RGBW neopixels.
    2. **Cartographer V4 CAN** (`scanner`, STM32F042 / RP2040) eddy-current probe mounted at $(X=0.0, Y=+27.8\text{ mm})$, providing high-speed bed scanning, Cartographer Touch Z-homing/calibration at $\le 150^\circ\text{C}$, and onboard ADXL345 accelerometer.
- **Motion & Kinematics**:
  - CoreXY gantry rebuilt with Mad Mechatronic 2-piece monolith joints and titanium X-beam.
  - 7 Stepper Motors driven via TMC2209 with `klipper_tmc_autotune`:
    - X/Y (`shengyang-42bygh2904-a-24nq1` / `ldo-42sth48-2504ah`), `rotation_distance: 40`, `homing_speed: 55`, `tuning_goal: performance`, `sg4_thrs: 75`.
    - Z0-Z3 (`shengyang-42bygh1603-a-20dnt`), `tuning_goal: silent`.
    - Extruder (`ldo-36sth20-1004ahg`), `rotation_distance: 4.637`, `run_current: 0.700`, `tuning_goal: performance`.
- **Wiping & Purge System**:
  - Armored Turtle `AT_Brush` silicone wiper mounted on the flying gantry extrusion at $(X=315..348, Y=358)$.
  - Stock rear-right bed-mounted pressure switch (`PE12`) and `[z_offset_calibration]` removed.
  - Two-stage smart scrubbing: `MODE=touch_prep` (75% hot scrub + fan cooldown to $150^\circ\text{C}$ for probe touch) and `MODE=wipe_only` (fast post-heating scrub).
- **User Interface & Displays**:
  - Primary UI: **BTT HDMI5 V1.2** 5-inch 800x480 DSI/HDMI touchscreen running KlipperScreen (`config/KlipperScreen.conf`).
  - Audio: Dual-path chimes in `BEEP` (`EXP1_1` physical buzzer + `[gcode_shell_command hdmi_beep]` over ALSA HDMI).
  - Secondary / Legacy: Stock 12864 LCD screen modularized into `config/lcd_12864.cfg` for easy removal.

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | Git Isolation | Ensure work is isolated on `agent/mainline-rapidburner-sync` | M1 | ORIGINAL_REQUEST §R1 |
| 2 | Repository Consolidation | Consolidate Docs, 3D Files, and Orca profiles from Rapidburner to SovolSV08Upgrade | M1 | ORIGINAL_REQUEST §R1 |
| 3 | Baseline Immutability | Ensure `originals/config/` is 100% byte-identical to pristine SHA-256 baseline | M1 | ORIGINAL_REQUEST §R1 |
| 4 | Proprietary Section Removal | Remove `extra_mcu`, inductive `[probe]`, `[probe_pressure]`, `[z_offset_calibration]`, `max_accel_to_decel` | M2 | ORIGINAL_REQUEST §R2 |
| 5 | Dual-CAN MCU Definitions | Add `[mcu can0]` and `[mcu scanner]` with MCU temperature sensors | M2 | ORIGINAL_REQUEST §R2 |
| 6 | Orbiter 2.5 + Rapido X Config | Configure `[extruder]` and `[tmc2209 extruder]` on `can0` for PT1000 and 0.8mm CHT | M2 | ORIGINAL_REQUEST §R2 |
| 7 | Cartographer V4 Configuration | Configure `[scanner]`, `[bed_mesh]`, `[quad_gantry_level]`, `[stepper_z]` | M2 | ORIGINAL_REQUEST §R2 |
| 8 | Dual Accelerometers | Configure `[adxl345]` on `scanner` and `[lis2dw]` on `can0` with `[resonance_tester]` | M2 | ORIGINAL_REQUEST §R2 |
| 9 | Moonraker Update Managers | Add `klipper_tmc_autotune`, `cartographer`, and `KlipperScreen` update blocks | M2 | ORIGINAL_REQUEST §R2 |
| 10 | `klipper_tmc_autotune` Steppers | Configure `[autotune_tmc]` for all 7 motors and set X/Y `homing_speed: 55` | M3 | ORIGINAL_REQUEST §R3 |
| 11 | Sensorless Homing Tuning | Add `TUNE_SENSORLESS_HOMING` convenience macro | M3 | ORIGINAL_REQUEST §R3 |
| 12 | Armored Turtle Brush Geometry | Configure `[_BRUSH_VARS]` with `X <= 348` and `CALIBRATE_BRUSH_POS` helper | M3 | ORIGINAL_REQUEST §R4 |
| 13 | Two-Stage Smart Scrub Macro | Upgrade `CLEAN_NOZZLE` and `AFC_BRUSH` alias for gantry-height wiping (3 modes) | M3 | ORIGINAL_REQUEST §R4 |
| 14 | BTT HDMI5 V1.2 KlipperScreen | Create `config/KlipperScreen.conf` with presets and custom menus | M4 | ORIGINAL_REQUEST §R5 |
| 15 | Modular Stock 12864 Display | Extract `[display]` and `[neopixel Screen_Colour]` into `config/lcd_12864.cfg` | M4 | ORIGINAL_REQUEST §R5 |
| 16 | Dual-Path Audio Chimes | Upgrade `[gcode_macro BEEP]` with `EXP1_1` and `[gcode_shell_command hdmi_beep]` | M4 | ORIGINAL_REQUEST §R5 |
| 17 | Synchronous `START_PRINT` | Linear synchronous start sequence with adaptive `LINE_PURGE` (remove `_print_start_wait`) | M4 | ORIGINAL_REQUEST §R5 |
| 18 | Native `[fan]` Part Cooling | Replace `fan0`/`fan1` with native `[fan]` and update `M106`/`M107`/pause/resume/recovery | M4 | ORIGINAL_REQUEST §R5 |
| 19 | Stealthburner RGBW Status | Define 3-LED RGBW status macros (`STATUS_*`) across all print/toolhead states | M4 | ORIGINAL_REQUEST §R5 |
| 20 | Resonance Calibration Macros | Add `SHAPER_CALIBRATE_XY` and `MEASURE_GANTRY_RESONANCE` macros | M4 | ORIGINAL_REQUEST §R5 |
| 21 | Rapido X Filament Retract Tuning | Update `config/smart_filament.cfg` for Rapido X ($360^\circ\text{C}$ max, 90mm gear-exit retract) | M4 | ORIGINAL_REQUEST §R5 |
| 22 | Safe PLR Toggle Guard | Guard shell commands behind `variable_plr_enabled: False` in `config/plr.cfg` | M4 | ORIGINAL_REQUEST §R5 |
| 23 | Comprehensive Master Flashing Guide | Author `docs/sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md` & update docs | M5 | ORIGINAL_REQUEST §R6 |
| 24 | Verification Suite Updates | Update `verify_config.py` and `test_filament_logic.py` for 100% automated pass & hash lock | M6 | ORIGINAL_REQUEST §R7 |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Repository Consolidation & Asset Migration | F1, F2, F3 | none | DONE |
| M2 | Mainline Klipper Core, Dual-CAN & Cartographer V4 | F4, F5, F6, F7, F8, F9 | M1 | DONE |
| M3 | `klipper_tmc_autotune` & Armored Turtle `AT_Brush` | F10, F11, F12, F13 | M2 | DONE |
| M4 | Macro Modernization, Native [fan], HDMI5 & Audio | F14, F15, F16, F17, F18, F19, F20, F21, F22 | M3 | DONE |
| M5 | Master Commissioning & macOS Flashing Guides | F23 | M1, M2, M3, M4 | DONE |
| M6 | Verification Suite Updates & Automated Testing | F24 | M1, M2, M3, M4, M5 | DONE |

## Interface Contracts
### `Rapidburner` $\rightarrow$ `SovolSV08Upgrade`
- `Docs/sovol_sv08_rapido_x_ebb36_can_guide.md` $\rightarrow$ `docs/sovol_sv08_rapido_x_ebb36_can_guide.md`
- `3D Files/` $\rightarrow$ `3d_files/rapidburner/`
- `Orca/` $\rightarrow$ `orca/`

### `printer.cfg` $\leftrightarrow$ `can0` (EBB36 Gen2) & `scanner` (Cartographer V4)
- Extruder: `step_pin: can0:PD0`, `dir_pin: !can0:PD1`, `enable_pin: !can0:PD2`, `heater_pin: can0:PB13`, `sensor_pin: can0:PA3` (PT1000, pullup 2200), `uart_pin: can0:PA15` (TMC2209).
- Cooling: Part fan `[fan]` on `can0:PA0`, Hotend fan `[heater_fan hotend_fan]` on `can0:PA1`.
- Probe: `[scanner]` on `mcu: scanner`, `x_offset: 0.0`, `y_offset: 27.8`, `mode: touch`, `scanner_touch_max_temp: 150`.
- Shapers: `[adxl345]` on `cs_pin: scanner:PA3` (`spi_bus: spi1`), `[lis2dw]` on `cs_pin: can0:PB12` (`spi_software_*`).
- Neopixel: `[neopixel toolhead_leds]` on `can0:PD3`, 3 LEDs (GRBW).

### `Macro.cfg` $\leftrightarrow$ `[_BRUSH_VARS]` & Motion
- Variables: `variable_brush_x_start: 315`, `variable_brush_x_end: 348`, `variable_brush_y: 358`, `variable_brush_y_depth: 3`, `variable_brush_strokes: 6`, `variable_brush_speed: 18000`, `variable_touch_max_temp: 150`.
- Clearance: Toolhead X position strictly $\le 348\text{ mm}$ during wiping.
- Z Motion: No Z moves to $Z0.2$ or $Z0.3$; wipes at current gantry height. If $Z < 5\text{ mm}$ and homed, lifts to $5\text{ mm}$.

### `Macro.cfg` $\leftrightarrow$ `BEEP` & Audio
- Dual-path: Toggles `SET_PIN PIN=beeper` (`EXP1_1`) AND invokes `[gcode_shell_command hdmi_beep]`.
- Shell command: `/usr/bin/aplay -q -D default /home/sovol/printer_data/config/sounds/chime.wav` (guarded by `variable_hdmi_audio_beep: True` on `_global_var`).

### `smart_filament.cfg` / `Macro.cfg` $\leftrightarrow$ Native `[fan]`
- Part cooling speed read via `printer.fan.speed`.
- Part cooling speed set via `M106_BASE S<val>` or `M107_BASE`.
- Chamber exhaust auxiliary fan preserved as `SET_FAN_SPEED FAN=fan3`.

## Code Layout
- `config/printer.cfg`: Main Klipper configuration (Dual-CAN MCUs, steppers, extruder, scanner, autotune_tmc, native fan, shaper chips).
- `config/moonraker.conf`: Moonraker API and update manager definitions.
- `config/Macro.cfg`: Core operational macros (`START_PRINT`, `CLEAN_NOZZLE`, `AFC_BRUSH`, `BEEP`, `TUNE_SENSORLESS_HOMING`, `STATUS_*`, shaper macros).
- `config/KlipperScreen.conf`: BTT HDMI5 V1.2 UI configuration and custom menus.
- `config/lcd_12864.cfg`: Modularized stock 12864 LCD and screen neopixel configuration.
- `config/smart_filament.cfg`: Smart filament management, load/unload, and recovery macros.
- `config/plr.cfg`: Power loss recovery with safe toggle.
- `docs/`: Engineering and commissioning guides.
- `3d_files/rapidburner/`: Consolidated 3D models and print files.
- `orca/`: Slicer project files.
- `verify_config.py` & `test_filament_logic.py`: Verification harness.
- `originals/config/`: Pristine baseline backup (read-only, SHA-256 immutable).
