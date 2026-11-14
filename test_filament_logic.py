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
        self.plr_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "plr.cfg"))
        self.delayed_macros = extract_delayed_gcodes(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.menu_items = extract_menu_items(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.printer = MockPrinter()

    def render_macro(self, macro_dict, name, params=None, state="Prepare", printing_state="standby", ext_temp=210.0, ext_target=None, resume_state=None, homed_axes="xyz", z_pos=15.0, is_loading=False, loading_status="", load_mat="PLA", print_temp=210, load_target=210, is_drying=False, dry_mat="", bed_temp=0, rem_time=0, is_recovery=False, recovery_saved_speed=100, recovery_saved_temp=210, recovery_saved_fan=0.0, recovery_z_resume=0.0, recovery_layers=1, record_ext_temp=0, fan0_speed=0.0, fan1_speed=0.0, fan3_speed=0.0, is_paused=False, filament_detected=True, fan_speed=0.0):
        if params is None:
            params = {}
        gcode = macro_dict[name]
        template = self.env.from_string(gcode)
        
        self.printer.print_stats.state = printing_state
        self.printer.pause_resume.is_paused = is_paused or (printing_state == "paused")
        self.printer.extruder.temperature = ext_temp
        self.printer.toolhead.homed_axes = homed_axes
        self.printer.gcode_move.position.z = z_pos
        self.printer._dict_access["filament_motion_sensor btt_sfs"].filament_detected = filament_detected
        self.printer._dict_access["gcode_macro START_PRINT"].state = state
        self.printer._dict_access["gcode_macro START_PRINT"].record_extruder_temp = record_ext_temp
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].is_loading = is_loading
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].loading_status = loading_status
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].target_temp = load_target
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].load_material = load_mat
        self.printer._dict_access["gcode_macro LOAD_FILAMENT"].print_temp = print_temp
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].is_drying = is_drying
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].drying_material = dry_mat
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].target_bed_temp = bed_temp
        self.printer._dict_access["gcode_macro DRY_FILAMENT"].remaining_time = rem_time

        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].is_active = is_recovery
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].saved_speed = recovery_saved_speed
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].saved_temp = recovery_saved_temp
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].saved_fan_speed = recovery_saved_fan
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].z_resume = recovery_z_resume
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = recovery_layers
        self.printer._dict_access["fan_generic fan0"].speed = fan0_speed
        self.printer._dict_access["fan_generic fan1"].speed = fan1_speed
        self.printer._dict_access["fan_generic fan3"].speed = fan3_speed
        if fan0_speed > 0.0 and fan_speed == 0.0:
            fan_speed = fan0_speed
        if hasattr(self.printer, "fan"):
            self.printer.fan.speed = fan_speed
        if "fan" in self.printer._dict_access:
            self.printer._dict_access["fan"].speed = fan_speed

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
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=285", out)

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
        extrude_stage1 = out.find("G1 E30 F300")
        extrude_stage2 = out.find("G1 E20 F250")
        self.assertNotEqual(extrude_stage1, -1, "LOAD_FILAMENT must perform stage 1 extrusion (30mm at F300)")
        self.assertNotEqual(extrude_stage2, -1, "LOAD_FILAMENT must perform stage 2 extrusion (20mm at F250)")
        self.assertGreater(extrude_stage1, sensor_disable_idx, "Extrusion must occur AFTER sensor is disabled")
        self.assertGreater(extrude_stage2, extrude_stage1, "Stage 2 extrusion must follow Stage 1")
        # Step 3: Interactive Prompt, arms safety timeout and displays Moonraker prompts
        self.assertIn("UPDATE_DELAYED_GCODE ID=_LOAD_SAFETY_TIMEOUT DURATION=300", out)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_begin Filament Loading"', out)
        self.assertIn('action:prompt_button Purge More (+25mm)|PURGE_MORE', out)
        self.assertIn('action:prompt_button Done Loading|LOAD_DONE', out)
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_show"', out)
        # Nozzle heater must stay on during confirmation (M104 S0 omitted)
        self.assertNotIn("M104 S0", out)

    def test_load_petcf_preset_temperatures(self):
        # Fiberon PET-CF: Load 285C, Print 285C
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"})
        self.assertIn("M109 S285", out, "PET-CF must heat to 285C for loading")
        self.assertIn("target_temp VALUE=285", out)
        self.assertIn("print_temp VALUE=285", out)
        self.assertIn("load_material VALUE=\"'PET-CF'\"", out)
        
        # When user clicks LOAD_DONE, active profile is recorded with 285C print temp
        done_out = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PET-CF", print_temp=285)
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PET-CF' TEMP=285", done_out)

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
        
        # 5. Dwell 2 seconds
        dwell = out.find("G4 P2000")
        self.assertNotEqual(dwell, -1)
        self.assertGreater(dwell, rapid_retract)
        
        # 6. Smooth retract 90mm (clears Rapido X 79.2mm melt zone + Orbiter 2.5 gears)
        smooth_retract = out.find("G1 E-90 F1200")
        self.assertNotEqual(smooth_retract, -1, "UNLOAD_FILAMENT Step 4 must retract 90mm at F1200 for Rapido X + Orbiter 2.5")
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
        # Fiberon PET-CF loads and prints at 285C.
        # When paused, LOAD_FILAMENT heats to 285C for extrusion and keeps heater active.
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"}, printing_state="paused")
        self.assertIn("M109 S285", out, "PET-CF must load at 285C")
        self.assertNotIn("M104 S0", out, "LOAD_FILAMENT must not shut off heater")

        # When LOAD_DONE is called while paused, it restores nozzle target to print temp (285C)
        done_out = self.render_macro(self.smart_macros, "LOAD_DONE", printing_state="paused", load_mat="PET-CF", print_temp=285)
        self.assertIn("M104 S285", done_out, "LOAD_DONE must set heater target to print temp (285C) when paused")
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
        # Min clamp: 100C -> clamped to 170C (Rapido X min_extrude_temp)
        out_low = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "100"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=170", out_low)

        # Max clamp: 500C -> clamped to 360C (Rapido X max_temp)
        out_high = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"TEMP": "500"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=360", out_high)

    def test_load_and_unload_temperature_clamping(self):
        # LOAD_FILAMENT TEMP=120 -> clamped to 170C (Rapido X min_extrude_temp)
        load_out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"TEMP": "120"})
        self.assertIn("M109 S170", load_out)

        # UNLOAD_FILAMENT TEMP=400 -> clamped to 360C (Rapido X max_temp)
        unload_out = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", {"TEMP": "400"})
        self.assertIn("M109 S360", unload_out)

    def test_cold_pull_temperature_clamping(self):
        # COLD_PULL TEMP=400 PULL_TEMP=30 -> melt clamped to 360C, pull clamped to 50C
        out = self.render_macro(self.smart_macros, "COLD_PULL", {"TEMP": "400", "PULL_TEMP": "30"})
        self.assertIn("M109 S360", out)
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
        active_commands = [line.strip() for line in out.splitlines() if line.strip() and not line.strip().startswith(("#", "//"))]
        self.assertFalse(any("G1 X" in cmd for cmd in active_commands), "No G1 X motion commands permitted when print is active")
        self.assertFalse(any("G28 Z0" in cmd for cmd in active_commands), "No G28 Z0 command permitted when print is active")

    def test_clean_nozzle_rejected_when_paused(self):
        # When print is paused, CLEAN_NOZZLE must refuse to run
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", state="Start", printing_state="paused")
        self.assertIn("CLEAN_NOZZLE cannot be run while print is active or paused", out)
        active_commands = [line.strip() for line in out.splitlines() if line.strip() and not line.strip().startswith(("#", "//"))]
        self.assertFalse(any("G1 X" in cmd for cmd in active_commands), "No G1 X motion commands permitted when paused")
        self.assertFalse(any("G28 Z0" in cmd for cmd in active_commands), "No G28 Z0 command permitted when paused")

    def test_clean_nozzle_allowed_standby_and_prepare(self):
        # On standby or during Prepare phase (before printing begins), CLEAN_NOZZLE runs normally
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", state="Prepare", printing_state="standby")
        self.assertIn("Clean Nozzle Complete", out)
        self.assertIn("G1 X315.0 Y358.0 F9000", out, "Must transit to brush start coordinate")
        active_commands = [line.strip() for line in out.splitlines() if line.strip() and not line.strip().startswith(("#", "//"))]
        self.assertFalse(any("G28 Z0" in cmd for cmd in active_commands), "Legacy bed switch G28 Z0 probe must NOT be present in executed commands")

    def test_clean_nozzle_before_homing_triggers_g28(self):
        # When axes are not homed, CLEAN_NOZZLE executes G28 X Y before moving
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", homed_axes="")
        self.assertIn("G28 X Y", out, "Must home XY when axes are not homed")
        g28_idx = out.find("G28 X Y")
        move_idx = out.find("G1 X315.0 Y358.0 F9000")
        self.assertNotEqual(g28_idx, -1)
        self.assertNotEqual(move_idx, -1)
        self.assertLess(g28_idx, move_idx, "G28 XY homing must execute BEFORE travel to brush")

    def test_clean_nozzle_safe_decoupled_transit(self):
        # Ensure AT_Brush gantry-plane wiping: XY moves to X315 Y358 at safe height and NEVER descends to Z0.3 bed level
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", z_pos=3.0)
        # When Z homed and < 5mm, it lifts to Z5 before XY travel
        z_lift_idx = out.find("G1 Z5 F600")
        xy_transit_idx = out.find("G1 X315.0 Y358.0 F9000")
        self.assertNotEqual(z_lift_idx, -1, "Must lift Z to safe clearance (5mm) before XY travel if below 5mm")
        self.assertNotEqual(xy_transit_idx, -1, "Must transit to brush entrance at X315 Y358")
        self.assertLess(z_lift_idx, xy_transit_idx, "Z clearance lift must precede XY travel")
        active_commands = [line.strip() for line in out.splitlines() if line.strip() and not line.strip().startswith(("#", "//"))]
        self.assertFalse(any("G1 Z0.3" in cmd or "G1 Z0.2" in cmd for cmd in active_commands), "No bed descent permitted for gantry wiper")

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
            ("Fiberon PET-CF @SV08", "PET-CF", 285),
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
        self.assertIn("G1 E25 F300", out, "PURGE_MORE must extrude 25mm at F300")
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
        # Anti-ooze 2.5mm retraction
        self.assertIn("G1 E-2.5 F2400", out, "LOAD_DONE must perform 2.5mm anti-ooze retraction at F2400")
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
        # When nozzle is cold (< min_extrude_temp 170C), PURGE_MORE reheats to target temp before extruding
        out_cold = self.render_macro(self.smart_macros, "PURGE_MORE", ext_temp=25.0, ext_target=0)
        self.assertIn("M109 S210", out_cold, "Must heat nozzle to target temp before purging if cold")
        self.assertIn("G1 E25 F300", out_cold)

    def test_load_done_skips_retraction_when_cold(self):
        # If nozzle is cold, LOAD_DONE must NOT emit G1 E-2.5 F2400 to prevent Klipper extrude below min temp crash
        out_cold = self.render_macro(self.smart_macros, "LOAD_DONE", load_mat="PLA", print_temp=210, ext_temp=25.0, is_loading=True)
        self.assertNotIn("G1 E-2.5 F2400", out_cold, "Must skip anti-ooze retraction if nozzle is cold")
        self.assertNotIn("G1 E-2 F1800", out_cold)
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
        self.assertNotIn("G1 E-2.5 F2400", out_printing, "LOAD_DONE must not retract filament while printing")
        self.assertNotIn("G1 E-2 F1800", out_printing)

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
        self.assertIn("G1 E25 F300", out)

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
        # PURGE_MORE must disable btt_sfs sensor before commanding G1 E25 F300
        out = self.render_macro(self.smart_macros, "PURGE_MORE")
        self.assertIn("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0", out)
        sensor_idx = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0")
        extrude_idx = out.find("G1 E25 F300")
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

    # -------------------------------------------------------------
    # Recovery Layer System (RESUME_FIRST_LAYER) Unit Tests
    # -------------------------------------------------------------
    def test_resume_first_layer_default_parameters(self):
        # Default invocation: 40% speed, +10C temp boost (210 -> 220C), M107 fan shutoff, arms watchdog, calls RESUME
        out = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {}, ext_temp=210.0, ext_target=210, z_pos=15.0)
        self.assertIn("M220 S40", out, "RESUME_FIRST_LAYER must apply default 40% speed override")
        self.assertIn("M107", out, "RESUME_FIRST_LAYER must shut off part cooling fans")
        self.assertIn("M104 S220", out, "RESUME_FIRST_LAYER must elevate temp by +10C over 210C setpoint")
        self.assertIn("is_active VALUE=True", out)
        self.assertIn("saved_temp VALUE=210", out)
        self.assertIn("saved_speed VALUE=100", out)
        self.assertIn("z_resume VALUE=15.0", out)
        self.assertIn("remaining_layers VALUE=1", out)
        self.assertIn("action:prompt_end", out, "RESUME_FIRST_LAYER must dismiss interactive action prompt")
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=1", out)
        self.assertIn("RESUME", out, "RESUME_FIRST_LAYER must call RESUME to resume the print")

    def test_resume_first_layer_speed_override(self):
        # Explicit SPEED override parameter
        out_30 = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"SPEED": "30"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M220 S30", out_30)

        out_60 = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"SPEED": "60"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M220 S60", out_60)

    def test_resume_first_layer_speed_clamping(self):
        # Speed outside [10%, 200%] must be clamped
        out_low = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"SPEED": "5"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M220 S10", out_low)

        out_high = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"SPEED": "300"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M220 S200", out_high)

    def test_resume_first_layer_temp_boost(self):
        # Custom TEMP_BOOST parameter
        out_boost = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"TEMP_BOOST": "15"}, ext_temp=240.0, ext_target=240)
        self.assertIn("M104 S255", out_boost, "240C + 15C boost must set nozzle to 255C")

    def test_resume_first_layer_explicit_temp(self):
        # Explicit TEMP overrides TEMP_BOOST
        out_temp = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"TEMP": "250", "TEMP_BOOST": "20"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M104 S250", out_temp, "Explicit TEMP=250 must override boost")

    def test_resume_first_layer_slicer_init_temp(self):
        # Uses slicer initial layer temp saved from START_PRINT if greater than current setpoint
        out = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {}, ext_temp=220.0, ext_target=220, record_ext_temp=235)
        self.assertIn("M104 S235", out, "Should use saved slicer initial temp 235C")

    def test_resume_first_layer_temperature_clamping(self):
        # Safe bounds clamping [170C, 360C] for Rapido X
        out_high = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"TEMP": "400"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M104 S360", out_high, "Must clamp to max_temp 360C")

        out_low = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"TEMP": "100"}, ext_temp=210.0, ext_target=210)
        self.assertIn("M104 S170", out_low, "Must clamp to min_extrude_temp 170C")

    def test_resume_first_layer_layers_parameter(self):
        # LAYERS parameter sets remaining_layers
        out = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {"LAYERS": "2"}, ext_temp=210.0, ext_target=210)
        self.assertIn("remaining_layers VALUE=2", out)

    def test_m106_intercepted_during_recovery(self):
        # During recovery layer, M106 must intercept part cooling fan commands without turning on fan0/fan1
        out = self.render_macro(self.macro_macros, "M106", {"S": "255"}, is_recovery=True)
        self.assertIn("saved_fan_speed VALUE=1.0", out)
        self.assertIn("M106 intercepted", out)
        self.assertNotIn("SET_FAN_SPEED FAN='fan0'", out)
        self.assertNotIn("SET_FAN_SPEED FAN='fan1'", out)

        # But exhaust fan (P3) is NOT part cooling and should still be controlled
        out_p3 = self.render_macro(self.macro_macros, "M106", {"P": "3", "S": "128"}, is_recovery=True)
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.5019607843137255", out_p3)

    def test_m106_normal_when_not_recovery(self):
        # When recovery is NOT active, M106 normally powers part cooling fans
        out = self.render_macro(self.macro_macros, "M106", {"S": "255"}, is_recovery=False)
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=1.0", out)
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=1.0", out)

    def test_m107_during_recovery(self):
        # M107 during recovery layer resets saved_fan_speed to 0 and keeps cooling fans off
        out = self.render_macro(self.macro_macros, "M107", {}, is_recovery=True)
        self.assertIn("saved_fan_speed VALUE=0.0", out)
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0", out)
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0", out)

    def test_recovery_watchdog_same_layer_continues(self):
        # Watchdog: toolhead has NOT advanced to next layer (z_pos <= z_resume + 0.05) -> timer reschedules
        out = self.render_macro(
            self.delayed_macros,
            "_RECOVERY_LAYER_WATCHDOG",
            is_recovery=True,
            printing_state="printing",
            z_pos=15.0,
            recovery_z_resume=15.0,
            recovery_layers=1
        )
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=1", out)
        self.assertNotIn("M220 S100", out)

    def test_recovery_watchdog_advances_layer_restores_all(self):
        # Watchdog: toolhead advances (z_pos > z_resume + 0.05) -> restores speed, temp, fan, disarms watchdog
        out = self.render_macro(
            self.delayed_macros,
            "_RECOVERY_LAYER_WATCHDOG",
            is_recovery=True,
            printing_state="printing",
            z_pos=15.1,
            recovery_z_resume=15.0,
            recovery_saved_speed=100,
            recovery_saved_temp=210,
            recovery_saved_fan=0.8,
            recovery_layers=1
        )
        self.assertIn("M220 S100", out, "Must restore standard print speed 100%")
        self.assertIn("M104 S210", out, "Must restore saved nozzle temperature 210C")
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.8", out, "Must restore saved cooling fan speed")
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0.8", out, "Must restore saved cooling fan speed")
        self.assertIn("is_active VALUE=False", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("Recovery complete", out)

    def test_recovery_watchdog_multi_layer_decrement(self):
        # Watchdog with remaining_layers=2: decrements to 1, updates z_resume, does not restore M220 S100 yet
        out = self.render_macro(
            self.delayed_macros,
            "_RECOVERY_LAYER_WATCHDOG",
            is_recovery=True,
            printing_state="printing",
            z_pos=15.1,
            recovery_z_resume=15.0,
            recovery_layers=2
        )
        self.assertIn("remaining_layers VALUE=1", out)
        self.assertIn("z_resume VALUE=15.1", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=1", out)
        self.assertNotIn("M220 S100", out)

    def test_cancel_print_and_end_print_clean_recovery(self):
        # CANCEL_PRINT and END_PRINT cleanly disarm recovery layer timer and reset is_active flag
        out_cancel = self.render_macro(self.macro_macros, "CANCEL_PRINT", is_recovery=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_cancel)
        self.assertIn("is_active VALUE=False", out_cancel)

        out_end = self.render_macro(self.macro_macros, "END_PRINT", is_recovery=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_end)
        self.assertIn("is_active VALUE=False", out_end)

    def test_start_print_cleans_recovery(self):
        # START_PRINT disarms recovery watchdog and resets is_active if dangling
        out_start = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare", is_recovery=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_start)
        self.assertIn("is_active VALUE=False", out_start)

    def test_pause_records_z_resume_and_shows_prompt(self):
        # PAUSE records z_resume before lifting Z and renders interactive action prompt
        out = self.render_macro(self.macro_macros, "PAUSE", z_pos=12.4, fan0_speed=0.65)
        self.assertIn("z_resume VALUE=12.4", out)
        self.assertIn("saved_fan_speed VALUE=0.65", out)
        self.assertIn('action:prompt_begin Print Paused', out)
        self.assertIn('action:prompt_button Resume (1st Layer Properties)|RESUME_FIRST_LAYER|primary', out)
        self.assertIn('action:prompt_button Standard Resume|RESUME|secondary', out)
        self.assertIn('action:prompt_show', out)

    def test_resume_macro_dismisses_prompt_and_disarms_recovery(self):
        # RESUME dismisses action prompts and disarms watchdog if resuming normally
        out = self.render_macro(self.macro_macros, "RESUME", is_recovery=False)
        self.assertIn("action:prompt_end", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)

    def test_lcd_menu_resume_items(self):
        # Physical 12864 LCD menu has Resume (1st Layer) and Resume (Normal)
        self.assertIn("__main __filament __resume_first_layer", self.menu_items)
        self.assertIn("__main __filament __resume_normal", self.menu_items)

        item_rfl = self.menu_items["__main __filament __resume_first_layer"]
        item_norm = self.menu_items["__main __filament __resume_normal"]

        self.assertEqual(item_rfl["type"], "command")
        self.assertEqual(item_norm["type"], "command")
        self.assertEqual(item_rfl["name"], "Resume (1st Layer)")
        self.assertEqual(item_norm["name"], "Resume (Normal)")
        self.assertIn("RESUME_FIRST_LAYER", item_rfl["gcode"])
        self.assertIn("RESUME", item_norm["gcode"])

    def test_resume_macro_resets_recovery_state_when_resumed_normally(self):
        # When user clicks Standard Resume (RESUME with no params) after recovery pause:
        # Must disarm watchdog, reset is_active, restore M220 S100, restore saved_temp, and restore saved fans
        out = self.render_macro(
            self.macro_macros,
            "RESUME",
            is_recovery=True,
            recovery_saved_temp=245,
            recovery_saved_fan=0.75,
            ext_target=245,
            ext_temp=245
        )
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("is_active VALUE=False", out)
        self.assertIn("M220 S100", out, "Normal RESUME must restore speed to 100%")
        self.assertIn("M104 S245", out, "Normal RESUME must restore saved normal print temp")
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.75", out, "Normal RESUME must restore fan0")
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0.75", out, "Normal RESUME must restore fan1")

    def test_resume_first_layer_cold_nozzle_uses_saved_temp(self):
        # If nozzle heater was shut off during pause (ext_target=0), RESUME_FIRST_LAYER
        # must retrieve saved_temp (245C) rather than falling back to default 210C!
        out = self.render_macro(
            self.smart_macros,
            "RESUME_FIRST_LAYER",
            {},
            ext_target=0,
            ext_temp=25.0,
            recovery_saved_temp=245
        )
        self.assertIn("M104 S255", out, "Must elevate +10C over saved_temp (245 -> 255C)")
        self.assertIn("saved_temp VALUE=245", out, "Must preserve true print temp in saved_temp")
        self.assertIn("RESUME RECOVERY=1", out, "Must pass RECOVERY=1 to RESUME")

    def test_pause_records_saved_temp(self):
        # PAUSE records the active print temperature into saved_temp
        out = self.render_macro(self.macro_macros, "PAUSE", ext_target=250.0, is_recovery=False)
        self.assertIn("saved_temp VALUE=250", out)

    def test_pause_during_active_recovery_resets_and_restores(self):
        # If print is paused AGAIN while recovery layer is active:
        # PAUSE must disarm watchdog, set is_active=False, restore M220 S100, and restore normal nozzle temp
        # Crucially: it must NOT clobber normal temp with elevated target, and must NOT clobber saved_fan_speed
        out = self.render_macro(self.macro_macros, "PAUSE", is_recovery=True, recovery_saved_temp=240, ext_target=250)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("is_active VALUE=False", out)
        self.assertIn("M220 S100", out)
        self.assertIn("M104 S240", out)
        self.assertNotIn("M104 S250", out, "Must not clobber restored normal temperature with elevated recovery target")
        self.assertNotIn("saved_fan_speed VALUE=0.0", out, "Must not overwrite saved fan speed with 0.0 when paused during recovery")

    def test_reset_recovery_layer_macro_emits_m220_s100(self):
        # _RESET_RECOVERY_LAYER must emit M220 S100 to restore feedrate factor
        out = self.render_macro(self.smart_macros, "_RESET_RECOVERY_LAYER")
        self.assertIn("M220 S100", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("is_active VALUE=False", out)

    def test_reset_recovery_layer_restores_temp_and_fan_when_active(self):
        # If _RESET_RECOVERY_LAYER is invoked while recovery is active, it must restore normal temp and saved fan speed
        out = self.render_macro(self.smart_macros, "_RESET_RECOVERY_LAYER", is_recovery=True, recovery_saved_temp=245, recovery_saved_fan=0.65)
        self.assertIn("M104 S245", out, "Must restore normal saved_temp before reset")
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.65", out, "Must restore saved fan0 speed")
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0.65", out, "Must restore saved fan1 speed")
        self.assertIn("M220 S100", out)
        self.assertIn("is_active VALUE=False", out)

    def test_cancel_and_start_print_restore_m220_s100(self):
        # CANCEL_PRINT and START_PRINT must emit M220 S100 if recovery was active
        out_cancel = self.render_macro(self.macro_macros, "CANCEL_PRINT", is_recovery=True)
        self.assertIn("M220 S100", out_cancel)

        out_start = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare", is_recovery=True)
        self.assertIn("M220 S100", out_start)

    def test_start_print_unconditionally_resets_m220(self):
        # START_PRINT must unconditionally emit M220 S100 so new jobs never inherit a throttled feedrate
        out_start = self.render_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"}, state="Prepare", is_recovery=False)
        self.assertIn("M220 S100", out_start, "START_PRINT must always ensure M220 S100")

    def test_resume_missing_filament_aborts_active_recovery(self):
        # If filament is missing on resume, RESUME must disarm watchdog, set is_active=False, and restore M220 S100
        out = self.render_macro(self.macro_macros, "RESUME", is_recovery=True, recovery_saved_temp=240, recovery_saved_fan=0.8, filament_detected=False)
        self.assertIn("Please Insert filament in Sensor!", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("is_active VALUE=False", out)
        self.assertIn("M220 S100", out)
        self.assertIn("M104 S240", out, "Must restore pre-pause nozzle temperature while waiting for filament")
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.8", out, "Must restore fan speed while waiting for filament")
        self.assertIn("_SHOW_RESUME_PROMPT", out)

    def test_resume_standard_after_heater_timeout_uses_saved_temp(self):
        # When printer is resumed normally after nozzle timed out to 0C, RESUME must recall saved_temp
        out = self.render_macro(self.macro_macros, "RESUME", ext_temp=50.0, ext_target=0.0, recovery_saved_temp=255, is_recovery=False)
        self.assertIn("M104 S255", out, "Must heat to saved_temp (255C) instead of falling back to default 210C")
        self.assertIn("M109 S255", out, "Must wait for 255C")

    def test_resume_standard_after_heater_timeout_uses_slicer_init_temp(self):
        # If saved_temp was 0, RESUME must fall back to slicer record_extruder_temp
        out = self.render_macro(self.macro_macros, "RESUME", ext_temp=50.0, ext_target=0.0, recovery_saved_temp=0, record_ext_temp=245, is_recovery=False)
        self.assertIn("M104 S245", out, "Must heat to slicer init temp (245C)")
        self.assertIn("M109 S245", out, "Must wait for 245C")

    def test_print_end_plr_cleans_recovery_and_resets_m220(self):
        # PRINT_END in plr.cfg must cleanly disarm watchdog, reset is_active, and restore M220 S100
        out = self.render_macro(self.plr_macros, "PRINT_END", is_recovery=True)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=RESUME_FIRST_LAYER VARIABLE=is_active VALUE=False", out)
        self.assertIn("M220 S100", out)

    def test_recovery_spiralized_vase_mode_continuous_z(self):
        # Simulate continuous Z climb during vase mode with LAYERS=3
        wd = self.delayed_macros["_RECOVERY_LAYER_WATCHDOG"]
        tpl = self.env.from_string(wd)

        # Step 1: Initial position Z=15.00, move to Z=15.02 (same perimeter, <= 15.05)
        self.printer.print_stats.state = "printing"
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].is_active = True
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = 3
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].z_resume = 15.00
        self.printer.gcode_move.position.z = 15.02
        ctx1 = {
            "printer": self.printer,
            "action_respond_info": lambda msg: f"// {msg}",
        }
        out1 = tpl.render(ctx1)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=1", out1)
        self.assertNotIn("remaining_layers", out1)

        # Step 2: Z advances to 15.06 (> 15.05 threshold) -> decrements to 2 remaining layers, updates z_resume to 15.06
        self.printer.gcode_move.position.z = 15.06
        out2 = tpl.render(ctx1)
        self.assertIn("remaining_layers VALUE=2", out2)
        self.assertIn("z_resume VALUE=15.06", out2)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=1", out2)

        # Step 3: Advance state to 2 remaining layers, z_resume=15.06, toolhead at 15.12 (> 15.11 threshold)
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = 2
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].z_resume = 15.06
        self.printer.gcode_move.position.z = 15.12
        out3 = tpl.render(ctx1)
        self.assertIn("remaining_layers VALUE=1", out3)
        self.assertIn("z_resume VALUE=15.12", out3)

        # Step 4: Advance state to 1 remaining layer, z_resume=15.12, toolhead at 15.18 (> 15.17 threshold)
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].remaining_layers = 1
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].z_resume = 15.12
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].saved_temp = 240
        self.printer._dict_access["gcode_macro RESUME_FIRST_LAYER"].saved_fan_speed = 0.5
        self.printer.gcode_move.position.z = 15.18
        out4 = tpl.render(ctx1)
        self.assertIn("M220 S100", out4)
        self.assertIn("M104 S240", out4)
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.5", out4)
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0.5", out4)
        self.assertIn("is_active VALUE=False", out4)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out4)

    def test_m106_speed_clamping(self):
        # M106 with S > 255 must clamp speed to 1.0
        out_high = self.render_macro(self.macro_macros, "M106", {"S": "300"}, is_recovery=False)
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=1.0", out_high)
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=1.0", out_high)

    def test_resume_first_layer_m107_does_not_clobber_saved_fan(self):
        # In RESUME_FIRST_LAYER, M107 must execute BEFORE setting is_active=True and saved_fan_speed
        # so sequential execution preserves the true pre-pause cooling fan speed
        out = self.render_macro(self.smart_macros, "RESUME_FIRST_LAYER", {}, ext_temp=240, ext_target=240, fan0_speed=0.8)
        m107_pos = out.find("M107")
        active_pos = out.find("is_active VALUE=True")
        saved_fan_pos = out.find("saved_fan_speed VALUE=0.8")
        self.assertNotEqual(m107_pos, -1, "M107 must be in RESUME_FIRST_LAYER")
        self.assertNotEqual(active_pos, -1, "is_active VALUE=True must be in RESUME_FIRST_LAYER")
        self.assertNotEqual(saved_fan_pos, -1, "saved_fan_speed VALUE=0.8 must be in RESUME_FIRST_LAYER")
        self.assertLess(m107_pos, active_pos, "M107 must precede is_active=True to prevent clobbering saved_fan_speed")
        self.assertLess(m107_pos, saved_fan_pos, "M107 must precede saved_fan_speed assignment")

    def test_resume_standard_after_pause_during_recovery_restores_fan_and_temp(self):
        # When print is paused during active recovery, PAUSE sets is_active=False.
        # A subsequent Standard Resume (RESUME with is_recovery=False) MUST unconditionally
        # restore M220 S100, M104 S{saved_temp}, and SET_FAN_SPEED to saved_fan_speed!
        out = self.render_macro(
            self.macro_macros,
            "RESUME",
            is_recovery=False,
            recovery_saved_temp=245,
            recovery_saved_fan=0.75,
            ext_target=245,
            ext_temp=245
        )
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out)
        self.assertIn("is_active VALUE=False", out)
        self.assertIn("M220 S100", out, "Standard RESUME must restore speed to 100%")
        self.assertIn("M104 S245", out, "Standard RESUME must restore saved normal print temp")
        self.assertIn("SET_FAN_SPEED FAN=fan0 SPEED=0.75", out, "Standard RESUME must restore fan0")
        self.assertIn("SET_FAN_SPEED FAN=fan1 SPEED=0.75", out, "Standard RESUME must restore fan1")

    def test_cancel_and_end_print_unconditionally_clean_recovery(self):
        # CANCEL_PRINT and END_PRINT must unconditionally disarm watchdog and reset is_active
        # even when rendered with is_recovery=False (e.g. after mid-recovery pause)
        out_cancel = self.render_macro(self.macro_macros, "CANCEL_PRINT", is_recovery=False)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_cancel)
        self.assertIn("is_active VALUE=False", out_cancel)
        self.assertIn("M220 S100", out_cancel)

        out_end = self.render_macro(self.macro_macros, "END_PRINT", is_recovery=False)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_end)
        self.assertIn("is_active VALUE=False", out_end)
        self.assertIn("M220 S100", out_end)

        out_plr = self.render_macro(self.plr_macros, "PRINT_END", is_recovery=False)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_RECOVERY_LAYER_WATCHDOG DURATION=0", out_plr)
        self.assertIn("is_active VALUE=False", out_plr)
        self.assertIn("M220 S100", out_plr)

    # -------------------------------------------------------------
    # 26. Armored Turtle AT_Brush, Native Fan & Rapido X Unit Tests
    # -------------------------------------------------------------
    def test_clean_nozzle_touch_prep_mode(self):
        # MODE=touch_prep heats to scrub temp, turns on fan M106 S255, cools to 150C, scrubs, and leaves heater at 150C (no M104 S0)
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", {"MODE": "touch_prep", "TEMP": "260"})
        self.assertIn("M109 S200", out, "Must heat to dynamic scrub temp (200C)")
        self.assertIn("M106 S255", out, "Must turn on part cooling fan to accelerate cooling to 150C")
        self.assertIn("M104 S150", out, "Must set nozzle target to touch_max_temp (150C)")
        self.assertIn("TEMPERATURE_WAIT SENSOR=extruder MAXIMUM=150", out, "Must block until nozzle drops to <=150C")
        self.assertIn("M107", out, "Must turn off cooling fan after touch prep")
        self.assertIn("M117 Touch Prep Complete", out)
        self.assertNotIn("M104 S0", out, "Touch prep must NOT turn off nozzle heater so it stays ready at <=150C")

    def test_clean_nozzle_wipe_only_mode(self):
        # MODE=wipe_only performs multi-axis wipes at print temp without changing heater targets
        out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", {"MODE": "wipe_only"})
        self.assertIn("M117 Wiping nozzle...", out)
        self.assertIn("G1 X348.0", out, "Must scrub across silicone pad")
        self.assertIn("G1 X315.0", out)
        self.assertIn("M117 Wipe complete", out)
        self.assertNotIn("TEMPERATURE_WAIT", out, "Wipe only mode must not wait for temperature changes")
        self.assertNotIn("M109", out, "Wipe only mode must not command M109 heating")
        self.assertNotIn("M104 S0", out, "Wipe only mode must not shut off heater")

    def test_clean_nozzle_clamped_x_end(self):
        # Toolhead X position must be clamped to 348.0mm even if brush_x_end config is set higher (355mm)
        brush_vars = self.printer._dict_access.get("gcode_macro _BRUSH_VARS")
        if brush_vars:
            orig_end = brush_vars.brush_x_end
            brush_vars.brush_x_end = 355.0
            try:
                out = self.render_macro(self.macro_macros, "CLEAN_NOZZLE", {"MODE": "wipe_only"})
                self.assertIn("G1 X348.0", out, "X travel must be clamped to 348.0mm")
                self.assertNotIn("G1 X355", out, "X travel must never exceed 348.0mm")
            finally:
                brush_vars.brush_x_end = orig_end

    def test_afc_brush_alias(self):
        # AFC_BRUSH must invoke CLEAN_NOZZLE with FORCE=1 and forward parameters
        out = self.render_macro(self.macro_macros, "AFC_BRUSH", {"MODE": "wipe_only"})
        self.assertIn("CLEAN_NOZZLE MODE=wipe_only FORCE=1", out)

    def test_calibrate_brush_pos_interactive(self):
        # CALIBRATE_BRUSH_POS provides interactive positioning moves and dialog dismissal
        out_start = self.render_macro(self.macro_macros, "CALIBRATE_BRUSH_POS", {"MOVE": "START"})
        self.assertIn("G1 X315.0 Y358.0 F6000", out_start)

        out_end = self.render_macro(self.macro_macros, "CALIBRATE_BRUSH_POS", {"MOVE": "END"})
        self.assertIn("G1 X348.0 Y358.0 F6000", out_end)

        out_close = self.render_macro(self.macro_macros, "CALIBRATE_BRUSH_POS", {"CLOSE": "1"})
        self.assertIn('RESPOND TYPE=command MSG="action:prompt_end"', out_close)

    def test_native_fan_speed_capture_and_restore(self):
        # PAUSE captures printer.fan.speed; RESUME restores it using M106_BASE
        out_pause = self.render_macro(self.macro_macros, "PAUSE", fan0_speed=0.6, fan_speed=0.6)
        self.assertIn("saved_fan_speed VALUE=0.6", out_pause, "PAUSE must capture active fan speed")

        out_resume = self.render_macro(
            self.macro_macros,
            "RESUME",
            is_recovery=False,
            recovery_saved_temp=240,
            recovery_saved_fan=0.6,
            ext_target=240,
            ext_temp=240
        )
        self.assertIn("M106_BASE S153", out_resume, "RESUME must restore captured fan speed via M106_BASE (0.6 * 255 = 153)")

    def test_thermal_bounds_rapido_x(self):
        # Rapido X PT1000 allows temperatures up to 360C and clamps above 360C
        out_valid = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "PET-CF", "TEMP": "360"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=360", out_valid)

        out_clamped = self.render_macro(self.smart_macros, "SET_FILAMENT_PROFILE", {"MATERIAL": "PET-CF", "TEMP": "375"})
        self.assertIn("SAVE_VARIABLE VARIABLE=active_filament_temp VALUE=360", out_clamped, "Must clamp to 360C max temp")

        out_load = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF", "TEMP": "375"})
        self.assertIn("M109 S360", out_load, "LOAD_FILAMENT must clamp requested temp to 360C")

        out_unload = self.render_macro(self.smart_macros, "UNLOAD_FILAMENT", {"TEMP": "375"})
        self.assertIn("M109 S360", out_unload, "UNLOAD_FILAMENT must clamp requested temp to 360C")

# =====================================================================
# 27. Sovol SV08 Max Chamber Heater & Carbon Filtration Unit Tests
# =====================================================================

class TestChamberHeaterLogic(unittest.TestCase):
    """
    Exhaustive verification of Sovol SV08 Max Chamber Heater, Carbon Filtration,
    15A staged heating interlocks, active venting, and print lifecycle automation.
    """
    def setUp(self):
        self.env = create_klipper_jinja_env()
        self.chamber_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "chamber_heater.cfg"))
        self.macro_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "Macro.cfg"))
        self.chamber_delayed = extract_delayed_gcodes(os.path.join(CONFIG_DIR, "chamber_heater.cfg"))
        self.printer = MockPrinter()
        
        # Ensure chamber hardware objects are registered on MockPrinter
        self.printer.chamber = type("ChamberHeater", (), {"temperature": 25.0, "target": 0.0})()
        self.printer.chamber_filter = type("Fan", (), {"speed": 0.0})()
        self.printer.chamber_core = type("ChamberCoreSensor", (), {"temperature": 30.0})()
        self.printer._dict_access["heater_generic chamber"] = self.printer.chamber
        self.printer._dict_access["fan_generic chamber_filter"] = self.printer.chamber_filter
        self.printer._dict_access["temperature_sensor chamber_core"] = self.printer.chamber_core
        self.printer._dict_access["gcode_macro _CHAMBER_VARS"] = type("ChamberVars", (), {
            "target_temp": 0.0,
            "fan_speed": 1.0,
            "is_scrubbing": False,
            "scrub_duration": 600
        })()

    def render_chamber_macro(self, macro_dict, name, params=None, chamber_target=0.0, chamber_temp=25.0,
                             chamber_filter_speed=0.0, bed_target=None, bed_temp=None, filament_type=None,
                             state="Prepare", printing_state="standby"):
        if params is None:
            params = {}
        template = self.env.from_string(macro_dict[name])
        self.printer.chamber.target = float(chamber_target)
        self.printer.chamber.temperature = float(chamber_temp)
        self.printer.chamber_filter.speed = float(chamber_filter_speed)
        self.printer._dict_access["gcode_macro _CHAMBER_VARS"].target_temp = float(chamber_target)
        self.printer._dict_access["gcode_macro _CHAMBER_VARS"].fan_speed = float(chamber_filter_speed)
        self.printer.print_stats.state = printing_state
        if bed_target is not None:
            self.printer.heater_bed.target = float(bed_target)
        if bed_temp is not None:
            self.printer.heater_bed.temperature = float(bed_temp)
        if filament_type is not None:
            self.printer.save_variables.variables["active_filament_type"] = str(filament_type)
        context = {
            "printer": self.printer,
            "params": params,
            "state": state,
            "action_respond_info": lambda msg: f"// RESPOND: {msg}",
            "action_emergency_stop": lambda msg: f"!! STOP: {msg}",
            "rawparams": " ".join(f"{k}={v}" for k, v in params.items())
        }
        return template.render(context)

    # -------------------------------------------------------------
    # 1. SET_CHAMBER & Parameter Clamping Tests
    # -------------------------------------------------------------
    def test_set_chamber_normal_and_params(self):
        out = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "55", "FAN_SPEED": "0.8"})
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=55.0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0.8", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=55.0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=fan_speed VALUE=0.8", out)

    def test_set_chamber_upper_clamp_70c(self):
        # Target above 70C must be strictly clamped to 70.0C max safe operating limit
        out = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "85"})
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=70.0", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=70.0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=1.0", out)

    def test_set_chamber_negative_clamp_0c(self):
        # Negative target must be clamped to 0.0C and shut off heating element
        out = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "-15"})
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)

    def test_set_chamber_min_fan_speed_floor_20_percent(self):
        # Fan speed < 0.20 when heating must be clamped up to 0.20 to guarantee PTC airflow
        out = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "45", "FAN_SPEED": "0.05"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0.2", out, "Fan must be clamped to minimum 0.20 floor")
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=fan_speed VALUE=0.2", out)

    def test_set_chamber_zero_with_stop_fan(self):
        # TARGET=0 without STOP_FAN=1 leaves fan running for convective cooling
        out_no_stop = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "0"})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out_no_stop)
        self.assertNotIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out_no_stop)

        # TARGET=0 with STOP_FAN=1 shuts down circulation fan
        out_stop = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "0", "STOP_FAN": "1"})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out_stop)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out_stop)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=fan_speed VALUE=0.0", out_stop)

        # TARGET=0 with FAN=0 or SPEED=0 alias shuts down circulation fan
        out_fan_zero = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "0", "FAN": "0"})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out_fan_zero)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out_fan_zero)

        out_speed_zero = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "0", "SPEED": "0"})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out_speed_zero)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out_speed_zero)

        # TARGET=0 with FAN_SPEED=0 also shuts down circulation fan
        out_fan_zero = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER", {"TARGET": "0", "FAN_SPEED": "0"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out_fan_zero)

    def test_set_chamber_temperature_alias(self):
        # Backward-compatible alias forwards parameters directly to SET_CHAMBER
        out = self.render_chamber_macro(self.chamber_macros, "SET_CHAMBER_TEMPERATURE", {"TARGET": "60"})
        self.assertIn("SET_CHAMBER", out)
        self.assertIn("TARGET=60", out)

    # -------------------------------------------------------------
    # 2. M141 & M191 Slicer Command Tests
    # -------------------------------------------------------------
    def test_m141_setpoint_forwarding(self):
        out_s = self.render_chamber_macro(self.chamber_macros, "M141", {"S": "55"})
        self.assertIn("SET_CHAMBER TARGET=55.0", out_s)

        out_p = self.render_chamber_macro(self.chamber_macros, "M141", {"P": "40"})
        self.assertIn("SET_CHAMBER TARGET=40.0", out_p)

        out_default = self.render_chamber_macro(self.chamber_macros, "M141", {})
        self.assertIn("SET_CHAMBER TARGET=0.0", out_default)

    def test_m191_wait_loop_invocation(self):
        out = self.render_chamber_macro(self.chamber_macros, "M191", {"S": "50"})
        self.assertIn("SET_CHAMBER TARGET=50.0", out)
        self.assertIn('TEMPERATURE_WAIT SENSOR="heater_generic chamber" MINIMUM=48.5 MAXIMUM=55.0', out)

    def test_m191_zero_setpoint_no_wait(self):
        out = self.render_chamber_macro(self.chamber_macros, "M191", {"S": "0"})
        self.assertIn("SET_CHAMBER TARGET=0.0", out)
        self.assertNotIn("TEMPERATURE_WAIT", out, "M191 S0 must not wait")

    def test_m191_clamped_bounds_wait(self):
        out = self.render_chamber_macro(self.chamber_macros, "M191", {"S": "85"})
        self.assertIn("SET_CHAMBER TARGET=70.0", out)
        self.assertIn('TEMPERATURE_WAIT SENSOR="heater_generic chamber" MINIMUM=68.5 MAXIMUM=75.0', out)

    # -------------------------------------------------------------
    # 3. SCRUB_CHAMBER & Delayed Gcode Timer Tests
    # -------------------------------------------------------------
    def test_scrub_chamber_default_scheduling(self):
        out = self.render_chamber_macro(self.chamber_macros, "SCRUB_CHAMBER", {})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=1.0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=is_scrubbing VALUE=True", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=scrub_duration VALUE=600", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=600", out)

    def test_scrub_chamber_custom_params_and_clamping(self):
        out = self.render_chamber_macro(self.chamber_macros, "SCRUB_CHAMBER", {"DURATION": "15", "SPEED": "0.7"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0.7", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=900", out)

        out_min = self.render_chamber_macro(self.chamber_macros, "SCRUB_CHAMBER", {"DURATION": "0", "SPEED": "1.5"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=1.0", out_min)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=60", out_min, "Minimum duration is 1 minute")

    def test_scrub_chamber_timer_delayed_gcode(self):
        out = self.render_chamber_macro(self.chamber_delayed, "_SCRUB_CHAMBER_TIMER", {})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=fan_speed VALUE=0.0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=is_scrubbing VALUE=False", out)
        self.assertIn("BEEP COUNT=2 DUR=150", out)

    # -------------------------------------------------------------
    # 4. START_CHAMBER_FILTER & STOP_CHAMBER_FILTER Tests
    # -------------------------------------------------------------
    def test_start_chamber_filter_speed_and_clamping(self):
        out_def = self.render_chamber_macro(self.chamber_macros, "START_CHAMBER_FILTER", {})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=1.0", out_def)

        out_custom = self.render_chamber_macro(self.chamber_macros, "START_CHAMBER_FILTER", {"SPEED": "0.65"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0.65", out_custom)

        out_clamped = self.render_chamber_macro(self.chamber_macros, "START_CHAMBER_FILTER", {"SPEED": "1.4"})
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=1.0", out_clamped)

    def test_stop_chamber_filter_interlock_shuts_off_active_heater(self):
        # Stopping filter fan when chamber heater is active MUST shut off heater to protect PTC module
        out = self.render_chamber_macro(self.chamber_macros, "STOP_CHAMBER_FILTER", {}, chamber_target=50.0)
        self.assertIn("Warning: Chamber heater is active", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0", out)

    def test_stop_chamber_filter_heater_already_off(self):
        out = self.render_chamber_macro(self.chamber_macros, "STOP_CHAMBER_FILTER", {}, chamber_target=0.0)
        self.assertNotIn("Warning: Chamber heater is active", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out)

    # -------------------------------------------------------------
    # 5. END_PRINT Automated VOC Scrubbing Tests
    # -------------------------------------------------------------
    def test_end_print_voc_scrub_engineering_materials(self):
        # Engineering and composite materials must automatically trigger 10-minute carbon air scrub
        for mat in ["PET-CF", "PA612-CF", "ABS", "ASA", "PC"]:
            out = self.render_chamber_macro(self.macro_macros, "END_PRINT", {}, filament_type=mat, bed_target=100, bed_temp=100)
            self.assertIn("SCRUB_CHAMBER DURATION=10 SPEED=1.0", out, f"END_PRINT must trigger SCRUB_CHAMBER for {mat}")
            self.assertNotIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out, f"chamber_filter must NOT be stopped immediately for {mat}")

    def test_end_print_voc_scrub_high_bed_temp_or_active_chamber(self):
        # Bed temp >= 90C or active chamber target must trigger scrub regardless of material name
        out_bed = self.render_chamber_macro(self.macro_macros, "END_PRINT", {}, filament_type="Generic", bed_target=100, bed_temp=95)
        self.assertIn("SCRUB_CHAMBER DURATION=10 SPEED=1.0", out_bed)

        out_ch = self.render_chamber_macro(self.macro_macros, "END_PRINT", {}, filament_type="Generic", bed_target=60, bed_temp=60, chamber_target=50)
        self.assertIn("SCRUB_CHAMBER DURATION=10 SPEED=1.0", out_ch)

    def test_end_print_voc_scrub_skipped_for_low_temp_materials(self):
        # Standard low-temp materials at modest bed temps skip scrub and shut off filter fan immediately
        for mat, bed in [("PLA", 60), ("PETG", 75), ("TPU", 50)]:
            out = self.render_chamber_macro(self.macro_macros, "END_PRINT", {}, filament_type=mat, bed_target=bed, bed_temp=bed, chamber_target=0)
            self.assertNotIn("SCRUB_CHAMBER", out, f"SCRUB_CHAMBER must NOT be called for {mat}")
            self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out, f"chamber_filter must be stopped for {mat}")

    def test_end_print_universal_chamber_heater_disarm(self):
        out = self.render_chamber_macro(self.macro_macros, "END_PRINT", {}, filament_type="PLA", bed_target=60, bed_temp=60)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)

    # -------------------------------------------------------------
    # 6. START_PRINT Staged Heating & Active Venting Tests
    # -------------------------------------------------------------
    def test_start_print_staged_heating_interlock_order(self):
        # Staged heating: chamber heater MUST be disarmed before bed heats, and energized only AFTER bed reaches target
        out = self.render_chamber_macro(self.macro_macros, "START_PRINT", {
            "EXTRUDER": "260",
            "BED": "100",
            "CHAMBER": "55",
            "MATERIAL": "ABS"
        }, bed_target=0, bed_temp=25)
        ch_off_pos = out.find("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0")
        bed_heat_pos = out.find("M190 S100")
        ch_on_pos = out.find("SET_CHAMBER TARGET=55")
        self.assertNotEqual(ch_off_pos, -1, "Chamber heater must be disarmed before bed heating")
        self.assertNotEqual(bed_heat_pos, -1, "Bed must heat to target (M190 S100)")
        self.assertNotEqual(ch_on_pos, -1, "Chamber must be energized after bed reaches target")
        self.assertLess(ch_off_pos, bed_heat_pos, "Chamber off must precede bed heating")
        self.assertLess(bed_heat_pos, ch_on_pos, "Bed heating must precede chamber energization")

    def test_start_print_chamber_soak_timer(self):
        out = self.render_chamber_macro(self.macro_macros, "START_PRINT", {
            "EXTRUDER": "260",
            "BED": "100",
            "CHAMBER": "55",
            "SOAK": "12",
            "MATERIAL": "ABS"
        })
        self.assertIn("G4 P720000", out, "Must hold for 12min soak (12 * 60,000 = 720,000 ms)")

    def test_start_print_active_venting_pla_tpu(self):
        # PLA and TPU require active chamber venting (fan3 at 30%) to prevent cold-zone heat creep
        out_pla = self.render_chamber_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60", "MATERIAL": "PLA"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.30", out_pla, "PLA must enable active venting fan3 at 30%")

        out_tpu = self.render_chamber_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "220", "BED": "50", "MATERIAL": "TPU"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.30", out_tpu, "TPU must enable active venting fan3 at 30%")

        out_inferred = self.render_chamber_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "210", "BED": "60"})
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.30", out_inferred, "Inferred PLA must enable active venting fan3 at 30%")

    def test_start_print_active_venting_disabled_for_engineering_materials(self):
        for mat in ["ABS", "ASA", "PC", "PET-CF", "PA612-CF"]:
            out = self.render_chamber_macro(self.macro_macros, "START_PRINT", {"EXTRUDER": "280", "BED": "100", "MATERIAL": mat})
            self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0.0", out, f"fan3 must be shut off for {mat}")

    # -------------------------------------------------------------
    # 7. CANCEL_PRINT & _IDLE_TIMEOUT Disarm Tests
    # -------------------------------------------------------------
    def test_cancel_print_chamber_disarm_and_timer_cleanup(self):
        out = self.render_chamber_macro(self.macro_macros, "CANCEL_PRINT", {})
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=is_scrubbing VALUE=False", out)

    def test_idle_timeout_complete_thermal_and_fan_disarm(self):
        out = self.render_chamber_macro(self.macro_macros, "_IDLE_TIMEOUT", {}, printing_state="standby")
        self.assertIn("M84", out)
        self.assertIn("TURN_OFF_HEATERS", out)
        self.assertIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=target_temp VALUE=0.0", out)
        self.assertIn("SET_GCODE_VARIABLE MACRO=_CHAMBER_VARS VARIABLE=is_scrubbing VALUE=False", out)
        self.assertIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out)
        self.assertIn("SET_FAN_SPEED FAN=fan3 SPEED=0", out)
        self.assertIn("UPDATE_DELAYED_GCODE ID=_SCRUB_CHAMBER_TIMER DURATION=0", out)

    def test_idle_timeout_paused_preserves_chamber_and_fans(self):
        out = self.render_chamber_macro(self.macro_macros, "_IDLE_TIMEOUT", {}, printing_state="paused")
        self.assertIn("No operations in 10min!", out)
        self.assertNotIn("SET_HEATER_TEMPERATURE HEATER=chamber TARGET=0", out, "Paused timeout must preserve chamber heater")
        self.assertNotIn("SET_FAN_SPEED FAN=chamber_filter SPEED=0", out, "Paused timeout must preserve chamber filter")

    def test_chamber_hardware_and_can_declarations(self):
        cfg_path = os.path.join(CONFIG_DIR, "chamber_heater.cfg")
        with open(cfg_path, "r", encoding="utf-8") as f:
            cfg_text = f.read()
        self.assertIn("[mcu hot_mcu]", cfg_text)
        self.assertIn("canbus_uuid:", cfg_text)
        self.assertIn("heater_pin: hot_mcu:PA0", cfg_text)
        self.assertIn("sensor_pin: hot_mcu:PA5", cfg_text)
        self.assertIn("[temperature_sensor chamber_core]", cfg_text)
        self.assertIn("sensor_pin: hot_mcu:PA4", cfg_text)
        self.assertIn("pin: hot_mcu:PA1", cfg_text)
        for bad in ["PE12", "PC4", "PB0"]:
            self.assertNotIn(bad, cfg_text, f"{bad} must not appear in chamber_heater.cfg")

        doc_path = os.path.join(os.path.dirname(CONFIG_DIR), "docs", "sovol_sv08_max_chamber_heater_wiring_guide.md")
        with open(doc_path, "r", encoding="utf-8") as f:
            doc_text = f.read()
        for bad in ["PE12", "PC4", "PB0"]:
            self.assertNotIn(bad, doc_text, f"{bad} must not appear in wiring guide")
        self.assertIn("hot_mcu:PA0", doc_text)
        self.assertIn("hot_mcu:PA5", doc_text)
        self.assertIn("hot_mcu:PA4", doc_text)
        self.assertIn("hot_mcu:PA1", doc_text)
        self.assertIn("High-Z Stub Node", doc_text)
        self.assertIn("40", doc_text)

if __name__ == "__main__":
    unittest.main(verbosity=2)
