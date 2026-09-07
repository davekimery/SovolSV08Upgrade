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
    extract_menu_items
)

class TestFilamentLogicDeep(unittest.TestCase):
    def setUp(self):
        self.env = create_klipper_jinja_env()
        self.smart_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "smart_filament.cfg"))
        self.macro_macros = extract_macro_gcodes(os.path.join(CONFIG_DIR, "Macro.cfg"))
        self.printer = MockPrinter()

    def render_macro(self, macro_dict, name, params=None, state="Prepare", printing_state="standby", ext_temp=210.0, ext_target=None, resume_state=None, homed_axes="xyz", z_pos=15.0):
        if params is None:
            params = {}
        gcode = macro_dict[name]
        template = self.env.from_string(gcode)
        
        self.printer.print_stats.state = printing_state
        self.printer.extruder.temperature = ext_temp
        self.printer.toolhead.homed_axes = homed_axes
        self.printer.gcode_move.position.z = z_pos
        self.printer._dict_access["gcode_macro START_PRINT"].state = state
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
        # 1. Heats to 210C
        self.assertIn("M109 S210", out)
        # 2. Silences BTT SFS sensor
        sensor_disable_idx = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=0")
        self.assertNotEqual(sensor_disable_idx, -1)
        # 3. Extrusion moves
        extrude_idx = out.find("G1 E50 F300")
        self.assertNotEqual(extrude_idx, -1)
        self.assertGreater(extrude_idx, sensor_disable_idx)
        # 4. Restores BTT SFS sensor after extrusion
        sensor_enable_idx = out.find("SET_FILAMENT_SENSOR SENSOR=btt_sfs ENABLE=1")
        self.assertNotEqual(sensor_enable_idx, -1)
        self.assertGreater(sensor_enable_idx, extrude_idx)
        # 5. Updates persistent profile
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PLA' TEMP=210", out)
        # 6. Turns off heater when not paused
        self.assertIn("M104 S0", out)

    def test_load_petcf_preset_temperatures(self):
        # PET-CF: Load 300C, Print 320C
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"})
        self.assertIn("M109 S300", out, "PET-CF must heat to 300C for loading")
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PET-CF' TEMP=320", out, "PET-CF profile print temp must be 320C")

    def test_load_filament_paused_state(self):
        # When paused, heater must NOT be turned off (M104 S0 should be omitted)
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
        # When paused, LOAD_FILAMENT must heat to 300C for extrusion,
        # but set nozzle target to 320C before returning so resumed print is at correct print temp.
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PET-CF"}, printing_state="paused")
        self.assertIn("M109 S300", out, "PET-CF must load at 300C")
        self.assertNotIn("M104 S0", out, "LOAD_FILAMENT must not shut off heater when paused")
        self.assertIn("M104 S320", out, "LOAD_FILAMENT must set heater target to print temp (320C) when paused")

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
        # the persistent memory should record the explicit requested temperature (225C), not the stock preset (210C)
        out = self.render_macro(self.smart_macros, "LOAD_FILAMENT", {"MATERIAL": "PLA", "TEMP": "225"})
        self.assertIn("M109 S225", out)
        self.assertIn("SET_FILAMENT_PROFILE MATERIAL='PLA' TEMP=225", out)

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

if __name__ == "__main__":
    unittest.main(verbosity=2)
