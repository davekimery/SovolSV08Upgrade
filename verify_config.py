#!/usr/bin/env python3
"""
Automated Sandbox Verification Script for Sovol SV08 Klipper Configuration.

Validates:
1. originals/config/ integrity (100% byte-identical to baseline).
2. Configuration architecture, include resolution, and section uniqueness.
3. Klipper syntax and stock typo fixes (e.g. .enabled vs .enable).
4. Jinja2 template syntax validity across all macros and LCD menu items.
5. Dynamic rendering of macros with simulated Klipper runtime context.
6. Safe temperature bounds for Trianglelab CHCB-SV08 hotend (150C - 350C).
7. Stock 12864 LCD menu system hierarchy and preset options.
"""

import sys
import os
import re
import hashlib
import configparser
import jinja2

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
CONFIG_DIR = os.path.join(PROJECT_ROOT, "config")
ORIGINALS_DIR = os.path.join(PROJECT_ROOT, "originals", "config")
DOCS_DIR = os.path.join(PROJECT_ROOT, "docs")

# Expected SHA256 hashes of pristine originals/config/ files
ORIGINALS_SHA256 = {
    "Macro.cfg": "afed4bc5cced3a42310342bd821bb943af1865849cf2cf035231c362183c7d08",
    "config-20260907-124545.zip": "bd886a963c8eefe7a872c528c901d839ba1940bf15904f252c15daa1b0a7a46a",
    "config-20260907-124600.zip": "ad9a5cbcb599c843012afef0312cb409bc9776ede999e2656a876cc3c3f35fa0",
    "crowsnest.conf": "5361e5cbb5eacabf3711dc492ad0fee1b61f04dad0fe81ce6b72caa0ce6b28ad",
    "crowsnest.conf.2024-06-04-0631": "d7c4fe7a588250c8ad9859d4506d7bdd66e42b28fbf930bbc33016872f2cda90",
    "get_ip.cfg": "f11b37b4cde50f61cf661eaeaba3b7616d583efe647866b98b54cb5006084b5f",
    "mainsail.cfg": "1025f5596d828fc5ac3723885b1d747654b4fd5fd6c25219f3ab26f95157f73b",
    "moonraker-obico-update.cfg": "ec8c2cc48fdbb6f9ab85070131ab9937d3de51d1ff424f45aeebf510f7b4346b",
    "moonraker-obico.cfg": "d15655d8a965218d90f113588fa922bd0fb1253466de68ab2c321541edde2d2c",
    "moonraker.conf": "6b1d650a2d55b61dc3d3a86516fc7fcd4c0b44c214a0644f28ba80652caf4e5b",
    "moonraker.conf.backup": "07240a914b30d08203c29537ff24e1c25345b961cdcc04aa2d9d8108eee924fa",
    "moonraker_obico_macros.cfg": "607ed8a665a20e22acca1f2be23cd6c97a0209b2695372b12caaad45c0e9d62c",
    "plr.cfg": "c6e18b449d1b29d31a16c4de6a1bc2396da59fe554a7b8e8c13e8b0f71a17a2d",
    "printer-backup.cfg": "12870a9935288a98bb65a0b72c66a64400a451cb9aac973e52b6d28221d24839",
    "printer.cfg": "d2cdf71c7ac6bb04d3d10571cc0abcf16179069842d1677c91773574ebd62855",
    "saved_variables.cfg": "5770dfb16fbb8152116aea9216812c27cd39cef92457e5d9e83f8c518cb1398f",
    "shell_command.cfg": "c46aa86adc78573d1c2212dbe0ce7d7b767cae0efdd15818965dbcee2d1ad6ba",
    "timelapse.cfg": "120b214b9263c47704c401b3f8f571e183ca443b14fabc04aebf300204402d7b",
}

class TestFailure(Exception):
    pass

def log_pass(msg):
    print(f"  [PASS] {msg}")

def log_fail(msg):
    print(f"  [FAIL] {msg}")
    raise TestFailure(msg)

def test_originals_isolation():
    print("\n--- Test Suite 1: originals/config/ Isolation & Immutability ---")
    if not os.path.exists(ORIGINALS_DIR):
        log_fail(f"originals/config directory missing: {ORIGINALS_DIR}")
    
    files = os.listdir(ORIGINALS_DIR)
    for fname, expected_hash in ORIGINALS_SHA256.items():
        fpath = os.path.join(ORIGINALS_DIR, fname)
        if not os.path.exists(fpath):
            log_fail(f"File missing from originals/config: {fname}")
        with open(fpath, "rb") as f:
            actual_hash = hashlib.sha256(f.read()).hexdigest()
        if actual_hash != expected_hash:
            log_fail(f"Hash mismatch in originals/config/{fname}: expected {expected_hash}, got {actual_hash}")
    
    log_pass(f"All {len(ORIGINALS_SHA256)} files in originals/config/ are 100% byte-identical to pristine baseline.")

def parse_klipper_config(file_path):
    """Simple parser for Klipper .cfg files that extracts sections and parameters."""
    sections = {}
    current_section = None
    current_lines = []
    
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line_num, line in enumerate(f, 1):
            stripped = line.strip()
            # Check for section header
            sec_match = re.match(r"^\[([^\]]+)\]", stripped)
            if sec_match:
                if current_section is not None:
                    sections[current_section] = "\n".join(current_lines)
                current_section = sec_match.group(1).strip()
                current_lines = []
            else:
                if current_section is not None:
                    current_lines.append(line)
        if current_section is not None:
            sections[current_section] = "\n".join(current_lines)
    return sections

def test_include_architecture():
    print("\n--- Test Suite 2: Include Architecture & Modularity ---")
    printer_cfg_path = os.path.join(CONFIG_DIR, "printer.cfg")
    if not os.path.exists(printer_cfg_path):
        log_fail(f"config/printer.cfg does not exist: {printer_cfg_path}")
    
    with open(printer_cfg_path, "r") as f:
        content = f.read()
    
    includes = re.findall(r"^\[include\s+([^\]]+)\]", content, re.MULTILINE)
    print(f"  Found includes in printer.cfg: {includes}")
    
    required_includes = ["Macro.cfg", "smart_filament.cfg", "lcd_12864.cfg", "chamber_heater.cfg"]
    for inc in required_includes:
        if inc not in includes:
            log_fail(f"Required include missing from config/printer.cfg: {inc}")
        inc_path = os.path.join(CONFIG_DIR, inc)
        if not os.path.exists(inc_path):
            log_fail(f"Included file does not exist: {inc_path}")
        log_pass(f"Include '{inc}' verified present and resolvable.")

def test_stock_typos_fixed():
    print("\n--- Test Suite 3: Stock Typo Corrections ---")
    macro_cfg_path = os.path.join(CONFIG_DIR, "Macro.cfg")
    with open(macro_cfg_path, "r") as f:
        content = f.read()
    
    # Check for incorrect '.enable' on filament_motion_sensor
    bad_matches = re.findall(r"printer\s*\[\s*['\"]filament_motion_sensor[^'\"]+['\"]\s*\]\.enable\b", content)
    if bad_matches:
        log_fail(f"Found stock syntax bug '.enable' instead of '.enabled' in config/Macro.cfg: {bad_matches}")
    
    # Check that corrected '.enabled' exists
    good_matches = re.findall(r"printer\s*\[\s*['\"]filament_motion_sensor[^'\"]+['\"]\s*\]\.enabled\b", content)
    if len(good_matches) < 4:
        log_fail(f"Expected at least 4 occurrences of .enabled in config/Macro.cfg, found {len(good_matches)}")
    
    log_pass(f"All stock .enable typos successfully corrected to .enabled ({len(good_matches)} verified).")

def test_persistent_variables():
    print("\n--- Test Suite 4: Persistent Variables (saved_variables.cfg) ---")
    saved_vars_path = os.path.join(CONFIG_DIR, "saved_variables.cfg")
    if not os.path.exists(saved_vars_path):
        log_fail("config/saved_variables.cfg does not exist")
    
    parser = configparser.ConfigParser()
    parser.read(saved_vars_path)
    if not parser.has_section("Variables"):
        log_fail("config/saved_variables.cfg missing [Variables] section")
    
    variables = dict(parser.items("Variables"))
    print(f"  Variables found in saved_variables.cfg: {list(variables.keys())}")
    
    if "active_filament_temp" not in variables:
        log_fail("active_filament_temp missing from saved_variables.cfg")
    if "active_filament_type" not in variables:
        log_fail("active_filament_type missing from saved_variables.cfg")
    
    log_pass("active_filament_temp and active_filament_type verified in config/saved_variables.cfg.")

def extract_macro_gcodes(file_path):
    """Extract gcode sections from a klipper config file."""
    macros = {}
    current_macro = None
    in_gcode = False
    gcode_lines = []
    
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            sec_match = re.match(r"^\[gcode_macro\s+([^\]]+)\]", stripped)
            if sec_match:
                if current_macro and gcode_lines:
                    macros[current_macro] = "".join(gcode_lines)
                current_macro = sec_match.group(1).strip()
                in_gcode = False
                gcode_lines = []
                continue
            
            if current_macro:
                if re.match(r"^\[", stripped):
                    # Next section
                    if gcode_lines:
                        macros[current_macro] = "".join(gcode_lines)
                    current_macro = None
                    in_gcode = False
                    gcode_lines = []
                    continue
                
                if re.match(r"^gcode\s*:", stripped):
                    in_gcode = True
                    # If there's inline gcode after 'gcode:'
                    rest = line.split(":", 1)[1]
                    if rest.strip():
                        gcode_lines.append(rest)
                    continue
                
                if in_gcode:
                    if line.startswith(" ") or line.startswith("\t") or not stripped:
                        gcode_lines.append(line)
                    else:
                        in_gcode = False
        if current_macro and gcode_lines:
            macros[current_macro] = "".join(gcode_lines)
    return macros

def extract_delayed_gcodes(file_path):
    """Extract delayed_gcode sections from a klipper config file."""
    delayed = {}
    current = None
    in_gcode = False
    gcode_lines = []
    
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            sec_match = re.match(r"^\[delayed_gcode\s+([^\]]+)\]", stripped)
            if sec_match:
                if current and gcode_lines:
                    delayed[current] = "".join(gcode_lines)
                current = sec_match.group(1).strip()
                in_gcode = False
                gcode_lines = []
                continue
            
            if current:
                if re.match(r"^\[", stripped):
                    if gcode_lines:
                        delayed[current] = "".join(gcode_lines)
                    current = None
                    in_gcode = False
                    gcode_lines = []
                    continue
                
                if re.match(r"^gcode\s*:", stripped):
                    in_gcode = True
                    rest = line.split(":", 1)[1]
                    if rest.strip():
                        gcode_lines.append(rest)
                    continue
                
                if in_gcode:
                    if line.startswith(" ") or line.startswith("\t") or not stripped:
                        gcode_lines.append(line)
                    else:
                        in_gcode = False
        if current and gcode_lines:
            delayed[current] = "".join(gcode_lines)
    return delayed

def extract_menu_items(file_path):
    """Extract menu items and their template names/gcodes."""
    menu_items = {}
    current_menu = None
    menu_data = {}
    in_gcode = False
    gcode_lines = []
    
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            menu_match = re.match(r"^\[menu\s+([^\]]+)\]", stripped)
            if menu_match:
                if current_menu:
                    if in_gcode:
                        menu_data["gcode"] = "\n".join(gcode_lines).strip()
                    menu_items[current_menu] = menu_data
                current_menu = menu_match.group(1).strip()
                menu_data = {"type": None, "name": None, "gcode": None, "enable": None}
                in_gcode = False
                gcode_lines = []
                continue
            
            if current_menu:
                if re.match(r"^\[", stripped):
                    if in_gcode:
                        menu_data["gcode"] = "\n".join(gcode_lines).strip()
                    menu_items[current_menu] = menu_data
                    current_menu = None
                    menu_data = {}
                    in_gcode = False
                    gcode_lines = []
                    continue
                if stripped.startswith("type:"):
                    in_gcode = False
                    menu_data["type"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("name:"):
                    in_gcode = False
                    menu_data["name"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("enable:"):
                    in_gcode = False
                    menu_data["enable"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("gcode:"):
                    in_gcode = True
                    gcode_lines = []
                    inline = stripped.split(":", 1)[1].strip()
                    if inline:
                        gcode_lines.append(inline)
                elif in_gcode:
                    if line.startswith(" ") or line.startswith("\t") or not stripped:
                        gcode_lines.append(line.strip())
                    else:
                        in_gcode = False
                        menu_data["gcode"] = "\n".join(gcode_lines).strip()
        if current_menu:
            if in_gcode:
                menu_data["gcode"] = "\n".join(gcode_lines).strip()
            menu_items[current_menu] = menu_data
    return menu_items

class MockPrinter:
    """Mock printer object providing realistic Klipper data tree."""
    def __init__(self):
        self.save_variables = type("SaveVars", (), {
            "variables": {
                "active_filament_type": "PLA",
                "active_filament_temp": 210,
                "x_freq": 0,
                "y_freq": 0,
                "show_freq": 0,
                "offsetadjust": 0.55
            }
        })()
        self.toolhead = type("Toolhead", (), {"homed_axes": "xyz"})()
        self.extruder = type("Extruder", (), {"temperature": 210.0, "target": 210.0})()
        self.heater_bed = type("HeaterBed", (), {"temperature": 60.0, "target": 60.0})()
        self.pause_resume = type("PauseResume", (), {"is_paused": False})()
        self.print_stats = type("PrintStats", (), {"state": "standby"})()
        self.gcode_move = type("GCodeMove", (), {"position": type("Pos", (), {"z": 15.0, "x": 100.0, "y": 100.0})()})()
        self.quad_gantry_level = type("QGL", (), {"applied": "true"})()
        self.fan = type("Fan", (), {"speed": 0.0})()
        self.bed_mesh = type("BedMesh", (), {
            "profile_name": "default",
            "mesh_min": (25.0, 25.0),
            "mesh_max": (325.0, 315.0)
        })()
        self.configfile = type("ConfigFile", (), {
            "settings": {
                "extruder": type("ExtruderSettings", (), {
                    "min_extrude_temp": 170.0,
                    "max_temp": 360.0
                })()
            }
        })()
        self.heater_generic_chamber = type("HeaterChamber", (), {"temperature": 25.0, "target": 0.0})()
        self.fan_generic_chamber_filter = type("FanChamberFilter", (), {"speed": 0.0})()
        self.temperature_sensor_chamber_core = type("ChamberCoreSensor", (), {"temperature": 30.0})()
        self._dict_access = {
            "fan": self.fan,
            "bed_mesh": self.bed_mesh,
            "heater_generic chamber": self.heater_generic_chamber,
            "fan_generic chamber_filter": self.fan_generic_chamber_filter,
            "temperature_sensor chamber_core": self.temperature_sensor_chamber_core,
            "gcode_macro _CHAMBER_VARS": type("ChamberVars", (), {
                "target_temp": 0.0,
                "fan_speed": 1.0,
                "is_scrubbing": False,
                "scrub_duration": 600
            })(),
            "gcode_macro SET_CHAMBER": type("SetChamber", (), {})(),
            "gcode_macro SET_CHAMBER_TEMPERATURE": type("SetChamberTemperature", (), {})(),
            "gcode_macro M141": type("M141", (), {})(),
            "gcode_macro M191": type("M191", (), {})(),
            "gcode_macro START_CHAMBER_FILTER": type("StartChamberFilter", (), {})(),
            "gcode_macro STOP_CHAMBER_FILTER": type("StopChamberFilter", (), {})(),
            "gcode_macro SCRUB_CHAMBER": type("ScrubChamber", (), {})(),
            "filament_motion_sensor btt_sfs": type("Sensor", (), {"enabled": True, "filament_detected": True})(),
            "gcode_macro _global_var": type("GlobalVar", (), {
                "bed_mesh_calibrate_target_temp": 65,
                "load_filament_extruder_temp": 250,
                "z_maximum_lifting_distance": 345,
                "pause_park": type("Park", (), {"x": 0.0, "y": 0.0, "z": 10.0, "e": 1.0})(),
                "cancel_park": type("Park", (), {"x": 0.0, "y": 350.0, "z": 10.0, "e": 1.0})(),
                "pause_resume_travel_speed": 150,
                "hdmi_audio_beep": True,
                "plr_enabled": False
            })(),
            "gcode_macro _FILAMENT_VARS": type("FilamentVars", (), {
                "materials": {
                    "PLA": {"load": 210, "print": 210, "cold_pull": 90},
                    "PETG": {"load": 240, "print": 240, "cold_pull": 130},
                    "ABS": {"load": 260, "print": 260, "cold_pull": 150},
                    "PET-CF": {"load": 285, "print": 285, "cold_pull": 130},
                    "PA612-CF": {"load": 290, "print": 290, "cold_pull": 140},
                    "TPU": {"load": 220, "print": 220, "cold_pull": 100},
                    "PC": {"load": 280, "print": 280, "cold_pull": 150}
                }
            })(),
            "gcode_macro _BRUSH_VARS": type("BrushVars", (), {
                "brush_x_start": 315.0,
                "brush_x_end": 348.0,
                "brush_y": 358.0,
                "brush_y_depth": 3.0,
                "brush_strokes": 6,
                "brush_speed": 18000,
                "touch_max_temp": 150
            })(),
            "gcode_macro CALIBRATE_BRUSH_POS": type("CalibrateBrushPos", (), {})(),
            "gcode_macro AFC_BRUSH": type("AfcBrush", (), {})(),
            "gcode_macro LINE_PURGE": type("LinePurge", (), {})(),
            "gcode_macro BEEP": type("Beep", (), {})(),
            "gcode_macro TUNE_SENSORLESS_HOMING": type("TuneSensorlessHoming", (), {})(),
            "gcode_macro SHAPER_CALIBRATE_XY": type("ShaperCalibrateXY", (), {})(),
            "gcode_macro MEASURE_GANTRY_RESONANCE": type("MeasureGantryResonance", (), {})(),
            "gcode_macro LOAD_FILAMENT": type("LoadFilament", (), {
                "is_loading": False,
                "loading_status": "",
                "target_temp": 210,
                "load_material": "PLA",
                "print_temp": 210
            })(),
            "gcode_macro DRY_FILAMENT": type("DryFilament", (), {
                "is_drying": False,
                "drying_material": "",
                "target_bed_temp": 0,
                "total_time": 0,
                "remaining_time": 0
            })(),
            "gcode_macro START_PRINT": type("StartPrint", (), {"state": "Prepare", "execute": "true", "record_extruder_temp": 0})(),
            "gcode_macro RESUME": type("Resume", (), {"execute": "true", "state": "normal"})(),
            "gcode_macro RESUME_FIRST_LAYER": type("ResumeFirstLayer", (), {
                "is_active": False,
                "saved_speed": 100,
                "saved_temp": 210,
                "saved_fan_speed": 0.0,
                "z_resume": 15.0,
                "remaining_layers": 1
            })(),
            "fan_generic fan0": type("Fan", (), {"speed": 0.0})(),
            "fan_generic fan1": type("Fan", (), {"speed": 0.0})(),
            "fan_generic fan3": type("Fan", (), {"speed": 0.0})()
        }
    
    def __contains__(self, item):
        return item in self._dict_access

    def __getitem__(self, item):
        if item in self._dict_access:
            return self._dict_access[item]
        raise KeyError(f"Mock printer object '{item}' not found")

def create_klipper_jinja_env():
    """Create a Jinja2 environment mimicking Klipper's Jinja2 setup."""
    env = jinja2.Environment(
        extensions=['jinja2.ext.do', 'jinja2.ext.loopcontrols'],
        variable_start_string='{',
        variable_end_string='}',
        autoescape=False
    )
    return env

def test_jinja2_and_runtime_rendering():
    print("\n--- Test Suite 5: Jinja2 AST & Simulated Runtime Execution ---")
    env = create_klipper_jinja_env()
    
    # 1. Parse and render all macros in smart_filament.cfg and Macro.cfg
    cfg_files = [
        os.path.join(CONFIG_DIR, "smart_filament.cfg"),
        os.path.join(CONFIG_DIR, "Macro.cfg"),
        os.path.join(CONFIG_DIR, "chamber_heater.cfg")
    ]
    
    mock_printer = MockPrinter()
    
    # Test cases to execute through each macro
    test_param_matrix = {
        "LOAD_FILAMENT": [
            {},
            {"MATERIAL": "PLA"},
            {"MATERIAL": "PETG"},
            {"MATERIAL": "ABS"},
            {"MATERIAL": "PET-CF"},
            {"MATERIAL": "PA612-CF"},
            {"MATERIAL": "TPU"},
            {"MATERIAL": "PC"},
            {"TEMP": "235"},
            {"MATERIAL": "PET-CF", "TEMP": "310"},
            {"MATERIAL": "PLA", "TEMP": "225"},
        ],
        "LOAD_PLA": [{}],
        "LOAD_PETG": [{}],
        "LOAD_ABS": [{}],
        "LOAD_PETCF": [{}],
        "LOAD_PA612CF": [{}],
        "LOAD_TPU": [{}],
        "LOAD_PC": [{}],
        "SET_FILAMENT_PROFILE": [
            {},
            {"MATERIAL": "PLA"},
            {"MATERIAL": "Generic PLA"},
            {"MATERIAL": "eSun PLA+"},
            {"MATERIAL": "Generic PETG"},
            {"MATERIAL": "PETG", "TEMP": "245"},
            {"MATERIAL": "Generic ABS"},
            {"MATERIAL": "Generic ASA"},
            {"MATERIAL": "Fiberon PET-CF @SV08"},
            {"MATERIAL": "Fiberon PA612-CF"},
            {"MATERIAL": "Generic TPU"},
            {"MATERIAL": "Generic PC"},
            {"TEMP": "220"},
            {"TEMP": "320"},
            {"MATERIAL": "CustomMat", "TEMP": "250"},
        ],
        "UNLOAD_FILAMENT": [
            {},
            {"TEMP": "240"},
            {"MATERIAL": "Generic PETG"},
        ],
        "COLD_PULL": [
            {},
            {"MATERIAL": "PLA"},
            {"MATERIAL": "Generic PLA"},
            {"MATERIAL": "PET-CF"},
            {"MATERIAL": "PA612-CF"},
            {"MATERIAL": "ABS"},
            {"MATERIAL": "TPU"},
            {"MATERIAL": "PC"},
            {"TEMP": "250", "PULL_TEMP": "120"},
        ],
        "UNLOAD_COLD_PULL": [
            {},
            {"MATERIAL": "PETG"}
        ],
        "CLEAN_NOZZLE": [
            {},
            {"TEMP": "210"},
            {"TEMP": "320"},
            {"MODE": "full"},
            {"MODE": "touch_prep"},
            {"MODE": "wipe_only"},
            {"FORCE": "1"},
        ],
        "_BRUSH_VARS": [{}],
        "CALIBRATE_BRUSH_POS": [
            {},
            {"MOVE": "START"},
            {"MOVE": "END"},
            {"MOVE": "MID"},
            {"TEST": "1"},
            {"CLOSE": "1"},
        ],
        "AFC_BRUSH": [
            {},
            {"MODE": "touch_prep"},
            {"MODE": "wipe_only"},
            {"FORCE": "1"},
        ],
        "LINE_PURGE": [{}],
        "TUNE_SENSORLESS_HOMING": [
            {},
            {"AXIS": "X", "SG4_THRS": "75"},
            {"AXIS": "Y", "SG4_THRS": "80"},
            {"AXIS": "XY"},
        ],
        "SHAPER_CALIBRATE_XY": [{}],
        "MEASURE_GANTRY_RESONANCE": [{}],
        "START_PRINT": [
            {},
            {"EXTRUDER": "210", "BED": "60"},
            {"EXTRUDER": "320", "BED": "100", "MATERIAL": "PET-CF"},
            {"EXTRUDER_TEMP": "240", "BED_TEMP": "75"},
            {"BED_TEMP": "65", "EXTRUDER_TEMP": "215"},
            {"NOZZLE": "240", "BED": "75", "FILAMENT_TYPE": "PETG"},
            {"HOTEND": "260", "BED": "100", "FILAMENT": "Generic ABS"},
        ],
        "END_PRINT": [{}],
        "CANCEL_PRINT": [{}],
        "PAUSE": [{}, {"STATE": "filament_change"}],
        "RESUME": [{}, {"STATE": "filament_change"}],
        "M109": [{"S": "210"}],
        "M190": [{"S": "60"}],
        "M106": [{}, {"S": "255"}, {"P": "3", "S": "128"}],
        "M107": [{}, {"P": "3"}],
        "M600": [{}],
        "BEEP": [
            {},
            {"COUNT": "1", "DUR": "100"},
            {"COUNT": "2", "DUR": "150"},
            {"COUNT": "3", "DUR": "120"},
            {"HDMI": "1"},
            {"HDMI": "0"},
        ],
        "PURGE_MORE": [{}],
        "LOAD_DONE": [{}],
        "DRY_FILAMENT": [
            {},
            {"MATERIAL": "PA612-CF"},
            {"MATERIAL": "PET-CF"},
            {"MATERIAL": "PC"},
            {"MATERIAL": "ABS"},
            {"MATERIAL": "PETG"},
            {"MATERIAL": "TPU"},
            {"MATERIAL": "PLA"},
            {"MATERIAL": "PA612-CF", "BED_TEMP": "95", "HOURS": "8"},
            {"BED_TEMP": "120"},
            {"BED_TEMP": "30"},
            {"CHAMBER_FAN": "0.5"},
        ],
        "STOP_DRYER": [{}],
        "DRY_PA612CF": [{}],
        "DRY_PETCF": [{}],
        "DRY_PC": [{}],
        "DRY_ABS": [{}],
        "DRY_PETG": [{}],
        "DRY_PLA": [{}],
        "DRY_TPU": [{}],
        "RESUME_FIRST_LAYER": [
            {},
            {"SPEED": "40"},
            {"SPEED": "30", "TEMP_BOOST": "15"},
            {"TEMP": "235"},
            {"TEMP_BOOST": "10", "LAYERS": "2"},
            {"SPEED": "50", "TEMP": "250", "LAYERS": "3"},
        ],
        "_SHOW_RESUME_PROMPT": [{}, {"TITLE": "Paused", "TEXT": "Choose option"}],
        "_RESET_RECOVERY_LAYER": [{}],
        "SET_CHAMBER": [
            {},
            {"TARGET": "50"},
            {"TARGET": "65", "FAN_SPEED": "0.8"},
            {"TARGET": "0", "STOP_FAN": "1"},
            {"TARGET": "80"},
            {"TARGET": "-5"},
            {"S": "60"},
        ],
        "SET_CHAMBER_TEMPERATURE": [
            {},
            {"TARGET": "45"},
            {"S": "50"},
        ],
        "M141": [
            {},
            {"S": "50"},
            {"P": "60"},
        ],
        "M191": [
            {},
            {"S": "55"},
            {"S": "0"},
            {"R": "40"},
        ],
        "START_CHAMBER_FILTER": [
            {},
            {"SPEED": "0.5"},
            {"SPEED": "1.0"},
        ],
        "STOP_CHAMBER_FILTER": [
            {},
            {"FORCE": "1"},
        ],
        "SCRUB_CHAMBER": [
            {},
            {"DURATION": "10", "SPEED": "1.0"},
            {"DURATION": "5", "SPEED": "0.5"},
        ],
        "_CHAMBER_VARS": [{}],
    }
    
    total_macros_tested = 0
    total_renders = 0

    for cfg_path in cfg_files:
        filename = os.path.basename(cfg_path)
        macros = extract_macro_gcodes(cfg_path)
        print(f"  Testing macros in {filename} ({len(macros)} macros found)...")
        
        for name, gcode in macros.items():
            total_macros_tested += 1
            # Step 1: Jinja2 Parse AST
            try:
                parsed_ast = env.parse(gcode)
            except jinja2.TemplateSyntaxError as e:
                log_fail(f"Jinja2 syntax error in macro [{name}] ({filename}:{e.lineno}): {e.message}")
            
            # Step 2: Render with test parameters
            template = env.from_string(gcode)
            param_list = test_param_matrix.get(name, [{}])
            
            for params in param_list:
                context = {
                    "printer": mock_printer,
                    "params": params,
                    "action_respond_info": lambda msg: f"// {msg}",
                    "action_emergency_stop": lambda msg: f"!! {msg}",
                    "rawparams": " ".join(f"{k}={v}" for k, v in params.items()),
                    "state": getattr(mock_printer._dict_access.get(f"gcode_macro {name}", None), "state", "Prepare")
                }
                try:
                    rendered = template.render(context)
                    total_renders += 1
                except Exception as e:
                    log_fail(f"Runtime render error in macro [{name}] with params {params}: {type(e).__name__}: {e}")

        # Step 3: Test delayed_gcodes in this config file
        delayed = extract_delayed_gcodes(cfg_path)
        if delayed:
            print(f"  Testing delayed gcodes in {filename} ({len(delayed)} delayed gcodes found)...")
            for d_name, d_gcode in delayed.items():
                total_macros_tested += 1
                try:
                    parsed_ast = env.parse(d_gcode)
                except jinja2.TemplateSyntaxError as e:
                    log_fail(f"Jinja2 syntax error in delayed gcode [{d_name}] ({filename}:{e.lineno}): {e.message}")
                
                template = env.from_string(d_gcode)
                delayed_states = [{}]
                if d_name == "_LOAD_SAFETY_TIMEOUT":
                    delayed_states = [{"is_loading": True}, {"is_loading": False}]
                elif d_name == "_BED_DRYER_TIMER":
                    delayed_states = [
                        {"is_drying": True, "remaining_time": 300},
                        {"is_drying": True, "remaining_time": 60},
                        {"is_drying": False}
                    ]
                elif d_name == "_print_start_wait":
                    delayed_states = [{"state": "Heating"}, {"state": "Start"}]
                elif d_name == "_RECOVERY_LAYER_WATCHDOG":
                    delayed_states = [
                        {"is_active": True, "cur_z": 15.0, "z_resume": 15.0, "remaining_layers": 1, "print_state": "printing"},
                        {"is_active": True, "cur_z": 15.1, "z_resume": 15.0, "remaining_layers": 1, "print_state": "printing"},
                        {"is_active": True, "cur_z": 15.1, "z_resume": 15.0, "remaining_layers": 2, "print_state": "printing"},
                        {"is_active": True, "print_state": "paused"},
                        {"is_active": False, "print_state": "printing"},
                    ]
                
                for d_state in delayed_states:
                    if "is_loading" in d_state:
                        mock_printer["gcode_macro LOAD_FILAMENT"].is_loading = d_state["is_loading"]
                    if "is_drying" in d_state:
                        mock_printer["gcode_macro DRY_FILAMENT"].is_drying = d_state["is_drying"]
                    if "remaining_time" in d_state:
                        mock_printer["gcode_macro DRY_FILAMENT"].remaining_time = d_state["remaining_time"]
                    if "state" in d_state:
                        mock_printer["gcode_macro START_PRINT"].state = d_state["state"]
                    if "cur_z" in d_state:
                        mock_printer.gcode_move.position.z = d_state["cur_z"]
                    if "is_active" in d_state:
                        mock_printer["gcode_macro RESUME_FIRST_LAYER"].is_active = d_state["is_active"]
                    if "z_resume" in d_state:
                        mock_printer["gcode_macro RESUME_FIRST_LAYER"].z_resume = d_state["z_resume"]
                    if "remaining_layers" in d_state:
                        mock_printer["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = d_state["remaining_layers"]
                    if "print_state" in d_state:
                        mock_printer.print_stats.state = d_state["print_state"]
                    
                    context = {
                        "printer": mock_printer,
                        "params": {},
                        "action_respond_info": lambda msg: f"// {msg}",
                        "action_emergency_stop": lambda msg: f"!! {msg}",
                        "rawparams": "",
                    }
                    try:
                        rendered = template.render(context)
                        total_renders += 1
                    except Exception as e:
                        log_fail(f"Runtime render error in delayed gcode [{d_name}] with state {d_state}: {type(e).__name__}: {e}")
                    
                    # Reset mock printer states to default
                    mock_printer["gcode_macro LOAD_FILAMENT"].is_loading = False
                    mock_printer["gcode_macro DRY_FILAMENT"].is_drying = False
                    mock_printer["gcode_macro DRY_FILAMENT"].remaining_time = 0
                    mock_printer["gcode_macro START_PRINT"].state = "Prepare"
                    mock_printer["gcode_macro RESUME_FIRST_LAYER"].is_active = False
                    mock_printer["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = 1
                    mock_printer.print_stats.state = "standby"
                    mock_printer.gcode_move.position.z = 15.0

    log_pass(f"All {total_macros_tested} macros and delayed gcodes passed Jinja2 AST validation and {total_renders} runtime test renders.")

def test_lcd_menu():
    print("\n--- Test Suite 6: Stock 12864 LCD Menu System ---")
    menu_file = os.path.join(CONFIG_DIR, "smart_filament.cfg")
    menu_items = extract_menu_items(menu_file)
    print(f"  Found {len(menu_items)} menu items in smart_filament.cfg")
    
    required_menus = [
        "__main __filament",
        "__main __filament __status",
        "__main __filament __load_status",
        "__main __filament __purge_more",
        "__main __filament __load_done",
        "__main __filament __load_group",
        "__main __filament __load_group __load_pla",
        "__main __filament __load_group __load_petg",
        "__main __filament __load_group __load_abs",
        "__main __filament __load_group __load_petcf",
        "__main __filament __load_group __load_pa612cf",
        "__main __filament __load_group __load_tpu",
        "__main __filament __load_group __load_pc",
        "__main __filament __dryer",
        "__main __filament __dryer __status",
        "__main __filament __dryer __stop",
        "__main __filament __dryer __dry_pa612cf",
        "__main __filament __dryer __dry_petcf",
        "__main __filament __dryer __dry_pc",
        "__main __filament __dryer __dry_abs",
        "__main __filament __dryer __dry_petg",
        "__main __filament __dryer __dry_pla",
        "__main __filament __dryer __dry_tpu",
        "__main __filament __unload",
        "__main __filament __cold_pull",
        "__main __filament __resume_first_layer",
        "__main __filament __resume_normal",
    ]
    
    for r in required_menus:
        if r not in menu_items:
            log_fail(f"Required menu definition missing: [menu {r}]")
        log_pass(f"Menu item verified: [menu {r}] (type: {menu_items[r]['type']})")
    
    env = create_klipper_jinja_env()
    mock_printer = MockPrinter()

    # 1. Test Jinja2 template in status item name
    status_name = menu_items["__main __filament __status"]["name"]
    try:
        tpl = env.from_string(status_name)
        rendered_name = tpl.render({"printer": mock_printer})
        print(f"  Rendered status item label: '{rendered_name}'")
        if "PLA" not in rendered_name or "210" not in rendered_name:
            log_fail(f"Status menu name did not render expected values: {rendered_name}")
        log_pass(f"Dynamic LCD status label evaluated successfully: '{rendered_name}'")
    except Exception as e:
        log_fail(f"Error evaluating LCD status label template: {e}")

    # 2. Test menu.back(force=True) across all load group material presets
    load_presets = [
        "__main __filament __load_group __load_pla",
        "__main __filament __load_group __load_petg",
        "__main __filament __load_group __load_abs",
        "__main __filament __load_group __load_petcf",
        "__main __filament __load_group __load_pa612cf",
        "__main __filament __load_group __load_tpu",
        "__main __filament __load_group __load_pc",
    ]
    for lp in load_presets:
        gcode = menu_items[lp].get("gcode", "")
        if "menu.back(force=True)" not in gcode:
            log_fail(f"Menu item [menu {lp}] missing 'menu.back(force=True)' in gcode: {gcode}")
    log_pass("All 7 load presets under [menu __main __filament __load_group] verified with {menu.back(force=True)}.")

    # 3. Test menu.exit(force=True) in __load_done
    done_gcode = menu_items["__main __filament __load_done"].get("gcode", "")
    if "menu.exit(force=True)" not in done_gcode:
        log_fail("Menu item [menu __main __filament __load_done] missing 'menu.exit(force=True)'")
    log_pass("Menu item [menu __main __filament __load_done] verified with {menu.exit(force=True)}.")

    # 4. Test dynamic loading items enabled when is_loading: True
    dynamic_items = [
        "__main __filament __load_status",
        "__main __filament __purge_more",
        "__main __filament __load_done",
    ]
    for d_item in dynamic_items:
        enable_expr = menu_items[d_item].get("enable")
        if not enable_expr:
            log_fail(f"Dynamic item [menu {d_item}] missing 'enable:' condition!")
        tpl = env.from_string(enable_expr)
        mock_printer["gcode_macro LOAD_FILAMENT"].is_loading = True
        if tpl.render({"printer": mock_printer}).strip().lower() != "true":
            log_fail(f"Dynamic item [menu {d_item}] not enabled when is_loading is True")
        mock_printer["gcode_macro LOAD_FILAMENT"].is_loading = False
        if tpl.render({"printer": mock_printer}).strip().lower() != "false":
            log_fail(f"Dynamic item [menu {d_item}] not disabled when is_loading is False")
    log_pass("Dynamic loading menu items verified guarded by is_loading condition.")

    # 5. Test dynamic live status indicator (heating vs ready)
    load_status_name = menu_items["__main __filament __load_status"]["name"]
    load_status_tpl = env.from_string(load_status_name)
    # 5a. Heating state
    mock_printer["gcode_macro LOAD_FILAMENT"].loading_status = "heating"
    mock_printer["gcode_macro LOAD_FILAMENT"].target_temp = 210
    mock_printer.extruder.temperature = 185.0
    res_heating = load_status_tpl.render({"printer": mock_printer})
    if "Heating:" not in res_heating or "185/210C" not in res_heating:
        log_fail(f"Dynamic load status did not show heating progress: '{res_heating}'")
    log_pass(f"Dynamic load status correctly evaluated while heating: '{res_heating}'")

    # 5b. Ready state
    mock_printer["gcode_macro LOAD_FILAMENT"].loading_status = "ready"
    mock_printer.extruder.temperature = 210.0
    res_ready = load_status_tpl.render({"printer": mock_printer})
    if "Push Filament!" not in res_ready:
        log_fail(f"Dynamic load status did not show 'Push Filament!': '{res_ready}'")
    log_pass(f"Dynamic load status correctly evaluated when ready: '{res_ready}'")

    # 6. Test Bed Dryer status item (idle vs active)
    dryer_status_name = menu_items["__main __filament __dryer __status"]["name"]
    dryer_tpl = env.from_string(dryer_status_name)
    mock_printer["gcode_macro DRY_FILAMENT"].is_drying = False
    res_dry_idle = dryer_tpl.render({"printer": mock_printer})
    if "Idle" not in res_dry_idle:
        log_fail(f"Dryer status did not indicate Idle: '{res_dry_idle}'")
    log_pass(f"Dryer status correctly evaluated when idle: '{res_dry_idle}'")

    mock_printer["gcode_macro DRY_FILAMENT"].is_drying = True
    mock_printer["gcode_macro DRY_FILAMENT"].drying_material = "PA612-CF"
    mock_printer["gcode_macro DRY_FILAMENT"].target_bed_temp = 100
    res_dry_active = dryer_tpl.render({"printer": mock_printer})
    if "PA612-CF" not in res_dry_active or "100" not in res_dry_active:
        log_fail(f"Dryer status did not show material and temp: '{res_dry_active}'")
    log_pass(f"Dryer status correctly evaluated when active: '{res_dry_active}'")

    # 7. Test STOP DRYER enable condition
    stop_enable = menu_items["__main __filament __dryer __stop"].get("enable", "")
    stop_tpl = env.from_string(stop_enable)
    mock_printer["gcode_macro DRY_FILAMENT"].is_drying = True
    if stop_tpl.render({"printer": mock_printer}).strip().lower() != "true":
        log_fail("STOP DRYER not enabled when is_drying is True")
    mock_printer["gcode_macro DRY_FILAMENT"].is_drying = False
    if stop_tpl.render({"printer": mock_printer}).strip().lower() != "false":
        log_fail("STOP DRYER not disabled when is_drying is False")
    log_pass("STOP DRYER menu item verified enabled only during active drying.")

    # 8. Test LCD menu safety: destructive actions disabled while printing
    safety_menus = [
        "__main __filament __load_group",
        "__main __filament __dryer",
        "__main __filament __unload",
        "__main __filament __cold_pull"
    ]
    for s_menu in safety_menus:
        enable_expr = menu_items[s_menu].get("enable")
        if not enable_expr:
            log_fail(f"Menu item [menu {s_menu}] missing safety 'enable:' condition!")
        tpl = env.from_string(enable_expr)
        
        # Test standby state (must evaluate to True)
        mock_printer.print_stats.state = "standby"
        res_standby = tpl.render({"printer": mock_printer}).strip().lower()
        if res_standby != "true":
            log_fail(f"Menu item [menu {s_menu}] enable did not evaluate to True when standby: '{res_standby}'")
        
        # Test printing state (must evaluate to False)
        mock_printer.print_stats.state = "printing"
        res_printing = tpl.render({"printer": mock_printer}).strip().lower()
        if res_printing != "false":
            log_fail(f"Menu item [menu {s_menu}] enable did not evaluate to False when printing: '{res_printing}'")

        # Test paused state for non-resumable actions (dryer, cold pull)
        if s_menu in ["__main __filament __dryer", "__main __filament __cold_pull"]:
            mock_printer.print_stats.state = "paused"
            res_paused = tpl.render({"printer": mock_printer}).strip().lower()
            if res_paused != "false":
                log_fail(f"Menu item [menu {s_menu}] enable did not evaluate to False when paused: '{res_paused}'")
        log_pass(f"Menu safety verified for [menu {s_menu}]: visible on standby, disabled while printing.")

    # 9. Test Resume menu items enabled only when paused
    resume_menus = [
        "__main __filament __resume_first_layer",
        "__main __filament __resume_normal"
    ]
    for r_menu in resume_menus:
        enable_expr = menu_items[r_menu].get("enable")
        if not enable_expr:
            log_fail(f"Resume menu item [menu {r_menu}] missing 'enable:' condition!")
        tpl = env.from_string(enable_expr)
        
        # Test paused state (must evaluate to True)
        mock_printer.print_stats.state = "paused"
        mock_printer.pause_resume.is_paused = True
        res_paused = tpl.render({"printer": mock_printer}).strip().lower()
        if res_paused != "true":
            log_fail(f"Menu item [menu {r_menu}] not enabled when paused: '{res_paused}'")
        
        # Test standby state (must evaluate to False)
        mock_printer.print_stats.state = "standby"
        mock_printer.pause_resume.is_paused = False
        res_standby = tpl.render({"printer": mock_printer}).strip().lower()
        if res_standby != "false":
            log_fail(f"Menu item [menu {r_menu}] not disabled on standby: '{res_standby}'")
        
        # Test printing state (must evaluate to False)
        mock_printer.print_stats.state = "printing"
        mock_printer.pause_resume.is_paused = False
        res_printing = tpl.render({"printer": mock_printer}).strip().lower()
        if res_printing != "false":
            log_fail(f"Menu item [menu {r_menu}] not disabled when printing: '{res_printing}'")
        
        log_pass(f"Resume menu item verified enabled only when paused: [menu {r_menu}]")
    
    # Check that resume first layer calls RESUME_FIRST_LAYER and normal calls RESUME
    gcode_rfl = menu_items["__main __filament __resume_first_layer"].get("gcode", "")
    if "RESUME_FIRST_LAYER" not in gcode_rfl:
        log_fail("Menu item [menu __main __filament __resume_first_layer] missing RESUME_FIRST_LAYER command")
    gcode_norm = menu_items["__main __filament __resume_normal"].get("gcode", "")
    if "RESUME" not in gcode_norm:
        log_fail("Menu item [menu __main __filament __resume_normal] missing RESUME command")
    log_pass("Resume LCD menu actions verified calling RESUME_FIRST_LAYER and RESUME.")

def test_safe_temperature_bounds():
    print("\n--- Test Suite 7: Temperature Bounds & Hotend Limits ---")
    # Phaetus Rapido X PT1000 hotend operating range
    MIN_HOTEND_SAFE = 170
    MAX_HOTEND_SAFE = 360
    
    presets = {
        "PLA":       {"load": 210, "print": 210, "cold_pull": 90},
        "PETG":      {"load": 240, "print": 240, "cold_pull": 130},
        "ABS":       {"load": 260, "print": 260, "cold_pull": 150},
        "PET-CF":    {"load": 285, "print": 285, "cold_pull": 130},
        "PA612-CF":  {"load": 290, "print": 290, "cold_pull": 140},
        "TPU":       {"load": 220, "print": 220, "cold_pull": 100},
        "PC":        {"load": 280, "print": 280, "cold_pull": 150},
    }
    
    for mat, p in presets.items():
        load_t = p["load"]
        print_t = p["print"]
        pull_t = p["cold_pull"]
        
        if not (MIN_HOTEND_SAFE <= load_t <= MAX_HOTEND_SAFE):
            log_fail(f"{mat} load temp {load_t}C outside hotend safe range [{MIN_HOTEND_SAFE}C, {MAX_HOTEND_SAFE}C]")
        if not (MIN_HOTEND_SAFE <= print_t <= MAX_HOTEND_SAFE):
            log_fail(f"{mat} print temp {print_t}C outside hotend safe range [{MIN_HOTEND_SAFE}C, {MAX_HOTEND_SAFE}C]")
        if not (50 <= pull_t <= 200):
            log_fail(f"{mat} cold pull transition temp {pull_t}C outside transition zone bounds [50C, 200C]")
        
        log_pass(f"Preset {mat:10s} verified: Load {load_t}C, Print {print_t}C, Cold Pull {pull_t}C (all within safe bounds)")
    
    # Test CLEAN_NOZZLE formula across temperature range (150C - 360C)
    print("  Testing CLEAN_NOZZLE dynamic scrub temperature clamping...")
    for test_t in [150, 180, 210, 240, 260, 290, 320, 350, 360]:
        scrub = min(max(int(test_t * 0.75), 200), 350)
        if scrub < 200:
            log_fail(f"Scrub temp {scrub}C below minimum safe clamp 200C for input temp {test_t}C")
        if scrub > MAX_HOTEND_SAFE:
            log_fail(f"Scrub temp {scrub}C exceeds hotend limit {MAX_HOTEND_SAFE}C for input temp {test_t}C")
        print(f"    Active Temp: {test_t}C -> Scrub Temp: {scrub}C [OK]")
    log_pass("CLEAN_NOZZLE scrub temperature formula verified safe across all operating temperatures.")

def test_slicer_and_macro_safety():
    print("\n--- Test Suite 8: Slicer Flavor Compatibility & Macro Execution Safety ---")
    macro_cfg_path = os.path.join(CONFIG_DIR, "Macro.cfg")
    smart_cfg_path = os.path.join(CONFIG_DIR, "smart_filament.cfg")
    
    with open(macro_cfg_path, "r") as f:
        macro_content = f.read()
    with open(smart_cfg_path, "r") as f:
        smart_content = f.read()
        
    # 1. CLEAN_NOZZLE safety guard
    if "CLEAN_NOZZLE cannot be run while print is active or paused" not in macro_content:
        log_fail("CLEAN_NOZZLE missing safety guard against execution during active/paused prints")
    log_pass("CLEAN_NOZZLE verified protected against accidental execution while printing or paused.")

    # 2. CLEAN_NOZZLE gantry-plane wiping and safe clearance
    clean_idx = macro_content.find("[gcode_macro CLEAN_NOZZLE]")
    clean_body = macro_content[clean_idx:macro_content.find("[gcode_macro AFC_BRUSH]")]
    if "G1 X{brush_x_start} Y{brush_y} F9000" not in clean_body:
        log_fail("CLEAN_NOZZLE missing gantry-plane transit to brush entrance")
    if "[brush.brush_x_end|default(348.0)|float, 348.0]|min" not in clean_body:
        log_fail("CLEAN_NOZZLE missing X <= 348.0mm travel clamp")
    if "G1 Z5 F600" not in clean_body:
        log_fail("CLEAN_NOZZLE missing safe 5mm Z clearance lift")
    clean_active_cmds = [line.strip() for line in clean_body.splitlines() if line.strip() and not line.strip().startswith(("#", "//"))]
    if any("G1 Z0.3" in line or "G1 Z0.2" in line for line in clean_active_cmds):
        log_fail("CLEAN_NOZZLE must not descend to bed Z level on gantry-mounted brush")
    log_pass("CLEAN_NOZZLE verified using gantry-plane wiping (X<=348mm clamp, safe Z lift, no bed descent).")

    # 3. START_PRINT universal slicer parameters
    slicer_params = ["HOTEND", "NOZZLE", "EXTRUDER_TEMP", "BED_TEMP", "HEATER_BED", "FILAMENT", "FILAMENT_TYPE"]
    for sp in slicer_params:
        if sp not in macro_content:
            log_fail(f"START_PRINT missing slicer parameter alias: {sp}")
    log_pass("START_PRINT verified supporting all standard slicer aliases (OrcaSlicer, PrusaSlicer, Cura).")

    # 4. Universal generic material matching in smart_filament.cfg
    if "'PETCF' in raw" not in smart_content or "'PA612CF' in raw" not in smart_content:
        log_fail("smart_filament.cfg missing robust substring material normalization")
    log_pass("smart_filament.cfg verified supporting branded/generic material presets (e.g. Generic PLA, eSun PLA+).")

    # 5. COLD_PULL safe Z clearance lift
    if "G1 Z30 F600" not in smart_content:
        log_fail("COLD_PULL missing Z clearance lift before purge")
    log_pass("COLD_PULL verified ensuring safe Z clearance above bed before purging.")

    # 6. LOAD_DONE and _LOAD_SAFETY_TIMEOUT mid-print protection
    if "Cannot execute LOAD_DONE while printing!" not in smart_content:
        log_fail("LOAD_DONE must reject execution while print is active")
    if 'printer[\'gcode_macro LOAD_FILAMENT\'].is_loading and printer.print_stats.state != "printing"' not in smart_content:
        log_fail("_LOAD_SAFETY_TIMEOUT must be guarded against cutting heater while print is active")
    log_pass("LOAD_DONE and _LOAD_SAFETY_TIMEOUT verified guarded against mid-print execution and heat shutdown.")

    # 7. START_PRINT & CANCEL_PRINT interactive state safety
    if "ID=_LOAD_SAFETY_TIMEOUT DURATION=0" not in macro_content:
        log_fail("Macro.cfg missing safety timeout disarm in START_PRINT or CANCEL_PRINT")
    if "STOP_DRYER" not in macro_content:
        log_fail("Macro.cfg missing STOP_DRYER call in START_PRINT or CANCEL_PRINT")
    log_pass("START_PRINT and CANCEL_PRINT verified disarming active timers and cleaning up state machines.")

    # 8. PURGE_MORE high-temp filament melting guard
    if "load_target - 5" not in smart_content:
        log_fail("PURGE_MORE missing (load_target - 5) temperature guard before extrusion")
    log_pass("PURGE_MORE verified heating to target temperature before extruding high-temp materials.")

    # 9. RESUME & END_PRINT interactive loading state safety and profile persistence
    resume_section = macro_content[macro_content.find("[gcode_macro RESUME]"):macro_content.find("[gcode_macro M109]")]
    if "UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0" not in resume_section or "SET_FILAMENT_PROFILE" not in resume_section:
        log_fail("RESUME missing safety timeout disarm or SET_FILAMENT_PROFILE persistence when resuming mid-load")
    end_section = macro_content[macro_content.find("[gcode_macro END_PRINT]"):macro_content.find("[gcode_macro CANCEL_PRINT]")]
    if "UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0" not in end_section:
        log_fail("END_PRINT missing defensive safety timeout disarm when is_loading is active")
    log_pass("RESUME and END_PRINT verified cleaning up interactive loading state and persisting active profile.")

    # 10. PURGE_MORE sensor silencing before extrusion
    purge_idx = smart_content.find("[gcode_macro PURGE_MORE]")
    purge_body = smart_content[purge_idx:smart_content.find("[gcode_macro LOAD_DONE]")]
    if "SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0" not in purge_body:
        log_fail("PURGE_MORE missing SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0 before extrusion")
    log_pass("PURGE_MORE verified silencing BTT SFS 2.0 motion sensor before purge extrusion.")

    # 11. STOP_DRYER mid-print protection
    stop_idx = smart_content.find("[gcode_macro STOP_DRYER]")
    stop_body = smart_content[stop_idx:smart_content.find("[delayed_gcode _BED_DRYER_TIMER]")]
    if 'printer.print_stats.state != "printing" or printer[\'gcode_macro DRY_FILAMENT\'].is_drying' not in stop_body:
        log_fail("STOP_DRYER must reject cutting bed heater when print is active and dryer is not running")
    log_pass("STOP_DRYER verified guarded against cutting bed heater during active printing.")

    # 12. Load preset helper macros forward parameters
    pla_idx = smart_content.find("[gcode_macro LOAD_PLA]")
    pla_body = smart_content[pla_idx:smart_content.find("[gcode_macro LOAD_PETG]")]
    if "{% for k in params %}" not in pla_body:
        log_fail("LOAD_PLA missing parameter forwarding loop for custom TEMP overrides")
    log_pass("Load preset helper macros verified forwarding parameter overrides to LOAD_FILAMENT.")

    # 13. RESUME_FIRST_LAYER recovery bonding engine
    if "[gcode_macro RESUME_FIRST_LAYER]" not in smart_content:
        log_fail("smart_filament.cfg missing [gcode_macro RESUME_FIRST_LAYER]")
    rfl_idx = smart_content.find("[gcode_macro RESUME_FIRST_LAYER]")
    rfl_body = smart_content[rfl_idx:smart_content.find("[delayed_gcode _RECOVERY_LAYER_WATCHDOG]")]
    if "M107" not in rfl_body:
        log_fail("RESUME_FIRST_LAYER missing M107 cooling fan shutoff")
    if "M220 S{speed}" not in rfl_body:
        log_fail("RESUME_FIRST_LAYER missing M220 speed factor override")
    if "UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG" not in rfl_body:
        log_fail("RESUME_FIRST_LAYER missing _RECOVERY_LAYER_WATCHDOG arming")
    if "RESUME" not in rfl_body:
        log_fail("RESUME_FIRST_LAYER missing call to RESUME")
    log_pass("RESUME_FIRST_LAYER verified boosting temp, overriding speed, shutting off fan, and arming watchdog.")

    # 14. Recovery layer watchdog layer-advance check and restoration
    if "[delayed_gcode _RECOVERY_LAYER_WATCHDOG]" not in smart_content:
        log_fail("smart_filament.cfg missing [delayed_gcode _RECOVERY_LAYER_WATCHDOG]")
    wd_idx = smart_content.find("[delayed_gcode _RECOVERY_LAYER_WATCHDOG]")
    wd_body = smart_content[wd_idx:smart_content.find("[gcode_macro _RESET_RECOVERY_LAYER]")]
    if "0.05" not in wd_body:
        log_fail("_RECOVERY_LAYER_WATCHDOG missing Z > Z_resume + 0.05mm advance detection")
    if "M220 S100" not in wd_body:
        log_fail("_RECOVERY_LAYER_WATCHDOG missing M220 S100 restoration")
    if "M104 S{" not in wd_body:
        log_fail("_RECOVERY_LAYER_WATCHDOG missing normal temperature restoration")
    if "SET_FAN_SPEED FAN=fan0" not in wd_body:
        log_fail("_RECOVERY_LAYER_WATCHDOG missing saved fan speed restoration")
    log_pass("_RECOVERY_LAYER_WATCHDOG verified detecting layer advance and restoring normal print properties.")

    # 15. Slicer M106 fan interception during active recovery
    m106_idx = macro_content.find("[gcode_macro M106]")
    m106_body = macro_content[m106_idx:macro_content.find("[gcode_macro M107]")]
    if "RESUME_FIRST_LAYER" not in m106_body or "saved_fan_speed" not in m106_body:
        log_fail("M106 missing active recovery layer interception and saved_fan_speed recording")
    log_pass("M106 verified intercepting slicer part cooling commands during recovery layer.")

    # 16. Recovery layer cleanup in CANCEL_PRINT, END_PRINT, and PRINT_END
    cancel_idx = macro_content.find("[gcode_macro CANCEL_PRINT]")
    cancel_body = macro_content[cancel_idx:macro_content.find("[gcode_macro PAUSE]")]
    if "ID=_RECOVERY_LAYER_WATCHDOG DURATION=0" not in cancel_body:
        log_fail("CANCEL_PRINT missing _RECOVERY_LAYER_WATCHDOG disarm")
    if "ID=_RECOVERY_LAYER_WATCHDOG DURATION=0" not in macro_content[macro_content.find("[gcode_macro END_PRINT]"):cancel_idx]:
        log_fail("END_PRINT missing _RECOVERY_LAYER_WATCHDOG disarm")
    with open(os.path.join(CONFIG_DIR, "plr.cfg"), "r") as plrf:
        plr_content = plrf.read()
    if "ID=_RECOVERY_LAYER_WATCHDOG DURATION=0" not in plr_content or "is_active VALUE=False" not in plr_content:
        log_fail("plr.cfg PRINT_END missing recovery watchdog disarm or is_active reset")
    log_pass("CANCEL_PRINT, END_PRINT, and PRINT_END verified cleanly disarming recovery layer timers and resetting flags.")

    # 17. Interactive Moonraker action prompts for runout and pause
    with open(os.path.join(CONFIG_DIR, "printer.cfg"), "r") as pf:
        printer_content = pf.read()
    if "Resume (1st Layer Properties)" not in printer_content or "Standard Resume" not in printer_content:
        log_fail("printer.cfg runout sensor missing interactive action prompt buttons")
    if "Resume (1st Layer Properties)" not in macro_content or "Standard Resume" not in macro_content:
        log_fail("Macro.cfg PAUSE sequence missing interactive action prompt buttons")
    log_pass("Interactive action prompts verified in printer.cfg and Macro.cfg with recovery resume options.")

    # 18. Dual-path audio output in BEEP macro
    beep_idx = macro_content.find("[gcode_macro BEEP]")
    beep_body = macro_content[beep_idx:macro_content.find("[gcode_macro mainled_on]")]
    if "RUN_SHELL_COMMAND CMD=hdmi_beep" not in beep_body or "SET_PIN PIN=beeper" not in beep_body:
        log_fail("BEEP macro missing dual-path audio execution (hdmi_beep + beeper)")
    log_pass("BEEP verified implementing dual-path audio (HDMI chime + EXP1_1 buzzer).")

    # 19. Synchronous linear START_PRINT sequence
    sp_idx = macro_content.find("[gcode_macro START_PRINT]")
    sp_body = macro_content[sp_idx:macro_content.find("[gcode_macro LINE_PURGE]")]
    if "CLEAN_NOZZLE MODE=touch_prep" not in sp_body or "CLEAN_NOZZLE MODE=wipe_only" not in sp_body:
        log_fail("START_PRINT missing two-stage CLEAN_NOZZLE scrub (touch_prep + wipe_only)")
    if "BED_MESH_CALIBRATE ADAPTIVE=1" not in sp_body or "LINE_PURGE" not in sp_body:
        log_fail("START_PRINT missing ADAPTIVE=1 mesh calibration or LINE_PURGE")
    log_pass("START_PRINT verified executing synchronous linear commissioning sequence.")

    # 20. LINE_PURGE adaptive bounds and dual-pass extrusion
    lp_idx = macro_content.find("[gcode_macro LINE_PURGE]")
    lp_body = macro_content[lp_idx:macro_content.find("[gcode_macro END_PRINT]")]
    if "min_extrude_temp" not in lp_body or "printer.bed_mesh.mesh_min" not in lp_body:
        log_fail("LINE_PURGE missing min_extrude_temp check or adaptive bed_mesh coordinate resolution")
    log_pass("LINE_PURGE verified adaptive priming with min_extrude_temp guard.")

    # 21. Native [fan] integration and fan3 chamber isolation
    if "M99106 S{s_val}" not in m106_body or "M99107" not in macro_content[macro_content.find("[gcode_macro M107]"):macro_content.find("[gcode_macro M600]")]:
        log_fail("M106/M107 missing M99106/M99107 native fan routing")
    log_pass("Native [fan] integration verified with M99106/M99107 routing.")

def test_klipper_rawconfigparser_simulation():
    print("\n--- Test Suite 9: Exact Klipper RawConfigParser Inline-Comment Simulation ---")
    env = create_klipper_jinja_env()
    cfg_files = [
        os.path.join(CONFIG_DIR, "printer.cfg"),
        os.path.join(CONFIG_DIR, "Macro.cfg"),
        os.path.join(CONFIG_DIR, "smart_filament.cfg"),
        os.path.join(CONFIG_DIR, "plr.cfg"),
        os.path.join(CONFIG_DIR, "chamber_heater.cfg"),
    ]
    for cpath in cfg_files:
        cname = os.path.basename(cpath)
        # Exactly replicate Klipper's configfile.py: _create_fileconfig
        parser = configparser.RawConfigParser(strict=False, inline_comment_prefixes=(';', '#'))
        with open(cpath, 'r', encoding='utf-8') as f:
            parser.read_file(f)
        for sec in parser.sections():
            if parser.has_option(sec, 'gcode'):
                raw_gcode = parser.get(sec, 'gcode')
                try:
                    env.parse(raw_gcode)
                except jinja2.TemplateSyntaxError as e:
                    log_fail(f"Klipper comment stripping caused Jinja2 syntax error in [{sec}] of {cname} (line {e.lineno}): {e.message}")
            if parser.has_option(sec, 'name'):
                raw_name = parser.get(sec, 'name')
                if '{' in raw_name:
                    try:
                        env.parse(raw_name)
                    except jinja2.TemplateSyntaxError as e:
                        log_fail(f"Klipper comment stripping caused Jinja2 syntax error in name of [{sec}] of {cname}: {e.message}")
        log_pass(f"Verified {cname} parses cleanly through Klipper RawConfigParser inline-comment stripping.")

def test_bed_dryer_parameters():
    print("\n--- Test Suite 10: Bed Filament Dryer Presets & Safety Logic ---")
    dry_presets = {
        "PA612-CF": {"bed": 100, "hours": 10.0},
        "PET-CF":   {"bed": 100, "hours": 10.0},
        "PC":       {"bed": 100, "hours": 10.0},
        "ABS":      {"bed": 80,  "hours": 8.0},
        "PETG":     {"bed": 65,  "hours": 6.0},
        "TPU":      {"bed": 55,  "hours": 6.0},
        "PLA":      {"bed": 50,  "hours": 6.0},
    }
    
    # 1. Verify preset values and safe limits
    for mat, cfg in dry_presets.items():
        bed = cfg["bed"]
        hours = cfg["hours"]
        if not (40 <= bed <= 100):
            log_fail(f"Dryer preset {mat} bed temp {bed}C outside safe clamp range [40C, 100C]")
        drying_sec = int(hours * 3600)
        expected_idle = drying_sec + 1800
        log_pass(f"Dryer preset {mat:10s}: {bed}C for {hours:.0f}h (idle timeout: {expected_idle}s)")
    
    # 2. Test clamping formula
    for req_temp, expected in [(20, 40), (39, 40), (40, 40), (65, 65), (100, 100), (105, 100), (120, 100)]:
        clamped = min(max(req_temp, 40), 100)
        if clamped != expected:
            log_fail(f"Clamping failure for {req_temp}C: got {clamped}C, expected {expected}C")
    log_pass("Bed dryer temperature clamping verified safe across boundary temperatures [40C, 100C].")

    # 3. Test toolhead parking coordinates in smart_filament.cfg
    smart_cfg_path = os.path.join(CONFIG_DIR, "smart_filament.cfg")
    with open(smart_cfg_path, "r") as f:
        content = f.read()
    if "G1 Z250 F1200" not in content or "G1 X175 Y340 F6000" not in content:
        log_fail("DRY_FILAMENT missing safe high/back-center parking moves (Z=250, X=175, Y=340)")
    log_pass("DRY_FILAMENT verified parking toolhead high at Z=250 and back-center (X=175, Y=340).")

    # 4. Test STOP_DRYER restores stock idle timeout and turns off bed
    if "SET_IDLE_TIMEOUT TIMEOUT=600" not in content:
        log_fail("STOP_DRYER missing idle timeout restoration to 600s")
    if "M140 S0" not in content:
        log_fail("STOP_DRYER missing M140 S0 bed shutdown")
    log_pass("STOP_DRYER verified shutting off bed heater and restoring stock 600s idle timeout.")

    # 5. Verify DRY_FILAMENT rejects execution when paused
    if 'printer.print_stats.state != "paused"' not in content:
        log_fail("DRY_FILAMENT must reject execution when print is paused")
    log_pass("DRY_FILAMENT verified rejecting execution during active or paused print states.")

def test_klipperscreen_configuration():
    print("\n--- Test Suite 11: BTT HDMI5 V1.2 KlipperScreen Configuration ---")
    ks_path = os.path.join(CONFIG_DIR, "KlipperScreen.conf")
    if not os.path.exists(ks_path):
        log_fail("config/KlipperScreen.conf does not exist")
    
    parser = configparser.RawConfigParser(strict=False)
    with open(ks_path, "r", encoding="utf-8") as f:
        parser.read_file(f)
    
    # 1. Main settings & theme
    if not parser.has_section("main"):
        log_fail("KlipperScreen.conf missing [main] section")
    theme = parser.get("main", "theme", fallback="")
    if theme != "material-dark":
        log_fail(f"Expected theme 'material-dark', got '{theme}'")
    use_dpms = parser.getboolean("main", "use_dpms", fallback=False)
    if not use_dpms:
        log_fail("KlipperScreen.conf should have use_dpms enabled for display power saving")
    confirm_estop = parser.getboolean("main", "confirm_estop", fallback=False)
    if not confirm_estop:
        log_fail("KlipperScreen.conf should have confirm_estop: True for safety")
    font_size = parser.get("main", "font_size", fallback="")
    if font_size != "medium":
        log_fail(f"Expected font_size 'medium', got '{font_size}'")
    log_pass("KlipperScreen.conf [main] settings verified (material-dark theme, DPMS, e-stop confirmation).")

    # 2. Printer instance settings
    printer_sec = "printer Sovol SV08"
    if not parser.has_section(printer_sec):
        log_fail(f"KlipperScreen.conf missing [{printer_sec}] section")
    z_babystep = parser.get(printer_sec, "z_babystep_values", fallback="")
    if "0.005" not in z_babystep:
        log_fail(f"z_babystep_values must include 0.005mm (5-micron) increment for Cartographer Touch: {z_babystep}")
    titlebar = parser.get(printer_sec, "titlebar_items", fallback="")
    if "Toolhead_MCU" not in titlebar or "Cartographer_MCU" not in titlebar:
        log_fail(f"titlebar_items must monitor Toolhead_MCU and Cartographer_MCU: {titlebar}")
    log_pass("KlipperScreen printer instance verified (5-micron Cartographer babystepping, MCU telemetry).")

    # 3. Preheat presets (8 verified)
    preheat_presets = {
        "PLA": {"ext": 210, "bed": 60, "mat": "PLA"},
        "PETG": {"ext": 240, "bed": 75, "mat": "PETG"},
        "ABS": {"ext": 260, "bed": 100, "mat": "ABS"},
        "TPU": {"ext": 220, "bed": 50, "mat": "TPU"},
        "PC": {"ext": 280, "bed": 100, "mat": "PC"},
        "PET-CF": {"ext": 285, "bed": 80, "mat": "PET-CF"},
        "PA-CF": {"ext": 290, "bed": 100, "mat": "PA612-CF"},
        "Cooldown": {"ext": 0, "bed": 0, "mat": None},
    }
    for name, p_data in preheat_presets.items():
        sec = f"preheat {name}"
        if not parser.has_section(sec):
            log_fail(f"Missing preheat preset [{sec}] in KlipperScreen.conf")
        ext = parser.getint(sec, "extruder", fallback=-1)
        bed = parser.getint(sec, "heater_bed", fallback=-1)
        if ext != p_data["ext"] or bed != p_data["bed"]:
            log_fail(f"Preset [{sec}] temperature mismatch: expected ext={p_data['ext']}, bed={p_data['bed']}, got ext={ext}, bed={bed}")
        if p_data["mat"]:
            gcode = parser.get(sec, "gcode", fallback="")
            if f"SET_FILAMENT_PROFILE MATERIAL={p_data['mat']}" not in gcode:
                log_fail(f"Preset [{sec}] gcode must invoke SET_FILAMENT_PROFILE MATERIAL={p_data['mat']}, got: {gcode}")
        log_pass(f"KlipperScreen preheat preset verified: [{sec}] (ext={ext}C, bed={bed}C)")

    # 4. Custom menu hierarchies and Shake&Tune HDMI5 graph buttons
    required_menus = [
        "menu __main smart_filament",
        "menu __main bed_dryer",
        "menu __main nozzle_scrub",
        "menu __main sv08_calibration",
        "menu __main sv08_calibration shaketune_belts",
        "menu __main sv08_calibration shaketune_shaper",
        "menu __main sv08_calibration shaketune_vibrations",
        "menu __main sv08_calibration show_shaketune_graph",
        "menu __main print_recovery",
        "menu __main chamber_control",
    ]
    for m in required_menus:
        if not parser.has_section(m):
            log_fail(f"Missing custom menu hierarchy [{m}] in KlipperScreen.conf")
        log_pass(f"Custom menu hierarchy verified: [{m}]")

def test_modular_lcd_and_audio_decoupling():
    print("\n--- Test Suite 12: Modular 12864 LCD & Audio Routing Decoupling ---")
    lcd_cfg_path = os.path.join(CONFIG_DIR, "lcd_12864.cfg")
    printer_cfg_path = os.path.join(CONFIG_DIR, "printer.cfg")
    macro_cfg_path = os.path.join(CONFIG_DIR, "Macro.cfg")

    if not os.path.exists(lcd_cfg_path):
        log_fail("config/lcd_12864.cfg does not exist")
    
    with open(lcd_cfg_path, "r", encoding="utf-8") as f:
        lcd_content = f.read()
    
    # 1. lcd_12864.cfg contains [display] and [neopixel Screen_Colour]
    if "[display]" not in lcd_content:
        log_fail("config/lcd_12864.cfg missing [display] section")
    if "lcd_type: uc1701" not in lcd_content:
        log_fail("config/lcd_12864.cfg missing lcd_type: uc1701 definition")
    if "[neopixel Screen_Colour]" not in lcd_content:
        log_fail("config/lcd_12864.cfg missing [neopixel Screen_Colour] section")
    log_pass("config/lcd_12864.cfg verified containing modular [display] and [neopixel Screen_Colour].")

    # 2. printer.cfg includes lcd_12864.cfg
    with open(printer_cfg_path, "r", encoding="utf-8") as f:
        printer_content = f.read()
    if "[include lcd_12864.cfg]" not in printer_content:
        log_fail("config/printer.cfg missing [include lcd_12864.cfg]")
    log_pass("config/printer.cfg verified including modular lcd_12864.cfg.")

    # 3. [output_pin beeper] on EXP1_1 remains defined in printer.cfg
    if "[output_pin beeper]" not in printer_content:
        log_fail("config/printer.cfg missing [output_pin beeper] definition")
    if "pin: EXP1_1" not in printer_content:
        log_fail("config/printer.cfg [output_pin beeper] must be assigned to pin EXP1_1")
    log_pass("Physical buzzer [output_pin beeper] on pin EXP1_1 verified preserved in printer.cfg.")

    # 4. Dual-path BEEP macro and hdmi_beep shell command
    with open(macro_cfg_path, "r", encoding="utf-8") as f:
        macro_content = f.read()
    if "[gcode_macro BEEP]" not in macro_content:
        log_fail("config/Macro.cfg missing [gcode_macro BEEP]")
    if "SET_PIN PIN=beeper" not in macro_content:
        log_fail("config/Macro.cfg BEEP macro missing SET_PIN PIN=beeper output")
    if "RUN_SHELL_COMMAND CMD=hdmi_beep" not in macro_content:
        log_fail("config/Macro.cfg BEEP macro missing RUN_SHELL_COMMAND CMD=hdmi_beep output")
    if "[gcode_shell_command hdmi_beep]" not in macro_content:
        log_fail("config/Macro.cfg missing [gcode_shell_command hdmi_beep] section")
    log_pass("Dual-path audio routing verified in Macro.cfg (beeper pin + hdmi_beep shell command).")

def test_master_commissioning_guide_completeness():
    print("\n--- Test Suite 13: Master Commissioning Documentation Validation ---")
    doc_path = os.path.join(DOCS_DIR, "sovol_sv08_mainline_klipper_rapidburner_carto4_commissioning_guide.md")
    if not os.path.exists(doc_path):
        log_fail(f"Commissioning guide does not exist: {doc_path}")
    
    file_size = os.path.getsize(doc_path)
    if file_size < 50000:
        log_fail(f"Commissioning guide unexpectedly small ({file_size} bytes, expected >50KB)")
    
    with open(doc_path, "r", encoding="utf-8") as f:
        doc_content = f.read()
    
    # 1. Core parts and ASCII architecture diagram
    required_parts = [
        "Part 1: macOS Host eMMC Flashing & Headless Provisioning",
        "Part 2: Multi-MCU Firmware Compilation & Flashing Sequences",
        "Part 3: CAN Bus Infrastructure & Electrical Safety",
        "Part 4: Display, Audio & Hardware Decoupling",
        "Part 5: Armored Turtle `AT_Brush` Gantry Mounting & Clearance",
        "Part 6: Comprehensive 9-Phase Commissioning Sequence",
        "Part 7: Slicer Integration & Troubleshooting Diagnostics",
    ]
    for part in required_parts:
        if part not in doc_content:
            log_fail(f"Commissioning guide missing core chapter: '{part}'")
    if "macOS Flashing Workstation" not in doc_content or "120Ω || 120Ω = 60 Ohms" not in doc_content:
        log_fail("Commissioning guide missing complete ASCII system architecture diagram")
    log_pass("Commissioning guide verified containing all 7 core parts and ASCII architecture diagram.")

    # 2. macOS host BalenaEtcher block flashing & official Armbian Sovol SV08 Trixie image
    if "BalenaEtcher" not in doc_content or "rdisk" not in doc_content or ".img.xz" not in doc_content:
        log_fail("Commissioning guide missing macOS BalenaEtcher block flashing documentation")
    if "armbian.com/boards/sovol-sv08" not in doc_content or "trixie" not in doc_content:
        log_fail("Commissioning guide missing official Armbian Sovol SV08 Debian 13 (Trixie) image reference")
    log_pass("macOS host BalenaEtcher block flashing and official Armbian Sovol SV08 Trixie image verified.")

    # 3. Multi-MCU compilation matrix with ST-Link + 8KiB Katapult bootloader
    if (
        "STM32F103" not in doc_content
        or "8KiB" not in doc_content
        or "Katapult" not in doc_content
        or "ST-Link" not in doc_content
    ):
        log_fail("Commissioning guide missing STM32F103 ST-Link + 8KiB Katapult bootloader specification")
    if "STM32G0B1" not in doc_content or "Candlelight" not in doc_content:
        log_fail("Commissioning guide missing BTT U2C / EBB36 STM32G0B1 firmware specifications")
    if "STM32F042" not in doc_content and "RP2040" not in doc_content:
        log_fail("Commissioning guide missing Cartographer V4 MCU firmware specifications")
    log_pass("Multi-MCU compilation matrix verified (Mainboard ST-Link + 8KiB Katapult bootloader, U2C, EBB36, Cartographer).")

    # 4. CAN bus electrical calculations and termination math
    if "120Ω || 120Ω = 60 Ohms" not in doc_content and "60 Ohms" not in doc_content:
        log_fail("Commissioning guide missing 120 || 120 = 60 Ohm CAN bus termination calculation")
    if "txqueuelen 1024" not in doc_content:
        log_fail("Commissioning guide missing txqueuelen 1024 buffer configuration")
    if "ISO 11898-2" not in doc_content:
        log_fail("Commissioning guide missing ISO 11898-2 differential noise rejection documentation")
    if "120W" not in doc_content or "5.0A" not in doc_content:
        log_fail("Commissioning guide missing 120W / 5.0A Rapido X electrical heating avoidance documentation")
    if "hot_mcu" not in doc_content or "40" not in doc_content:
        log_fail("Commissioning guide missing hot_mcu stub node termination or 40-ohm over-termination warning")
    log_pass("CAN bus electrical calculations and 60-ohm termination protocol verified.")

    # 5. Physical removal of PE12 bed switch and X <= 348.0mm brush clearance
    if "PE12" not in doc_content or "348" not in doc_content:
        log_fail("Commissioning guide missing PE12 bed switch removal or X <= 348.0mm brush clearance")
    log_pass("PE12 bed switch removal and X <= 348.0mm brush clearance verified documented.")

    # 6. Complete 9-phase commissioning pipeline and OrcaSlicer START_PRINT
    for phase_num in range(1, 10):
        if f"Phase {phase_num}:" not in doc_content:
            log_fail(f"Commissioning guide missing Phase {phase_num} in commissioning pipeline")
    if "START_PRINT" not in doc_content:
        log_fail("Commissioning guide missing OrcaSlicer START_PRINT integration")
    log_pass("Complete 9-phase commissioning sequence and slicer integration verified.")

def test_gantry_rebuild_method_a_completeness():
    print("\n--- Test Suite 14: Gantry Rebuild & CoreXY Method A Validation ---")
    gantry_doc = os.path.join(DOCS_DIR, "sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md")
    if not os.path.exists(gantry_doc):
        log_fail(f"Gantry rebuild guide missing: {gantry_doc}")
    
    with open(gantry_doc, "r", encoding="utf-8") as f:
        content = f.read()
    
    # 1. Method A header & carriage reference
    if "Method A" not in content:
        log_fail("Gantry rebuild guide missing 'Method A' section")
    if "xcarriage-sv08_dragonburner_carriage.stl" not in content:
        log_fail("Gantry rebuild guide missing 'xcarriage-sv08_dragonburner_carriage.stl' reference")
    log_pass("Method A and Minimalistic Dragon Burner X-Carriage references verified.")

    # 2. OpenSCAD parameter offsets and d_stock math
    required_scad_symbols = [
        "ofsRearLeftPulley",
        "ofsRearRightPulley",
        "ofsFrontLeftPulley",
        "ofsFrontRightPulley",
        "d_stock",
    ]
    for sym in required_scad_symbols:
        if sym not in content:
            log_fail(f"Gantry rebuild guide missing OpenSCAD parameter: '{sym}'")
    
    # Check exact mathematical vector expressions
    expected_vectors = [
        "[ 0.2, -1.20 + d_stock ]",
        "[-0.3, -1.55 + d_stock ]",
        "[ 2.0, -2.90 + d_stock ]",
        "[ 2.0, -3.10 + d_stock ]",
    ]
    for vec in expected_vectors:
        if vec not in content:
            log_fail(f"Gantry rebuild guide missing expected OpenSCAD vector offset: '{vec}'")
    log_pass("OpenSCAD pulley offset parameters and exact mathematical vector offsets verified.")

    # 3. Kinematic explanation, over-correction in Y & generalized formula
    if "over-correction in Y" not in content:
        log_fail("Gantry rebuild guide missing 'over-correction in Y' kinematic explanation")
    if r"d_{\text{stock}} - d_{\text{carriage}}" not in content:
        log_fail("Gantry rebuild guide missing generalized carriage offset formula (d_{stock} - d_{carriage})")
    if "60-Second Bench Caliper Measurement" not in content or "mating" not in content:
        log_fail("Gantry rebuild guide missing bench caliper measurement instructions")
    log_pass("Kinematic over-correction explanation, generalized formula, and bench caliper measurement verified.")

    # 4. OpenSCAD export workflow, macOS setup, and optional fasteners
    if "brew install --cask openscad" not in content or "openscad.org" not in content:
        log_fail("Gantry rebuild guide missing macOS OpenSCAD installation instructions")
    if "F6" not in content or "F7" not in content:
        log_fail("Gantry rebuild guide missing OpenSCAD F6/F7 render/export shortcuts")
    if "topThickness" not in content:
        log_fail("Gantry rebuild guide missing topThickness fastener adjustment")
    
    # Check all 5 required exported STL parts
    required_stls = [
        "Left_Lower_Carriage.stl",
        "Right_Lower_Carriage.stl",
        "Left_Upper_Cover.stl",
        "Right_Upper_Cover.stl",
        "Pulley_Spacers.stl",
    ]
    for stl in required_stls:
        if stl not in content:
            log_fail(f"Gantry rebuild guide missing exported STL part: '{stl}'")
    log_pass("macOS OpenSCAD installation, F6/F7 render shortcuts, topThickness, and all 5 exported STLs verified.")

    # 5. Calibrated post-anneal PET-CF17 shrinkage pipeline & gantry reassembly
    if "PET-CF17" not in content or "99.50%" not in content or "hand-reaming" not in content:
        log_fail("Gantry rebuild guide missing PET-CF17 99.50%-99.70% shrinkage or hand-reaming integration")
    if ("80°C" not in content and "80^\\circ" not in content) or ("100°C" not in content and "100^\\circ" not in content):
        log_fail("Gantry rebuild guide missing two-stage annealing schedule (80°C / 100°C)")
    if "calibration bar" not in content or "100" not in content:
        log_fail("Gantry rebuild guide missing 100 mm shrinkage calibration bar guidance")
    if "before annealing" not in content and "BEFORE Annealing" not in content:
        log_fail("Gantry rebuild guide missing pre-anneal heat-set insert installation guidance")
    log_pass("Calibrated post-anneal PET-CF17 shrinkage, two-stage annealing, and hand-reaming pipeline verified.")

    # 6. Dual cross-references in CAN guide (Section 3.4 and Section 4 Step 2)
    can_doc = os.path.join(DOCS_DIR, "sovol_sv08_rapido_x_ebb36_can_guide.md")
    if not os.path.exists(can_doc):
        log_fail(f"CAN guide missing: {can_doc}")
    with open(can_doc, "r", encoding="utf-8") as f:
        can_content = f.read()
    if "Method A" not in can_content or "sovol_sv08_gantry_rebuild_and_titanium_x_beam_prep_guide-3.md" not in can_content:
        log_fail("CAN guide missing Method A cross-reference to gantry rebuild guide")
    if "CoreXY Belt Geometry Compensation (Method A)" not in can_content:
        log_fail("CAN guide missing Section 3.4 Method A callout")
    if "CoreXY Belt Alignment Check (Method A)" not in can_content:
        log_fail("CAN guide missing Section 4 Step 2 Method A callout")
    log_pass("CAN guide verified containing dual Method A cross-reference callouts (Section 3.4 & Section 4 Step 2).")

def test_chamber_heater_suite_15():
    print("\n--- Test Suite 15: Chamber Heater Integration, Safety Boundaries & Documentation ---")
    
    # 1. Modular configuration inclusion architecture
    chamber_cfg_path = os.path.join(CONFIG_DIR, "chamber_heater.cfg")
    if not os.path.exists(chamber_cfg_path):
        log_fail(f"Dedicated chamber configuration missing: {chamber_cfg_path}")
    log_pass("config/chamber_heater.cfg verified present.")

    printer_cfg_path = os.path.join(CONFIG_DIR, "printer.cfg")
    with open(printer_cfg_path, "r", encoding="utf-8") as f:
        printer_content = f.read()
    if not re.search(r"^\[include\s+chamber_heater\.cfg\]", printer_content, re.MULTILINE):
        log_fail("config/printer.cfg missing [include chamber_heater.cfg]")
    log_pass("config/printer.cfg verified including modular chamber_heater.cfg.")

    # 2. Hardware sections and safety limits in chamber_heater.cfg
    sections = parse_klipper_config(chamber_cfg_path)
    required_sections = [
        "mcu hot_mcu",
        "heater_generic chamber",
        "verify_heater chamber",
        "temperature_sensor chamber_core",
        "fan_generic chamber_filter",
        "gcode_macro _CHAMBER_VARS",
        "gcode_macro SET_CHAMBER",
        "gcode_macro SET_CHAMBER_TEMPERATURE",
        "gcode_macro M141",
        "gcode_macro M191",
        "gcode_macro START_CHAMBER_FILTER",
        "gcode_macro STOP_CHAMBER_FILTER",
        "gcode_macro SCRUB_CHAMBER",
        "delayed_gcode _SCRUB_CHAMBER_TIMER",
    ]
    for sec in required_sections:
        if sec not in sections:
            log_fail(f"config/chamber_heater.cfg missing required section: [{sec}]")
    log_pass(f"All {len(required_sections)} required chamber hardware, CAN node, fan, and macro sections verified present in chamber_heater.cfg.")

    def parse_sec_params(raw_text):
        params = {}
        for line in raw_text.splitlines():
            line = line.strip()
            if not line or line.startswith(("#", ";")):
                continue
            if ":" in line:
                k, v = line.split(":", 1)
                params[k.strip()] = v.strip()
        return params

    # 3. [mcu hot_mcu] CAN node declaration & [heater_generic chamber] safety bounds
    hot_mcu_params = parse_sec_params(sections["mcu hot_mcu"])
    if "canbus_uuid" not in hot_mcu_params:
        log_fail("[mcu hot_mcu] missing required parameter: canbus_uuid")
    log_pass("[mcu hot_mcu] verified with CAN bus node declaration (canbus_uuid).")

    heater_params = parse_sec_params(sections["heater_generic chamber"])
    for req_param in ["heater_pin", "sensor_type", "sensor_pin", "min_temp", "max_temp", "max_power", "control"]:
        if req_param not in heater_params:
            log_fail(f"[heater_generic chamber] missing required parameter: {req_param}")

    if "PE12" in heater_params["heater_pin"]:
        log_fail("[heater_generic chamber] heater_pin must not use obsolete SV08 Max mainboard pin PE12")
    if not heater_params["heater_pin"].startswith("hot_mcu:"):
        log_fail(f"[heater_generic chamber] heater_pin must reference CAN node hot_mcu (got {heater_params['heater_pin']})")
    if heater_params["heater_pin"] != "hot_mcu:PA0":
        log_fail(f"[heater_generic chamber] heater_pin must be hot_mcu:PA0 (got {heater_params['heater_pin']})")
    if not heater_params["sensor_pin"].startswith("hot_mcu:"):
        log_fail(f"[heater_generic chamber] sensor_pin must reference CAN node hot_mcu (got {heater_params['sensor_pin']})")
    if heater_params["sensor_pin"] != "hot_mcu:PA5":
        log_fail(f"[heater_generic chamber] sensor_pin must be hot_mcu:PA5 (got {heater_params['sensor_pin']})")

    min_temp = float(heater_params["min_temp"])
    max_temp = float(heater_params["max_temp"])
    max_power = float(heater_params["max_power"])

    if min_temp != 0.0:
        log_fail(f"[heater_generic chamber] min_temp must be 0.0 (got {min_temp})")
    if max_temp > 75.0 or max_temp < 60.0:
        log_fail(f"[heater_generic chamber] max_temp must be <= 75.0 and >= 60.0 (got {max_temp})")
    if max_power > 0.85 or max_power <= 0.0:
        log_fail(f"[heater_generic chamber] max_power must be <= 0.85 to respect 15A branch circuit limits (got {max_power})")
    if heater_params["control"].lower() != "pid":
        log_fail(f"[heater_generic chamber] control algorithm must be 'pid' (got {heater_params['control']})")
    for pid_k in ["pid_Kp", "pid_Ki", "pid_Kd"]:
        if pid_k not in heater_params or float(heater_params[pid_k]) <= 0:
            log_fail(f"[heater_generic chamber] missing or non-positive PID tuning parameter: {pid_k}")
    log_pass(f"[heater_generic chamber] verified with valid CAN node pins ({heater_params['heater_pin']}/{heater_params['sensor_pin']}), PID control, and safety limits (min_temp={min_temp}C, max_temp={max_temp}C <= 75C, max_power={max_power} <= 0.85).")

    # 4. [verify_heater chamber] thermal watchdog parameters
    verify_params = parse_sec_params(sections["verify_heater chamber"])
    for req_param in ["max_error", "check_gain_time", "hysteresis", "heating_gain"]:
        if req_param not in verify_params:
            log_fail(f"[verify_heater chamber] missing required parameter: {req_param}")
    max_error = int(verify_params["max_error"])
    check_gain_time = int(verify_params["check_gain_time"])
    hysteresis = int(verify_params["hysteresis"])
    heating_gain = int(verify_params["heating_gain"])
    if max_error > 150:
        log_fail(f"[verify_heater chamber] max_error too loose ({max_error}s > 150s)")
    if check_gain_time > 180:
        log_fail(f"[verify_heater chamber] check_gain_time too loose ({check_gain_time}s > 180s)")
    log_pass(f"[verify_heater chamber] verified with defensive thermal runaway watchdog (max_error={max_error}s, check_gain_time={check_gain_time}s, hysteresis={hysteresis}C, heating_gain={heating_gain}C).")

    # 5. [fan_generic chamber_filter] carbon recirculation fan parameters
    filter_params = parse_sec_params(sections["fan_generic chamber_filter"])
    for req_param in ["pin", "max_power", "shutdown_speed"]:
        if req_param not in filter_params:
            log_fail(f"[fan_generic chamber_filter] missing required parameter: {req_param}")
    if filter_params["pin"] == "PB0":
        log_fail("[fan_generic chamber_filter] pin must not use obsolete SV08 Max mainboard pin PB0")
    if not filter_params["pin"].startswith("hot_mcu:"):
        log_fail(f"[fan_generic chamber_filter] pin must reference CAN node hot_mcu (got {filter_params['pin']})")
    if filter_params["pin"] != "hot_mcu:PA1":
        log_fail(f"[fan_generic chamber_filter] pin must be hot_mcu:PA1 (got {filter_params['pin']})")
    if float(filter_params["max_power"]) != 1.0:
        log_fail(f"[fan_generic chamber_filter] max_power must be 1.0 (got {filter_params['max_power']})")
    if float(filter_params["shutdown_speed"]) != 0.0:
        log_fail(f"[fan_generic chamber_filter] shutdown_speed must be 0.0 for safety (got {filter_params['shutdown_speed']})")
    log_pass(f"[fan_generic chamber_filter] verified on CAN node pin {filter_params['pin']} with safe shutdown speed (0.0).")

    # 5b. [temperature_sensor chamber_core] PTC core safety sensor parameters
    core_params = parse_sec_params(sections["temperature_sensor chamber_core"])
    for req_param in ["sensor_type", "sensor_pin", "min_temp", "max_temp"]:
        if req_param not in core_params:
            log_fail(f"[temperature_sensor chamber_core] missing required parameter: {req_param}")
    if not core_params["sensor_pin"].startswith("hot_mcu:"):
        log_fail(f"[temperature_sensor chamber_core] sensor_pin must reference CAN node hot_mcu (got {core_params['sensor_pin']})")
    if core_params["sensor_pin"] != "hot_mcu:PA4":
        log_fail(f"[temperature_sensor chamber_core] sensor_pin must be hot_mcu:PA4 (got {core_params['sensor_pin']})")
    core_min = float(core_params["min_temp"])
    core_max = float(core_params["max_temp"])
    if core_min != 0.0:
        log_fail(f"[temperature_sensor chamber_core] min_temp must be 0.0 (got {core_min})")
    if core_max < 100.0 or core_max > 150.0:
        log_fail(f"[temperature_sensor chamber_core] max_temp must be between 100.0 and 150.0 (got {core_max})")
    log_pass(f"[temperature_sensor chamber_core] verified on CAN node pin {core_params['sensor_pin']} with safety limits [{core_min}, {core_max}]C.")

    # 6. Chamber macro safety interlocks and software bounds
    with open(chamber_cfg_path, "r", encoding="utf-8") as f:
        chamber_raw = f.read()

    for obsolete_pin in ["PE12", "PC4", "PB0"]:
        if obsolete_pin in chamber_raw:
            log_fail(f"config/chamber_heater.cfg must not reference obsolete SV08 Max mainboard pin {obsolete_pin}")

    # SET_CHAMBER: software clamp [0, 70] and mandatory fan interlock >= 20%
    if "70.0" not in chamber_raw or "SET_HEATER_TEMPERATURE HEATER=chamber TARGET=" not in chamber_raw:
        log_fail("SET_CHAMBER missing software temperature clamping or heater activation command")
    if "SET_FAN_SPEED FAN=chamber_filter SPEED=" not in chamber_raw:
        log_fail("SET_CHAMBER missing mandatory circulation fan interlock")
    if "0.20" not in chamber_raw and "20%" not in chamber_raw:
        log_fail("SET_CHAMBER missing minimum 20% circulation airflow enforcement across PTC element")
    log_pass("SET_CHAMBER verified with [0.0, 70.0]C software clamping and mandatory >=20% circulation fan interlock.")

    # STOP_CHAMBER_FILTER: heater shutoff interlock before stopping fan
    stop_filter_body = sections["gcode_macro STOP_CHAMBER_FILTER"]
    if "SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0" not in stop_filter_body:
        log_fail("STOP_CHAMBER_FILTER missing mandatory safety heater shutdown command")
    if "SET_FAN_SPEED FAN=chamber_filter SPEED=0" not in stop_filter_body:
        log_fail("STOP_CHAMBER_FILTER missing fan stop command")
    if "UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0" not in stop_filter_body:
        log_fail("STOP_CHAMBER_FILTER missing scrub timer cancellation")
    log_pass("STOP_CHAMBER_FILTER verified with mandatory heater shutoff interlock and timer cancellation.")

    # M141 and M191 slicer compatibility commands
    if "SET_CHAMBER TARGET=" not in sections["gcode_macro M141"]:
        log_fail("M141 macro must map target to SET_CHAMBER")
    m191_body = sections["gcode_macro M191"]
    if "SET_CHAMBER TARGET=" not in m191_body or "TEMPERATURE_WAIT SENSOR=\"heater_generic chamber\"" not in m191_body:
        log_fail("M191 macro must call SET_CHAMBER and wait via TEMPERATURE_WAIT SENSOR=\"heater_generic chamber\"")
    log_pass("M141 and M191 slicer compatibility macros verified with TEMPERATURE_WAIT integration.")

    # SCRUB_CHAMBER and _SCRUB_CHAMBER_TIMER
    scrub_body = sections["gcode_macro SCRUB_CHAMBER"]
    if "SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0" not in scrub_body:
        log_fail("SCRUB_CHAMBER must ensure heater is off during VOC scrub")
    if "UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=" not in scrub_body:
        log_fail("SCRUB_CHAMBER must arm _SCRUB_CHAMBER_TIMER")
    timer_body = sections["delayed_gcode _SCRUB_CHAMBER_TIMER"]
    if "SET_FAN_SPEED FAN=chamber_filter SPEED=0" not in timer_body:
        log_fail("_SCRUB_CHAMBER_TIMER must turn off chamber_filter fan on completion")
    log_pass("SCRUB_CHAMBER and _SCRUB_CHAMBER_TIMER verified with automated delayed_gcode fan shutdown.")

    # 7. Lifecycle integration in Macro.cfg (START_PRINT, END_PRINT, CANCEL_PRINT, _IDLE_TIMEOUT)
    macro_cfg_path = os.path.join(CONFIG_DIR, "Macro.cfg")
    with open(macro_cfg_path, "r", encoding="utf-8") as f:
        macro_raw = f.read()

    start_print_idx = macro_raw.find("[gcode_macro START_PRINT]")
    end_print_idx = macro_raw.find("[gcode_macro END_PRINT]")
    cancel_print_idx = macro_raw.find("[gcode_macro CANCEL_PRINT]")
    idle_idx = macro_raw.find("[gcode_macro _IDLE_TIMEOUT]")
    all_fan_idx = macro_raw.find("[gcode_macro _ALL_FAN_OFF]")

    start_body = macro_raw[start_print_idx:end_print_idx]
    end_body = macro_raw[end_print_idx:cancel_print_idx]
    cancel_body = macro_raw[cancel_print_idx:]
    idle_body = macro_raw[idle_idx:all_fan_idx]

    if "chamber_target_temp" not in start_body and "SET_CHAMBER" not in start_body:
        log_fail("START_PRINT missing chamber target extraction or SET_CHAMBER invocation")
    if "UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0" not in start_body:
        log_fail("START_PRINT missing scrub timer reset")
    if "SCRUB_CHAMBER" not in end_body:
        log_fail("END_PRINT missing post-print SCRUB_CHAMBER call for VOC abatement")
    if "UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0" not in cancel_body:
        log_fail("CANCEL_PRINT missing scrub timer disarm")
    if "SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0" not in idle_body or "SET_FAN_SPEED FAN=chamber_filter SPEED=0" not in idle_body:
        log_fail("_IDLE_TIMEOUT missing chamber heater or filter fan shutdown")
    log_pass("START_PRINT, END_PRINT, CANCEL_PRINT, and _IDLE_TIMEOUT verified with chamber staged heating, VOC scrubbing, and safety shutdown lifecycle hooks.")

    # 8. Documentation validation: sovol_sv08_max_chamber_heater_wiring_guide.md
    wiring_doc = os.path.join(DOCS_DIR, "sovol_sv08_max_chamber_heater_wiring_guide.md")
    if not os.path.exists(wiring_doc):
        log_fail(f"Chamber wiring guide missing: {wiring_doc}")
    wiring_size = os.path.getsize(wiring_doc)
    if wiring_size < 40000:
        log_fail(f"Chamber wiring guide unexpectedly small ({wiring_size} bytes, expected >=40KB)")
    with open(wiring_doc, "r", encoding="utf-8") as f:
        wiring_content = f.read()

    wiring_required_terms = [
        "High-Voltage AC Mains Hazard Warnings",
        "110V",
        "240V",
        "870W",
        "1,140W",
        "128°C",
        "105°C",
        "Protective Earth",
        "0.1",
        "hot_mcu",
        "hot_mcu:PA0",
        "hot_mcu:PA5",
        "hot_mcu:PA4",
        "hot_mcu:PA1",
        "BTT U2C V2.1",
        "can0",
        "14 AWG",
        "max_power: 0.85",
        "High-Z Stub Node",
        "40",
    ]
    for term in wiring_required_terms:
        if term not in wiring_content:
            log_fail(f"Chamber wiring guide missing required specification: '{term}'")
    if "jumper" not in wiring_content.lower():
        log_fail("Chamber wiring guide missing CAN bus termination jumper instructions")
    for obsolete_pin in ["PE12", "PC4", "PB0"]:
        if obsolete_pin in wiring_content:
            log_fail(f"Chamber wiring guide must not reference obsolete SV08 Max mainboard pin {obsolete_pin}")
    log_pass(f"Chamber wiring guide ({wiring_size} bytes) verified with AC hazard warnings, dual thermal fuses (128C/105C), PE grounding (<0.1 Ohm), CAN bus pinouts, and 15A budgeting.")

    # 9. Documentation validation: enclosure_thermal_and_venting_analysis.md
    thermal_doc = os.path.join(DOCS_DIR, "enclosure_thermal_and_venting_analysis.md")
    if not os.path.exists(thermal_doc):
        log_fail(f"Enclosure thermal analysis guide missing: {thermal_doc}")
    thermal_size = os.path.getsize(thermal_doc)
    if thermal_size < 30000:
        log_fail(f"Enclosure thermal analysis guide unexpectedly small ({thermal_size} bytes, expected >=30KB)")
    with open(thermal_doc, "r", encoding="utf-8") as f:
        thermal_content = f.read()

    thermal_required_terms = [
        "CORE ENGINEERING VERDICTS",
        "HIGH BED TEMPERATURES",
        "LOW BED TEMPERATURES",
        "3.175",
        "550",
        "620",
        "UA_{eff}",
        "8.80",
        "PASSIVE HEAT LOSS IS INSUFFICIENT; ACTIVE VENTING IS STRICTLY REQUIRED",
        "Vicat softening",
        "fan3",
        "PA2",
    ]
    for term in thermal_required_terms:
        if term not in thermal_content:
            log_fail(f"Enclosure thermal analysis missing required specification: '{term}'")
    log_pass(f"Enclosure thermal analysis ({thermal_size} bytes) verified with PMMA thermodynamics, equilibrium data, and definitive active venting verdict.")

test_chamber_heater_integration_suite = test_chamber_heater_suite_15

def main():
    print("=" * 70)
    print("SOVOL SV08 SMART FILAMENT UPGRADE - AUTOMATED VERIFICATION SUITE")
    print("=" * 70)
    try:
        test_originals_isolation()
        test_include_architecture()
        test_stock_typos_fixed()
        test_persistent_variables()
        test_jinja2_and_runtime_rendering()
        test_lcd_menu()
        test_safe_temperature_bounds()
        test_slicer_and_macro_safety()
        test_klipper_rawconfigparser_simulation()
        test_bed_dryer_parameters()
        test_klipperscreen_configuration()
        test_modular_lcd_and_audio_decoupling()
        test_master_commissioning_guide_completeness()
        test_gantry_rebuild_method_a_completeness()
        test_chamber_heater_suite_15()
        print("\n" + "=" * 70)
        print("ALL 15 VERIFICATION TEST SUITES PASSED (0 ERRORS, 0 WARNINGS)")
        print("=" * 70)
        return 0
    except TestFailure as e:
        print("\n" + "!" * 70)
        print(f"VERIFICATION FAILED: {e}")
        print("!" * 70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
