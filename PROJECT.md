# Project: Sovol SV08 Max Chamber Heater Module Integration

## Architecture
- **Host System**: Sovol SV08 Mainboard host (STM32F103) running Mainline Klipper.
- **Chamber Heating Architecture**:
  - Module: Sovol SV08 Max Chamber Heater Module (PTC heating element, recirculating dual 5015 fan duct, carbon/HEPA filtration canister, dual thermistors, dual hardware thermal fuses).
  - Power: Mains AC powered (870W–900W continuous, ~1,140W peak at 110V AC).
  - Control: Dedicated CAN node on can0 via BigTreeTech U2C V2.1 (`hot_mcu:PA0` driving zero-crossing SSR).
  - Safety Watchdog: Dual hardware thermal cutoffs (128°C thermal fuse + 105°C bi-metal thermostat in series with AC line), protective earth (PE) grounding (<0.1Ω), 14 AWG high-temp silicone AC wiring.
  - Power Management: Software interlock in `START_PRINT` preventing simultaneous full-power bed (800W) and chamber (1,140W) heating on 15A/120V household branch circuits, capping chamber heater `max_power: 0.85`.
- **Chamber Sensing & Safety**:
  - Node: Dedicated CAN bus controller `[mcu hot_mcu]` on `can0` via BTT U2C V2.1 (`canbus_uuid`).
  - Primitive: `[heater_generic chamber]` on `heater_pin: hot_mcu:PA0`, `sensor_pin: hot_mcu:PA5` with `min_temp: 0`, `max_temp: 75`, software clamp `[0, 70]°C`.
  - Core Safety Sensor: `[temperature_sensor chamber_core]` on `sensor_pin: hot_mcu:PA4` with safety limits `[0, 130]°C`.
  - Watchdog: `[verify_heater chamber]` (`check_gain_time: 120`, `heating_gain: 1`, `hysteresis: 5`, `max_error: 120`).
  - Thermistor Type: Generic 3950 (NTC 100K B3950).
- **Carbon Filtration & Air Circulation**:
  - Circulation / Filter Fan: `[fan_generic chamber_filter]` operating as a closed recirculating loop through the PTC heater and carbon filter.
  - Rear Exhaust Fan: `[fan_generic fan3]` on mainboard pin `PA2` dedicated to active chamber venting and exhaust.
  - Software Interlocks: Activating chamber heater automatically activates circulation fan; stopping circulation fan shuts off heater element.
- **Macro Control Suite**:
  - Temperature Control: `SET_CHAMBER [TARGET=<temp>] [FAN_SPEED=<speed>]`, `SET_CHAMBER_TEMPERATURE`.
  - Slicer Compatibility: `M141 [S<temp>]` (setpoint), `M191 [S<temp>]` (wait for chamber temp).
  - Filtration Control: `START_CHAMBER_FILTER [SPEED=<0.0-1.0>]`, `STOP_CHAMBER_FILTER`.
  - Post-Print VOC Scrubbing: `SCRUB_CHAMBER [DURATION=<mins>] [SPEED=<speed>]` with `[delayed_gcode _SCRUB_CHAMBER_TIMER]`.
  - Lifecycle Integration: Integrated into `START_PRINT` (preheat soak) and `END_PRINT` (10-minute post-print VOC scrub for ABS/ASA/PC/Nylon).
- **Enclosure Thermal Dynamics**:
  - Enclosure: Full 1/8" (3.175mm) acrylic panels ($550\times 550\times 620\text{ mm}$, $1.67\text{ m}^2$ surface, $UA_{eff} \approx 8.80\text{ W/K}$, $\tau \approx 11.2\text{ min}$).
  - High Bed Temp (100–110°C): Steady-state passive chamber reaches 44–47°C without risking component damage ($\ge 85^\circ\text{C}$ rated), but active 150–250W heater is required to achieve 55–65°C for ABS/ASA.
  - Low Bed Temp (55–65°C PLA): Passive heat dissipation is insufficient; active venting via `fan3` (PA2) or open top/door is strictly required to prevent PLA heat creep and cold-zone clogs.

## Feature Inventory
| # | Feature | Description | Milestone | Source |
|---|---------|-------------|-----------|--------|
| 1 | Hardware Wiring & Pinout Guide | Dedicated guide in `docs/` detailing physical/electrical connections, pin assignments (heater, sensor, fan), power supply sourcing, and safety grounding | M1 | ORIGINAL_REQUEST §R1 |
| 2 | Enclosure Thermal & Venting Analysis | Comprehensive thermal equilibrium analysis in `docs/` evaluating passive heat loss vs high bed temp and determining active venting necessity | M1 | ORIGINAL_REQUEST §R4 |
| 3 | Dedicated Chamber Heater Config | Modular `config/chamber_heater.cfg` defining `[heater_generic chamber]` and `[verify_heater chamber]` with safety limits [0, 75]C and included in `config/printer.cfg` | M2 | ORIGINAL_REQUEST §R2 |
| 4 | Dual Fan Filtration & Circulation Topology | Fan configuration for internal carbon filter circulation (`[fan_generic chamber_filter]`) and rear exhaust (`fan3`) with hardware/software safety interlocks | M2 | ORIGINAL_REQUEST §R3 |
| 5 | Chamber Temperature Macros | Implement `SET_CHAMBER`, `SET_CHAMBER_TEMPERATURE`, `M141`, and `M191` macros with safe temperature clamping and fan interlock | M2 | ORIGINAL_REQUEST §R2, §R3 |
| 6 | Carbon Filtration & Scrubbing Macros | Implement `START_CHAMBER_FILTER`, `STOP_CHAMBER_FILTER`, and post-print `SCRUB_CHAMBER` with delayed_gcode watchdog timer | M2 | ORIGINAL_REQUEST §R3 |
| 7 | Print Lifecycle Integration | Integrate chamber preheating into `START_PRINT` and automated post-print scrubbing into `END_PRINT` | M2 | ORIGINAL_REQUEST §R2, §R3 |
| 8 | Automated Verification Suite 15 | Extend `verify_config.py` with Suite 15 to validate `chamber_heater.cfg`, syntax, include in `printer.cfg`, temperature limits, and docs existence | M3 | ORIGINAL_REQUEST AC |
| 9 | Macro Logic Unit Test Suite | Extend `test_filament_logic.py` with comprehensive unit tests for chamber temperature macros, fan interlocks, scrub timer, and clamps | M3 | ORIGINAL_REQUEST AC |
| 10 | Baseline SHA-256 Immutability Check | Verify that `originals/config/` remains 100% byte-identical to pristine baseline | M3 | ORIGINAL_REQUEST AC |

## Milestones
| # | Name | Scope | Dependencies | Status |
|---|------|-------|-------------|--------|
| M1 | Hardware Wiring & Enclosure Thermal Documentation | F1, F2 | none | DONE (`docs/sovol_sv08_max_chamber_heater_wiring_guide.md`, `docs/enclosure_thermal_and_venting_analysis.md`) |
| M2 | Mainline Klipper Firmware Configuration & Filtration Macros | F3, F4, F5, F6, F7 | M1 | DONE (config/chamber_heater.cfg, printer.cfg, Macro.cfg) |
| M3 | Automated Verification Harness & Full Regression Suite | F8, F9, F10 | M1, M2 | DONE (verify_config.py Suite 15, test_filament_logic.py TestChamberHeaterLogic) |

## Interface Contracts
### `docs/` Hardware Documentation Contracts
- Guide 1: `docs/sovol_sv08_max_chamber_heater_wiring_guide.md`
  - Pinout: Heater control (`hot_mcu:PA0` via CAN), Thermistors (`hot_mcu:PA5` ambient, `hot_mcu:PA4` core), Circulation fan (`hot_mcu:PA1` / exhaust `PA2`).
  - AC Power: 110V/220V AC Line, Neutral, Protective Earth (PE). Star-washer grounding to frame, 14 AWG high-temp silicone, dual thermal cutoffs (128°C fuse + 105°C bi-metal).
  - Circuit Budgeting: 15A branch circuit interleaving and power capping (`max_power: 0.85`).
- Guide 2: `docs/enclosure_thermal_and_venting_analysis.md`
  - Dimensions: $550\times 550\times 620\text{ mm}$, $1.67\text{ m}^2$ PMMA surface, $UA_{eff} \approx 8.80\text{ W/K}$.
  - Equilibrium tables: 55°C, 65°C, 80°C, 100°C, 110°C bed temperatures.
  - Venting verdict: PLA requires active venting via `fan3` or open top/door; ABS/PETG safe with passive enclosure.

### `config/chamber_heater.cfg` $\leftrightarrow$ `config/printer.cfg`
- Included in `config/printer.cfg` via `[include chamber_heater.cfg]`.
- Section `[mcu hot_mcu]`: Dedicated CAN bus node on `can0` via BTT U2C V2.1 (`canbus_uuid`).
- Section `[heater_generic chamber]`: `heater_pin: hot_mcu:PA0`, `sensor_pin: hot_mcu:PA5`, `sensor_type: Generic 3950`, `min_temp: 0`, `max_temp: 75`, `max_power: 0.85`.
- Section `[verify_heater chamber]`: `max_error: 120`, `check_gain_time: 120`, `hysteresis: 5`, `heating_gain: 1`.
- Section `[temperature_sensor chamber_core]`: `sensor_pin: hot_mcu:PA4`, `sensor_type: Generic 3950`, `min_temp: 0`, `max_temp: 130`.
- Section `[fan_generic chamber_filter]`: `pin: hot_mcu:PA1`, `shutdown_speed: 0.0`.

### Macro API Contracts
- `SET_CHAMBER [TARGET=<temp>] [FAN_SPEED=<speed>]`: Clamped `[0, 70]°C`. Enforces circulation fan on if `TARGET > 0`.
- `M141 [S<temp>]`: Calls `SET_CHAMBER TARGET=<temp>`.
- `M191 [S<temp>]`: Calls `SET_CHAMBER TARGET=<temp>` and waits via `TEMPERATURE_WAIT SENSOR="heater_generic chamber" MINIMUM=<temp-1.5> MAXIMUM=<temp+5.0>`.
- `START_CHAMBER_FILTER [SPEED=<speed>]`: Runs `SET_FAN_SPEED FAN=chamber_filter SPEED=<speed>`.
- `STOP_CHAMBER_FILTER`: Shuts off chamber heater if active, then sets `chamber_filter` speed to 0.
- `SCRUB_CHAMBER [DURATION=<mins>] [SPEED=<speed>]`: Starts filter and schedules `_SCRUB_CHAMBER_TIMER` to stop after `DURATION`.

## Code Layout
- `config/printer.cfg`: Core printer configuration including `config/chamber_heater.cfg`.
- `config/chamber_heater.cfg`: Dedicated chamber heater hardware definitions, fan configuration, and macro suite.
- `config/Macro.cfg`: Printer operational macros (`START_PRINT` and `END_PRINT` lifecycle hooks).
- `docs/sovol_sv08_max_chamber_heater_wiring_guide.md`: Physical wiring, pinout, power budget, and safety grounding documentation.
- `docs/enclosure_thermal_and_venting_analysis.md`: Enclosure heat transfer equations, equilibrium data tables, and venting analysis.
- `verify_config.py`: Automated configuration and documentation verification test harness (Suite 15).
- `test_filament_logic.py`: Unit test suite for macro execution, Jinja2 AST, and parameter validation.
- `originals/config/`: Untouched pristine baseline backup (read-only, SHA-256 byte-identical).
