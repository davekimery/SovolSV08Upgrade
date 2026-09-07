[gcode_macro BEEP]
gcode:
  SET_PIN PIN=beeper VALUE=1
  G4 P10  
  SET_PIN PIN=beeper VALUE=0

[gcode_macro mainled_on]
gcode:
    SET_PIN PIN=main_led VALUE=1

[gcode_macro mainled_off]
gcode:
    SET_PIN PIN=main_led VALUE=0

[gcode_macro _global_var]
variable_pause_park:{'x': 0, 'y': 0, 'z': 10, 'e': 1}
variable_cancel_park:{'x': 0, 'y': 350, 'z': 10, 'e': 1}
variable_z_maximum_lifting_distance: 345
variable_pause_resume_travel_speed: 150
variable_bed_mesh_calibrate_target_temp: 65
variable_load_filament_extruder_temp: 250 # Fallback default
gcode:

# --------------------------------------------------------------------
# SMART FILAMENT MANAGEMENT
# --------------------------------------------------------------------

[gcode_macro SET_FILAMENT_PROFILE]
description: Internal helper to update the printer's filament memory
gcode:
    {% set temp = params.TEMP|default(250)|int %}
    SAVE_VARIABLE VARIABLE=active_filament_temp VALUE={temp}
    {action_respond_info("Printer memory updated: Active filament temp set to %dC" % (temp))}

# --- Filament Specific Shells ---

[gcode_macro LOAD_PLA]
gcode:
    SET_FILAMENT_PROFILE TEMP=210
    LOAD_FILAMENT TEMP=210

[gcode_macro LOAD_PETG]
gcode:
    SET_FILAMENT_PROFILE TEMP=240
    LOAD_FILAMENT TEMP=240

[gcode_macro LOAD_PETCF]
gcode:
    # We load PET-CF at 300C to ensure high flow even if printing at 320C
    SET_FILAMENT_PROFILE TEMP=320 
    LOAD_FILAMENT TEMP=300

[gcode_macro LOAD_ABS]
gcode:
    SET_FILAMENT_PROFILE TEMP=260
    LOAD_FILAMENT TEMP=260

# --- Core Logic Macros ---

[gcode_macro LOAD_FILAMENT]
description: Core loading logic. Updates memory after loading.
gcode:
    {% set load_temp = params.TEMP|default(printer.save_variables.variables.active_filament_temp)|int %}
    
    {% if printer.print_stats.state != "printing" %}
        M117 Heating to {load_temp}C...
        M109 S{load_temp}
        M117 Extruding...
        G91 
        G1 E70 F300 # Purge enough to clear the old color/material
        G90
        M400
        M117 Load Complete
        # If we didn't specify a profile shell, at least remember this temp
        SET_FILAMENT_PROFILE TEMP={load_temp}
        {% if printer.print_stats.state != "paused" %}
            M104 S0
        {% endif %}
    {% else %}
        {action_respond_info("Don't load filament during printing!!!")}
    {% endif %}

[gcode_macro UNLOAD_FILAMENT]
description: Heats to the temperature of the CURRENTLY LOADED filament to unload
gcode:
    # Use the remembered temperature of what is already in the nozzle
    {% set unload_temp = printer.save_variables.variables.active_filament_temp|default(250)|int %}
    
    {% if printer.print_stats.state != "printing" %}
        M117 Heating to {unload_temp}C for Unload...
        M109 S{unload_temp}
        M117 Unloading...
        SAVE_GCODE_STATE NAME=UNLOAD_state
        G91
        G1 E+20 F300                ; melt the tip / clear nozzle
        G1 E-100 F2000               ; RAPID retraction to prevent bulbs
        G90
        M400
        M117 Unload Finish
        RESTORE_GCODE_STATE NAME=UNLOAD_state
        {% if printer.print_stats.state != "paused" %}
            M104 S0
        {% endif %}
    {% else %}
        {action_respond_info("Don't unload filament during printing!!!")}
    {% endif %}

# --------------------------------------------------------------------
# PRINT SEQUENCING
# --------------------------------------------------------------------

[gcode_macro START_PRINT]
variable_state: 'Prepare'
gcode:
    {% set extruder_temp = params.EXTRUDER|default(250)|int %}
    {% set bed_temp = params.BED|default(65)|int %}
    
    # Slicer updates the printer's memory of what is loaded
    SET_FILAMENT_PROFILE TEMP={extruder_temp}

    M400
    CLEAR_PAUSE
    G90
    {% if state == 'Prepare' %}
        M140 S{bed_temp}
        M104 S150 # Standby temp for probing
        M190 S{bed_temp}
        {% if printer.toolhead.homed_axes|lower != "xyz" %}
            G28
        {% endif %}
        {% if printer.quad_gantry_level.applied|lower != 'true' %}
            QUAD_GANTRY_LEVEL
        {% endif %}
        BED_MESH_CALIBRATE ADAPTIVE=1 
        SET_GCODE_VARIABLE MACRO=START_PRINT VARIABLE=state VALUE='"Start"' 
    {% endif %}

[gcode_macro CLEAN_NOZZLE] 
description: Smart scrub using percentage of active filament temperature
gcode:
    # Logic: Scrub at 75% of the active filament temp (min 200C)
    {% set active_temp = printer.save_variables.variables.active_filament_temp|default(250)|int %}
    {% set scrub_temp = [((active_temp * 0.75)|int), 200]|max %}

    {% if printer.toolhead.homed_axes != "xyz" %}
       G28
    {% endif %}
    G90 
    G1 X348 Y0 Z0.3 F9000
    M117 Scrubbing at {scrub_temp}C...
    M109 S{scrub_temp}
    G91
    G1 Z10 F300
    G90
    M106 S255
    M104 S130
    M117 Scrubbing...
    G1 X315 Y360 F9000
    G1 Z0.2 F300
    G1 X352 F4500
    # [Rest of your factory wipe movements continue here...]
    G1 Y360 X324
    G1 Y360 X345
    M400
    M117 Clean Finish
    M104 S130
    M107 
    G91
    G1 Z10 F300
    G90
    G28 Z0

# [REMAINDER OF ORIGINAL MACROS: END_PRINT, CANCEL_PRINT, PAUSE, RESUME, ETC. UNCHANGED]