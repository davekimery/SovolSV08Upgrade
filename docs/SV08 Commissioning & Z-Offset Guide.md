# **SV08 Commissioning & Z-Offset Guide: "Bambu-Style" Edition**

## **1\. The "Smart" Filament System**

We have upgraded your SV08 to remember its filament settings, similar to how a Bambu Lab machine functions.

### **How to use the Smart Macros:**

> * **To Set Filament Manually:** In the console, type SET\_FILAMENT\_TEMP TEMP=320. The printer will now remember 320°C is the "Active" filament.  
> * **To Load/Unload:** Just run LOAD\_FILAMENT. It will automatically look up your last set temperature and heat to it.  
> * **To Print:** When you send a file from OrcaSlicer, the printer automatically updates its "Last Known Temp" based on the sliced file.

## **2\. Updated Start G-Code (OrcaSlicer)**

To make the "Smart" logic work, your Slicer must pass the temperatures to the printer. Replace your **Machine start G-code** with this:  
; \--- SV08 Smart Start G-Code \---  
M117 Pre-heating...  
; Pass temps to the macro and save them to printer memory  
START\_PRINT EXTRUDER=\[nozzle\_temperature\_initial\_layer\] BED=\[bed\_temperature\_initial\_layer\_single\]

M117 Scrubbing Nozzle...  
CLEAN\_NOZZLE ; Now automatically calculates scrub temp based on print temp

M117 Final Heating...  
M109 S\[nozzle\_temperature\_initial\_layer\]  
; ... Prime Line Sequence ...

## **3\. Calibration Profile: Fiberon PET-CF**

| Parameter | Value |
| :---- | :---- |
| **Print Temp** | **320°C** |
| **Scrub Temp** | **\~250°C** (Auto-calculated) |
| **Load Temp** | **300°C** (Auto-calculated) |
| **Z-Offset** | **0.25mm** |

## **4\. Maintenance & Safety**

> * **Ooze Control:** The new CLEAN\_NOZZLE logic scrubs at 75% of your printing temperature. This is hot enough to soften PET-CF but cool enough to prevent "stringing" all over your wipe pad.  
> * **3kg Spools:** Keep the filament path as straight as possible. If you hear "clicking" during a print, your 3kg spool is creating too much drag.