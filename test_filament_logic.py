#!/usr/bin/env python3
"""
Deep Unit & Edge-Case Verification for Sovol SV08 Smart Filament System.
Exhaustively tests rendered macro outputs, command sequences, state handling,
and boundary values.
"""

import sys
import os
import re
import unittest
import jinja2

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
CONFIG_DIR = os.path.join(PROJECT_ROOT, "config")
sys.path.insert(0, PROJECT_ROOT)

from verify_config import (
    MockPrinter,
    create_klipper_jinja_env,
    extract_macro_gcodes,
    extract_delayed_gcodes,
    extract_menu_items
)

class TestFilamentLogicDeep(unittest.TestCase):
    def setUp(self):
        self.env = create_klipper_jinja_env()
        self.smart_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.macro_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "Macro.cfg"))
        self.delayed_macros = extract_delayed_gcodes(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.menu_items = extract_menu_items(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.printer = MockPrinter()

    def render_macro(self, macro_dict, name, params=None, state="Prepare", printing_state="standby", ext_temp=210.0, ext_target=None, resume_state=None, homed_axes="xyz", z_pos=15.0, is_loading=False, loading_status="", load_mat="PLA", print_temp=210, load_target=210, is_drying=False, dry_mat="", bed_temp=0, rem_time=0):
        if params is None:
            params = {}
        gcode = macro_dict[name]
        template = self.env.from_string(gcode)
        
        self.printer.print_stats.state = printing_state
        self.printer.extruder.temperature = ext_temp
        self.printer.toolhead.homed_axes = homed_axes
        self.printer.gcode_move.position.z = z_pos
        self.printer._dict_access["gcode_macro START_PRINT"].state = state
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].is_loading = is_loading
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].loading_status = loading_status
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].target_temp = load_target
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].load_material = load_mat
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].print_temp = print_temp
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].is_drying = is_drying
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].drying_material = dry_mat
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].target_bed_temp = bed_temp
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].remaining_time = rem_time

        if ext_target is not None:
            self.printer.extruder.target = ext_target
        if resume_state is not None:
            self.printer._dict_access["gcode_macro RESUME"].state = resume_state
        
        context = {
            "printer": self.printer,
            "params": params,
            "action_respond_info": lambda msg: f"// RESPOND: {msg}",
            "action_emergency_stop": lambda msg: f"!! STOP: {msg}",
            "rawparams": " ".join(f"{k}={v}" for k, v in params.items()),
            "state": state
        }
        return template.render(context)

    # -------------------------------------------------------------
    # 1. SET_FILAMENT_PROFILE Tests
    # -------------------------------------------------------------
    def test_set_filament_profile_pla(self):
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "PLA"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'PLA'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=210", out)

    def test_set_filament_profile_petcf(self):
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "Fiberon PET-CF"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'PET-CF'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=320", out)

    def test_set_filament_profile_pa612cf_override_temp(self):
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "PA612-CF", "TEMP": "295"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'PA612-CF'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=295", out)

    def test_set_filament_profile_temp_only_inferred(self):
        # 240C -> PETG
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "240"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'PETG'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=240", out)

        # 220C -> TPU
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "220"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'TPU'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=220", out)

        # 260C -> ABS
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "260"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'ABS'\"", out)
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=260", out)

    def test_set_filament_profile_literal_eval_quotes(self):
        # Klipper's SAVE_VARIABLE requires string literals to be passed quoted e.g. "'PLA'"
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "PC"})
        match = re.search(r"SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'([^']+)'\"", out)
        self.assertIsNotNone(match, f"Value must be quoted inside quotes: {out}")
        self.assertEqual(match.group(1), "PC")

    # -------------------------------------------------------------
    # 2. LOAD_FILAMENT & Presets Tests
    # -------------------------------------------------------------
    def test_load_filament_sequence(self):
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PLA"})
        # Step 1: Audible beep, heating to 210C
        self.assertIn("BEEP COUNT=1 DUR=100", out)
        self.assertIn("M109 S210", out)
        self.assertIn("M117 Heating to 210C...", out)
        # Step 2: Double beep, silence BTT SFS sensor, initial 50mm feed
        self.assertIn("BEEP COUNT=2 DUR=150", out)
        sensor_disable_idx = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0")
        self.assertNotEqual(sensor_disable_idx, -1)
        extrude_idx = out.find("G1 E50 F300")
        self.assertNotEqual(extrude_idx, -1)
        self.assertGreater(extrude_idx, sensor_disable_idx)
        # Step 3: Interactive Prompt, arms safety timeout and displays Moonraker prompts
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=300", out)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_begin Filament Loading"', out)
        self.assertIn('action:prompt_button Purge More (+25mm)|PURGE_MORE', out)
        self.assertIn('action:prompt_button Done Loading|LOAD_DONE', out)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_show"', out)
        # Nozzle heater must stay on during confirmation (M104 S0 omitted)
        self.assertNotIn("M104 S0", out)

    def test_load_petcf_preset_temperatures(self):
        # Fiberon PET-CF: Load 300C, Print 320C
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"})
        self.assertIn("M109 S300", out, "PET-CF must heat to 300C for loading")
        self.assertIn("target_temp VALUE=300", out)
        self.assertIn("print_temp VALUE=320", out)
        self.assertIn("load_material VALUE=\"'PET-CF'\"", out)
        
        # When user clicks LOAD_DONE, active profile is recorded with 320C print temp
        done_out = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PET-CF", print_temp=320)
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PET-CF' TEMP=320", done_out)

    def test_load_filament_paused_state(self):
        # When paused, heater must NOT be turned off
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PLA"}, printing_state="paused")
        self.assertNotIn("M104 S0", out, "Should not turn off nozzle heater when printer is paused")

    def test_load_filament_printing_rejected(self):
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PLA"}, printing_state="printing")
        self.assertIn("Don't load filament during printing", out)
        self.assertNotIn("G1 E50", out)

    # -------------------------------------------------------------
    # 3. UNLOAD_FILAMENT (Cutter-less Tip Shaping) Tests
    # -------------------------------------------------------------
    def test_unload_filament_tip_shaping(self):
        self.printer.save_variables.variables["active_filament_temp"] = 240
        self.printer.save_variables.variables["active_filament_type"] = "PETG"
        out = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT")
        
        # 1. Heats to active temp (240C)
        self.assertIn("M109 S240", out)
        
        # 2. Sensor disabled
        s_off = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0")
        self.assertNotEqual(s_off, -1)
        
        # 3. Purge 20mm forward
        purge = out.find("G1 E20 F300")
        self.assertNotEqual(purge, -1)
        self.assertGreater(purge, s_off)
        
        # 4. Rapid retract 15mm into transition zone
        rapid_retract = out.find("G1 E-15 F3000")
        self.assertNotEqual(rapid_retract, -1)
        self.assertGreater(rapid_retract, purge)
        
        # 5. Dwell 4 seconds
        dwell = out.find("G4 P4000")
        self.assertNotEqual(dwell, -1)
        self.assertGreater(dwell, rapid_retract)
        
        # 6. Smooth retract 80mm
        smooth_retract = out.find("G1 E-80 F1000")
        self.assertNotEqual(smooth_retract, -1)
        self.assertGreater(smooth_retract, dwell)
        
        # 7. Nozzle heater off
        heater_off = out.find("M104 S0")
        self.assertNotEqual(heater_off, -1)
        self.assertGreater(heater_off, smooth_retract)
        
        # 8. Sensor re-enabled
        s_on = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1")
        self.assertNotEqual(s_on, -1)
        self.assertGreater(s_on, smooth_retract)

    # -------------------------------------------------------------
    # 4. COLD_PULL Tests
    # -------------------------------------------------------------
    def test_cold_pull_pla(self):
        # Test with HOT nozzle at invocation time (210C) - MUST still generate FORCE_MOVE
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": "PLA"}, ext_temp=210.0)
        # Melt temp 210, Pull temp 90
        self.assertIn("M109 S210", out)
        self.assertIn("G1 E20 F300", out)
        self.assertIn("M106 S255", out, "Part fan assist must turn on")
        self.assertIn("TEMPERATURE_WAIT SENSOR=extruder MAXIMUM=91", out)
        self.assertIn("M107", out, "Part fan must turn off after reaching pull temp")
        # Pull temp is 90C (<= 150C min_extrude_temp), FORCE_MOVE must be used regardless of initial hotend temp!
        self.assertIn("FORCE_MOVE STEPPER=extruder DISTANCE=-100 VELOCITY=15", out)
        self.assertIn("G92 E0", out)
        self.assertIn("M104 S0", out)

    def test_cold_pull_pla_cold_invocation(self):
        # Test with cold nozzle at invocation time (25C)
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": "PLA"}, ext_temp=25.0)
        self.assertIn("FORCE_MOVE STEPPER=extruder DISTANCE=-100 VELOCITY=15", out)

    def test_cold_pull_abs_boundary(self):
        # ABS pull temp is 150C - exact boundary of min_extrude_temp (150C)
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": "ABS"}, ext_temp=260.0)
        self.assertIn("M109 S260", out)
        self.assertIn("TEMPERATURE_WAIT SENSOR=extruder MAXIMUM=151", out)
        self.assertIn("FORCE_MOVE STEPPER=extruder DISTANCE=-100 VELOCITY=15", out)

    def test_cold_pull_transition_temps_all_materials(self):
        expected_pull_temps = {
            "PLA": 90,
            "PETG": 130,
            "ABS": 150,
            "PET-CF": 130,
            "PA612-CF": 140,
            "TPU": 100,
            "PC": 150
        }
        for mat, expected_temp in expected_pull_temps.items():
            out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": mat})
            self.assertIn(f"TEMPERATURE_WAIT SENSOR=extruder MAXIMUM={expected_temp + 1}", out,
                          f"Material {mat} expected cold pull transition temp {expected_temp}C")
            self.assertIn("FORCE_MOVE STEPPER=extruder DISTANCE=-100 VELOCITY=15", out)

    def test_unload_cold_pull_quoted_parameters(self):
        # UNLOAD_COLD_PULL alias with spaces in material parameter
        out = self.render_macro(self.smart_macros, "UNLOAD_COLD_PULL", {"MATERIAL": "Fiberon PET-CF"})
        self.assertIn('COLD_PULL MATERIAL="Fiberon PET-CF"', out)

    # -------------------------------------------------------------
    # 5. START_PRINT Memory Integration & Two-Phase Safety
    # -------------------------------------------------------------
    def test_start_print_slicer_memory_update(self):
        out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "245", "BED": "70", "MATERIAL": "PETG"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PETG' TEMP=245", out)
        self.assertIn("M140 S70", out)
        self.assertIn("M104 S245", out)

    def test_start_print_slicer_temp_only(self):
        out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE TEMP=210", out)

    def test_start_print_phase_two_does_not_overwrite_material(self):
        # Phase 2: state == 'Start', called by _print_start_wait with NO parameters
        out = self.render_macro(self.macro_macros, "START_PRINT", {}, state="Start")
        # In Phase 2, SET_FILAMENT_PROFILE must NOT be called so it cannot overwrite slicer material
        self.assertNotIn("SET_FILAMENT_PROFILE", out)
        self.assertIn("Printing now!!!", out)

    # -------------------------------------------------------------
    # 6. UNLOAD_FILAMENT Material Lookup
    # -------------------------------------------------------------
    def test_unload_filament_with_material_param(self):
        out = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", {"MATERIAL": "PC"})
        # PC load/unload temp is 280C
        self.assertIn("M109 S280", out)
        self.assertIn("Unload complete for PC at 280C", out)

    # -------------------------------------------------------------
    # 7. CLEAN_NOZZLE Dynamic Scrub Temperature
    # -------------------------------------------------------------
    def test_clean_nozzle_scrub_temp_pla(self):
        self.printer.save_variables.variables["active_filament_temp"] = 210
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE")
        # 210 * 0.75 = 157.5 -> clamped to 200C minimum
        self.assertIn("M109 S200", out)

    def test_clean_nozzle_scrub_temp_petcf(self):
        self.printer.save_variables.variables["active_filament_temp"] = 320
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE")
        # 320 * 0.75 = 240C
        self.assertIn("M109 S240", out)

    def test_clean_nozzle_scrub_temp_pc(self):
        self.printer.save_variables.variables["active_filament_temp"] = 280
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE")
        # 280 * 0.75 = 210C
        self.assertIn("M109 S210", out)

    # -------------------------------------------------------------
    # 8. LCD Menu Safety Tests
    # -------------------------------------------------------------
    def test_lcd_menu_safety_conditions(self):
        menu_items = extract_menu_items(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        destructive_menus = [
            "__main __filament __load_group",
            "__main __filament __unload",
            "__main __filament __cold_pull"
        ]
        for m in destructive_menus:
            enable_expr = menu_items[m]["enable"]
            self.assertIsNotNone(enable_expr)
            tpl = self.env.from_string(enable_expr)
            
            # Standby: must be True
            self.printer.print_stats.state = "standby"
            res = tpl.render({"printer": self.printer}).strip().lower()
            self.assertEqual(res, "true", f"{m} should be enabled on standby")
            
            # Printing: must be False
            self.printer.print_stats.state = "printing"
            res = tpl.render({"printer": self.printer}).strip().lower()
            self.assertEqual(res, "false", f"{m} should be disabled while printing")

    # -------------------------------------------------------------
    # 9. Pause/Resume State & Heater Restoration Edge Cases
    # -------------------------------------------------------------
    def test_unload_filament_paused_state_maintains_heater(self):
        # When paused, UNLOAD_FILAMENT must NOT shut off nozzle heat (M104 S0 omitted)
        # Instead, it must maintain the pre-unload target temperature
        self.printer.save_variables.variables["active_filament_temp"] = 240
        self.printer.save_variables.variables["active_filament_type"] = "PETG"
        out = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", printing_state="paused", ext_target=240.0)
        self.assertNotIn("M104 S0", out, "UNLOAD_FILAMENT must not shut off heater when paused")
        self.assertIn("M104 S240", out, "UNLOAD_FILAMENT must maintain nozzle target temperature when paused")

    def test_load_petcf_paused_restores_print_temperature(self):
        # Fiberon PET-CF loads at 300C, but prints at 320C.
        # When paused, LOAD_FILAMENT heats to 300C for extrusion and keeps heater active.
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"}, printing_state="paused")
        self.assertIn("M109 S300", out, "PET-CF must load at 300C")
        self.assertNotIn("M104 S0", out, "LOAD_FILAMENT must not shut off heater")

        # When LOAD_DONE is called while paused, it restores nozzle target to print temp (320C)
        done_out = self.render_macro(self.smart_macros, "LOAD_DONE", printing_state="paused", load_mat="PET-CF", print_temp=320)
        self.assertIn("M104 S320", done_out, "LOAD_DONE must set heater target to print temp (320C) when paused")
        self.assertNotIn("M104 S0", done_out, "LOAD_DONE must not shut off heater when paused")

    def test_cold_pull_rejected_when_paused(self):
        # Cold pull must NEVER be executable while a print is paused
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": "PLA"}, printing_state="paused")
        self.assertIn("Cold pull cannot be performed while print is active or paused", out)
        self.assertNotIn("FORCE_MOVE", out)

    def test_pause_records_filament_change_state(self):
        # M600 / PAUSE STATE=filament_change must record state to RESUME macro variable
        out = self.render_macro(self.macro_macros, "PAUSE", {"STATE": "filament_change"})
        self.assertIn("SET_GCODE_VARIABLE MACRO=RESUME VARIABLE=state VALUE=\"'filament_change'\"", out)

    def test_resume_from_filament_change_primes_and_resets(self):
        # RESUME with recorded state 'filament_change' (invoked with no params e.g. from UI)
        out = self.render_macro(self.macro_macros, "RESUME", {}, resume_state="filament_change", ext_temp=240.0, ext_target=240.0)
        # 1. Defensively ensures sensor enabled
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", out)
        # 2. Filament change prime sequence (30mm + 10mm)
        self.assertIn("G1 E30 F300", out)
        self.assertIn("G1 E10 F150", out)
        # 3. Resets state back to normal
        self.assertIn("SET_GCODE_VARIABLE MACRO=RESUME VARIABLE=state VALUE=\"'normal'\"", out)
        # 4. Calls base resume
        self.assertIn("RESUME_BASE", out)

    def test_resume_cold_nozzle_heats_before_extrude(self):
        # If nozzle cooled down during pause (e.g. ext_temp 25C, target 0),
        # RESUME must heat to active_filament_temp before any extrusion move!
        self.printer.save_variables.variables["active_filament_temp"] = 210
        out = self.render_macro(self.macro_macros, "RESUME", {}, resume_state="normal", ext_temp=25.0, ext_target=0.0)
        self.assertIn("M104 S210", out)
        self.assertIn("M109 S210", out)
        heat_idx = out.find("M109 S210")
        extrude_idx = out.find("G1 E")
        self.assertNotEqual(heat_idx, -1)
        self.assertNotEqual(extrude_idx, -1)
        self.assertLess(heat_idx, extrude_idx, "Heating must occur BEFORE extrusion in RESUME")

    def test_sensor_defensive_restore_in_start_cancel_end(self):
        # START_PRINT, CANCEL_PRINT, and END_PRINT must defensively re-enable sensor
        start_out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", start_out)

        cancel_out = self.render_macro(self.macro_macros, "CANCEL_PRINT")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", cancel_out)

        end_out = self.render_macro(self.macro_macros, "END_PRINT")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", end_out)

    # -------------------------------------------------------------
    # 10. Temperature Bounds Clamping & Unknown Material Handling
    # -------------------------------------------------------------
    def test_set_filament_profile_clamping_bounds(self):
        # Min clamp: 100C -> clamped to 150C
        out_low = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "100"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=150", out_low)

        # Max clamp: 500C -> clamped to 350C
        out_high = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "500"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=350", out_high)

    def test_load_and_unload_temperature_clamping(self):
        # LOAD_FILAMENT TEMP=120 -> clamped to 150C
        load_out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"TEMP": "120"})
        self.assertIn("M109 S150", load_out)

        # UNLOAD_FILAMENT TEMP=400 -> clamped to 350C
        unload_out = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", {"TEMP": "400"})
        self.assertIn("M109 S350", unload_out)

    def test_cold_pull_temperature_clamping(self):
        # COLD_PULL TEMP=400 PULL_TEMP=30 -> melt clamped to 350C, pull clamped to 50C
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"TEMP": "400", "PULL_TEMP": "30"})
        self.assertIn("M109 S350", out)
        self.assertIn("TEMPERATURE_WAIT SENSOR=extruder MAXIMUM=51", out)

    def test_set_filament_profile_unknown_material(self):
        out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "SpecialNylon"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'SpecialNylon'\"", out)
        self.assertIn("is not in preset library", out)

    def test_lcd_menu_cold_pull_disabled_when_paused(self):
        menu_items = extract_menu_items(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        cold_pull_enable = menu_items["__main __filament __cold_pull"]["enable"]
        tpl = self.env.from_string(cold_pull_enable)

        # Paused state: must be False
        self.printer.print_stats.state = "paused"
        res_paused = tpl.render({"printer": self.printer}).strip().lower()
        self.assertEqual(res_paused, "false", "Cold pull menu item must be disabled when paused")

        # Standby state: must be True
        self.printer.print_stats.state = "standby"
        res_standby = tpl.render({"printer": self.printer}).strip().lower()
        self.assertEqual(res_standby, "true", "Cold pull menu item must be enabled on standby")

    # -------------------------------------------------------------
    # 11. CLEAN_NOZZLE State Safety & Decoupled Safe Transit Tests
    # -------------------------------------------------------------
    def test_clean_nozzle_rejected_when_printing_active(self):
        # When actively printing (state='Start' and print_stats.state='printing'),
        # CLEAN_NOZZLE must refuse to run to avoid crashing into the printed part!
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", state="Start", printing_state="printing")
        self.assertIn("CLEAN_NOZZLE cannot be run while print is active or paused", out)
        self.assertNotIn("G1 X348", out)
        self.assertNotIn("G28 Z0", out)

    def test_clean_nozzle_rejected_when_paused(self):
        # When print is paused, CLEAN_NOZZLE must refuse to run
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", state="Start", printing_state="paused")
        self.assertIn("CLEAN_NOZZLE cannot be run while print is active or paused", out)
        self.assertNotIn("G1 X348", out)
        self.assertNotIn("G28 Z0", out)

    def test_clean_nozzle_allowed_standby_and_prepare(self):
        # On standby or during Prepare phase (before printing begins), CLEAN_NOZZLE runs normally
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", state="Prepare", printing_state="standby")
        self.assertIn("Clean nozzle", out)
        self.assertIn("G28 Z0", out)

    def test_clean_nozzle_before_homing_triggers_g28(self):
        # When axes are not homed, CLEAN_NOZZLE executes G28 before moving
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", homed_axes="")
        self.assertIn("G28", out)
        # Verify G28 occurs before the XY move to X348 Y0
        g28_idx = out.find("G28")
        move_idx = out.find("G1 X348 Y0")
        self.assertNotEqual(g28_idx, -1)
        self.assertNotEqual(move_idx, -1)
        self.assertLess(g28_idx, move_idx)

    def test_clean_nozzle_safe_decoupled_transit(self):
        # Ensure XY moves to X348 Y0 at safe height before descending Z to 0.3
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE")
        xy_idx = out.find("G1 X348 Y0 F9000")
        z_idx = out.find("G1 Z0.3 F300")
        self.assertNotEqual(xy_idx, -1)
        self.assertNotEqual(z_idx, -1)
        self.assertLess(xy_idx, z_idx, "XY travel move must occur BEFORE Z descent to prevent bed drag")

    # -------------------------------------------------------------
    # 12. Slicer Flavor Compatibility & Generic Material Name Tests
    # -------------------------------------------------------------
    def test_slicer_generic_material_presets(self):
        # Slicers like OrcaSlicer and PrusaSlicer prefix/suffix filament presets (e.g. Generic PLA, eSun PLA+)
        test_cases = [
            ("Generic PLA", "PLA", 210),
            ("eSun PLA+", "PLA", 210),
            ("Generic PETG", "PETG", 240),
            ("Overture PETG", "PETG", 240),
            ("Generic ABS", "ABS", 260),
            ("Generic ASA", "ABS", 260),
            ("Polymaker PolyLite ASA", "ABS", 260),
            ("Fiberon PET-CF @SV08", "PET-CF", 320),
            ("Fiberon PA612-CF", "PA612-CF", 290),
            ("Generic TPU", "TPU", 220),
            ("Generic PC", "PC", 280),
        ]
        for slicer_input, expected_mat, expected_temp in test_cases:
            out = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": slicer_input})
            self.assertIn(f"SAVE_VARIABLE VARIABLE=active_filament_type VALUE=\"'{expected_mat}'\"", out,
                          f"Failed to normalize slicer preset '{slicer_input}' to '{expected_mat}'")
            self.assertIn(f"SAVE_VARIABLE VARIABLE=active_filament_temp VALUE={expected_temp}", out)

    def test_start_print_slicer_flavor_aliases(self):
        # 1. Cura style: BED_TEMP and EXTRUDER_TEMP
        cura_out = self.render_macro(self.macro_macros, "START_PRINT", {"BED_TEMP": "65", "EXTRUDER_TEMP": "215"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE TEMP=215", cura_out)
        self.assertIn("M140 S65", cura_out)
        self.assertIn("M104 S215", cura_out)

        # 2. PrusaSlicer style: NOZZLE, BED, and FILAMENT_TYPE
        prusa_out = self.render_macro(self.macro_macros, "START_PRINT", {"NOZZLE": "240", "BED": "75", "FILAMENT_TYPE": "PETG"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PETG' TEMP=240", prusa_out)
        self.assertIn("M140 S75", prusa_out)
        self.assertIn("M104 S240", prusa_out)

        # 3. SuperSlicer style: HOTEND, BED, and FILAMENT
        ss_out = self.render_macro(self.macro_macros, "START_PRINT", {"HOTEND": "260", "BED": "100", "FILAMENT": "Generic ABS"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='Generic ABS' TEMP=260", ss_out)
        self.assertIn("M140 S100", ss_out)
        self.assertIn("M104 S260", ss_out)

        # 4. OrcaSlicer style: EXTRUDER, BED, and MATERIAL
        orca_out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "300", "BED": "100", "MATERIAL": "Fiberon PET-CF"}, state="Prepare")
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='Fiberon PET-CF' TEMP=300", orca_out)
        self.assertIn("M140 S100", orca_out)
        self.assertIn("M104 S300", orca_out)

    def test_load_filament_explicit_temp_override_with_material(self):
        # When user calls LOAD_FILAMENT with BOTH material AND temp override (e.g. PLA at 225C),
        # LOAD_FILAMENT records target_temp and print_temp as 225C, and LOAD_DONE saves profile as 225C.
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PLA", "TEMP": "225"})
        self.assertIn("M109 S225", out)
        self.assertIn("target_temp VALUE=225", out)
        self.assertIn("print_temp VALUE=225", out)
        
        done_out = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PLA", print_temp=225)
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PLA' TEMP=225", done_out)

    # -------------------------------------------------------------
    # 13. COLD_PULL Z Clearance Safety Tests
    # -------------------------------------------------------------
    def test_cold_pull_z_clearance_lift_when_homed_and_low(self):
        # When printer is homed and Z < 30mm, COLD_PULL lifts Z to 30mm before purging
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"MATERIAL": "PLA"}, homed_axes="xyz", z_pos=5.0)
        lift_idx = out.find("G1 Z30 F600")
        purge_idx = out.find("G1 E20 F300")
        self.assertNotEqual(lift_idx, -1, "Must lift Z to safe clearance height if resting near bed")
        self.assertNotEqual(purge_idx, -1)
        self.assertLess(lift_idx, purge_idx, "Z lift must precede filament purge")

    # -------------------------------------------------------------
    # 14. Interactive Confirmation & Loading State Machine Tests
    # -------------------------------------------------------------
    def test_purge_more_execution_and_prompt(self):
        out = self.render_macro(self.smart_macros, "PURGE_MORE")
        self.assertIn("G1 E25 F200", out, "PURGE_MORE must extrude 25mm at F200")
        self.assertIn("BEEP COUNT=1 DUR=100", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=300", out, "PURGE_MORE must reset safety timer")
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_begin Filament Loading"', out)
        self.assertIn('action:prompt_button Purge More (+25mm)|PURGE_MORE', out)
        self.assertIn('action:prompt_button Done Loading|LOAD_DONE', out)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_show"', out)

    def test_purge_more_rejected_when_printing(self):
        out = self.render_macro(self.smart_macros, "PURGE_MORE", printing_state="printing")
        self.assertIn("Cannot purge filament while printing", out)
        self.assertNotIn("G1 E25", out)

    def test_load_done_standby_sequence(self):
        out = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PLA", print_temp=210, is_loading=True)
        # Anti-ooze 2mm retraction
        self.assertIn("G1 E-2 F1800", out)
        # Re-enables BTT SFS sensor
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", out)
        # Saves profile
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PLA' TEMP=210", out)
        # Cancels safety timer
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out)
        # Closes prompt
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_end"', out)
        # 3-beep completion chime
        self.assertIn("BEEP COUNT=3 DUR=120", out)
        # Resets loading state
        self.assertIn("is_loading VALUE=False", out)
        self.assertIn("loading_status VALUE=\"''\"", out)
        # Heater shut off when not paused
        self.assertIn("M104 S0", out)

    def test_load_safety_timeout_active_and_inactive(self):
        # When is_loading is True, timeout shuts off heater, enables sensor, and sounds warning tone
        out_active = self.render_macro(self.delayed_macros, "_LOAD_SAFETY_TIMEOUT", is_loading=True)
        self.assertIn("M104 S0", out_active)
        self.assertIn("is_loading VALUE=False", out_active)
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", out_active)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_end"', out_active)
        self.assertIn("BEEP COUNT=3 DUR=200", out_active)

        # When is_loading is False, timeout does nothing
        out_inactive = self.render_macro(self.delayed_macros, "_LOAD_SAFETY_TIMEOUT", is_loading=False)
        self.assertNotIn("M104 S0", out_inactive)
        self.assertNotIn("BEEP", out_inactive)

    # -------------------------------------------------------------
    # 15. Configurable Beeper Feedback Tests
    # -------------------------------------------------------------
    def test_beep_macro_defaults_and_custom_params(self):
        # Default: 1 beep, 100ms
        out_def = self.render_macro(self.macro_macros, "BEEP")
        self.assertEqual(out_def.count("SET_PIN PIN=beeper VALUE=1"), 1)
        self.assertIn("G4 P100", out_def)

        # Custom: 2 beeps, 150ms
        out_2 = self.render_macro(self.macro_macros, "BEEP", {"COUNT": "2", "DUR": "150"})
        self.assertEqual(out_2.count("SET_PIN PIN=beeper VALUE=1"), 2)
        self.assertEqual(out_2.count("G4 P150"), 2)
        self.assertEqual(out_2.count("G4 P100"), 1, "Inter-beep pause must appear between beeps")

        # Custom: 3 beeps, 120ms
        out_3 = self.render_macro(self.macro_macros, "BEEP", {"COUNT": "3", "DUR": "120"})
        self.assertEqual(out_3.count("SET_PIN PIN=beeper VALUE=1"), 3)
        self.assertEqual(out_3.count("G4 P120"), 3)
        self.assertEqual(out_3.count("G4 P100"), 2, "Two pauses for three beeps")

    # -------------------------------------------------------------
    # 16. Bed Filament Drying System Tests
    # -------------------------------------------------------------
    def test_dry_filament_presets_and_idle_timeouts(self):
        presets = {
            "PA612-CF": (100, 37800),
            "PET-CF":   (100, 37800),
            "PC":       (100, 37800),
            "ABS":      (80,  30600),
            "PETG":     (65,  23400),
            "TPU":      (55,  23400),
            "PLA":      (50,  23400),
        }
        for mat, (exp_bed, exp_timeout) in presets.items():
            out = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": mat})
            self.assertIn(f"M140 S{exp_bed}", out, f"{mat} must set bed to {exp_bed}C")
            self.assertIn(f"SET_IDLE_TIMEOUT TIMEOUT={exp_timeout}", out, f"{mat} idle timeout must be {exp_timeout}s")
            self.assertIn("is_drying VALUE=True", out)
            self.assertIn(f"target_bed_temp VALUE={exp_bed}", out)
            self.assertIn("UPDATE_DELAYED_GCODE ID=_BED_DRYER_TIMER DURATION=60", out)

    def test_dry_filament_temperature_clamping(self):
        # Clamped to max 100C
        out_high = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"BED_TEMP": "120"})
        self.assertIn("M140 S100", out_high, "Bed temp 120C must clamp to 100C")
        self.assertNotIn("M140 S120", out_high)

        # Clamped to min 40C
        out_low = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"BED_TEMP": "25"})
        self.assertIn("M140 S40", out_low, "Bed temp 25C must clamp to 40C")
        self.assertNotIn("M140 S25", out_low)

    def test_dry_filament_toolhead_parking(self):
        # When homed, parks high at Z=250 and back-center (X=175, Y=340)
        out_homed = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA"}, homed_axes="xyz", z_pos=10.0)
        z_idx = out_homed.find("G1 Z250 F1200")
        xy_idx = out_homed.find("G1 X175 Y340 F6000")
        self.assertNotEqual(z_idx, -1, "Must lift Z to 250")
        self.assertNotEqual(xy_idx, -1, "Must park at X=175, Y=340")
        self.assertLess(z_idx, xy_idx, "Z lift must precede XY travel")

        # When not homed, does not move
        out_unhomed = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA"}, homed_axes="")
        self.assertNotIn("G1 Z250", out_unhomed)
        self.assertNotIn("G1 X175 Y340", out_unhomed)

    def test_dry_filament_fans_and_rejection(self):
        out = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA", "CHAMBER_FAN": "0.4"})
        self.assertIn("M104 S0", out, "Nozzle heater must be turned off")
        self.assertIn("M107", out, "Part fan must be turned off")
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.4", out)

        out_print = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA"}, printing_state="printing")
        self.assertIn("Cannot start bed filament drying while print is active", out_print)
        self.assertNotIn("M140", out_print)

    def test_stop_dryer(self):
        out = self.render_macro(self.smart_macros, "STOP_DRYER")
        self.assertIn("M140 S0", out, "Bed heater must be shut off")
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0", out, "Chamber fan must be stopped")
        self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=600", out, "Idle timeout must be restored to stock 600s")
        self.assertIn("UPDATE_DELAYED_GCODE ID=_BED_DRYER_TIMER DURATION=0", out, "Timer must be canceled")
        self.assertIn("is_drying VALUE=False", out)
        self.assertIn("BEEP COUNT=3 DUR=120", out)

    def test_bed_dryer_timer_delayed_gcode(self):
        # In progress: rem = 300 -> decrements by 60 to 240, updates timer
        out_prog = self.render_macro(self.delayed_macros, "_BED_DRYER_TIMER", is_drying=True, rem_time=300)
        self.assertIn("remaining_time VALUE=240", out_prog)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_BED_DRYER_TIMER DURATION=60", out_prog)
        self.assertNotIn("STOP_DRYER", out_prog)

        # Finished: rem = 60 -> triggers STOP_DRYER and completion tone
        out_done = self.render_macro(self.delayed_macros, "_BED_DRYER_TIMER", is_drying=True, rem_time=60, dry_mat="PET-CF", bed_temp=100)
        self.assertIn("STOP_DRYER", out_done)
        self.assertIn("BEEP COUNT=3 DUR=150", out_done)

    def test_convenience_dry_macros(self):
        macros = [
            ("DRY_PA612CF", "MATERIAL=PA612-CF"),
            ("DRY_PETCF",   "MATERIAL=PET-CF"),
            ("DRY_PC",      "MATERIAL=PC"),
            ("DRY_ABS",     "MATERIAL=ABS"),
            ("DRY_PETG",    "MATERIAL=PETG"),
            ("DRY_PLA",     "MATERIAL=PLA"),
            ("DRY_TPU",     "MATERIAL=TPU"),
        ]
        for macro_name, exp_arg in macros:
            out = self.render_macro(self.smart_macros, macro_name)
            self.assertIn(f"DRY_FILAMENT {exp_arg}", out)

    # -------------------------------------------------------------
    # 17. LCD Dynamic Workflow & Navigation Tests
    # -------------------------------------------------------------
    def test_lcd_load_presets_back_navigation(self):
        presets = [
            "__main __filament __load_group __load_pla",
            "__main __filament __load_group __load_petg",
            "__main __filament __load_group __load_abs",
            "__main __filament __load_group __load_petcf",
            "__main __filament __load_group __load_pa612cf",
            "__main __filament __load_group __load_tpu",
            "__main __filament __load_group __load_pc",
        ]
        for p in presets:
            gcode = self.menu_items[p].get("gcode", "")
            self.assertIn("menu.back(force=True)", gcode, f"{p} must call menu.back(force=True)")

    def test_lcd_load_done_exit_navigation(self):
        gcode = self.menu_items["__main __filament __load_done"].get("gcode", "")
        self.assertIn("menu.exit(force=True)", gcode, "__load_done must call menu.exit(force=True)")
        self.assertIn("LOAD_DONE", gcode)

    def test_lcd_dryer_menu_items(self):
        dryer_menus = [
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
        ]
        for dm in dryer_menus:
            self.assertIn(dm, self.menu_items)

    # -------------------------------------------------------------
    # 18. Adversarial Edge Cases & Safety Robustness Tests
    # -------------------------------------------------------------
    def test_dry_filament_rejected_when_paused(self):
        # DRY_FILAMENT must be strictly rejected during paused print state to protect print geometry & nozzle temp
        out_paused = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA"}, printing_state="paused")
        self.assertIn("Cannot start bed filament drying while print is active or paused", out_paused)
        self.assertNotIn("M140", out_paused)
        self.assertNotIn("G1 Z250", out_paused)

    def test_purge_more_cold_reheats_nozzle(self):
        # When nozzle is cold (< min_extrude_temp 150C), PURGE_MORE reheats to target temp before extruding
        out_cold = self.render_macro(self.smart_macros, "PURGE_MORE", ext_temp=25.0, ext_target=0)
        self.assertIn("M109 S210", out_cold, "Must heat nozzle to target temp before purging if cold")
        self.assertIn("G1 E25 F200", out_cold)

    def test_load_done_skips_retraction_when_cold(self):
        # If nozzle is cold, LOAD_DONE must NOT emit G1 E-2 F1800 to prevent Klipper extrude below min temp crash
        out_cold = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PLA", print_temp=210, ext_temp=25.0, is_loading=True)
        self.assertNotIn("G1 E-2 F1800", out_cold, "Must skip anti-ooze retraction if nozzle is cold")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1", out_cold)
        self.assertIn("is_loading VALUE=False", out_cold)

    def test_start_print_cancels_active_bed_dryer(self):
        # If bed dryer is active when START_PRINT is called, STOP_DRYER must be called so timer doesn't cut heat mid-print
        out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare", is_drying=True)
        self.assertIn("STOP_DRYER", out, "START_PRINT must stop active dryer to disarm _BED_DRYER_TIMER")

    def test_cancel_print_resets_loading_state(self):
        # CANCEL_PRINT must disarm _LOAD_SAFETY_TIMEOUT and reset is_loading if cancelled mid-load
        out = self.render_macro(self.macro_macros, "CANCEL_PRINT", is_loading=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out)
        self.assertIn("is_loading VALUE=False", out)
        self.assertIn('action:prompt_end', out)

    def test_beep_macro_negative_dur_and_count_clamped(self):
        # DUR < 1 must be clamped to 1ms to avoid G4 invalid delay errors; COUNT <= 0 produces no beeps
        out_neg_dur = self.render_macro(self.macro_macros, "BEEP", {"DUR": "-50", "COUNT": "1"})
        self.assertIn("G4 P1", out_neg_dur, "Negative DUR must clamp to at least 1ms")
        self.assertNotIn("G4 P-50", out_neg_dur)

        out_zero_count = self.render_macro(self.macro_macros, "BEEP", {"COUNT": "0"})
        self.assertEqual(out_zero_count.count("SET_PIN PIN=beeper VALUE=1"), 0)

    def test_dry_filament_chamber_fan_clamping(self):
        # Fan speeds outside [0.0, 1.0] must be clamped to avoid Klipper range errors
        out_over = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA", "CHAMBER_FAN": "1.5"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=1.0", out_over)

        out_normal = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA", "CHAMBER_FAN": "0.75"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.75", out_normal)

        out_neg = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "PLA", "CHAMBER_FAN": "-0.5"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.0", out_neg)

    def test_load_safety_timeout_does_not_shut_off_heater_when_printing(self):
        # _LOAD_SAFETY_TIMEOUT must NOT shut off nozzle heater if a print is active
        out_printing = self.render_macro(self.delayed_macros, "_LOAD_SAFETY_TIMEOUT", is_loading=True, printing_state="printing")
        self.assertNotIn("M104 S0", out_printing, "Safety timeout must not cut heater during active print")
        self.assertNotIn("Load timeout - heater off", out_printing)

    def test_load_done_rejected_when_printing(self):
        # LOAD_DONE must reject execution while printing to protect active extrusion and nozzle heat
        out_printing = self.render_macro(self.smart_macros, "LOAD_DONE", is_loading=True, printing_state="printing")
        self.assertIn("Cannot execute LOAD_DONE while printing!", out_printing)
        self.assertNotIn("M104 S0", out_printing, "LOAD_DONE must not shut off heater while printing")
        self.assertNotIn("G1 E-2 F1800", out_printing, "LOAD_DONE must not retract filament while printing")

    def test_start_print_cancels_active_loading_state(self):
        # START_PRINT must cleanly cancel interactive loading state to prevent mid-print safety timeout
        out = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare", is_loading=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out)
        self.assertIn("is_loading VALUE=False", out)
        self.assertIn("action:prompt_end", out)

    def test_cancel_print_cancels_active_bed_dryer(self):
        # CANCEL_PRINT must stop active bed dryer to disarm timer and update LCD status
        out = self.render_macro(self.macro_macros, "CANCEL_PRINT", is_drying=True)
        self.assertIn("STOP_DRYER", out, "CANCEL_PRINT must call STOP_DRYER when is_drying is active")

    def test_purge_more_heats_when_below_target_temp_even_if_above_min_extrude(self):
        # When nozzle is below load target temp (e.g. PC at 280C, current 210C), PURGE_MORE must heat to 280C before extruding
        out = self.render_macro(self.smart_macros, "PURGE_MORE", ext_temp=210.0, ext_target=210, load_target=280)
        self.assertIn("M109 S280", out, "Must heat to 280C before extruding high-temp filament")
        self.assertIn("G1 E25 F200", out)

    def test_purge_more_restores_is_loading_and_loading_status(self):
        # PURGE_MORE must restore is_loading=True and loading_status='ready' for consistent state machine recovery
        out = self.render_macro(self.smart_macros, "PURGE_MORE", is_loading=False)
        self.assertIn("is_loading VALUE=True", out)
        self.assertIn("loading_status VALUE=\"'ready'\"", out)

    def test_unload_and_cold_pull_reset_active_loading(self):
        # UNLOAD_FILAMENT and COLD_PULL must cleanly cancel dangling interactive loading state
        out_unload = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", is_loading=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out_unload)
        self.assertIn("is_loading VALUE=False", out_unload)
        self.assertIn("action:prompt_end", out_unload)

        out_cp = self.render_macro(self.smart_macros, "COLD_PULL", is_loading=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out_cp)
        self.assertIn("is_loading VALUE=False", out_cp)
        self.assertIn("action:prompt_end", out_cp)

    def test_dry_filament_polycarbonate_alias(self):
        # DRY_FILAMENT must recognize POLYCARBONATE alias for PC preset (100C for 10h)
        out = self.render_macro(self.smart_macros, "DRY_FILAMENT", {"MATERIAL": "POLYCARBONATE"})
        self.assertIn("M140 S100", out, "POLYCARBONATE must use 100C bed preset")
        self.assertIn("SET_IDLE_TIMEOUT TIMEOUT=37800", out, "POLYCARBONATE must extend idle timeout for 10h")

    def test_resume_resets_loading_state_and_saves_profile(self):
        # If print is resumed while is_loading is True, RESUME must disarm safety timeout,
        # save the loaded profile, reset is_loading=False, and dismiss prompt
        out = self.render_macro(self.macro_macros, "RESUME", is_loading=True, load_mat="PETG", print_temp=240)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out)
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PETG' TEMP=240", out)
        self.assertIn("is_loading VALUE=False", out)
        self.assertIn("loading_status VALUE=\"''\"", out)
        self.assertIn("action:prompt_end", out)

    def test_end_print_resets_loading_state(self):
        # END_PRINT must defensively disarm _LOAD_SAFETY_TIMEOUT and reset is_loading if active
        out = self.render_macro(self.macro_macros, "END_PRINT", is_loading=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=0", out)
        self.assertIn("is_loading VALUE=False", out)
        self.assertIn("action:prompt_end", out)

    def test_purge_more_disables_sensor_before_extrusion(self):
        # PURGE_MORE must disable btt_sfs sensor before commanding G1 E25 F200
        out = self.render_macro(self.smart_macros, "PURGE_MORE")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0", out)
        sensor_idx = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0")
        extrude_idx = out.find("G1 E25 F200")
        self.assertNotEqual(sensor_idx, -1)
        self.assertNotEqual(extrude_idx, -1)
        self.assertLess(sensor_idx, extrude_idx, "Sensor must be disabled BEFORE extrusion move")

    def test_stop_dryer_rejected_when_printing_and_not_drying(self):
        # When print is active and dryer is NOT running, STOP_DRYER must reject and NOT cut bed heater
        out_reject = self.render_macro(self.smart_macros, "STOP_DRYER", printing_state="printing", is_drying=False)
        self.assertIn("Cannot stop bed dryer while print is active", out_reject)
        self.assertNotIn("M140 S0", out_reject, "Must not cut bed heater when printing and not drying")

        # When dryer IS active (e.g. cancelled by START_PRINT), STOP_DRYER must execute
        out_active = self.render_macro(self.smart_macros, "STOP_DRYER", printing_state="printing", is_drying=True)
        self.assertIn("M140 S0", out_active)
        self.assertIn("is_drying VALUE=False", out_active)

    def test_load_preset_convenience_macros_forward_temp_override(self):
        # Convenience load helper macros must forward custom parameter overrides (e.g. TEMP) to LOAD_FILAMENT
        out_pla = self.render_macro(self.smart_macros, "LOAD_PLA", {"TEMP": "225"})
        self.assertIn('LOAD_FILAMENT MATERIAL=PLA TEMP="225"', out_pla)

        out_petcf = self.render_macro(self.smart_macros, "LOAD_PETCF", {"TEMP": "315"})
        self.assertIn('LOAD_FILAMENT MATERIAL=PET-CF TEMP="315"', out_petcf)

if __name__ == "__main__":
    unittest.main(verbosity=2)
