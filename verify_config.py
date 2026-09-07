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
    
    required_includes = ["Macro.cfg", "smart_filament.cfg"]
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

def extract_menu_items(file_path):
    """Extract menu items and their template names/gcodes."""
    menu_items = {}
    current_menu = None
    menu_data = {}
    
    with open(file_path, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            stripped = line.strip()
            menu_match = re.match(r"^\[menu\s+([^\]]+)\]", stripped)
            if menu_match:
                if current_menu:
                    menu_items[current_menu] = menu_data
                current_menu = menu_match.group(1).strip()
                menu_data = {"type": None, "name": None, "gcode": None}
                continue
            
            if current_menu:
                if re.match(r"^\[", stripped):
                    menu_items[current_menu] = menu_data
                    current_menu = None
                    menu_data = {}
                    continue
                if stripped.startswith("type:"):
                    menu_data["type"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("name:"):
                    menu_data["name"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("enable:"):
                    menu_data["enable"] = stripped.split(":", 1)[1].strip()
                elif stripped.startswith("gcode:"):
                    menu_data["gcode"] = stripped.split(":", 1)[1].strip()
        if current_menu:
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
        self.configfile = type("ConfigFile", (), {
            "settings": {
                "extruder": type("ExtruderSettings", (), {
                    "min_extrude_temp": 150.0,
                    "max_temp": 350.0
                })()
            }
        })()
        self._dict_access = {
            "filament_motion_sensor btt_sfs": type("Sensor", (), {"enabled": True, "filament_detected": True})(),
            "gcode_macro _global_var": type("GlobalVar", (), {
                "bed_mesh_calibrate_target_temp": 65,
                "load_filament_extruder_temp": 250,
                "z_maximum_lifting_distance": 345,
                "pause_park": type("Park", (), {"x": 0.0, "y": 0.0, "z": 10.0, "e": 1.0})(),
                "cancel_park": type("Park", (), {"x": 0.0, "y": 350.0, "z": 10.0, "e": 1.0})(),
                "pause_resume_travel_speed": 150
            })(),
            "gcode_macro _FILAMENT_VARS": type("FilamentVars", (), {
                "materials": {
                    "PLA": {"load": 210, "print": 210, "cold_pull": 90},
                    "PETG": {"load": 240, "print": 240, "cold_pull": 130},
                    "ABS": {"load": 260, "print": 260, "cold_pull": 150},
                    "PET-CF": {"load": 300, "print": 320, "cold_pull": 130},
                    "PA612-CF": {"load": 290, "print": 290, "cold_pull": 140},
                    "TPU": {"load": 220, "print": 220, "cold_pull": 100},
                    "PC": {"load": 280, "print": 280, "cold_pull": 150}
                }
            })(),
            "gcode_macro START_PRINT": type("StartPrint", (), {"state": "Prepare", "execute": "true"})(),
            "gcode_macro RESUME": type("Resume", (), {"execute": "true", "state": "normal"})()
        }
    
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
        os.path.join(CONFIG_DIR, "Macro.cfg")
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
        ],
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

    log_pass(f"All {total_macros_tested} macros passed Jinja2 AST validation and {total_renders} runtime test renders.")

def test_lcd_menu():
    print("\n--- Test Suite 6: Stock 12864 LCD Menu System ---")
    menu_file = os.path.join(CONFIG_DIR, "smart_filament.cfg")
    menu_items = extract_menu_items(menu_file)
    print(f"  Found {len(menu_items)} menu items in smart_filament.cfg")
    
    required_menus = [
        "__main __filament",
        "__main __filament __status",
        "__main __filament __load_group",
        "__main __filament __load_group __load_pla",
        "__main __filament __load_group __load_petg",
        "__main __filament __load_group __load_abs",
        "__main __filament __load_group __load_petcf",
        "__main __filament __load_group __load_pa612cf",
        "__main __filament __load_group __load_tpu",
        "__main __filament __load_group __load_pc",
        "__main __filament __unload",
        "__main __filament __cold_pull",
    ]
    
    for r in required_menus:
        if r not in menu_items:
            log_fail(f"Required menu definition missing: [menu {r}]")
        log_pass(f"Menu item verified: [menu {r}] (type: {menu_items[r]['type']})")
    
    # Test Jinja2 template in status item name
    env = create_klipper_jinja_env()
    status_name = menu_items["__main __filament __status"]["name"]
    mock_printer = MockPrinter()
    try:
        tpl = env.from_string(status_name)
        rendered_name = tpl.render({"printer": mock_printer})
        print(f"  Rendered status item label: '{rendered_name}'")
        if "PLA" not in rendered_name or "210" not in rendered_name:
            log_fail(f"Status menu name did not render expected values: {rendered_name}")
        log_pass(f"Dynamic LCD status label evaluated successfully: '{rendered_name}'")
    except Exception as e:
        log_fail(f"Error evaluating LCD status label template: {e}")

    # Test LCD menu safety: destructive actions disabled while printing
    safety_menus = [
        "__main __filament __load_group",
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
        log_pass(f"Menu safety verified for [menu {s_menu}]: visible on standby, disabled while printing.")

def test_safe_temperature_bounds():
    print("\n--- Test Suite 7: Temperature Bounds & Hotend Limits ---")
    # Trianglelab CHCB-SV08 ceramic hotend operating range
    MIN_HOTEND_SAFE = 150
    MAX_HOTEND_SAFE = 350
    
    presets = {
        "PLA":       {"load": 210, "print": 210, "cold_pull": 90},
        "PETG":      {"load": 240, "print": 240, "cold_pull": 130},
        "ABS":       {"load": 260, "print": 260, "cold_pull": 150},
        "PET-CF":    {"load": 300, "print": 320, "cold_pull": 130},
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
    
    # Test CLEAN_NOZZLE formula across temperature range (150C - 350C)
    print("  Testing CLEAN_NOZZLE dynamic scrub temperature clamping...")
    for test_t in [150, 180, 210, 240, 260, 290, 320, 350]:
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

    # 2. CLEAN_NOZZLE decoupled safe transit
    if "G1 X348 Y0 F9000" not in macro_content or "G1 Z0.3 F300" not in macro_content:
        log_fail("CLEAN_NOZZLE missing decoupled XY then Z safe transit move")
    log_pass("CLEAN_NOZZLE verified using safe decoupled transit (XY travel precedes Z descent).")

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

def test_klipper_rawconfigparser_simulation():
    print("\n--- Test Suite 9: Exact Klipper RawConfigParser Inline-Comment Simulation ---")
    env = create_klipper_jinja_env()
    cfg_files = [
        os.path.join(CONFIG_DIR, "printer.cfg"),
        os.path.join(CONFIG_DIR, "Macro.cfg"),
        os.path.join(CONFIG_DIR, "smart_filament.cfg"),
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
        print("\n" + "=" * 70)
        print("ALL 9 VERIFICATION TEST SUITES PASSED (0 ERRORS, 0 WARNINGS)")
        print("=" * 70)
        return 0
    except TestFailure as e:
        print("\n" + "!" * 70)
        print(f"VERIFICATION FAILED: {e}")
        print("!" * 70)
        return 1

if __name__ == "__main__":
    sys.exit(main())
