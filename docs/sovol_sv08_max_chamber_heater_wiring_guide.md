# Sovol SV08 Max Chamber Heater & Carbon Filtration Hardware Wiring Guide

**Document ID**: `SV08-DOC-CHAMBER-WIRING-001`  
**Revision**: `v1.0.0` (Mainline Klipper Architecture)  
**Applicability**: Sovol SV08 CoreXY with Mainline Klipper, BTT U2C V2.1 CAN Bridge, BTT EBB36 Gen2 Toolhead, Cartographer V4 Eddy Probe, Phaetus Rapido X 120W, and Sovol SV08 Max Chamber Heater Module.

---

## 1. System Architecture & Safety Protocols

### 1.1 High-Voltage AC Mains Hazard Warnings

```
  DANGER: HAZARDOUS VOLTAGE PRESENT (110V - 240V AC)
  ================================================================================
  Mains voltage can cause severe electric shock, permanent injury, or electrocution.
  The Sovol SV08 Max Chamber Heater Module operates directly on 110V/120V or 220V/240V
  AC line power, drawing continuous power of 870W to 900W and up to 1,140W peak at 110V.
  
  MANDATORY SAFETY RULES:
  1. ALWAYS physically unplug the IEC AC power cord before opening the electronics bay
     or servicing any chamber heater wiring. Flipping the power switch is NOT enough.
  2. NEVER operate the chamber heater without verifying Protective Earth (PE) chassis
     grounding with a multimeter (< 0.1 Ohm between heater casing and mains ground).
  3. NEVER defeat, bypass, or omit the dual hardware thermal cutoffs (128°C thermal fuse
     and 105°C bi-metal thermostat). They are your only defense against SSR short circuits.
  4. NEVER use open spade/fork terminals or solder-tinned wire ends in high-current screw
     terminals; use ONLY closed ring lugs or insulated bootlace ferrules.
  ================================================================================
```

### 1.2 System Specification Matrix

The following specification matrix establishes the electrical, mechanical, and thermal ratings for the integrated heating, filtration, and control subsystems:

| Parameter | Specification | Engineering Context / Standards |
|:---|:---|:---|
| **Heating Technology** | Self-regulating PTC Ceramic Fin Element | Dynamic inrush resistance, positive temperature coefficient |
| **AC Line Voltage** | $110\text{V} - 120\text{V}\text{ AC}\ (60\text{ Hz})$ or $220\text{V} - 240\text{V}\text{ AC}\ (50\text{ Hz})$ | Sourced directly from fused AC inlet distribution block |
| **Continuous Power Draw** | $870\text{W} - 900\text{W}$ | Steady-state running at $20^\circ\text{C}$ to $60^\circ\text{C}$ chamber ambient |
| **Peak Power Draw** | $1,140\text{W}\text{ @ }110\text{V}\text{ AC}$ ($10.36\text{ A}$ RMS) | Cold-core inrush current for first 15–30 seconds |
| **Control Interface** | Sovol CAN Node (`hot_mcu:PA0`) | Dedicated onboard STM32F103 CAN bus slave module on `can0` |
| **CAN Bus Transceiver** | ISO 11898-2 CAN via BTT U2C V2.1 | Differential signaling at 1 Mbps SocketCAN on `can0` |
| **AC Switching Mechanism** | Industrial Zero-Crossing Solid State Relay (SSR) | Crydom D2425/D2450, Omron G3NA-220B, or integrated module triac/SSR |
| **SSR Control Signal** | $3.3\text{V}\text{ DC}$ Logic from `hot_mcu:PA0` | Driven directly by dedicated CAN module microcontroller (`hot_mcu`) |
| **Primary Thermal Fuse** | $128^\circ\text{C}$ One-Shot Ceramic Thermal Pellet (TCO) | Schott SF129E / SEFUSE SF128E ($250\text{V}, 15\text{A}$), irreversible |
| **Secondary Thermostat** | $105^\circ\text{C}$ Snap-Action Bi-Metal Thermostat | KSD301 NC ($250\text{V}, 16\text{A}$), auto-resets at $\approx 85^\circ\text{C}$ |
| **Protective Grounding** | Star-washer equipotential bond to chassis | Measured resistance $< 0.1\ \Omega$ to wall inlet ground pin |
| **AC Wire Gauge** | $14\text{ AWG}$ ($2.08\text{ mm}^2$) Stranded Silicone | UL3239 / UL3135 rated for $200^\circ\text{C}, 600\text{V}$ |
| **Filtration Media** | Acid-free Virgin Coconut Shell Activated Carbon | Dual canisters with integrated HEPA particulate filters |
| **Recirculation Blowers**| 24V PWM Radial Fan (`hot_mcu:PA1`) / Dual 5015 | Driven by CAN node `hot_mcu:PA1` (module blower) and/or `PA2` (`fan3`) |
| **Chamber Temperature** | NTC 100K B3950 (`hot_mcu:PA5`) & Core (`hot_mcu:PA4`) | Dual sensor telemetry: bulk air on `PA5`, internal core safety on `PA4` |

### 1.3 System Integration Architecture: Dedicated CAN Bus via BTT U2C V2.1 (`can0`)

On the standard Sovol SV08, the chamber heating module integrates over **CAN bus** via the **BigTreeTech U2C V2.1 USB-to-CAN bridge** operating on network interface **`can0`** at **1 Mbps SocketCAN**:

1. **Elimination of Motherboard Pin Dependencies:**
   - The standard SV08 mainboard (`H616_JC_6Z_V1_2_MCU`) is dedicated exclusively to core XY/Z motion and heated bed operation. It features only one high-current heater output (`PA0`, bed SSR) and only one analog thermistor ADC channel (`PC5`, bed thermistor).
   - Obsolete direct motherboard pin assignments do not exist for chamber heating on the standard SV08. The mainboard processor has no spare heater outputs or analog ADC channels.
   - No high-voltage switching lines or analog thermistor signals are routed back to the mainboard processor, preventing ground bounce, inductive spikes, and EMI from disrupting sensitive stepper driver clocks.

2. **Official Sovol SV08 Max Chamber CAN Controller (`hot_mcu`):**
   - The official Sovol SV08 Max chamber module houses a dedicated onboard STM32 microcontroller board (`hot_mcu`) connected directly into an open CAN port on the BTT U2C V2.1 bridge alongside the toolhead MCU (`can0` / EBB36 Gen2) and eddy probe (`scanner` / Cartographer V4).
   - The `hot_mcu` board natively integrates:
     - **AC Heater Switching Driver (`hot_mcu:PA0`):** Drives the zero-crossing SSR / optocoupler triac.
     - **Chamber Ambient Air Thermistor (`hot_mcu:PA5`):** Reads the primary chamber bulk air temperature (NTC 100K B3950).
     - **Core Safety Thermistor (`hot_mcu:PA4`):** Monitors PTC heating element discharge air temperature for thermal runaway protection.
     - **24V PWM Circulation Blower (`hot_mcu:PA1`):** Drives the module's integrated internal air recirculation blower.
   - Auxiliary under-bed carbon filtration or chassis exhaust can optionally utilize mainboard port **`PA2`** (`[fan_generic fan3]`), maintaining total decoupling between heating logic and chassis ventilation.

---

## 2. Power Supply Sourcing & Electrical Budgeting

### 2.1 Stock 150W 24V DC PSU Load Analysis & Upgrade Paths

The Sovol SV08 ships with a factory 150W (24V @ 6.25A) enclosed power supply. Under high-performance Mainline Klipper operation with high-flow extruders and multiple CAN nodes, the 24V DC load budget is distributed as follows:

```
+------------------------------------------+------------+------------+-----------+
| Subsystem Component                      | Voltage    | Current    | Power     |
+------------------------------------------+------------+------------+-----------+
| Phaetus Rapido X Hotend (max_power 0.95) | 24V DC     | 4.75 A     | 114.0 W   |
| CoreXY Motion (2x Steppers @ 1.5A RMS)   | 24V DC     | 1.25 A     |  30.0 W   |
| Z-Axis Motion (4x Steppers @ 0.58A RMS)  | 24V DC     | 0.60 A     |  14.4 W   |
| Dual 4010 Part Cooling Blowers (RapidB.) | 24V DC     | 0.25 A     |   6.0 W   |
| Hotend 3010 Heatsink Fan                 | 24V DC     | 0.08 A     |   1.9 W   |
| Electronics Bay Blower (PA1)             | 24V DC     | 0.15 A     |   3.6 W   |
| White Case LEDs (PA3)                    | 24V DC     | 0.30 A     |   7.2 W   |
| Allwinner H616 Host SoC + eMMC           | 5V (Buck)  | 1.20 A     |   6.0 W   |
| BTT HDMI5 V1.2 Touchscreen Display       | 5V (Buck)  | 0.80 A     |   4.0 W   |
| CAN Bus Nodes (EBB36 Gen2 + Carto V4)    | 24V DC     | 0.15 A     |   3.6 W   |
| Dual 5015 Carbon Scrubber Blowers (PA2)  | 24V DC     | 0.36 A     |   8.6 W   |
+------------------------------------------+------------+------------+-----------+
| TOTAL PEAK CONCURRENT DC LOAD:                                     | 199.3 W   |
+--------------------------------------------------------------------+-----------+
```

#### Engineering Takeaways:
1. **Zero DC Heating Capacity:** The stock 150W power supply is already operating at 133% of its continuous rating during peak motion accelerations and 120W hotend preheating. Attempting to run a 24V DC chamber heating element would cause instant brownout, host reboots, and PSU shutdown.
2. **AC Mains Heating is Strictly Mandatory:** The high-power chamber heater must be powered entirely by AC mains through a dedicated Solid State Relay.
3. **PSU Upgrade Recommendation:** While the dual 5015 circulation blowers draw only 0.36A (8.64W) and operate safely on the stock PSU, builders running sustained high-speed production are strongly encouraged to replace the stock PSU with a **Mean Well LRS-200-24** (200W, 8.8A, identical chassis mounting footprint) or **Mean Well LRS-350-24** (350W, 14.6A).

---

### 2.2 AC Mains Power Distribution & 15A Residential Branch Circuit Budget

In North America, standard residential branch circuits are protected by 15A circuit breakers at 120V AC. The National Electrical Code (NEC Article 210.20) establishes that continuous loads (operating for 3 hours or more) must not exceed 80% of branch capacity:

- **15A Branch Continuous Capacity (80% Rule):** $15\text{ A} \times 0.80 = 12.0\text{ A} \implies \mathbf{1,440\text{ W}}$
- **15A Branch Maximum Non-Continuous Capacity (100%):** $15\text{ A} \times 120\text{ V} \implies \mathbf{1,800\text{ W}}$

The table below calculates total AC current and power consumption when running unconstrained:

```
+------------------------------------------+------------+------------+-----------+
| AC Subsystem                             | Voltage    | Current    | Power     |
+------------------------------------------+------------+------------+-----------+
| AC Silicone Heated Bed (350x350mm)       | 120V AC    | 6.67 A     |  800.0 W  |
| Sovol SV08 Max Chamber Heater Module     | 120V AC    | 9.50 A     | 1140.0 W  |
| 24V DC Power Supply (Electronics & Extr) | 120V AC    | 1.80 A     |  216.0 W  |
+------------------------------------------+------------+------------+-----------+
| UNCONSTRAINED TOTAL CONCURRENT LOAD:     | 120V AC    | 17.97 A    | 2156.0 W  |
+------------------------------------------+------------+------------+-----------+
```

#### The Circuit Breaker Hazard:
If the heated bed ($800\text{W}$), chamber heater ($1,140\text{W}$), and toolhead extruder ($114\text{W}$) are energized simultaneously at 100% duty cycle, the total draw of **$17.97\text{ A}$ ($2,156\text{ W}$)** will trip standard 15A household circuit breakers within minutes.

---

### 2.3 Firmware-Level Power Interleaving & Duty Cycle Capping (`max_power: 0.85`)

To operate safely within standard 15A residential branch circuit constraints, the SV08 firmware configuration and print start macros employ two mandatory mitigation strategies:

#### 1. Software Duty Cycle Capping (`max_power: 0.85`)
In `config/chamber_heater.cfg`, the chamber heater's maximum PWM duty cycle is clamped to `0.85`:
```ini
[heater_generic chamber]
heater_pin: hot_mcu:PA0     # CAN node hot_mcu onboard SSR driver
sensor_pin: hot_mcu:PA5     # CAN node ambient air thermistor
max_power: 0.85             # Caps continuous draw to ~969W peak
pwm_cycle_time: 0.100       # 10Hz zero-cross switching frequency
```
This limits the chamber heater's peak continuous draw to $1,140\text{ W} \times 0.85 \approx 969\text{ W}$ ($8.08\text{ A}$).

#### 2. Sequential Staged Heating Interlocking in `START_PRINT`
The heating phase in `START_PRINT` is staged sequentially so that the high-power heated bed and chamber heater never draw peak power concurrently:
1. **Stage 1 (Bed Ramp):** The heated bed ramps to target ($100^\circ\text{C} - 110^\circ\text{C}$) at 100% duty cycle ($800\text{W}$). The chamber heater remains at 0% or low pre-soak duty ($30\%$). Total draw: $\approx 1,016\text{ W}$ ($8.47\text{ A}$).
2. **Stage 2 (Equilibrium Hand-Off):** Once the bed reaches target temperature, its maintenance duty cycle drops to $25\% - 30\%$ ($\sim 200\text{W} - 240\text{W}$ average).
3. **Stage 3 (Chamber Ramp):** The chamber heater is commanded to ramp to target ($55^\circ\text{C} - 65^\circ\text{C}$) at capped power ($969\text{W}$). Total combined draw remains safely below **$1,385\text{ W}$ ($11.54\text{ A}$)**, well within the 12A continuous rating.
4. **Stage 4 (Print Execution):** Once the chamber reaches target, its maintenance duty cycle drops to $20\% - 25\%$ ($\sim 200\text{W}$). Combined steady-state printing load settles at **$\sim 650\text{ W}$ ($5.42\text{ A}$)**.

---

## 3. Standard SV08 CAN Bus Architecture & Hardware Resource Allocation

### 3.1 Hardware Pin Mapping & CAN Node Topology

The table below outlines the resource allocations across the standard Sovol SV08 mainboard (`H616_JC_6Z_V1_2_MCU`) and the dedicated Chamber CAN Controller node (`hot_mcu`) connected via the BTT U2C V2.1 USB-to-CAN bridge on `can0`:

| Node / Pin | Physical Hardware Location | Electrical Specification | Active Mainline Role | Chamber Role | Architectural Notes |
|:---|:---|:---|:---|:---|:---|
| **`PA0`** | Mainboard High-Current Block | 24V Open-Drain MOSFET | `[heater_bed]` | **RESERVED** | Factory Bed SSR drive. Do not modify. |
| **`PC5`** | Mainboard 2-pin JST-XH (ADC) | 3.3V ADC, 4.7kΩ Pullup | `[heater_bed]` sensor | **RESERVED** | Bed NTC 100K thermistor. |
| **`PA1`** | Mainboard 2-pin JST-XH (Fan 1)| 24V PWM Open-Drain (1.5A) | `[controller_fan MCU_fan]`| **RESERVED** | Electronics bay cooling fan. |
| **`PA2`** | Mainboard 2-pin JST-XH (Fan 2)| 24V PWM Open-Drain (1.5A) | `[fan_generic fan3]` | **Exhaust / Aux Fan** | Optional chassis exhaust or auxiliary under-bed fan. |
| **`PA3`** | Mainboard 2-pin JST-XH (LED)  | 24V PWM Open-Drain (1.5A) | `[output_pin main_led]` | In Use | Overhead white lighting bars. |
| **`hot_mcu:PA0`**| SV08 Max CAN Board (`can0`)| Logic Output / Opto Driver | `[heater_generic chamber]` | **Chamber SSR Trigger** | Native zero-cross SSR control on official CAN module. |
| **`hot_mcu:PA5`**| SV08 Max CAN Board (`can0`)| 3.3V Analog ADC Input | `[heater_generic chamber]` | **Ambient Thermistor** | Primary chamber bulk air temperature (NTC 100K B3950).|
| **`hot_mcu:PA4`**| SV08 Max CAN Board (`can0`)| 3.3V Analog ADC Input | `[temperature_sensor chamber_core]` | **Core Safety Sensor** | PTC heater internal element discharge air temperature. |
| **`hot_mcu:PA1`**| SV08 Max CAN Board (`can0`)| 24V PWM Output | `[fan_generic chamber_filter]` | **Recirculation Fan** | Integrated high-pressure radial blower on chamber unit.|

> **Crucial Architecture Distinction: SV08 Max Motherboard vs. Standard SV08:**
> Direct motherboard chamber pin assignments from the SV08 Max do NOT apply to the standard Sovol SV08.
> The standard SV08 mainboard features no spare analog ADC channels or heater MOSFET outputs.
> All chamber heating, sensing, and recirculation fan controls are executed natively on the dedicated CAN bus node (`hot_mcu`) via SocketCAN `can0`.

### 3.2 CAN Bus Control Interface (`hot_mcu:PA0`) & BTT U2C V2.1 Integration

1. **Differential Signaling over SocketCAN (`can0`):**
   - The chamber heater communicates using differential high-speed CAN (ISO 11898-2) at 1,000,000 bps (1 Mbps) via the BigTreeTech U2C V2.1 bridge.
   - When Klipper computes a PID duty cycle for `[heater_generic chamber]`, digital control packets are transmitted over `can0` directly to `hot_mcu:PA0`.
   - The onboard optocoupler isolates low-voltage microcontroller logic from high-voltage AC mains transients.

2. **Zero Modification to Host Motherboard:**
   - Wiring requires only connecting a 4-conductor umbilical cable (+24V, GND, CAN_H, CAN_L) from the chamber module into an open CAN port on the BTT U2C V2.1.
   - No ribbon cables, EXP headers, or vacant switch sockets on the motherboard are tapped or modified.

3. **120Ω Bus Termination Jumper Removal on `hot_mcu` (High-Z Stub Node):**
   - In the standard Sovol SV08 3-node CAN topology, the bus start is terminated at the BTT U2C V2.1 (120Ω jumper installed) and the bus end is terminated at the Cartographer V4 (120Ω jumper installed), providing a nominal parallel bus impedance of:
     $$R_{total} = R_{term1} \parallel R_{term2} = 120\ \Omega \parallel 120\ \Omega = \mathbf{60.0\ \Omega}$$
   - The chamber heater controller board (`hot_mcu`) connects into the BTT U2C V2.1 CAN Port 3 as an intermediate stub node. The factory 120Ω termination jumper on the `hot_mcu` board **MUST BE REMOVED (OPEN)** prior to commissioning.
   - **Over-Termination Hazard (40Ω Failure Mode):** If the 120Ω jumper is mistakenly left installed on `hot_mcu`, three 120Ω termination resistors sit in parallel:
     $$R_{total} = \frac{120\ \Omega}{3} = \mathbf{40.0\ \Omega}$$
     This 40Ω over-termination severely attenuates differential signal levels ($V_{diff} < 1.5\text{ V}$), overloads the CAN transceiver output stages, and causes packet drops, frame error spikes, or Klipper communication timeouts (`timer too close`) on `can0`.

### 3.3 Dual Thermistor & Temperature Telemetry Architecture

The official Sovol SV08 Max Chamber module provides dual high-accuracy thermistor channels on the `hot_mcu` node:
- **Primary Ambient Sensor (`hot_mcu:PA5`):** Measures bulk chamber air temperature to govern the PID closed-loop heating cycle in `[heater_generic chamber]`.
- **Secondary Core Safety Sensor (`hot_mcu:PA4`):** Measures air temperature directly at the PTC fin exhaust face inside the module (`[temperature_sensor chamber_core]`), triggering firmware-level protective shutdowns if plenum airflow drops.

### 3.4 Module Recirculation Blower (`hot_mcu:PA1`) & Auxiliary Exhaust (`PA2`)

1. **Integrated Recirculation Blower (`hot_mcu:PA1`):**
   - Configured as `[fan_generic chamber_filter]` in `config/chamber_heater.cfg`.
   - Driven by the 24V PWM MOSFET on the CAN node at 100 Hz (`cycle_time: 0.010`), providing mandatory airflow interlock whenever the PTC heater is active.
2. **Auxiliary Under-Bed Scrubber / Chassis Exhaust (`PA2`):**
   - Retained on mainboard port `PA2` as `[fan_generic fan3]` for post-print air exchange or auxiliary under-bed dual 5015 circulation.

---

## 4. Comprehensive ASCII Electrical Schematics

### 4.1 Master System Schematic: Topology A (Sovol CAN `hot_mcu` Architecture)

```
========================================================================================================
             TOPOLOGY A: SOVOL SV08 MAX CHAMBER HEATER (CAN BUS / hot_mcu ARCHITECTURE)
========================================================================================================

  120V / 240V AC MAINS INLET
  [ IEC C14 Inlet + 15A Fuse + Rocker Switch ]
          │          │          │
         LIVE     NEUTRAL     EARTH (PE)
          │          │          │
          ▼          ▼          ▼
    ┌──────────┐┌──────────┐┌────────────────────────────────────────────────────────────────────────┐
    │ WAGO 221 ││ WAGO 221 ││ CENTRAL CHASSIS GROUND BUS (Star Washers to Bottom Plate < 0.1 Ohm)    │
    │  LIVE    ││ NEUTRAL  │└──────┬──────────────────┬──────────────────┬───────────────────────────┘
    └─┬──┬──┬──┘└──┬──┬──┬─┘       │                  │                  │
      │  │  │      │  │  │         │                  │                  │
      │  │  │      │  │  └─────────┼──────────┐       │                  │
      │  │  │      │  └─────────┐  │          │       │                  │
      │  │  │      └─────────┐  │  │          │       │                  │
      │  │  │                │  │  │          │       │                  │
      │  │  ▼                ▼  ▼  ▼          │       │                  │
      │  │ ┌────────────────────────┐         │       │                  │
      │  │ │ 24V DC POWER SUPPLY    │         │       │                  │
      │  │ │ Mean Well LRS-150/200  │         │       │                  │
      │  │ │ V+                V-   │         │       │                  │
      │  │ └─┬──────────────────┬───┘         │       │                  │
      │  │   │ +24V DC          │ GND         │       │                  │
      │  │   ├──────────┐       ├─────────┐   │       │                  │
      │  │   │          │       │         │   │       │                  │
      │  │   ▼          ▼       ▼         ▼   ▼       ▼                  ▼
      │  │ ┌──────────────────────┐     ┌────────────────────────────────────────────────────────────┐
      │  │ │ SOVOL SV08 MAINBOARD │     │ BTT U2C V2.1 CAN BRIDGE                                    │
      │  │ │ (STM32F103RET6)      │     │ USB from Host H616 ──► CAN Transceiver (1 Mbps)            │
      │  │ │                      │     │ CAN Port 1: BTT EBB36 Gen2 Toolhead (`can0`)               │
      │  │ │ Bed SSR Out: PA0 ────┼──┐  │ CAN Port 2: Cartographer V4 Eddy Probe (`scanner`)         │
      │  │ │ Bed Therm:   PC5     │  │  │ CAN Port 3: Sovol SV08 Max Module (`hot_mcu`)              │
      │  │ │ Scrubber:    PA2 ────┼┐ │  └──────┬────────────┬────────────┬────────────┬──────────────┘
      │  │ └──────────────────────┘│ │         │ +24V       │ GND        │ CAN_H      │ CAN_L
      │  │                         │ │         │            │            │            │
      │  │   ┌─────────────────────┘ │         │            │            │            │
      │  │   ▼                       │         ▼            ▼            ▼            ▼
      │  │ ┌──────────────────────┐  │       ┌───────────────────────────────────────────────────────┐
      │  │ │ FACTORY BED SSR      │  │       │ SOVOL SV08 MAX CHAMBER MODULE CONTROLLER (`hot_mcu`)  │
      │  │ │ Term 3 (+)   4 (-) ◄─┴──┘       │ STM32 MCU Node on CAN Bus                             │
      │  │ │ Term 1 (L)   2 (Out)            │                                                       │
      │  │ └──┬─────────────┬─────┘          │ Connectors:                                           │
      │  │    │             └────────────┐   │   CAN Bus In: [+24V, GND, CAN_H, CAN_L]               │
      │  │    │                          │   │   Heater Drive: PA0 (Onboard Opto/MOSFET)             │
      │  │    │                          │   │   Ambient Thermistor: PA5 (NTC 100K B3950)            │
      │  │    │                          ▼   │   Heater Core Thermistor: PA4 (NTC 100K B3950)        │
      │  │    │                 ┌──────────┐ │   Module Internal Fan: PA1 (24V PWM)                   │
      │  │    │                 │ 800W BED │ └─┬──────────────┬──────────┬────────────┬──────────────┘
      │  │    │                 │ HEATER   │   │              │          │            │
      │  │    │                 └────┬─────┘   │ (Switched L) │ Neutral  │ Dual Sens  │ Fan Drive
      │  │    │                      │         │              │          │            │
      │  ▼    ▼                      │         ▼              │          │            │
      │  To Bed SSR                  │     ┌─────────────────────────────────────────────────────────┐
      │                              │     │ SOVOL SV08 MAX CHAMBER HEATER ENCLOSURE                 │
      │                              │     │                                                         │
      │                              │     │ [SERIES HARDWARE SAFETY LOOP]                           │
      │                              │     │ Switched L ──► [ 128°C Thermal Fuse (One-Shot) ]        │
      │                              │     │                     │                                   │
      │                              │     │                     ▼                                   │
      │                              │     │                [ 105°C Bi-Metal KSD301 (Auto-Reset) ]   │
      │                              │     │                     │                                   │
      │                              │     │                     ▼                                   │
      │                              │     │           ┌───────────────────┐                         │
      │                              │     │           │ PTC HEATING CORE  │                         │
      │                              │     │           │ (870W-1140W AC)   │                         │
      │                              │     │           └─────────┬─────────┘                         │
      │                              │     │                     │                                   │
      │                              │     │ Neutral Return ◄────┴───────────────────────────────────┤
      │                              │     │                                                         │
      │                              │     │ Dual Thermistors:                                       │
      │                              │     │   TH1 (Core Exhaust Air):   NTC 100K ──► hot_mcu:PA4    │
      │                              │     │   TH2 (Chamber Ambient):    NTC 100K ──► hot_mcu:PA5    │
      │                              │     │                                                         │
      │                              │     │ Module Blower Fan:          24V PWM  ──► hot_mcu:PA1    │
      │                              │     │ Frame Ground: Star-Washer Bond to PE ──► Chassis PE     │
      │                              │     └─────────────────────────────────────────────────────────┘
      │                              │
      └──────────────────────────────┴───────────────────────────────────────────────────────────────► Neutral Return Bus
```

---

### 4.2 BTT U2C V2.1 3-Node CAN Bus Architecture & Termination Protocol (`can0`)

```
========================================================================================================
         BTT U2C V2.1 3-NODE CAN BUS ARCHITECTURE & TERMINATION TOPOLOGY (can0 @ 1 Mbps)
========================================================================================================

   HOST ALLWINNER H616 (Armbian Linux 6.18 LTS)
   [ Native gs_usb Kernel Driver / Pure SocketCAN @ 1 Mbps ]
                      │
                      │  High-Speed USB-C Cable (Host USB Port)
                      ▼
   ┌────────────────────────────────────────────────────────────────────────────────────────────────┐
   │ BIGTREETECH U2C V2.1 USB-TO-CAN BRIDGE (STM32G0B1 Candlelight Firmware)                        │
   │                                                                                                │
   │ [Bus Start Terminator]: 120 Ohm Termination Jumper INSTALLED (R1 = 120 Ohms)                   │
   │ Differential Transceiver: ISO 11898-2 Standard (CAN_H / CAN_L Differential Voltage: 2.0V Nom.) │
   └───────┬────────────────────────────┬────────────────────────────┬──────────────────────────────┘
           │ CAN Port 1                 │ CAN Port 2                 │ CAN Port 3
           │ (4-Pin JST-GH / Screw)     │ (4-Pin JST-GH)             │ (4-Pin Molex / Screw)
           │                            │                            │
           │ 4-Wire Umbilical           │ 4-Wire Umbilical           │ 4-Wire Umbilical
           │ [+24V, GND, CAN_H, CAN_L]  │ [+24V, GND, CAN_H, CAN_L]  │ [+24V, GND, CAN_H, CAN_L]
           ▼                            ▼                            ▼
   ┌──────────────────────────┐ ┌──────────────────────────┐ ┌──────────────────────────────────────┐
   │ BTT EBB36 CAN GEN2       │ │ CARTOGRAPHER V4 (EDDY)   │ │ SOVOL SV08 MAX CHAMBER MODULE        │
   │ Toolhead Node (`can0`)   │ │ Eddy Probe Node (`scan`) │ │ Chamber Heater Node (`hot_mcu`)      │
   │                          │ │                          │ │                                      │
   │ Jumper: REMOVED          │ │ Jumper: INSTALLED (120Ω) │ │ Jumper: REMOVED (High-Z Stub Node)   │
   │ MCU: STM32G0B1 (Katapult)│ │ MCU: STM32F042 / RP2040  │ │ MCU: STM32F103 (Klipper Firmware)    │
   │                          │ │                          │ │                                      │
   │ Node Resources:          │ │ Node Resources:          │ │ Native Onboard Control Resources:    │
   │  - Extruder Motor Drive  │ │  - High-Freq Eddy Coil   │ │  - SSR Trigger:     hot_mcu:PA0      │
   │  - Rapido X Heater 120W  │ │  - ADXL345 Accelerometer │ │  - Ambient Sensor:  hot_mcu:PA5      │
   │  - PT1000 Temp Sensor    │ │  - Probe MCU Thermistor  │ │  - Core Safety Temp:hot_mcu:PA4      │
   │  - Dual 4010 Part Fans   │ │                          │ │  - Circulation Fan: hot_mcu:PA1      │
   │  - Hotend Heatsink Fan   │ │                          │ │                                      │
   │  - Toolhead NeoPixels    │ │                          │ │ AC Mains Connections:                │
   │  - LIS2DW Accelerometer  │ │                          │ │  - Switched AC Live through SSR      │
   │                          │ │                          │ │  - 128°C Schott Thermal Fuse (TCO)   │
   │                          │ │                          │ │  - 105°C KSD301 Bi-Metal Thermostat  │
   │                          │ │                          │ │  - PTC Heating Element (870W-1140W)  │
   │                          │ │                          │ │  - Central PE Chassis Ground Bond    │
   └──────────────────────────┘ └──────────────────────────┘ └──────────────────────────────────────┘

========================================================================================================
   CAN BUS TRANSMISSION LINE IMPEDANCE CALCULATION:
   Total Bus Resistance = R_term1 || R_term2 = 120 Ohms || 120 Ohms = 60.0 Ohms
   Measured across CAN_H and CAN_L with system de-energized: 60 +/- 3 Ohms (PASS)
========================================================================================================
```

---

### 4.3 AC Mains Distribution & WAGO 221 Splicing Block Sub-Circuit

```
========================================================================================================
             AC MAINS DISTRIBUTION & WAGO 221 SPLITTER TOPOLOGY
========================================================================================================

  AC Inlet Line (Black/Brown 14 AWG) ──────► [ 15A Power Switch ] ──► [ WAGO 221-413 (LIVE) ]
                                                                             ├─► Branch 1: 24V PSU (L)
                                                                             ├─► Branch 2: Bed SSR (Term 1)
                                                                             └─► Branch 3: Chamber SSR (Term 1)

  AC Inlet Neutral (White/Blue 14 AWG) ────────────────────────────► [ WAGO 221-413 (NEUTRAL) ]
                                                                             ├─► Branch 1: 24V PSU (N)
                                                                             ├─► Branch 2: Bed Heater (Neutral)
                                                                             └─► Branch 3: Chamber Heater (Neutral)

  AC Inlet Ground (Green/Yellow 14 AWG) ───────────────────────────► [ CENTRAL CHASSIS PE BUS ]
                                                                             ├─► M4 Stud with Star Washer: Bottom Chassis
                                                                             ├─► Branch 1: 24V PSU (Earth G)
                                                                             ├─► Branch 2: Heated Bed Aluminum Plate
                                                                             ├─► Branch 3: Chamber Heater Metal Shroud
                                                                             └─► Branch 4: Printer Frame Extrusions
```

---

### 4.4 Dual Hardware Thermal Cutoff (128°C + 105°C) Safety Sub-Circuit

```
========================================================================================================
             DUAL HARDWARE THERMAL CUTOFF SUB-CIRCUIT (SERIES FAIL-SAFE DEFENSE)
========================================================================================================

    Switched AC Line
    (From SSR Term 2)
           │
           │  14 AWG High-Temp Silicone Wire (UL3239, 200°C)
           ▼
    ┌──────────────┐
    │ High-Temp    │
    │ Crimp Sleeve │
    └──────┬───────┘
           │
           ▼
    ┌────────────────────────────────────────────────────────┐
    │ ONE-SHOT THERMAL CUTOFF (TCO) PELLET                   │
    │ Rating: 128°C, 250V AC, 15A (Schott / SEFUSE SF129E)   │
    │ Function: Irreversible melting of thermal pellet       │
    │ Clamped directly against aluminum PTC heat sink base   │
    └──────────────────────┬─────────────────────────────────┘
                           │
                           │  Solid Nickel / High-Temp Crimp
                           ▼
    ┌────────────────────────────────────────────────────────┐
    │ AUTO-RESETTING SNAP-ACTION THERMOSTAT (KSD301)         │
    │ Rating: 105°C NC, 250V AC, 16A                         │
    │ Function: Opens contact at 105°C; auto-resets at 85°C  │
    │ Surface-mounted with thermal pad to air plenum casing  │
    └──────────────────────┬─────────────────────────────────┘
                           │
                           │  14 AWG High-Temp Silicone Wire
                           ▼
    ┌────────────────────────────────────────────────────────┐
    │ PTC HEATING ELEMENT INLET TERMINAL                     │
    │ Continuous 870W–900W / Peak 1,140W @ 120V AC           │
    └────────────────────────────────────────────────────────┘
```

---

### 4.5 Under-Bed Dual 5015 Fan & Carbon Scrubber Harness

```
========================================================================================================
             UNDER-BED DUAL 5015 FAN & CARBON SCRUBBER HARNESS
========================================================================================================

  Mainboard PA2 Connector (Fan 2)
  ┌───────────────────────────────┐
  │ Pin 1: +24V DC                ├────────────┐ 22 AWG Red
  │ Pin 2: Switched GND (MOSFET)  ├──────────┐ │ 22 AWG Black
  └───────────────────────────────┘          │ │
                                             │ │
           ┌─────────────────────────────────┼─┘
           │                                 │
           ▼                                 ▼
  ┌──────────────────┐              ┌──────────────────┐
  │ BLOWER 1: 5015   │              │ BLOWER 2: 5015   │
  │ (Left Scrubber)  │              │ (Right Scrubber) │
  │ 24V @ 0.18A      │              │ 24V @ 0.18A      │
  │ [+] Red  [-] Blk │              │ [+] Red  [-] Blk │
  └────────┬────┬────┘              └────────┬────┬────┘
           │    │                            │    │
           └────┼────────────────────────────┘    │  (Wired in Parallel)
                └─────────────────────────────────┘  (Total Current = 0.36A)
```

---

## 5. Solid State Relay (SSR) Selection & Thermal Management

### 5.1 Industrial Zero-Cross SSR Specifications

When operating or interfacing the Solid State Relay for the chamber heater, builders must adhere to industrial switching standards:
- **Zero-Crossing Switching:** The SSR must switch AC power at the zero-voltage crossing point of the AC sine wave. Random-turn-on SSRs generate intense electromagnetic interference (EMI) that can corrupt high-speed CAN bus packets on `can0` and `scanner`.
- **Triac / Back-to-Back SCR Output:** Prefer back-to-back thyristor (SCR) architectures (e.g. Crydom D2425/D2450 or Omron G3NA-220B) over cheap triac modules. SCRs provide superior surge current ratings ($I_{TSM} \ge 250\text{ A}$) to handle PTC cold inrush surges without degradation.
- **Genuine Certification:** Beware of counterfeit Fotek SSR-25DA units sold online, which frequently contain undersized 10A triacs that overheat and fail shorted under continuous 9.5A loads. Purchase only authentic Crydom, Omron, or genuine authorized Fotek units.

### 5.2 SSR Thermal Dissipation (1.2–1.5 W/A) & Chassis Heatsink Mounting

Internal forward voltage drops across conducting thyristors generate substantial waste heat:
$$P_{dissipated} = V_{forward} \cdot I_{RMS} \approx 1.3\text{ V} \times 9.5\text{ A} = \mathbf{12.35\text{ W}}$$

#### Mandatory Mounting Protocol:
1. **Never mount an SSR floating in free stagnant air.** Without conduction cooling, internal junction temperature will exceed $125^\circ\text{C}$ within 10 minutes, leading to thermal runaway and permanent short-circuit failure.
2. **Thermal Interface Material (TIM):** Apply an even, paper-thin coat of non-conductive thermal paste (or a pre-cut silicone thermal interface pad) across the SSR's aluminum baseplate.
3. **Chassis Fastening:** Bolt the SSR directly against the printer's lower aluminum chassis bottom plate using two M4 machine screws with thread-locking compound. The entire 2mm bottom plate acts as a massive heat sink, keeping SSR case temperature below $45^\circ\text{C}$.

### 5.3 DC Control Signal Driving from Dedicated CAN Node (`hot_mcu:PA0`)

The dedicated STM32 microcontroller on the Sovol SV08 Max chamber module drives the SSR control input natively:
- The module's internal optocoupler driver is mapped to GPIO **`hot_mcu:PA0`**.
- If an external industrial SSR (such as a Crydom D2425 or Omron G3NA) is used, its DC control input is triggered from `hot_mcu:PA0` (Terminal 3 positive) and module ground `GND` (Terminal 4 negative).
- At 3.3V, the SSR's optocoupler LED draws between 4.5 mA and 6.5 mA, well within the STM32 pin's 20 mA maximum rating, ensuring clean, latch-free switching.
- Set `pwm_cycle_time: 0.100` in `config/chamber_heater.cfg` to establish a 10 Hz zero-crossing PWM cycle, which provides smooth proportional heating over 50 Hz / 60 Hz mains cycles without emitting high-frequency EMI onto the CAN bus.

---

## 6. Dual Hardware Thermal Protection Loops

### 6.1 128°C One-Shot Thermal Cutoff Pellet (Schott/SEFUSE 15A 250V)
- **Part Number:** Schott SEFUSE SF129E or SF128E ($128^\circ\text{C}$ functioning temperature, $102^\circ\text{C}$ holding temperature, $250\text{V}\text{ AC}, 15\text{A}$).
- **Operating Principle:** Contains a solid organic thermal pellet that melts irreversibly if the local temperature reaches $128^\circ\text{C}$. When melted, a pre-loaded internal spring snaps the electrical contacts open, permanently interrupting AC Live power.
- **Termination:** NEVER solder directly to a thermal cutoff fuse; the soldering iron heat will trip the pellet during assembly. Terminate using high-temperature nickel-plated crimp splices or screw barrier blocks.

### 6.2 105°C Auto-Resetting Bi-Metal Thermostat Switch (KSD301 NC)
- **Part Number:** KSD301 Normally Closed (NC) snap-action disc thermostat ($105^\circ\text{C}$ trip, $\approx 85^\circ\text{C}$ reset, $250\text{V}\text{ AC}, 16\text{A}$).
- **Operating Principle:** A calibrated bimetallic disc snaps convex to concave when air plenum temperatures exceed $105^\circ\text{C}$, breaking contact. Once circulation cools the plenum back down to $85^\circ\text{C}$, the disc snaps back closed.
- **Role:** Protects the 3D-printed enclosure ductwork and filtration media against air stagnation if the circulation blowers fail while the heater is active.

### 6.3 Physical Mounting, Mechanical Clamping & Thermal Coupling to PTC Fins
- The $128^\circ\text{C}$ one-shot fuse is clamped mechanically against the aluminum root plate of the PTC heating core using an aluminum bracket and high-temperature thermal compound.
- The $105^\circ\text{C}$ KSD301 thermostat is mounted with its sensing face directly in the discharge plenum directly downstream of the PTC element.
- Both devices are wired in direct electrical series with the switched AC Live line coming from SSR Terminal 2.

---

## 7. Protective Earth (PE) Grounding & Mechanical Installation

### 7.1 Equipotential Ground Bonding & Serrated Star-Washer Protocol (<0.1Ω)

```
  STAR WASHER GROUND BONDING DETAIL
  ==============================================================================
   (Bolt Head M4) ──► [ Flat Washer ]
                           │
                      [ 14 AWG Ring Terminal (PE Wire) ]
                           │
                      [ SERRATED EXTERNAL-TOOTH STAR WASHER ] ◄── Bites through anodization!
                           │
  ────────────────────[ BARE ALUMINUM CHASSIS / FRAME ]─────────────────────────
  ==============================================================================
```

1. **Anodization Hazard:** Sovol SV08 aluminum extrusions and bottom chassis plates feature a hard-anodized surface layer that is electrically non-conductive ($> 1\text{ M}\Omega$). Fastening a smooth ground ring terminal against anodized aluminum will produce an open ground fault!
2. **Serrated Star Washers:** Always place an **external-tooth serrated star lock washer (DIN 6798A)** directly between the crimped ring terminal and the chassis aluminum. When the M4 machine screw is torqued to $2.0\text{ N}\cdot\text{m}$, the hardened teeth pierce through the non-conductive oxide layer into the bare metallic aluminum substrate.
3. **Verification Standard:** Measure resistance with a low-resistance multimeter between the outer metal shroud of the chamber heater and the earth pin of the main AC wall inlet plug. Resistance must be **$< 0.1\ \Omega$** before plugging into mains power.

### 7.2 Wire Sizing, High-Temperature Silicone Insulation & Ferrule Standards
- **AC Mains Lines (Live, Neutral, PE):** Use **14 AWG ($2.08\text{ mm}^2$)** ultra-flexible stranded copper wire insulated with high-temperature silicone rubber (rated for $200^\circ\text{C}, 600\text{V}$, UL3239 or UL3135).
- **DC Control Lines:** Use 22 AWG or 24 AWG stranded wire.
- **Ferrule Crimp Standards:** Every stranded wire entering a terminal block, WAGO connector, or SSR clamp must be crimped using a calibrated ratcheting hexagonal crimper and insulated bootlace ferrules (DIN 46228-4).
- **No Fork/Spade Terminals:** Vibrations from CoreXY motion can loosen screw clamps and allow fork terminals to slip out. Use exclusively closed ring lugs or captive ferrules.

### 7.3 Electronics Bay Routing, Cable Glands (PG7/PG9) & EMI Isolation from CAN Bus
1. **Cable Glands:** When passing high-voltage AC cables through sheet metal or acrylic bulkheads, use **PG7 or PG9 nylon compression cable glands** with rubber gaskets. Never pass wires through unlined bare metal cutouts.
2. **EMI Separation:** Run high-power AC cables along the bottom perimeter extrusion, physically separated by at least **$50\text{ mm}$** from the CAN bus umbilical and probe signal lines.
3. **Right-Angle Crossings:** Where AC lines and CAN data cables must intersect, route them at strict **90° perpendicular angles** to minimize inductive magnetic coupling.

---

## 8. Under-Bed Carbon Scrubber & 7mm Slot Jet Assembly

### 8.1 Dual 24V 5015 Blower Integration & Parallel Wiring Harness
- Two high-static-pressure 24V 5015 radial blowers (rated $\ge 4.5\text{ CFM}$ and $\ge 25\text{ mm H}_2\text{O}$) are mounted directly beneath the heated bed inside the recirculating duct assembly.
- The blowers are wired in parallel into a single 2-pin JST-XH connector terminating at motherboard port **`PA2`**.
- Drawing a combined current of $0.36\text{ A}$, the blowers operate quietly while generating sufficient pressure to overcome activated carbon pellet bed flow resistance.

### 8.2 Activated Carbon Canister Media (Anycubic AirPure) & Under-Bed Jet Placement
- The scrubber canister accepts acid-free virgin coconut shell activated carbon pellets (e.g. Anycubic AirPure or Nevermore carbon). Never use acid-washed aquarium carbon, as released acid vapors will rapidly corrode linear rails and lead screws.
- Air discharge is directed through a calibrated **7mm high-aspect-ratio slot jet** positioned beneath the bed, ejecting heated, scrubbed air upward across the build volume to eliminate thermal stratification.

---

## 9. Step-by-Step Commissioning & Safety Verification Protocol

### 9.1 Phase 1: Cold De-Energized Resistance & Ground Bond Verification
1. **Ensure AC power cord is UNPLUGGED.**
2. Set multimeter to low resistance mode ($200\ \Omega$ scale).
3. Measure resistance from the chamber heater aluminum shroud to the earth pin of the IEC AC power inlet.
   - **Specification:** **$< 0.10\ \Omega$**. If higher, re-torque star-washer ground lugs.
4. Measure resistance from AC Live to AC Neutral at the inlet (with switch ON, SSR off).
   - **Specification:** Infinite open circuit ($OL$).
5. Measure resistance across the series thermal fuse + thermostat terminals.
   - **Specification:** **$< 0.5\ \Omega$** (Closed circuit).
6. Measure CAN bus differential termination resistance across `CAN_H` and `CAN_L`:
   - Place multimeter probes across CAN_H and CAN_L terminals on the U2C V2.1 or chamber module connector.
   - **Specification:** **$60\ \Omega \pm 3\ \Omega$** (PASS: $120\ \Omega \parallel 120\ \Omega = 60\ \Omega$).
   - **Diagnostic:** If the multimeter reads **$\approx 40\ \Omega$**, three terminators are active ($120/3 = 40\ \Omega$). Remove the 120Ω termination jumper shunt from the `hot_mcu` board (or EBB36) to restore nominal 60Ω impedance.

### 9.2 Phase 2: DC Control Logic & Fan Function Test
1. Connect host USB and apply 24V DC power (leave AC wall plug disconnected).
2. Test CAN bus connectivity to `hot_mcu`:
   In host terminal, verify `hot_mcu` is recognized over `can0`:
   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
   ```
   Confirm `can0` reports the UUID for the chamber module node alongside `can0` (EBB36) and `scanner` (Cartographer).
3. Test module recirculation blower on `hot_mcu:PA1`:
   ```gcode
   SET_FAN_SPEED FAN=chamber_filter SPEED=0.5
   SET_FAN_SPEED FAN=chamber_filter SPEED=1.0
   SET_FAN_SPEED FAN=chamber_filter SPEED=0.0
   ```
   Confirm smooth PWM speed modulation and immediate fan response over CAN bus.
4. Test chamber heater trigger signal via Klipper console (AC still unplugged):
   ```gcode
   SET_HEATER_TEMPERATURE HEATER=chamber TARGET=35
   ```
   Verify that the LED indicator on the SSR begins pulsing at 10 Hz (controlled via `hot_mcu:PA0`).
   ```gcode
   SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0
   ```
   Verify that the SSR LED turns off immediately.

### 9.3 Phase 3: AC Mains Power-On & Single-Element Isolation Test
1. Plug the printer into a GFCI-protected 120V household receptacle.
2. In Klipper console, verify that the chamber thermistor displays ambient room temperature ($20^\circ\text{C} - 25^\circ\text{C}$).
3. Command a modest chamber target:
   ```gcode
   SET_CHAMBER TARGET=35
   ```
4. Confirm:
   - The dual 5015 circulation blowers engage immediately.
   - The SSR indicator LED begins pulsing at 10 Hz.
   - Warm air exhausts smoothly from the 7mm under-bed jet.
   - Chamber temperature climbs steadily without overshoot.
   - Shut off heating: `SET_CHAMBER TARGET=0`.

### 9.4 Phase 4: Klipper `[verify_heater]` Thermal Runaway Emulation Test
1. With chamber heating active, simulate a sensor failure (or temporarily raise `check_gain_time` threshold during bench testing).
2. Verify that Klipper raises an immediate error and shuts down heater power:
   `Heater chamber not heating at expected rate` or `ADC out of range`.
3. Verify that the SSR drops out immediately upon firmware shutdown.

### 9.5 Phase 5: Branch Circuit Load Test (Concurrent Bed + Chamber Heating)
1. Set up an inline AC clamp meter or Kill-A-Watt power meter at the wall receptacle.
2. Execute the staged heating routine:
   ```gcode
   SET_HEATER_TEMPERATURE HEATER=heater_bed TARGET=100
   ```
   Observe peak current during bed ramp: $\approx 6.7\text{ A}$ ($800\text{ W}$).
3. Once the bed stabilizes, command chamber heating:
   ```gcode
   SET_CHAMBER TARGET=60
   ```
4. Observe total combined branch current:
   - Total current should settle at **$11.2\text{ A} - 11.8\text{ A}$ ($1,340\text{ W} - 1,415\text{ W}$)**.
   - Confirm that the residential 15A breaker remains cool and closed without tripping.

---

## 10. Maintenance & Troubleshooting Diagnostic Matrix

```
┌─────────────────────────────────┬───────────────────────────────┬────────────────────────────────────────────────────────┐
│ Symptom / Error Message         │ Probable Root Cause           │ Corrective Action / Verification                       │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ Chamber does not heat; SSR LED  │ 1. CAN node / pin misconfig.  │ 1. Check canbus_uuid and pin mapping (hot_mcu:PA0).    │
│ does not illuminate.            │ 2. CAN bus connection failure.│ 2. Verify hot_mcu on can0 via canbus_query.py.         │
│                                 │ 3. Reversed polarity on DC    │ 3. Verify SSR Term 3 connects to (+) and Term 4 to (-).│
│                                 │    control input (Term 3/4).  │ 4. Measure 3.3V DC across Term 3 & 4 with DMM.         │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ SSR LED illuminates bright red, │ 1. Blown 128°C thermal fuse.  │ 1. Unplug AC cord and measure continuity across TCO.   │
│ but PTC element remains cold.   │ 2. Open 105°C thermostat.     │ 2. If open, replace 128°C Schott thermal fuse.         │
│                                 │ 3. Triac failed open circuit. │ 3. Inspect AC Line wiring at WAGO 221 splitter blocks. │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ Chamber temperature runs away;  │ Solid State Relay triac has   │ 1. Shut off main AC switch immediately!                │
│ heater remains on when target=0.│ failed short-circuit.         │ 2. Replace SSR with genuine Crydom or certified unit.  │
│                                 │                               │ 3. Verify thermal compound was applied beneath SSR.    │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ Household 15A circuit breaker   │ Simultaneous 100% bed and     │ 1. Enforce staged heating in START_PRINT macro.        │
│ trips during machine preheating.│ chamber ramp overloading 15A. │ 2. Verify max_power: 0.85 in config/chamber_heater.cfg.│
│                                 │                               │ 3. Check for ground fault leakage with megohmmeter.    │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ Klipper throws: "ADC out of     │ Thermistor disconnected, open │ 1. Check 2-pin JST sensor connection at MCU port.      │
│ range" on chamber sensor.       │ circuit, or pinched wire.     │ 2. Measure thermistor resistance (100kΩ @ 25°C).       │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ Scrubber fans (PA2) do not spin │ Blown mainboard MOSFET or     │ 1. Test port with multimeter: SET_FAN_SPEED SPEED=1.0. │
│ or spin at reduced speed.       │ reversed fan polarity.        │ 2. Check JST-XH crimp pins on 22 AWG fan harness.      │
├─────────────────────────────────┼───────────────────────────────┼────────────────────────────────────────────────────────┤
│ CAN frame errors, packet drops, │ 1. 120Ω termination jumper left│ 1. Remove 120Ω jumper from hot_mcu board (stub node). │
│ or bus impedance reads ~40Ω.    │    installed on hot_mcu board. │ 2. Verify multimeter reads 60Ω across CAN_H and CAN_L.│
│                                 │ 2. Stub line length > 100mm.   │ 3. Shorten stub harness or twist CAN_H/CAN_L tightly. │
└─────────────────────────────────┴───────────────────────────────┴────────────────────────────────────────────────────────┘
```

---
*Document certified for Mainline Klipper on Sovol SV08 CoreXY.*
