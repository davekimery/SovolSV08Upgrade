# Sovol SV08 Mainline Klipper, RapidBurner v8, Cartographer V4 & BTT HDMI5 Master Commissioning Guide

**Target Hardware Stack:** Sovol SV08 CoreXY Printer  
**Electronics & Toolhead Upgrades:**  
- **Host System:** Allwinner H616 SoC running Official Mainline Armbian for Sovol SV08 — Debian 13 (`trixie`, Linux 6.18 LTS) / Debian 12 (`bookworm`) with Klipper, Moonraker & KlipperScreen  
- **Display & Audio:** BigTreeTech (BTT) HDMI5 V1.2 (800×480 DSI/HDMI touchscreen) + ALSA HDMI Chime Audio  
- **Host CAN Bridge:** BigTreeTech U2C V2.1 (STM32G0B1 Candlelight firmware) @ 1 Mbps SocketCAN  
- **Toolhead Controller (`can0`):** BigTreeTech EBB36 CAN Gen2 (STM32G0B1) @ 1 Mbps CAN bus  
- **Eddy-Current Probe (`scanner`):** Cartographer V4 CAN (STM32F042 / RP2040) @ 1 Mbps CAN bus  
- **Extruder & Hotend:** LDO Orbiter 2.5 Extruder + 120W Phaetus Rapido X PT1000 Hotend + 0.8mm CHT Nozzle  
- **Kinematics & Motion:** CoreXY Gantry with Mad Mechatronic Monolith Joints, Titanium X-Beam, TMC2209 with `klipper_tmc_autotune` & Sensorless Homing  
- **Nozzle Scrubbing:** Armored Turtle `AT_Brush` Silicone Wiper on Flying Gantry ($Y=358\text{ mm}$, $X \le 348.0\text{ mm}$)  
- **Vibration Sensing:** Dual Accelerometers — ADXL345 on Cartographer V4 (`scanner:PA3`) + LIS2DW on EBB36 Gen2 (`can0:PB12`)  

---

## Table of Contents

1. [System Architecture & Signal Routing](#1-system-architecture--signal-routing)
2. [Part 1: macOS Host eMMC Flashing & Headless Provisioning](#part-1-macos-host-emmc-flashing--headless-provisioning)
   - [1.1 OS Image Selection: Official Armbian Sovol SV08 (Debian 13 Trixie) vs. Stock Sovol Image](#11-os-image-selection-official-armbian-sovol-sv08-debian-13-trixie-vs-stock-sovol-image)
   - [1.2 Flashing Hardware: Dedicated USB eMMC Reader vs. FEL Mode](#12-flashing-hardware-dedicated-usb-emmc-reader-vs-fel-mode)
   - [1.3 BalenaEtcher on macOS: Step-by-Step Block Flashing](#13-balenaetcher-on-macos-step-by-step-block-flashing)
   - [1.4 Pre-Boot Wi-Fi Configuration & Headless First Boot](#14-pre-boot-wi-fi-configuration--headless-first-boot)
   - [1.5 Initial SSH Access & KIAUH Mainline Deployment](#15-initial-ssh-access--kiauh-mainline-deployment)
3. [Part 2: Multi-MCU Firmware Compilation & Flashing Sequences](#part-2-multi-mcu-firmware-compilation--flashing-sequences)
   - [2.1 Master Firmware Compilation Reference Matrix](#21-master-firmware-compilation-reference-matrix)
   - [2.2 SV08 Mainboard MCU: STM32F103 (ST-Link + 8KiB Katapult Bootloader)](#22-sv08-mainboard-mcu-stm32f103-st-link--8kib-katapult-bootloader)
   - [2.3 BTT U2C V2.1 CAN Bridge: STM32G0B1 (Candlelight Firmware)](#23-btt-u2c-v21-can-bridge-stm32g0b1-candlelight-firmware)
   - [2.4 Toolhead MCU: BTT EBB36 CAN Gen2 (`can0`: STM32G0B1)](#24-toolhead-mcu-btt-ebb36-can-gen2-can0-stm32g0b1)
   - [2.5 Eddy Probe MCU: Cartographer V4 CAN (`scanner`: STM32F042)](#25-eddy-probe-mcu-cartographer-v4-can-scanner-stm32f042)
   - [2.6 CAN Bus Query & Node UUID Disambiguation](#26-can-bus-query--node-uuid-disambiguation)
4. [Part 3: CAN Bus Infrastructure & Electrical Safety](#part-3-can-bus-infrastructure--electrical-safety)
   - [3.1 BTT U2C V2.1 vs. Stock Companion Board: Thermal & EMI Analysis](#31-btt-u2c-v21-vs-stock-companion-board-thermal--emi-analysis)
   - [3.2 High-Speed 1M Baud Bitrate & Buffer Engineering (`txqueuelen 1024`)](#32-high-speed-1m-baud-bitrate--buffer-engineering-txqueuelen-1024)
   - [3.3 120Ω Termination Jumpers & 60Ω Transmission Line Impedance](#33-120ω-termination-jumpers--60ω-transmission-line-impedance)
   - [3.4 Cold Multimeter Impedance Verification Protocol](#34-cold-multimeter-impedance-verification-protocol)
5. [Part 4: Display, Audio & Hardware Decoupling](#part-4-display-audio--hardware-decoupling)
   - [4.1 BTT HDMI5 V1.2 Installation & Dual Cable Routing](#41-btt-hdmi5-v12-installation--dual-cable-routing)
   - [4.2 Host ALSA HDMI Audio Setup & Sound Asset Placement](#42-host-alsa-hdmi-audio-setup--sound-asset-placement)
   - [4.3 Dual-Path Audio Architecture in `[gcode_macro BEEP]`](#43-dual-path-audio-architecture-in-gcode_macro-beep)
   - [4.4 Safe Removal of Stock 12864 LCD & Modular Decoupling](#44-safe-removal-of-stock-12864-lcd--modular-decoupling)
   - [4.5 Physical Removal of Stock Bed Z-Datum Pressure Switch (`PE12`)](#45-physical-removal-of-stock-bed-z-datum-pressure-switch-pe12)
6. [Part 5: Armored Turtle `AT_Brush` Gantry Mounting & Clearance](#part-5-armored-turtle-at_brush-gantry-mounting--clearance)
   - [5.1 Flying Gantry 2020 Mounting ($Y=358\text{ mm}$) & Gantry-Plane Scrubbing](#51-flying-gantry-2020-mounting-y358text-mm--gantry-plane-scrubbing)
   - [5.2 Mad Mechatronic Clamshell Joint Clearance ($X \le 348.0\text{ mm}$)](#52-mad-mechatronic-clamshell-joint-clearance-x-le-3480text-mm)
   - [5.3 Interactive Calibration via `CALIBRATE_BRUSH_POS`](#53-interactive-calibration-via-calibrate_brush_pos)
   - [5.4 Scrubbing Operational Modes (`touch_prep`, `wipe_only`, `full`)](#54-scrubbing-operational-modes-touch_prep-wipe_only-full)
7. [Part 6: Comprehensive 9-Phase Commissioning Sequence](#part-6-comprehensive-9-phase-commissioning-sequence)
   - [Phase 1: Cold Electrical & 60Ω CAN Termination Checks](#phase-1-cold-electrical--60ω-can-termination-checks)
   - [Phase 2: Host Boot, `can0` Interface & MCU CAN UUID Discovery](#phase-2-host-boot-can0-interface--mcu-can-uuid-discovery)
   - [Phase 3: Stepper Motor Direction Buzz & Sensorless Homing Tuning at 55 mm/s](#phase-3-stepper-motor-direction-buzz--sensorless-homing-tuning-at-55-mms)
   - [Phase 4: Rapido X 120W PID Tuning & Orbiter 2.5 Extrusion Calibration](#phase-4-rapido-x-120w-pid-tuning--orbiter-25-extrusion-calibration)
   - [Phase 5: Thermal Soaking & Quad Gantry Leveling (QGL to $< 0.0075\text{ mm}$)](#phase-5-thermal-soaking--quad-gantry-leveling-qgl-to--00075text-mm)
   - [Phase 6: Cartographer V4 Calibration (Eddy Frequency + Backlash + Touch Mode)](#phase-6-cartographer-v4-calibration-eddy-frequency--backlash--touch-mode)
   - [Phase 7: High-Speed 625-Point Eddy Current Bed Mesh Scan Verification](#phase-7-high-speed-625-point-eddy-current-bed-mesh-scan-verification)
   - [Phase 8: Dual-Chip Input Shaper Calibration & Resonance Testing](#phase-8-dual-chip-input-shaper-calibration--resonance-testing)
   - [Phase 9: OrcaSlicer Setup & First Print Validation at 75 mm³/s](#phase-9-orcaslicer-setup--first-print-validation-at-75-mm³s)
8. [Part 7: Slicer Integration & Troubleshooting Diagnostics](#part-7-slicer-integration--troubleshooting-diagnostics)
   - [7.1 Machine Start & End G-Code (OrcaSlicer / PrusaSlicer)](#71-machine-start--end-g-code-orcaslicer--prusaslicer)
   - [7.2 Master Troubleshooting & Diagnostics Matrix](#72-master-troubleshooting--diagnostics-matrix)

---

## 1. System Architecture & Signal Routing

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                               macOS Flashing Workstation                               │
│                   (Terminal, BalenaEtcher, Homebrew dfu-util, SSH)                     │
└───────────────────────────┬────────────────────────────────┬───────────────────────────┘
                            │ USB 3.0 eMMC Reader / FEL      │ USB-C / SSH Network
                            ▼                                ▼
                ┌───────────────────────┐        ┌───────────────────────┐
                │   SV08 8GB/32GB eMMC  │ ─────► │   SV08 Motherboard    │
                │  (Armbian Trixie 6.18)│ (Slot) │ (Allwinner H616 Host) │
                └───────────────────────┘        └───────────┬───────────┘
                                                             │
                           ┌─────────────────────────────────┼────────────────────────────────┐
                           │ Internal USB                    │ Internal USB                   │ Internal USB / SWD
                           ▼                                 ▼                                ▼
                ┌──────────────────────┐         ┌──────────────────────┐         ┌──────────────────────┐
                │  BTT HDMI5 V1.2 LCD  │         │   BTT U2C V2.1 CAN   │         │ SV08 Mainboard MCU   │
                │  (Touch + HDMI Audio)│         │ (STM32G0B1 Candle)   │         │ (STM32F103 8KiB Kat.)│
                └──────────────────────┘         └──────────┬───────────┘         └──────────────────────┘
                                                            │ [Terminator: 120Ω ON]
                                                            │
                                                            │ 4-Conductor High-Flex Umbilical:
                                                            │ ├─ 2× 18 AWG Silicone (24V + GND from PSU)
                                                            │ └─ 2× 24 AWG Twisted Pair (CAN_H + CAN_L)
                                                            ▼
                                                 ┌──────────────────────┐
                                                 │    BTT EBB36 Gen2    │ [Terminator: 120Ω REMOVED]
                                                 │   (Toolhead MCU)     │ (Pass-through Daisy-Chain Node)
                                                 └──────────┬───────────┘
                                                            │ Stub / Daisy-Chain Extension (< 100mm)
                                                            ▼
                                                 ┌──────────────────────┐
                                                 │   Cartographer V4    │ [Terminator: 120Ω ON]
                                                 │     (CAN Probe)      │ (Bus End-of-Line Terminator)
                                                 └──────────────────────┘
                                                 [Bus Impedance: 120Ω || 120Ω = 60 Ohms]
```

> ### 💡 Chamber Heating & Active Enclosure Integration (Optional Upgrade)
> When integrating the **Sovol SV08 Max Chamber Heater Module** and full acrylic enclosure:
> - **Hardware & Wiring Guide:** See [`docs/sovol_sv08_max_chamber_heater_wiring_guide.md`](./sovol_sv08_max_chamber_heater_wiring_guide.md) for 110V/220V AC wiring, CAN bus control via BTT U2C V2.1 (`can0` / `hot_mcu:PA0`), dual thermal fuses (128°C + 105°C), star-grounding, and branch circuit budgeting.
> - **Thermal & Venting Dynamics:** See [`docs/enclosure_thermal_and_venting_analysis.md`](./enclosure_thermal_and_venting_analysis.md) for heat transfer equations ($UA_{eff} \approx 8.80\text{ W/K}$), equilibrium tables, and active venting requirements for PLA via `fan3` on mainboard pin `PA2`.

---

## Part 1: macOS Host eMMC Flashing & Headless Provisioning

### 1.1 OS Image Selection: Official Armbian Sovol SV08 (Debian 13 Trixie) vs. Stock Sovol Image

The factory Sovol SV08 operating system is built on a deprecated 32-bit/64-bit hybrid Allwinner Linux 4.9/5.16 kernel laden with outdated Python shims, proprietary daemon wrappers, and a frozen Klipper build that breaks whenever upstream packages are updated.

Early SV08 mainline conversions required flashing a generic BigTreeTech CB1 Debian 11/12 image and manually replacing device tree (`.dtb`) files and `BoardEnv.txt` overlays. Today, the **Sovol SV08 is natively supported in mainline Armbian** (`config/boards/sovol-sv08.csc`, merged via `armbian/build#10255` and maintained by Aleksei/`lexfrei`, replacing the retired `sovobian` project).

Upgrading to the **Official Armbian Sovol SV08 Image (Debian 13 `trixie` + Linux 6.18 LTS)** delivers:
1. **Dedicated Sovol SV08 Device Tree (`sun50i-h616-sovol-sv08.dtb`):** Pre-configured specifically for the SV08 host board out of the box—clocks the onboard eMMC (`&mmc2`) at the exact vendor-validated **45 MHz** (`max-frequency = <45000000>`, 8-bit bus width) for rock-solid eMMC reliability and automatically enables the `uart3-pi` overlay without any manual `BoardEnv.txt` hacks.
2. **macOS-Native FAT32 Boot Partition (`BOOT`):** Formats `/boot` as FAT32 (`BOOT_FS_LABEL="BOOT"`), allowing macOS Finder to mount `/Volumes/BOOT` natively after flashing so you can pre-configure Wi-Fi before first boot.
3. **Modern Linux 6.18 LTS Kernel & Pure SocketCAN:** Native in-kernel `gs_usb` driver support for the BTT U2C V2.1, high-resolution timer interrupt handling, and deterministic USB packet scheduling.
4. **Debian 13 (`trixie`) & Python 3 Compatibility:** Full compatibility with KIAUH, Mainline Klipper, Moonraker, Mainsail, KlipperScreen, `klipper_tmc_autotune`, Cartographer V4, and Klippain Shake&Tune, plus direct `apt` access to `can-utils`, `dfu-util`, `alsa-utils`, and `feh`.

**Recommended Official Image Asset:**
- **Download Page:** [**Official Armbian Sovol SV08 Board Page (`https://armbian.com/boards/sovol-sv08`)**](https://armbian.com/boards/sovol-sv08)
- **Direct Image File:** Download the latest **Trixie Current Minimal** rolling release from the official Armbian board page (e.g., `Armbian_community_26.11.0-trunk.100_Sovol-sv08_trixie_current_6.18.57_minimal.img.xz`).
  - *Note on `armbian.com` vs. GitHub Community Releases:* Both pull from the same official Armbian `sovol-sv08` build pipeline; the image on `https://armbian.com/boards/sovol-sv08` (`trunk.100` / kernel `6.18.57`) is simply the newest rolling build (ahead of the `trunk.95` / `6.18.56` snapshot on the GitHub community releases mirror). Always prefer the newer `trunk` build from the official Armbian SV08 board page.

---

### 1.2 Flashing Hardware: Dedicated USB eMMC Reader vs. FEL Mode

#### Method A: Dedicated USB 3.0 eMMC Reader (Recommended)
This is the fastest, cleanest, and most reliable method on macOS.
- **Hardware required:** Makerbase MKS eMMC-Adapter V2, BTT eMMC Reader, or standard multi-pin eMMC USB 3.0 reader.
- **Procedure:**
  1. Power off the SV08 and unplug the AC power cord.
  2. Open the electronics compartment cover on the bottom plate.
  3. Locate the small eMMC daughterboard seated on the motherboard socket. Remove the 2 retaining screws and gently lift both edges straight up to disengage the high-density board-to-board connector (note the orientation arrow on the board/module).
  4. Seat the eMMC daughterboard into the USB eMMC reader, aligning the orientation arrow / pin 1.
  5. Plug the USB eMMC reader into your Mac (use a certified USB-C to USB-A adapter if on Apple Silicon MacBooks).
  6. **CRITICAL macOS DIALOG:** macOS will pop up an alert stating:  
     `"The disk you attached was not readable by this computer."`  
     **Click "Ignore".**  
     *Warning:* **NEVER** click "Initialize..." or format the drive in macOS Disk Utility. macOS cannot natively parse ext4 Linux partitions, but raw block-level writing via BalenaEtcher requires the unmounted raw disk.

#### Method B: Zero-Hardware Unbricking via Allwinner H616 FEL Mode & MicroSD Bypass
If you do not have a dedicated USB eMMC adapter, or if the eMMC is soft-bricked:
1. Install open-source Allwinner utilities on macOS via Homebrew:
   ```bash
   brew install pkg-config libusb sunxi-tools
   ```
2. Locate the **FEL** (or RECOVERY) button/pads adjacent to the Allwinner H616 SoC on the SV08 motherboard.
3. Connect a high-speed USB-C data cable between your Mac and the SV08 host's USB-C OTG maintenance port.
4. Press and hold the **FEL** button on the SV08 board, then plug the USB-C cable into your Mac (or power on 24V standby power while holding FEL). Release the button after 3 seconds.
5. In macOS Terminal, verify the FEL connection:
   ```bash
   sunxi-fel version
   ```
   *Expected output:* `AWUSBFEX soc=00001823(H616) ...`
6. **MicroSD Bypass Alternative:** If FEL mode is inconvenient, burn the Armbian image to a standard MicroSD card using BalenaEtcher on Mac. Insert the card into the SV08's external TF card slot. The Allwinner H616 boot ROM checks the external SD slot before eMMC. Once booted from MicroSD, SSH in and clone the running OS to the internal eMMC via:
   ```bash
   sudo armbian-install
   # Or raw block clone:
   # sudo dd if=/dev/mmcblk1 of=/dev/mmcblk0 bs=4M status=progress conv=fsync
   ```

---

### 1.3 BalenaEtcher on macOS: Step-by-Step Block Flashing

BalenaEtcher performs raw sector-by-sector writing and bitstream verification on Apple Silicon (M1–M4) and Intel Macs.

1. **Grant macOS Permissions:**
   - In macOS, navigate to **System Settings > Privacy & Security > Full Disk Access**.
   - Verify that **balenaEtcher** is toggled ON (required to write to physical raw block devices `/dev/rdiskN`).
2. **Execute Flashing:**
   - Launch **balenaEtcher** (or **Armbian Imager** / **Raspberry Pi Imager**).
   - Click **Flash from file** $\rightarrow$ select your downloaded `Armbian_community_26.11.0-trunk.100_Sovol-sv08_trixie_current_6.18.57_minimal.img.xz` file (no need to manually extract `.xz` first).
   - Click **Select target** $\rightarrow$ choose the eMMC reader drive.
     - *Safety Check:* Look for the drive corresponding to the eMMC capacity (~8.0 GB, 16.0 GB, or 32.0 GB). Ensure you do **NOT** select your macOS system drive (`Macintosh HD`) or external Time Machine backup drives.
   - Click **Flash!**.
   - Enter your macOS local administrator password when prompted by the helper tool.
   - BalenaEtcher will decompress the image on-the-fly, stream the raw sectors, and execute a cryptographic SHA verification pass.
3. **Safe Removal:**
   - Once BalenaEtcher displays **Flash Complete!**, close the application.
   - Open macOS Terminal and ensure the disk is unmounted:
     ```bash
     diskutil list
     diskutil eject /dev/diskN  # Replace N with the eMMC disk identifier
     ```
   - Unplug the USB eMMC reader.

---

### 1.4 Pre-Boot Wi-Fi Configuration & Headless First Boot

#### Optional: Pre-Configuring Wi-Fi on macOS (`/Volumes/BOOT`)
Because the official Armbian `sovol-sv08` board configuration formats the boot partition as FAT32 with label `BOOT`, macOS mounts it natively in Finder:
1. Re-insert the flashed USB eMMC reader into your Mac (click **Ignore** if macOS warns about the second ext4 partition, while Finder mounts the FAT32 **`BOOT`** volume at `/Volumes/BOOT`).
2. In `/Volumes/BOOT`, rename (or copy) **`armbian_first_run.txt.template`** to **`armbian_first_run.txt`** (removing the `.template` extension).
3. Open `/Volumes/BOOT/armbian_first_run.txt` in a plain-text editor (or `nano /Volumes/BOOT/armbian_first_run.txt` in Terminal) and configure the Wi-Fi block:
   ```ini
   FR_general_delete_this_file_after_completion=1
   FR_net_change_defaults=1
   FR_net_wifi_enabled=1
   FR_net_wifi_ssid='YOUR_2.4GHZ_WIFI_SSID'
   FR_net_wifi_key='YOUR_WIFI_PASSWORD'
   FR_net_wifi_countrycode='US'
   ```
4. Save the file and safely eject `/Volumes/BOOT` (`diskutil eject /Volumes/BOOT`).

#### Hardware Reinstallation & First Boot
1. Align the eMMC module carefully over the socket on the SV08 motherboard (matching the orientation arrow) and press down firmly until the connector clicks into place, then reinstall the 2 small retaining screws.
2. Connect an Ethernet cable from the SV08 to your local router (recommended for first boot if you skipped `armbian_first_run.txt`).
3. Connect power and switch on the SV08.
4. **First Boot Initialization:** Wait **90 to 120 seconds**. Armbian automatically expands the root ext4 partition across the full eMMC capacity and generates SSH host keys.

---

### 1.5 Initial SSH Access & KIAUH Mainline Deployment

#### Discovering the Printer on macOS
Open macOS Terminal:
```bash
# Check default Armbian mDNS hostname for the sovol-sv08 board
ping -c 3 sovol-sv08.local

# Or check your router's DHCP client list / sweep local subnet via nmap
nmap -sn 192.168.1.0/24
```

#### Initial SSH Connection & First-Boot Account Setup Wizard (`root` $\rightarrow$ `sovol`)
On a freshly flashed official Armbian Minimal image, the initial first-boot login is `root`:
```bash
ssh root@sovol-sv08.local
# Or: ssh root@192.168.1.XXX
```
- **Default One-Time Credentials:** User `root`, Password **`1234`**.
- **Interactive Armbian First-Boot Wizard:** Immediately upon logging in, Armbian will walk you through 3 prompts:
  1. **New `root` password:** Enter and confirm a new password for `root`.
  2. **Default shell:** Select **`bash`**.
  3. **Create a normal user account:** **Enter `sovol` as the username** (and set your chosen password and display name).
     > [!IMPORTANT] **Why You Must Name the User `sovol`**
     > Every path across [`config/printer.cfg`](file:///Users/davekimery/Code/SovolSV08Upgrade/config/printer.cfg), [`config/Macro.cfg`](file:///Users/davekimery/Code/SovolSV08Upgrade/config/Macro.cfg), [`config/moonraker.conf`](file:///Users/davekimery/Code/SovolSV08Upgrade/config/moonraker.conf), and [`config/KlipperScreen.conf`](file:///Users/davekimery/Code/SovolSV08Upgrade/config/KlipperScreen.conf) (e.g., `/home/sovol/printer_data/...`, `/home/sovol/klippy-env/...`, `/home/sovol/klipper_tmc_autotune`) is pre-configured for `/home/sovol`. Naming your user `sovol` during Armbian's setup wizard guarantees 100% drop-in compatibility with zero path edits!
- Once the wizard finishes, log out of `root` (`exit`) and log back in as **`sovol`** for all remaining steps (KIAUH refuses to run as `root`):
  ```bash
  ssh sovol@sovol-sv08.local
  ```

#### Post-Boot Wi-Fi Setup (if Ethernet was used initially)
```bash
sudo nmtui
# Select "Activate a connection" -> Choose SSID -> Enter password -> Activate
ip -br addr show wlan0
```

#### System Updates & KIAUH Installation
```bash
# Update base Debian 13 (Trixie) repositories
sudo apt update && sudo apt upgrade -y
sudo apt install -y git curl wget build-essential libusb-1.0-0-dev pkg-config can-utils dfu-util alsa-utils feh

# Clone KIAUH
cd ~
git clone https://github.com/dw-0/kiauh.git

# Launch KIAUH
./kiauh/kiauh.sh
```

In KIAUH, install in sequence:
1. `1) [Install]` $\rightarrow$ `1) [Klipper]` (Select Python 3.x, 1 instance)
2. `1) [Install]` $\rightarrow$ `2) [Moonraker]`
3. `1) [Install]` $\rightarrow$ `3) [Mainsail]` (or Fluidd)
4. `1) [Install]` $\rightarrow$ `4) [KlipperScreen]`
5. `4) [Advanced]` $\rightarrow$ `8) [G-Code Shell Command]` (Required for HDMI audio chimes `hdmi_beep` and on-screen Shake&Tune graph popup `show_shaketune_graph`)

#### Host Klipper Extensions (`klipper_tmc_autotune`, `cartographer-klipper`, & `Klippain Shake&Tune`)
Run the three official host installers so Klipper recognizes `[autotune_tmc]`, `[scanner]`, and `[shaketune]`:
```bash
# 1. Klipper TMC Autotune
wget -O - https://raw.githubusercontent.com/andrewmcgr/klipper_tmc_autotune/main/install.sh | bash

# 2. Cartographer V4 Klipper Plugin
git clone https://github.com/Cartographer3D/cartographer-klipper.git ~/cartographer-klipper
~/cartographer-klipper/install.sh

# 3. Klippain Shake&Tune (Belt Tension Comparison, Shaper & Vibrations Graphs)
wget -O - https://raw.githubusercontent.com/Frix-x/klippain-shaketune/main/install.sh | bash
```

---

## Part 2: Multi-MCU Firmware Compilation & Flashing Sequences

### 2.1 Master Firmware Compilation Reference Matrix

| Parameter | SV08 Mainboard MCU | BTT U2C V2.1 | BTT EBB36 Gen2 | Cartographer V4 |
| :--- | :--- | :--- | :--- | :--- |
| **Klipper MCU ID** | `[mcu]` | N/A (Host USB Bridge) | `[mcu can0]` | `[mcu scanner]` |
| **Architecture** | STMicroelectronics STM32 | STMicroelectronics STM32 | STMicroelectronics STM32 | STMicroelectronics STM32 |
| **Processor Model** | STM32F103 | STM32G0B1 | STM32G0B1 | STM32F042 |
| **Bootloader Offset** | **8KiB bootloader** (Katapult) | 0KiB (DFU system) | **8KiB bootloader** | **8KiB bootloader** |
| **Clock Reference** | 8 MHz crystal | 8 MHz crystal | 8 MHz crystal | 8 MHz crystal |
| **Comm Interface** | USB (PA11/PA12) | Candlelight (`gs_usb`) | CAN bus (PB12/PB13) | CAN bus (PB8/PB9) |
| **CAN Bus Speed** | N/A | 1,000,000 baud | 1,000,000 baud | 1,000,000 baud |
| **Flashing Method** | ST-Link V2 (Katapult) → `flashtool.py` (USB) | `dfu-util` (USB DFU) | `flashtool.py` (over CAN) | `flashtool.py` (over CAN) |

---

### 2.2 SV08 Mainboard MCU: STM32F103 (ST-Link + 8KiB Katapult Bootloader)

The SV08 mainboard (`STM32F103RET6` / `stm32f103xe`) communicates directly with the Allwinner H616 host over an internal USB trace (`PA11/PA12`) and ships with Sovol's factory MCU firmware (e.g., `v0.12.0-6-gbae6898-dirty-...-SPI-XI`).

> **No MicroSD Bootloader:** The SV08's TF/MicroSD card slot connects to the **Allwinner H616 Linux host** (for booting OS images), **not** to the `STM32F103` printer MCU. Copying `klipper.bin` onto a MicroSD card is silently ignored, and a `28KiB` SD bootloader offset does **not** apply to the SV08.
>
> **Optional Timing:** Mainline Klipper `v0.13.0` still communicates cleanly with Sovol's factory `v0.12.0` mainboard MCU (it only shows a non-blocking `STEPPER_STEP_BOTH_EDGE` deprecation notice). Reflashing `[mcu]` can safely be deferred until convenient.

#### Stage 1: One-Time Katapult Bootloader Flash via ST-Link V2 (SWD)
1. **Power off completely and unplug AC mains.** Never power the mainboard from the 24V PSU while an ST-Link V2's 3.3V line is connected.
2. Wire the **ST-Link V2** to the mainboard's 4-pin SWD header (`3V3`, `GND`, `SWDIO`, `SWCLK`).
3. *(Optional Backup)* Read and save the factory flash image using STM32CubeProgrammer or `st-flash`.
4. Compile **Katapult** for the SV08 mainboard (`cd ~/katapult && make clean && make menuconfig`):
   ```text
   Micro-controller Architecture (STMicroelectronics STM32)  --->
   Processor model (STM32F103)  --->
   Build Katapult deployment application (Do not build)  --->
   Clock Reference (8 MHz crystal)  --->
   Communication interface (USB (on PA11/PA12))  --->
   Application start offset (8KiB offset)  --->
   [*] Support bootloader entry on rapid double click of reset button
   ```
   Build with `make -j4` to generate `~/katapult/out/katapult.bin`.
5. Perform a **Full Chip Erase** via STM32CubeProgrammer (or `st-flash erase`), then flash `katapult.bin` to address **`0x08000000`**.
6. Disconnect the ST-Link V2 before restoring mains power.

> **Direct ST-Link Alternative (No Bootloader):** If you bypass Katapult and flash Klipper directly via ST-Link V2, select `Bootloader offset (No bootloader)` in Klipper `menuconfig` and flash `klipper.bin` to `0x08000000`. Note that every future Klipper MCU update will then require re-attaching the ST-Link V2.

#### Stage 2: Klipper Compilation & USB Flashing via `flashtool.py`
Once the `8KiB` Katapult bootloader is installed, all future mainboard MCU updates happen over the internal USB link with no disassembly:

```bash
cd ~/klipper
make clean
make menuconfig
```

Configure the interactive menu with these exact parameters:
```text
[*] Enable extra low-level configuration options
    Micro-controller Architecture (STMicroelectronics STM32)  --->
    Processor model (STM32F103)  --->
    Bootloader offset (8KiB bootloader)  --->
    Clock Reference (8 MHz crystal)  --->
    Communication interface (USB (on PA11/PA12))  --->
    USB ids  --->
        (1d50) USB vendor ID
        (614e) USB device ID
    GPIO pins to set at micro-controller startup: ()
```
Press `Q` $\rightarrow$ `Y` to save, then compile:
```bash
make -j4
```

Stop Klipper, reboot the mainboard into Katapult (or double-tap the mainboard reset button), and flash over USB:
```bash
sudo systemctl stop klipper
python3 ~/katapult/scripts/flashtool.py -d /dev/serial/by-id/usb-Klipper_stm32f103xe_<ID> -r
ls -la /dev/serial/by-id/
# Confirm usb-katapult_stm32f103xe_<ID> appears, then flash:
python3 ~/katapult/scripts/flashtool.py -d /dev/serial/by-id/usb-katapult_stm32f103xe_<ID> -f ~/klipper/out/klipper.bin
sudo systemctl start klipper
```

Verify USB detection and the updated MCU firmware version:
```bash
ls -la /dev/serial/by-id/
grep "Loaded MCU 'mcu'" ~/printer_data/logs/klippy.log | tail -n 3
```
*Expected device ID format:*
`usb-Klipper_stm32f103xe_36FFDC054755303917531457-if00`

---

### 2.3 BTT U2C V2.1 CAN Bridge: STM32G0B1 (Candlelight Firmware)

The BTT U2C V2.1 converts host USB packets into differential CAN frames. It runs the **Candlelight** open-source firmware, utilizing the native Linux kernel `gs_usb` driver.

#### Initial Inspection
Connect the U2C V2.1 to one of the host USB ports. Check if it is already recognized:
```bash
ip link show can0
# Or:
lsusb | grep -iE "candle|can"
```
If `can0` appears, the U2C V2.1 is already running Candlelight and does not require re-flashing! Proceed to Section 2.4.

#### Re-Flashing / Updating via USB DFU Mode
If the board is blank, corrupted, or running older firmware:
1. Install `dfu-util`:
   ```bash
   sudo apt install -y dfu-util
   ```
2. Unplug the U2C V2.1 from the host.
3. Press and hold the small **BOOT** button on the U2C V2.1 PCB while inserting the USB-C cable into the SV08 host (or your Mac). Release the button after 2 seconds.
4. Verify DFU mode:
   ```bash
   lsusb
   ```
   *Expected output:* `ID 0483:df11 STMicroelectronics STM Device in DFU Mode`
5. Download the verified Candlelight binary for U2C V2.1 (STM32G0B1):
   ```bash
   mkdir -p ~/u2c_firmware && cd ~/u2c_firmware
   wget https://github.com/bigtreetech/U2C/raw/master/firmware/U2C_V2_STM32G0B1.bin
   ```
6. Flash the binary:
   ```bash
   sudo dfu-util -a 0 -d 0483:df11 -s 0x08000000:leave -D U2C_V2_STM32G0B1.bin
   ```
7. Unplug and reconnect the U2C USB cable. Verify kernel binding:
   ```bash
   dmesg | grep -i gs_usb
   ```
   *Expected output:* `gs_usb 1-1.2:1.0: Registered gs_usb device can0`

---

### 2.4 Toolhead MCU: BTT EBB36 CAN Gen2 (`can0`: STM32G0B1)

The BTT EBB36 CAN Gen2 features an STM32G0B1CBT6 MCU, an onboard LIS2DW accelerometer, and drives the Orbiter 2.5 extruder, 120W Rapido X heater, and cooling fans.

#### Step 1: Katapult Bootloader Installation (via USB DFU)
If the board does not have Katapult:
1. Power off, **remove the `USB/CAN` mode jumper** on the EBB36 Gen2, and connect a USB-C data cable from the SV08 host to the **electronics-bay daughterboard's USB-C port** (keep 24V power connected through the adapter when flashing, per BTT documentation).
2. Hold down the **BOOT** button on the EBB36, press and release the **RST** button, then release **BOOT**.
3. Confirm DFU mode:
   ```bash
   lsusb | grep 0483:df11
   ```
4. Clone and configure Katapult:
   ```bash
   cd ~
   git clone https://github.com/Arksine/katapult.git
   cd katapult
   make menuconfig
   ```
   Katapult Configuration:
   ```text
   [*] Enable extra low-level configuration options
       Micro-controller Architecture (STMicroelectronics STM32)  --->
       Processor model (STM32G0B1)  --->
       Build Katapult deployment image (No)  --->
       Clock Reference (8 MHz crystal)  --->
       Communication interface (CAN bus (on PB12/PB13))  --->
       CAN bus speed (1000000)  --->
       Support bootloader entry on rapid double click of reset button (Yes)
       Status LED GPIO pin: (PA13)
   ```
   Compile and flash Katapult (use `mass-erase:force:leave` for a clean write; an `Error during download get_status` after `Submitting leave request...` is normal as the MCU reboots out of DFU):
   ```bash
   make -j4
   sudo dfu-util -a 0 -d 0483:df11 -s 0x08000000:mass-erase:force:leave -D ~/katapult/out/katapult.bin
   ```
5. Power off, disconnect the temporary USB-C cable from the daughterboard, **re-install the `USB/CAN` mode jumper** on the EBB36 Gen2 for CAN mode, and connect the daughterboard's 2-pin `CAN` header (`CAN_H`/`CAN_L`) to the U2C V2.1.

#### Step 2: Klipper Firmware Compilation for EBB36 Gen2
```bash
cd ~/klipper
make clean
make menuconfig
```

Configure exact parameters for EBB36 Gen2 *(Note: Gen2 uses `PB12/PB13`, not the older Gen1 `PB0/PB1`)*:
```text
[*] Enable extra low-level configuration options
    Micro-controller Architecture (STMicroelectronics STM32)  --->
    Processor model (STM32G0B1)  --->
    Bootloader offset (8KiB bootloader)  --->
    Clock Reference (8 MHz crystal)  --->
    Communication interface (CAN bus (on PB12/PB13))  --->
    (1000000) CAN bus speed
    GPIO pins to set at micro-controller startup: ()
```
Compile:
```bash
make -j4
```
The output binary is `~/klipper/out/klipper.bin`.

#### Step 3: Flashing Klipper over CAN Bus via Katapult
With the U2C V2.1 powered and the umbilical connected:
1. Query Katapult devices on the CAN bus:
   ```bash
   python3 ~/katapult/scripts/flashtool.py -i can0 -q
   ```
   *Expected output:*
   `Detected UUID: a1b2c3d4e5f6, Application: Katapult`
2. Flash Klipper to the EBB36 using its detected UUID:
   ```bash
   python3 ~/katapult/scripts/flashtool.py -i can0 -u a1b2c3d4e5f6 -f ~/klipper/out/klipper.bin
   ```
   The script uploads the binary, verifies flash blocks, and triggers an MCU software reset.
3. Verify Klipper runtime query:
   ```bash
   ~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
   ```
   *Expected output:*
   `Found canbus_uuid=a1b2c3d4e5f6, Application: Klipper`
4. Update `config/printer.cfg`:
   ```ini
   [mcu can0]
   canbus_uuid: a1b2c3d4e5f6
   ```

---

### 2.5 Eddy Probe MCU: Cartographer V4 CAN (`scanner`: STM32F042)

The Cartographer V4 CAN probe integrates an STM32F042 MCU, an onboard ADXL345 accelerometer, and an eddy-current coil.

#### Factory Pre-Flash Status (USB Mode by Default)
**Important:** Cartographer V4 units ship from the factory pre-flashed in **USB mode** (not CAN mode). Plugging a USB-mode Cartographer V4 into a live CAN header pulls `CAN_H`/`CAN_L` high (~3.2V) via its USB `D+` pull-up resistor and blocks the entire bus.

Switch the Cartographer V4 to **CAN @ 1,000,000** over USB on the SV08 host **before** wiring it to the EBB36 Gen2's **5V** CAN port (`5V`, `GND`, `CAN_H`, `CAN_L` — **never 24V**):
```bash
cd ~
git clone https://github.com/Cartographer3D/cartographer_firmware.git
cd ~/cartographer_firmware
./fw_update.sh --switch-to-can
# Or use the local browser flasher hosted on the SV08:
# ./fw_update.sh --web
```

#### Step 1: Compiling Cartographer Klipper Firmware (Manual Reference — STM32F042 CAN)
```bash
cd ~
git clone https://github.com/Cartographer3D/cartographer-klipper.git
cd ~/cartographer-klipper
make clean
make menuconfig
```

Cartographer V4 (STM32F042 CAN) Menuconfig Settings:
```text
[*] Enable extra low-level configuration options
    Micro-controller Architecture (STMicroelectronics STM32)  --->
    Processor model (STM32F042)  --->
    Bootloader offset (8KiB bootloader)  --->
    Clock Reference (8 MHz crystal)  --->
    Communication interface (CAN bus (on PB8/PB9))  --->
    (1000000) CAN bus speed
    GPIO pins to set at micro-controller startup: ()
```
Compile:
```bash
make -j4
```

#### Step 2: Flashing Cartographer over CAN via Katapult
Put the Cartographer into Katapult bootloader mode and flash:
```bash
# Request Katapult bootloader reset
python3 ~/katapult/scripts/flashtool.py -i can0 -u <CARTOGRAPHER_UUID> -r

# Flash firmware
python3 ~/katapult/scripts/flashtool.py -i can0 -u <CARTOGRAPHER_UUID> -f ~/cartographer-klipper/out/klipper.bin
```

---

### 2.6 CAN Bus Query & Node UUID Disambiguation

With both the EBB36 Gen2 and Cartographer V4 wired to the bus:
```bash
~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0
```
*Expected output showing both nodes active:*
```text
Found canbus_uuid=a1b2c3d4e5f6, Application: Klipper
Found canbus_uuid=7c8d9e0f1a2b, Application: Klipper
```

#### Disambiguation Method
If you are unsure which UUID corresponds to which MCU:
1. Temporarily unplug the 4-pin JST-XH connector from the Cartographer V4 probe.
2. Run `~/klippy-env/bin/python ~/klipper/scripts/canbus_query.py can0`.
3. The **single remaining UUID** belongs to `can0` (EBB36 Gen2).
4. Reconnect the Cartographer V4 and run the query again. The **newly appearing UUID** belongs to `scanner` (Cartographer V4).
5. Bind both UUIDs in `config/printer.cfg`:
   ```ini
   [mcu can0]
   canbus_uuid: a1b2c3d4e5f6

   [mcu scanner]
   canbus_uuid: 7c8d9e0f1a2b
   ```

---

## Part 3: CAN Bus Infrastructure & Electrical Safety

### 3.1 BTT U2C V2.1 vs. Stock Companion Board: Thermal & EMI Analysis

The Sovol SV08 original factory toolhead uses a passive companion breakout board that routes USB 2.0 full-speed signals alongside DC heater and fan lines across a fragile flat flexible cable (FFC) or unshielded umbilical.

**Upgrading to the Rapid Burner v8 + Rapido X mandates the complete removal and abandonment of the stock companion board.**

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                      ENGINEERING HAZARD COMPARISON MATRIX                              │
├──────────────────────┬───────────────────────────────┬─────────────────────────────────┤
│ Evaluation Vector    │ Stock SV08 Companion Board    │ Dedicated BTT U2C V2.1 + CAN    │
├──────────────────────┼───────────────────────────────┼─────────────────────────────────┤
│ Signaling Topology   │ Single-ended USB 2.0 (D+/D-)  │ True Differential CAN ISO 11898 │
│ Noise Rejection      │ Low (unshielded, asymmetric)  │ Extreme (> 60 dB Common Mode)   │
│ Continuous Current   │ Rated ~2.0A max (40W heater)  │ Rated 10.0A+ (Screw Terminals)  │
│ 120W Heater Impact   │ Severe thermal trace melting  │ Safe (Dedicated 18 AWG wiring)  │
│ Multi-Drop Node Count│ 1 Node (Point-to-point only)  │ Up to 32 Nodes (EBB36 + Carto)  │
│ Umbilical Integrity  │ FFC prone to micro-fractures  │ 3.0m High-Flex Silicone Cable   │
│ Protection Circuitry │ None (direct SoC USB lines)   │ TVS Diodes + Isolated Bridge    │
└──────────────────────┴───────────────────────────────┴─────────────────────────────────┘
```

#### Detailed Physical & Electrical Analysis

1. **High-Current Ohmic Heating ($I^2R$) & Fire Safety:**
   - The Phaetus Rapido X features a monolithic 120W ceramic heating core. At 24V nominal, the continuous resistive current is:
     $$I = \frac{P}{V} = \frac{120\text{ W}}{24\text{ V}} = 5.00\text{ A}$$
   - The stock companion board utilizes 1 oz/ft² copper foil with trace widths of $\le 0.8\text{ mm}$ and micro-pin JST/FFC connectors rated for a maximum of 2.0A to 2.5A. Under a continuous 5.0A current, trace temperature rises by $> 65^\circ\text{C}$, leading to delamination, charred solder joints, connector pin melting, and catastrophic open-circuit arc hazards.
   - The BTT U2C V2.1 + EBB36 Gen2 architecture routes 24V power and ground through heavy-duty **18 AWG high-strand silicone wire terminated with insulated bootlace ferrules** directly clamped into 10A-rated screw terminals.

2. **Inductive EMI Noise Coupling ($V = -L \frac{di}{dt}$):**
   - The Rapido X ceramic core is modulated via high-frequency Pulse Width Modulation (PWM) at 24V / 5.0A. Stepper motor phase transitions on the LDO pancake motor generate steep current transients ($\frac{di}{dt} > 10^6\text{ A/s}$).
   - On the stock companion board, single-ended USB signals ($D+/D-$) run parallel to these high $\frac{di}{dt}$ lines over unshielded traces. Inductive and capacitive crosstalk injects severe common-mode voltage spikes into the USB transceivers, causing USB packet corruption, frame desynchronization, and the dreaded runtime failure:
     `"Lost communication with MCU 'extra_mcu': Timer too close"`
   - In contrast, the **BTT U2C V2.1** employs an **ISO 11898-2 CAN transceiver**. CAN transmits data as a symmetrical differential voltage:
     $$V_{\text{diff}} = V_{\text{CAN\_H}} - V_{\text{CAN\_L}}$$
     When an EMI spike from the 120W heater couples into the twisted pair, it shifts both lines equally ($V_{\text{CAN\_H}} + \Delta V$ and $V_{\text{CAN\_L}} + \Delta V$). The differential receiver subtracts the two signals:
     $$(V_{\text{CAN\_H}} + \Delta V) - (V_{\text{CAN\_L}} + \Delta V) = V_{\text{CAN\_H}} - V_{\text{CAN\_L}} = V_{\text{diff}}$$
     The common-mode noise $\Delta V$ is completely eliminated.

3. **Multi-Drop Bus Topology:**
   - The stock companion board is strictly point-to-point. Adding a second USB device (such as the Cartographer V4) would require pulling a second independent USB cable through the gantry drag chain.
   - CAN is an addressable, multi-drop bus. Both the BTT EBB36 Gen2 toolhead and the Cartographer V4 eddy probe share the exact same two signal wires (`CAN_H` and `CAN_L`), reducing gantry umbilical wiring to a single clean 4-conductor harness.

---

### 3.2 High-Speed 1M Baud Bitrate & Buffer Engineering (`txqueuelen 1024`)

High-speed 3D printing with real-time eddy-current bed scanning demands substantial bus throughput:
- **Cartographer V4 Telemetry:** Streams raw high-frequency inductive coil phase shift data (> 500 samples/sec) during fast bed mesh sweeps.
- **Vibration Compensation:** Streams 3-axis accelerometer data (up to 3200 Hz ODR) from the onboard ADXL345 (Cartographer) and LIS2DW (EBB36) during input shaper calibration.
- **Motion Control:** Streams microstep pulse timings and TMC2209 driver diagnostics to the Orbiter 2.5 extruder.

Operating at **1,000,000 bps (1 Mbps)** provides the necessary headroom to guarantee deterministic packet latency (< 1 ms).

#### Host Linux SocketCAN Configuration

##### Method A: `/etc/network/interfaces.d/can0` (Debian ifupdown)
Create the configuration file:
```bash
sudo nano /etc/network/interfaces.d/can0
```
Insert the following definition:
```text
allow-hotplug can0
iface can0 can static
    bitrate 1000000
    up ip link set $IFACE txqueuelen 1024
```

##### Method B: Systemd-Networkd (Modern Linux Standard)
Create the link definition to enforce queue length:
```bash
sudo nano /etc/systemd/network/10-can0.link
```
```ini
[Match]
OriginalName=can0

[Link]
TransmitQueueLength=1024
```
Create the network definition:
```bash
sudo nano /etc/systemd/network/10-can0.network
```
```ini
[Match]
Name=can0

[CAN]
BitRate=1000000
```
> **Note:** Do **not** include `RestartSec=100ms` with the `gs_usb` Candlelight firmware on the BTT U2C V2.1—`gs_usb` rejects `RestartSec`, causing `systemd-networkd` to fail configuration and leave `can0` `DOWN` after boot.

Apply the network configuration:
```bash
sudo systemctl restart systemd-networkd
```

#### Why `txqueuelen 1024` is Mandatory
The default Linux kernel transmit queue length for network devices is `txqueuelen 10`. When Cartographer sweeps the bed or input shaper executes an axis resonance sweep, Klipper dumps bursts of hundreds of CAN frames within a few milliseconds.
With `txqueuelen 10`, the queue instantly overflows, resulting in:
- `ENOBUFS (No buffer space available)`
- Missed heartbeat acknowledgments
- Immediate emergency shutdown: `"Lost communication with MCU 'scanner'"`
Setting `txqueuelen 1024` provides an ample hardware buffer, absorbing high-speed burst traffic without dropped frames.

---

### 3.3 120Ω Termination Jumpers & 60Ω Transmission Line Impedance

High-speed CAN signals operate with edge transition rates of a few nanoseconds. At 1 Mbps, signal reflections from unterminated or improperly terminated line ends create destructive standing waves that corrupt packet cyclic redundancy checks (CRC).

#### Transmission Line Termination Theory
According to transmission line physics, a high-frequency bus must be terminated at its **two extreme physical ends** by a resistance equal to the characteristic differential impedance of the twisted-pair cable ($Z_0 \approx 120\ \Omega$):

$$R_1 = 120\ \Omega \quad (\text{Node 1: U2C V2.1})$$
$$R_2 = 120\ \Omega \quad (\text{Node 2: Cartographer V4})$$

Because the two termination resistors sit in parallel across the bus, the total DC equivalent resistance measured across `CAN_H` and `CAN_L` anywhere on the bus is:

$$R_{\text{total}} = \frac{R_1 \times R_2}{R_1 + R_2} = \frac{120 \times 120}{120 + 120} = 60\ \Omega$$

#### Hardware Jumper Placement Matrix

```
  [BTT U2C V2.1] ═════════════════► [BTT EBB36 Gen2] ═════════════════► [Cartographer V4]
  (Bus Origin)                     (Intermediate Node)                 (End of Line)
  Terminator: INSTALLED (120Ω)     Terminator: REMOVED (Open)          Terminator: INSTALLED (120Ω)
```

1. **BTT U2C V2.1 (Electronics Bay):**
   - Locate the 2-pin header labeled **120R** adjacent to the CAN screw terminals.
   - **INSTALL** the 2-pin jumper shunt. (This provides $R_1 = 120\ \Omega$ at the trunk start).
2. **BTT EBB36 Gen2 (Toolhead):**
   - Locate the 120-ohm termination jumper pins on the back of the EBB36 PCB.
   - **REMOVE** the jumper shunt. (Because the EBB36 is an intermediate pass-through node on the daisy-chain, leaving a terminator installed here would over-terminate the bus).
3. **Cartographer V4 CAN (Probe):**
   - Locate the 120-ohm termination jumper pins (or solder bridge pads on some V4 variants).
   - **INSTALL** the jumper shunt (or bridge the pads). (This provides $R_2 = 120\ \Omega$ at the extreme physical end of the bus).
4. **Sovol SV08 Max Chamber Module (`hot_mcu` - Optional Sub-Board):**
   - Locate the 120-ohm termination jumper header on the `hot_mcu` board.
   - **REMOVE** the jumper shunt. (Like the EBB36, `hot_mcu` connects into the U2C as a high-Z stub node; leaving this jumper installed drops bus impedance to $120/3 = \mathbf{40\ \Omega}$, causing packet corruption).

---

### 3.4 Cold Multimeter Impedance Verification Protocol

Before applying 24V power, verify bus impedance to prevent transceiver destruction:
1. **Safety First:** Disconnect AC mains power. Ensure the 24V power supply capacitors have fully discharged (status LEDs unlit).
2. Set a digital multimeter to **Resistance ($\Omega$)** on the 200 $\Omega$ range.
3. Place probe tips across the **CAN_H** and **CAN_L** terminals at any accessible connector (e.g., at the U2C V2.1 screw terminal or the toolhead wiring block).

```
┌────────────────────────┬─────────────────────────┬─────────────────────────────────────────────┐
│ Multimeter Reading     │ Bus Impedance Verdict   │ Diagnostic Root Cause & Required Fix        │
├────────────────────────┼─────────────────────────┼─────────────────────────────────────────────┤
│ 58.0 Ω – 62.0 Ω        │ PASS (Optimal)          │ Perfectly terminated: 2× 120Ω in parallel.  │
│ 115.0 Ω – 125.0 Ω      │ FAIL (Under-Terminated) │ Only ONE terminator active. Check missing   │
│                        │                         │ jumper on U2C or Cartographer.              │
│ 38.0 Ω – 42.0 Ω        │ FAIL (Over-Terminated)  │ THREE terminators active (120/3). Remove    │
│                        │                         │ the jumper from EBB36 Gen2 or hot_mcu!      │
│ 0.0 Ω – 2.0 Ω          │ FAIL (Dead Short)       │ Short circuit between CAN_H and CAN_L wires.│
│ Infinite (O.L. / Open) │ FAIL (Open Circuit)     │ Broken wire, disconnected plug, or no 120R. │
└────────────────────────┴─────────────────────────┴─────────────────────────────────────────────┘
```

**Do NOT power on the machine until the multimeter reads between 58 $\Omega$ and 62 $\Omega$.**

> **EBB36 Gen2 Exception (Active USB/CAN Mux):** The BTT EBB36 Gen2 uses an active multiplexer IC controlled by the `USB/CAN` jumper to route the umbilical data pair between USB and CAN. When powered **OFF**, the mux chip is high-Z and isolates the EBB36's onboard `120R` resistor, so a cold resistance check at the U2C V2.1 screw terminals will read **~120 Ω** (only the U2C terminator) even when properly jumpered. Once powered **ON**, both transceivers actively bias `CAN_H` and `CAN_L` to **~1.5–2.5 VDC** idle relative to `GND`.

---

## Part 4: Display, Audio & Hardware Decoupling

### 4.1 BTT HDMI5 V1.2 Installation & Dual Cable Routing

The BigTreeTech HDMI5 V1.2 provides an $800 \times 480$ 5-inch capacitive touchscreen powered by KlipperScreen:
1. **Mechanical Mounting:** Mount the HDMI5 into the front-right lower frame cradle using M3 button-head screws and roll-in T-nuts on the 2020 extrusion.
2. **Dual-Cable Routing:**
   - **HDMI Cable:** Carries digital video ($800 \times 480@60\text{Hz}$) and multi-channel digital audio PCM packets. Route through the lower frame extrusion channel into the bottom electronics bay, connecting to the Allwinner H616 host HDMI port.
   - **USB Type-C Cable:** Supplies 5V DC power ($\approx 500\text{ mA}$) and carries standard USB HID capacitive touchscreen input events (`/dev/input/event*`). Connect to an available USB port on the SV08 motherboard.
3. **KlipperScreen Configuration:** `config/KlipperScreen.conf` is optimized for $800 \times 480$ resolution with material preheat presets (PLA, PETG, ABS, TPU, PC, PET-CF, PA-CF), 5-micron babystepping (`0.005, 0.010, ...`), and custom menu trees for Smart Filament, Bed Dryer, Armored Turtle Nozzle Scrub, and Chamber Control.

---

### 4.2 Host ALSA HDMI Audio Setup & Sound Asset Placement

The BTT HDMI5 board features an integrated digital audio DAC and stereo speaker amplifier driven directly by HDMI audio:

1. **Verify ALSA Sound Cards:**
   ```bash
   aplay -l
   ```
   *Expected output identifying HDMI card:*
   `card 0: rockchiphdmi [rockchiphdmi], device 0: ...`
2. **Configure `/etc/asound.conf`:**
   To guarantee audio routing without index drift:
   ```bash
   sudo nano /etc/asound.conf
   ```
   ```text
   pcm.!default {
       type hw
       card 0
       device 0
   }
   ctl.!default {
       type hw
       card 0
   }
   ```
3. **Stage Sound Assets:**
   Create the sounds directory and stage the chime sound file:
   ```bash
   mkdir -p /home/sovol/printer_data/config/sounds
   # Ensure chime.wav is placed at:
   # /home/sovol/printer_data/config/sounds/chime.wav
   ```
4. **Test Playback:**
   ```bash
   /usr/bin/aplay -q -D default /home/sovol/printer_data/config/sounds/chime.wav
   ```
   Confirm clear chime output from the HDMI5 display speakers.

---

### 4.3 Dual-Path Audio Architecture in `[gcode_macro BEEP]`

To maintain complete backward compatibility and deliver rich user feedback, `config/Macro.cfg` implements a synchronized dual-path audio architecture:
- **Physical Buzzer Path:** Directly toggles `SET_PIN PIN=beeper` on mainboard pin `EXP1_1` for frequency-based tones.
- **HDMI Audio Path:** Invokes `[gcode_shell_command hdmi_beep]` to trigger high-fidelity chime playback through the HDMI5 speakers.

```ini
[gcode_macro BEEP]
description: Dual-path alert: pulses EXP1_1 buzzer pin and plays HDMI chime
gcode:
    {% set count = params.COUNT|default(1)|int %}
    {% set dur = params.DUR|default(100)|int %}
    {% set freq = params.FREQ|default(1000)|int %}
    {% set hdmi_opt = params.HDMI|default(1)|int %}
    {% set hdmi_audio_enabled = printer["gcode_macro _global_var"].hdmi_audio_beep|default(True) %}

    {% if count > 0 and hdmi_audio_enabled and hdmi_opt == 1 %}
        RUN_SHELL_COMMAND CMD=hdmi_beep
    {% endif %}

    {% for i in range(count) %}
        SET_PIN PIN=beeper VALUE=1
        G4 P{dur}
        SET_PIN PIN=beeper VALUE=0
        {% if i < count - 1 %}
            G4 P{dur}
        {% endif %}
    {% endfor %}

[gcode_shell_command hdmi_beep]
command: /usr/bin/aplay -q -D default /home/sovol/printer_data/config/sounds/chime.wav
timeout: 2.
verbose: False
```

---

### 4.4 Safe Removal of Stock 12864 LCD & Modular Decoupling

The stock Sovol Mini 12864 display connects via two ribbon cables (`EXP1` and `EXP2`). When removing the physical screen to make room for the HDMI5:
1. **Unplug Ribbon Cables:** Disconnect both `EXP1` and `EXP2` ribbon cables from the SV08 mainboard.
2. **Modular Firmware Decoupling:** In `config/printer.cfg`, ensure the modular include is disabled:
   ```ini
   #[include lcd_12864.cfg]
   ```
   - *Why this is critical:* Leaving `[display]` active in Klipper without hardware connected causes continuous bit-banged software SPI transactions on floating pins and generates spurious rotary encoder interrupt traffic.
   - *Pin Safety:* Crucially, `[output_pin beeper]` remains defined in `config/printer.cfg` on pin `EXP1_1`. This ensures that any macro or G-code file invoking `SET_PIN PIN=beeper` executes safely without throwing an `Unknown pin beeper` error.

---

### 4.5 Physical Removal of Stock Bed Z-Datum Pressure Switch (`PE12`)

The stock SV08 included a mechanical microswitch on the rear-right bed extrusion (`pin: ^!PE12`), used by proprietary `[probe_pressure]` and `[z_offset_calibration]` modules.

#### Technical Justification & Collision Hazard
1. **Cartographer Touch Superiority:** Cartographer V4 Touch mode uses the nozzle tip itself as the probing datum directly against the PEI sheet at sub-micron repeatability ($0.001\text{ mm}$), rendering the bed switch completely obsolete.
2. **Severe Kinematic Crash Hazard:** The stock switch assembly rises $\approx 18\text{ mm}$ above the rear-right bed extrusion plane at $X \approx 289\text{--}352\text{ mm}, Y \approx 360\text{--}361\text{ mm}$. With the Armored Turtle `AT_Brush` mounted to the flying gantry's rear 2020 extrusion ($Y=358\text{ mm}$), whenever the gantry descends to bed level ($Z \le 5\text{ mm}$), the gantry wiper bracket and fasteners will violently collide with the bed switch tower.

#### Removal Procedure
1. Disconnect printer power.
2. Locate the rear-right bed pressure switch tower.
3. Unscrew the two M4 mounting screws securing the switch bracket to the bed extrusion.
4. Trace the two-conductor wire down through the chassis into the electronics bay.
5. Unplug the JST-XH connector from mainboard socket `PE12`.
6. Remove the switch assembly and harness from the printer completely.

> **Note on Chamber Heater Control Architecture:**
> On the standard Sovol SV08, the official Sovol SV08 Max Chamber Heater Module does not use mainboard socket `PE12`; it connects directly over CAN bus via the BigTreeTech U2C V2.1 USB-to-CAN bridge on `can0` (1 Mbps SocketCAN) using dedicated CAN node `hot_mcu`. Refer to [`docs/sovol_sv08_max_chamber_heater_wiring_guide.md`](./sovol_sv08_max_chamber_heater_wiring_guide.md) for complete CAN wiring schematics.

---

## Part 5: Armored Turtle `AT_Brush` Gantry Mounting & Clearance

### 5.1 Flying Gantry 2020 Mounting ($Y=358\text{ mm}$) & Gantry-Plane Scrubbing

The Armored Turtle `AT_Brush` silicone wiper cleans the nozzle tip to prepare for Cartographer Touch probing and print starts:
- **Mounting Location:** Bolted directly to the **flying gantry rear 2020 extrusion** at $Y = 358.0\text{ mm}$ using M4 button-head screws and roll-in T-nuts.
- **Synchronous Z Motion:** Because the brush moves with the gantry in Z, the toolhead scrubs at the current gantry height without ever descending to the bed ($Z=0.2\text{ mm}$). If $Z < 5\text{ mm}$ when scrubbing is requested, the macro lifts Z to $5\text{ mm}$ for bed clearance before moving to $Y=358\text{ mm}$.

---

### 5.2 Mad Mechatronic Clamshell Joint Clearance ($X \le 348.0\text{ mm}$)

The Mad Mechatronic CoreXY Fix encloses the stock XY idler pulleys in rigid two-piece split clamshells (`Right_Lower_Carriage.stl` and `Right_Upper_Cover.stl`). To ensure proper belt alignment without cosine errors, the upper cover extends slightly further inboard on the right gantry shoulder:
- **Collision Risk:** On stock SV08 setups, nozzle cleaning moved out to $X = 352\text{ mm}$ or $X = 355\text{ mm}$. On the upgraded gantry, traveling past $X = 348.0\text{ mm}$ at $Y \ge 355\text{ mm}$ causes the Rapid Burner cowl to strike the Mad Mechatronic right joint cover.
- **Clamped Safety Boundary:** All nozzle scrubbing and calibration moves are strictly clamped to **$X \le 348.0\text{ mm}$**, guaranteeing an immutable mechanical safety margin of at least $2.0\text{ mm}$.

---

### 5.3 Interactive Calibration via `CALIBRATE_BRUSH_POS`

The `CALIBRATE_BRUSH_POS` macro in `config/Macro.cfg` provides an interactive calibration routine:
1. Home the printer: `G28`.
2. Move to brush entrance:
   ```gcode
   CALIBRATE_BRUSH_POS MOVE=START
   ```
   Observe the nozzle over the left bristle boundary ($X \approx 315.0\text{ mm}$).
3. Move to brush end:
   ```gcode
   CALIBRATE_BRUSH_POS MOVE=END
   ```
   Observe the nozzle over the right bristle boundary. The macro automatically clamps this move to $X \le 348.0\text{ mm}$. Visually verify a $2.0\text{ mm}$ gap between the toolhead cowl and the right XY joint cover.
4. Fine-Tune Coordinates (if needed):
   ```gcode
   # Jog nozzle using Mainsail/KlipperScreen, then save:
   CALIBRATE_BRUSH_POS SET=START   ; Sets brush_x_start to current X
   CALIBRATE_BRUSH_POS SET=END     ; Sets brush_x_end to current X (clamped <= 348)
   CALIBRATE_BRUSH_POS SET=Y       ; Sets brush_y to current Y
   ```
5. Test Wipe Execution:
   ```gcode
   CALIBRATE_BRUSH_POS TEST=1
   ```
   The toolhead performs 6 full wipes across the silicone pad.

---

### 5.4 Scrubbing Operational Modes (`touch_prep`, `wipe_only`, `full`)

`CLEAN_NOZZLE` supports three specialized operating modes:
- **`MODE=touch_prep`:** Used during `START_PRINT`. Heats nozzle to 75% of print temperature, scrubs silicone bristles, turns on dual 4010 part cooling fans at 100% to cool the nozzle below $150^\circ\text{C}$, and performs bare-metal wipes. This guarantees a clean, solid nozzle tip for Cartographer Touch without molten ooze.
- **`MODE=wipe_only`:** Fast hot shear wipe after final nozzle heating at the brush, removing any residual drip before moving to `LINE_PURGE`.
- **`MODE=full`:** Standard 6-stroke cleaning pass at operating temperature for manual maintenance.
- **`AFC_BRUSH`:** Drop-in compatibility alias for automated filament changers (Any Filament Changer).

---

## Part 6: Comprehensive 9-Phase Commissioning Sequence

```
┌────────────────────────────────────────────────────────────────────────────────────────┐
│                        MASTER COMMISSIONING WORKFLOW PIPELINE                          │
├─────────────────┬─────────────────┬─────────────────┬────────────────┬─────────────────┤
│    Phase 1      │    Phase 2      │    Phase 3      │    Phase 4     │     Phase 5     │
│ Cold Electrical │ Power-On & CAN  │ Stepper Buzz &  │ Rapido X PID & │  Thermal Soak   │
│ & 60Ω Bus Check │ UUID Discovery  │ Sensorless 55   │ Orbiter E-Step │    & QGL Run    │
├─────────────────┼─────────────────┼─────────────────┼────────────────┼─────────────────┤
│    Phase 6      │    Phase 7      │    Phase 8      │    Phase 9     │                 │
│  Cartographer   │ 25x25 Eddy Scan │ Dual-Chip Input │  OrcaSlicer &  │      READY      │
│ Touch Calibrate │ Bed Mesh Verify │ Shaper Calibrate│ First 75 mm³/s │   FOR FLIGHT    │
└─────────────────┴─────────────────┴─────────────────┴────────────────┴─────────────────┘
```

---

### Phase 1: Cold Electrical & 60Ω CAN Termination Checks

**Warning:** Do NOT apply 24V DC main power or connect the AC wall plug until all checks in Phase 1 pass.

1. **24V Bus Short-Circuit Check:** Measure resistance between `+24V` and `GND` at PSU terminals and EBB36 screw terminals. Must be $> 100\text{ k}\Omega$ (capacitors will briefly chirp then climb).
2. **24V Polarity Check:** Verify positive conductor connects to `+24V` and negative connects to `GND`. Reversing polarity on EBB36 will immediately destroy the MCU and TMC2209 driver.
3. **Data Isolation Check:** Measure resistance between `+24V` and `CAN_H` / `CAN_L`. Must be infinite open circuit ($OL$).
4. **CAN Bus Impedance Measurement:** With power strictly OFF, measure DC resistance across `CAN_H` and `CAN_L`:
   - **Target:** **$58.0\ \Omega - 62.0\ \Omega$** ($120 \parallel 120 = 60\ \Omega$).
   - Jumpers: U2C V2.1 jumper INSTALLED; Cartographer V4 jumper INSTALLED; EBB36 Gen2 jumper REMOVED; hot_mcu jumper REMOVED (if installed).
   - If reading is $\approx 40\ \Omega$, remove the termination jumper from EBB36 Gen2 or `hot_mcu`.
5. **Chamber Heater AC Ground & Thermal Cutoff Check (If Installed):**
   - Measure resistance between the chamber heater aluminum housing and the printer chassis / AC power ground lug. Must be **$< 0.1\ \Omega$** (Protective Earth star-grounding).
   - Verify continuity across the in-series 128°C thermal fuse and 105°C bi-metal switch prior to applying mains voltage.

---

### Phase 2: Host Boot, `can0` Interface & MCU CAN UUID Discovery

1. Connect host USB to BTT U2C V2.1.
2. Turn on main 24V power.
3. SSH into the host: `ssh sovol@sv08.local`.
4. Verify `can0` interface status:
   ```bash
   ip -details link show can0
   ```
   *Expected:* `state UP`, `qlen 1024`, `bitrate 1000000`.
5. Discover connected CAN microcontrollers:
   ```bash
   python3 ~/klipper/scripts/canbus_query.py can0
   ```
   *Expected:* Two distinct UUIDs (one for EBB36 Gen2, one for Cartographer V4).
6. Bind UUIDs in `config/printer.cfg` under `[mcu can0]` and `[mcu scanner]`.
7. Issue `FIRMWARE_RESTART` and verify all 4 temperature sensors report ambient temperatures ($\approx 20^\circ\text{C} - 28^\circ\text{C}$): `mcu_temp`, `Host_temp`, `Toolhead_MCU`, `Cartographer_MCU`.

---

### Phase 3: Stepper Motor Direction Buzz & Sensorless Homing Tuning at 55 mm/s

#### 3.1 Stepper Direction Buzz Verification
Center the toolhead manually away from frame boundaries. Test each motor:
```gcode
STEPPER_BUZZ STEPPER=stepper_x
STEPPER_BUZZ STEPPER=stepper_y
```
- In CoreXY: `stepper_x` (Motor A) moves toolhead diagonally front-right/back-left; `stepper_y` (Motor B) moves diagonally back-right/front-left. If reversed, toggle `!` on `dir_pin`.

```gcode
STEPPER_BUZZ STEPPER=stepper_z
STEPPER_BUZZ STEPPER=stepper_z1
STEPPER_BUZZ STEPPER=stepper_z2
STEPPER_BUZZ STEPPER=stepper_z3
```
- **Z Direction Safety Rule:** All 4 Z motors MUST move **UP (+Z)** on the first movement. If any motor moves down, immediately invert its `dir_pin` to prevent gantry racking!

```gcode
STEPPER_BUZZ STEPPER=extruder
```
- Filament must feed **DOWNWARD** toward the nozzle. Orbiter 2.5 uses `dir_pin: !can0:PD1`.

#### 3.2 Sensorless Homing Tuning via `TUNE_SENSORLESS_HOMING` at 55 mm/s
- **Physics Requirement:** `homing_speed` must be set to **55 mm/s** (higher than the $40\text{ mm}$ rotation distance) to produce sufficient StallGuard4 back-EMF above electrical noise.
- **Tuning Commands:**
  ```gcode
  TUNE_SENSORLESS_HOMING AXIS=X SG4_THRS=75 HOME=1
  TUNE_SENSORLESS_HOMING AXIS=Y SG4_THRS=75 HOME=1
  TUNE_SENSORLESS_HOMING AXIS=XY SG4_THRS=75 HOME=1
  ```
  - If stops in mid-air: sensitivity too high $\rightarrow$ lower `SG4_THRS` by 5 (e.g. 70).
  - If grinds hard into stops: sensitivity too low $\rightarrow$ raise `SG4_THRS` by 5 (e.g. 80).
  - Save calibrated values to `[autotune_tmc stepper_x]` and `[autotune_tmc stepper_y]` in `printer.cfg`.

---

### Phase 4: Rapido X 120W PID Tuning & Orbiter 2.5 Extrusion Calibration

#### 4.1 Thermal & Fan Checks
1. Verify PT1000 ambient readout.
2. Test dual 4010 fans: `M106 S128` (50%), `M106 S255` (100%), `M107` (off).
3. Verify 3010 heatsink fan engages automatically when extruder temp exceeds $50^\circ\text{C}$.
4. **Chamber Ventilation & Filtration Fan Checks:**
   - Test rear exhaust fan (`fan3` on `PA2`): `SET_FAN_SPEED FAN=fan3 SPEED=1.0` then `SPEED=0.0` (or `M106 P3 S255` / `M107 P3`).
   - Test recirculating filter fan: `SET_FAN_SPEED FAN=chamber_filter SPEED=1.0` then `SPEED=0.0`.
   - Confirm chamber thermistor (`[heater_generic chamber]`) reads ambient temperature (20–28°C).

#### 4.2 120W Rapido X PID Tuning
Because the Rapido X ceramic core delivers 120W, run PID tuning with part cooling active:
```gcode
M106 S77                                   ; Set part fans to 30% speed
PID_CALIBRATE HEATER=extruder TARGET=250   ; Run 8-cycle PID routine
SAVE_CONFIG
```
*Ramp Speed:* Reaches $250^\circ\text{C}$ in $\approx 25\text{ seconds}$ without overshoot exceeding $2^\circ\text{C}$.

#### 4.3 Orbiter 2.5 100mm Extrusion Calibration
1. Heat nozzle to $230^\circ\text{C}$: `M109 S230`.
2. Latch Orbiter 2.5 tension lever to middle notch.
3. Mark filament exactly **$120.0\text{ mm}$** above the extruder intake.
4. Extrude $100.0\text{ mm}$ at slow feedrate:
   ```gcode
   M83
   G1 E100 F60
   ```
5. Measure remaining distance ($L_{\text{remain}}$). Actual extruded length: $L_{\text{actual}} = 120.0 - L_{\text{remain}}$.
6. Target remaining length is $20.0\text{ mm}$. If deviation exceeds $0.5\%$, calculate new `rotation_distance`:
   $$\text{rotation\_distance}_{\text{new}} = 4.637 \cdot \frac{L_{\text{actual}}}{100.0}$$
7. Update `config/printer.cfg` and save.

---

### Phase 5: Thermal Soaking & Quad Gantry Leveling (QGL to $< 0.0075\text{ mm}$)

1. Heat bed to $65^\circ\text{C}$ and soak for 5 minutes: `M190 S65`.
   > **Heated Enclosure Preheating Note:**
   > For high-temperature materials (ABS, ASA, PC, PA-CF), preheat the chamber using `SET_CHAMBER TARGET=60` alongside the heated bed. Allow a 10–15 minute thermal soak ($\tau \approx 11.2\text{ min}$) to equilibrate gantry extrusions and the Cartographer V4 eddy probe before executing `QUAD_GANTRY_LEVEL` and bed mesh calibration. See [`docs/enclosure_thermal_and_venting_analysis.md`](./enclosure_thermal_and_venting_analysis.md) for soak dynamics.
2. Home all axes: `G28`.
3. Execute Quad Gantry Leveling:
   ```gcode
   QUAD_GANTRY_LEVEL
   ```
4. Cartographer probes the 4 corner points:
   - Point 1: $(50, 25)$ — Front Left (Z3)
   - Point 2: $(50, 275)$ — Rear Left (Z1)
   - Point 3: $(300, 275)$ — Rear Right (Z2)
   - Point 4: $(300, 25)$ — Front Right (Z4)
5. Confirm convergence within `retry_tolerance: 0.0075` ($7.5\ \mu\text{m}$) within 2–3 passes.
6. Re-home Z axis: `G28 Z`.

---

### Phase 6: Cartographer V4 Calibration (Eddy Frequency + Backlash + Touch Mode)

#### 6.1 Mechanical Probe Height Check
Ensure the bottom of the Cartographer eddy coil sits **$2.6\text{ mm} - 3.0\text{ mm}$ above the nozzle tip**. Mount offset: $(X=0.0\text{ mm}, Y=+27.8\text{ mm})$.

#### 6.2 Eddy Inductive Response Curve (`CARTOGRAPHER_CALIBRATE`)
1. Center toolhead at $Z=10\text{ mm}$: `G1 X175 Y175 Z10 F6000`.
2. Execute calibration:
   ```gcode
   CARTOGRAPHER_CALIBRATE
   ```
3. Perform standard manual paper test using `TESTZ Z=-...` until consistent paper friction is felt.
4. Accept and save:
   ```gcode
   ACCEPT
   SAVE_CONFIG
   ```

#### 6.3 Backlash Compensation Estimation (`CARTOGRAPHER_ESTIMATE_BACKLASH`)
```gcode
CARTOGRAPHER_ESTIMATE_BACKLASH
```
Klipper records backlash compensation ($\approx 0.005\text{ mm}$).

#### 6.4 Touch Mode Threshold Calibration (`CARTOGRAPHER_TOUCH_CALIBRATE`)
- **Safety Prerequisite:** Clean nozzle thoroughly. Nozzle temperature MUST be $\le 150^\circ\text{C}$ (`scanner_touch_max_temp: 150`).
- **Execution:**
  ```gcode
  CARTOGRAPHER_TOUCH_CALIBRATE
  SAVE_CONFIG
  ```
  The nozzle gently taps the bed center and registers dynamic touch deflection.

---

### Phase 7: High-Speed 625-Point Eddy Current Bed Mesh Scan Verification

1. Heat bed to $65^\circ\text{C}$ (or $100^\circ\text{C}$ for ABS).
2. Level gantry: `QUAD_GANTRY_LEVEL`.
3. Trigger full-bed $25 \times 25$ scan:
   ```gcode
   BED_MESH_CALIBRATE METHOD=scan
   ```
4. Toolhead sweeps the entire bed at $350\text{ mm/s}$ without stopping, finishing in under 20 seconds.
5. In `config/printer.cfg`, verify `[bed_mesh]` limits:
   ```ini
   mesh_min: 25, 30
   mesh_max: 325, 315
   ```
   *Y bound note:* `mesh_min` Y must be $\ge 28\text{ mm}$ (set to $30\text{ mm}$) because Cartographer's $Y=+27.8\text{ mm}$ offset places the nozzle at $Y = 30 - 27.8 = 2.2\text{ mm}$ ($\ge 0$). `mesh_max` Y is clamped to $Y \le 315\text{ mm}$ for safe rear clearance from the brush ($Y=358\text{ mm}$).
6. Save baseline mesh:
   ```gcode
   BED_MESH_PROFILE SAVE=default
   SAVE_CONFIG
   ```

---

### Phase 8: Two-Stage Belt Tensioning (Acoustic + Klippain Shake&Tune) & Input Shaper on the BTT HDMI5

Because the CoreXY belt paths and XY joints have been rebuilt with the Mad Mechatronic split clamshell assemblies, proper belt tensioning requires a **two-stage workflow**:
1. **Stage 1 (Static Acoustic Dial-In):** Equalizes raw static tension across a $150\text{ mm}$ span using a smartphone acoustic frequency app (Gates Carbon Drive / Spectroid / Sonic Tools).
2. **Stage 2 (Dynamic CoreXY Differential Matching via Klippain Shake&Tune):** Uses the onboard accelerometers (`[adxl345]` on Cartographer V4 and `[lis2dw]` on EBB36 Gen2) to sweep the diagonal CoreXY belt paths ($A$ vs. $B$), verify gantry squareness/idler health, and pop the resulting PNG graph **directly onto the BTT HDMI5 V1.2 touchscreen** without needing to SSH in.

#### 8.1 Stage 1: Coarse Mechanical Squareness & Acoustic Phone App Dial-In
1. With motors disabled (`M84`), gently push the X-beam all the way to the front idler mounts. Both left and right XY joints must touch the front stops simultaneously with zero gap ($< 0.2\text{ mm}$).
2. Move the gantry to `Y = 350 mm` and center the toolhead at `X = 175 mm` so the front-to-XY-joint belt spans measure **$150\text{ mm}$** on both the left and right sides.
3. Pluck the upper (Belt A) and lower (Belt B) outer spans like a guitar string while holding your smartphone microphone $10 - 20\text{ mm}$ from the belt:
   - **6mm Gates 2GT Belts (Today's Rebuild):** Target **$110\text{ Hz} \pm 2\text{ Hz}$** on both belts.
   - **9mm Gates 2GT Belts (Future Monolith 2WD Upgrade):** Target **$140\text{ Hz} \pm 2\text{ Hz}$** on both belts.
   - *Optional Live Excitation Helper:* You can also run `EXCITATE_BELT_FOR_TENSION FREQUENCY=110 AXIS=a` (or `AXIS=b`) from the console while adjusting the front M5 tensioners.

#### 8.2 Stage 2: Fine CoreXY Belt Matching with Klippain Shake&Tune (`SHAKETUNE_BELTS`)
Acoustic plucking only measures static standing-wave tension on a single span—it cannot detect dynamic CoreXY differential imbalance, belt twist, or idler bearing rub inside the XY joints.
1. On the **BTT HDMI5 V1.2** touchscreen, navigate to **Calibration $\rightarrow$ Compare Belts A/B (Shake&Tune)** (or run `SHAKETUNE_BELTS` in Mainsail).
2. The printer automatically:
   - Homes all axes and runs `QUAD_GANTRY_LEVEL` if not already leveled.
   - Parks at $(175, 175, 20)$ and runs `COMPARE_BELTS_RESPONSES`, sweeping the two diagonal CoreXY belt vectors independently.
   - Renders a high-resolution twin-belt PSD comparison chart + **Mechanical Health Index (MHI)** in `~/printer_data/config/ShakeTune_results/belts/`.
   - **Automatically pops the finished PNG graph full-screen (`800x480`) onto the BTT HDMI5 V1.2 touchscreen!**
3. **How to Read the Belt Graph on Your BTT HDMI5 Screen:**
   - **Peak Alignment (Belt A vs. Belt B):** The primary resonant peaks of Belt A and Belt B should overlap within **$1 - 2\text{ Hz}$** and have nearly identical amplitude. If Belt A's peak is at a lower frequency than Belt B, tighten the Belt A front M5 tensioner by $1/8$ to $1/4$ turn and re-run **Compare Belts A/B (Shake&Tune)**.
   - **Single Clean Peak vs. Double/Jagged Peaks:** A single sharp peak with an MHI score labeled **Excellent / Good ($> 85\%$ similarity)** confirms smooth idler bearings and zero belt flange rub. A split double-peak indicates a belt riding against an idler flange or an over-compressed XY joint M5 bolt.
   - **Dismissing the Graph:** Simply **tap anywhere on the BTT HDMI5 touchscreen** to close the full-screen graph and return to KlipperScreen. You can re-open the most recent graph anytime via **Calibration $\rightarrow$ View Latest Graph on Screen** (`SHOW_SHAKETUNE_GRAPH`), or view/download all historical plots in Mainsail under `Configuration -> ShakeTune_results`.

#### 8.3 Stage 3: Input Shaper Spectrograms (`SHAKETUNE_INPUT_SHAPER`) & Vibrations Profile (`SHAKETUNE_VIBRATIONS`)
1. On the **BTT HDMI5 V1.2** touchscreen, tap **Calibration $\rightarrow$ Shaper Plots (Shake&Tune)** (or run `SHAKETUNE_INPUT_SHAPER` / `SHAPER_CALIBRATE_XY CHIP=adxl345`).
2. When the X and Y sweeps finish, the annotated Input Shaper spectrogram PNG pops up directly on the BTT HDMI5 screen showing recommended shapers, damping ratios, and remaining vibration percentages.
3. Optional: Tap **Calibration $\rightarrow$ Vibrations Profile (Shake&Tune)** (`SHAKETUNE_VIBRATIONS`) to sweep travel speeds and angles and verify how `klipper_tmc_autotune` suppresses stepper motor modal resonances.

#### Expected Benchmark Results (RapidBurner v8 + Rebuilt Gantry Joints):
| Axis | Natural Frequency ($f_n$) | Recommended Shaper | Max Recommended Accel |
| :--- | :--- | :--- | :--- |
| **X-Axis** | **$75 - 82\text{ Hz}$** | **MZV** (or EI) | **$12,000 - 15,000\text{ mm/s}^2$** |
| **Y-Axis** | **$52 - 58\text{ Hz}$** | **MZV** | **$6,500 - 8,000\text{ mm/s}^2$** |

Apply the recommended shaper settings (or run `SAVE_CONFIG` if using `SHAPER_CALIBRATE_XY`).

---

### Phase 9: OrcaSlicer Setup & First Print Validation at 75 mm³/s

1. Configure OrcaSlicer Machine Start G-code (see Section 7.1).
2. Slice a $100 \times 100\text{ mm}$ single-layer test square and launch print.
3. Observe the synchronous start sequence:
   - Bed heating $\rightarrow$ Sensorless homing $\rightarrow$ Touch-prep scrub & fan cooldown ($\le 150^\circ\text{C}$) $\rightarrow$ Cartographer Touch Z-homing $\rightarrow$ Quad Gantry Leveling $\rightarrow$ Adaptive bed mesh $\rightarrow$ Final hotend heating at brush $\rightarrow$ Fast wipe $\rightarrow$ Adaptive `LINE_PURGE` $\rightarrow$ Printing.
4. Verify first layer squish across the entire square without baby-stepping (dynamic Cartographer Touch zero).
5. Verify toolhead stays strictly at $X \le 348.0\text{ mm}$ during wiping.
6. Verify smooth extrusion flow at volumetric flow rates up to **$75\text{ mm}^3/\text{s}$** with the 0.8mm CHT nozzle.

---

## Part 7: Slicer Integration & Troubleshooting Diagnostics

### 7.1 Machine Start & End G-Code (OrcaSlicer / PrusaSlicer)

In OrcaSlicer, open **Printer Settings $\rightarrow$ Machine G-code**:

#### Machine start G-code (MANDATORY EXACT ONE-LINER):
```gcode
START_PRINT EXTRUDER=[nozzle_temperature_initial_layer] BED=[bed_temperature_initial_layer_single] MATERIAL=[filament_type]
```

> **CRITICAL RULE:** Do NOT place manual `M109`, `M190`, `G28`, `CLEAN_NOZZLE`, or prime lines in your slicer start g-code! All heating, homing, wiping, leveling, and adaptive purging are handled synchronously inside `START_PRINT`.

#### Machine end G-code:
```gcode
END_PRINT
```

### Enclosure Temperature Slicer Commands & Active Venting Protocol
- Slicer chamber temperature gcodes: `M141 S[chamber_temperature]` (setpoint) and `M191 S[chamber_temperature]` (wait for soak).
- **Mandatory PLA Venting Rule:** When printing PLA (bed 55–65°C), the passive chamber reaches 44–47°C, which exceeds the PLA softening point and induces cold-zone heat creep. Ensure the slicer filament profile sets `fan3` (PA2 rear exhaust) to 100% or open the enclosure door/top lid.

---

### 7.2 Master Troubleshooting & Diagnostics Matrix

```
┌──────────────────────────────────┬─────────────────────────────┬───────────────────────────────────────────────────────┐
│ Symptom / Error Message          │ Root Cause                  │ Corrective Action                                     │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ "Lost communication with MCU     │ txqueuelen too low (10)     │ Set txqueuelen 1024 in /etc/network/interfaces.d/can0 │
│ 'scanner': Timer too close"      │ causing packet drop buffer  │ or systemd-networkd. Restart network service.         │
│                                  │ overflow during mesh scan.  │                                                       │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ canbus_query.py discovers 0 or   │ Bus under/over-terminated;  │ Measure cold bus resistance: must be 60Ω ± 3Ω.        │
│ only 1 UUID on can0.             │ reversed CAN_H/CAN_L wires; │ Check U2C jumper ON, EBB36 jumper OFF, Carto ON.      │
│                                  │ missing 24V power to node.  │ Check 24V screw terminals and bootlace ferrules.      │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ Sensorless homing false triggers │ StallGuard threshold        │ Run TUNE_SENSORLESS_HOMING AXIS=X/Y. Decrease         │
│ (toolhead stops in mid-air).     │ (sg4_thrs) too high.        │ sg4_thrs in steps of 5. Verify homing_speed: 55.       │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ Sensorless homing grinds hard    │ StallGuard threshold        │ Increase sg4_thrs in steps of 5. Ensure belts are     │
│ into rail stops and skips teeth. │ (sg4_thrs) too low.         │ tensioned to ~140 Hz over 150mm span.                 │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ Cartographer Touch throws        │ Nozzle temperature exceeds  │ Wait for nozzle to cool <= 150°C. CLEAN_NOZZLE        │
│ temperature protection error.    │ scanner_touch_max_temp (150)│ MODE=touch_prep runs fan to accelerate cooldown.      │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ First layer squish is too high   │ Plastic drool crust on      │ Run CLEAN_NOZZLE MODE=touch_prep before touch. Ensure │
│ (nozzle printing in mid-air).    │ nozzle tip elevated datum.  │ bare metal nozzle contacts build plate.               │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ Wipe macro strikes right XY      │ Toolhead commanded to X>348 │ Verify brush_x_end <= 348.0 in [_BRUSH_VARS].         │
│ joint upper cover.               │ colliding with Mad Mech.    │ Run CALIBRATE_BRUSH_POS MOVE=END to confirm 2mm gap.  │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ No audio chime on BEEP command.  │ ALSA default device not     │ Configure /etc/asound.conf for card 0. Run aplay test │
│                                  │ bound to HDMI audio sink.   │ with chime.wav. Verify hdmi_audio_beep: True.         │
├──────────────────────────────────┼─────────────────────────────┼───────────────────────────────────────────────────────┤
│ Clicking / underextrusion at     │ 3kg spool inertia drag      │ Ensure 3kg spool rolls freely on ball bearings.       │
│ high volumetric flow rate.       │ triggering SFS v2.0 sensor. │ Verify Orbiter 2.5 thumb latch on middle notch.       │
└──────────────────────────────────┴─────────────────────────────┴───────────────────────────────────────────────────────┘
```
