import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import xml.etree.ElementTree as ET
import binascii
import os
import re

# By Antus @ PCMHacking.net
#
# Seeks DTC items by matching enough of the bytes and a string of BB bytes in close proximity in Holden ALDL PCM bins
# Then updates an XDF to add the items, after removing existing entries in any DTC category. If existing DTC flags are not removed
# they should be removed by hand.
#
# Usage: Load a bin, Load it's XDF. Search for DTCs. If they're found, Update XDf. Take a look in the viewer if need be, save XDF with a new filename.
#
# (c) 2026 GPL v3. See LICENSE.

class PCMHackingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PCMHacking Commodore ALDL PCM XDF DTC adder.")
        self.root.geometry("1800x800")
        self.root.minsize(800, 600)
        
        # Variables to store file data
        self.bin_data = None
        self.bin_filename = ""
        self.xdf_data = ""
        self.xdf_filename = ""
        self.last_match_position = None
        self.updated_xdf_data = ""
        
        # Search pattern
        self.search_pattern = bytes([0xFB, 0xFB, 0xCC, 0x6F, 0xFE, 0xFF, 0xD6, 0xDF, 0xF3, 0xB8, 0xE3, 0xA2, 0xC0, 0x6E, 0x26, 0x1F, 0xD0, 0x0F, 0xF2, 0xA0, 0x32, 0x40, 0x06, 0x60, 0x90, 0xFF, 0x02, 0x0A, 0x46, 0x05, 0x03, 0x63, 0xA2, 0x00, 0x00, 0x18, 0x60, 0xF2, 0x8F, 0x00])
        
        self.dtcs = [
            {'dtc_number': 13, 'offset': 0, 'bit': 7, 'type': 'Process', 'title': 'RH O2 Sensor Open'},
            {'dtc_number': 14, 'offset': 0, 'bit': 6, 'type': 'Process', 'title': 'Coolant High Temp'},
            {'dtc_number': 15, 'offset': 0, 'bit': 5, 'type': 'Process', 'title': 'Coolant Low Temp'},
            {'dtc_number': 16, 'offset': 0, 'bit': 4, 'type': 'Process', 'title': 'Coolant Sensor Unstable'},
            {'dtc_number': 17, 'offset': 0, 'bit': 3, 'type': 'Process', 'title': 'Coolant Pull-up Failure'},
            {'dtc_number': 18, 'offset': 0, 'bit': 2, 'type': 'Process', 'title': 'Linear EGR Flow Check'},
            {'dtc_number': 19, 'offset': 0, 'bit': 1, 'type': 'Process', 'title': 'TPS Sensor Stuck'},
            {'dtc_number': 21, 'offset': 0, 'bit': 0, 'type': 'Process', 'title': 'TPS Sensor High'},
            {'dtc_number': 22, 'offset': 1, 'bit': 7, 'type': 'Process', 'title': 'TPS Sensor Low'},
            {'dtc_number': 23, 'offset': 1, 'bit': 6, 'type': 'Process', 'title': 'IAT Sensor Low'},
            {'dtc_number': 24, 'offset': 1, 'bit': 5, 'type': 'Process', 'title': 'Vehicle Speed Sensor'},
            {'dtc_number': 25, 'offset': 1, 'bit': 4, 'type': 'Process', 'title': 'IAT Sensor High'},
            {'dtc_number': 26, 'offset': 1, 'bit': 3, 'type': 'Process', 'title': 'IAT Sensor Unstable'},
            {'dtc_number': 27, 'offset': 1, 'bit': 2, 'type': 'Process', 'title': 'PSM Open'},
            {'dtc_number': 28, 'offset': 1, 'bit': 1, 'type': 'Process', 'title': 'PSM'},
            {'dtc_number': 29, 'offset': 1, 'bit': 0, 'type': 'Process', 'title': 'EGR Pintle Position'},
            {'dtc_number': 31, 'offset': 2, 'bit': 7, 'type': 'Process', 'title': 'Theft Deterrent Missing'},
            {'dtc_number': 32, 'offset': 2, 'bit': 6, 'type': 'Process', 'title': 'MAF Out of Range'},
            {'dtc_number': 33, 'offset': 2, 'bit': 5, 'type': 'Process', 'title': 'BAP High'},
            {'dtc_number': 34, 'offset': 2, 'bit': 4, 'type': 'Process', 'title': 'BAP Low'},
            {'dtc_number': 35, 'offset': 2, 'bit': 3, 'type': 'Process', 'title': 'IAC Failure'},
            {'dtc_number': 36, 'offset': 2, 'bit': 2, 'type': 'Process', 'title': 'Vacuum Leak'},
            {'dtc_number': 39, 'offset': 3, 'bit': 7, 'type': 'Process', 'title': 'TCC Off'},
            {'dtc_number': 41, 'offset': 3, 'bit': 6, 'type': 'Process', 'title': 'EST Open / Shorted'},
            {'dtc_number': 42, 'offset': 3, 'bit': 5, 'type': 'Process', 'title': 'Bypass Open / Shorted'},
            {'dtc_number': 43, 'offset': 3, 'bit': 4, 'type': 'Process', 'title': 'LH ESC Failure'},
            {'dtc_number': 44, 'offset': 3, 'bit': 3, 'type': 'Process', 'title': 'RH O2 Sensor Lean'},
            {'dtc_number': 45, 'offset': 3, 'bit': 2, 'type': 'Process', 'title': 'RH O2 Sensor Rich'},
            {'dtc_number': 46, 'offset': 3, 'bit': 1, 'type': 'Process', 'title': 'Crank Reference Pulses'},
            {'dtc_number': 47, 'offset': 3, 'bit': 0, 'type': 'Process', 'title': 'No 18x Signal'},
            {'dtc_number': 48, 'offset': 4, 'bit': 7, 'type': 'Process', 'title': 'Cam Signal Missing / Grounded'},
            {'dtc_number': 49, 'offset': 4, 'bit': 6, 'type': 'Process', 'title': 'Cam / Crank Signal Error'},
            {'dtc_number': 51, 'offset': 4, 'bit': 5, 'type': 'Process', 'title': 'Prom Checksum Error'},
            {'dtc_number': 52, 'offset': 4, 'bit': 4, 'type': 'Process', 'title': 'Voltage High - Long Test'},
            {'dtc_number': 53, 'offset': 4, 'bit': 3, 'type': 'Process', 'title': 'Voltage High'},
            {'dtc_number': 54, 'offset': 4, 'bit': 2, 'type': 'Process', 'title': 'Voltage Unstable'},
            {'dtc_number': 55, 'offset': 4, 'bit': 1, 'type': 'Process', 'title': 'A/D Conversion Error'},
            {'dtc_number': 56, 'offset': 4, 'bit': 0, 'type': 'Process', 'title': 'Fuel Starvation Under Load (Lean)'},
            {'dtc_number': 57, 'offset': 5, 'bit': 7, 'type': 'Process', 'title': 'Injector Monitor Failure'},
            {'dtc_number': 58, 'offset': 5, 'bit': 6, 'type': 'Process', 'title': 'Trans. Temp. High'},
            {'dtc_number': 59, 'offset': 5, 'bit': 5, 'type': 'Process', 'title': 'Trans. Temp. Low'},
            {'dtc_number': 63, 'offset': 5, 'bit': 2, 'type': 'Process', 'title': 'LH O2 Sensor Open'},
            {'dtc_number': 64, 'offset': 5, 'bit': 1, 'type': 'Process', 'title': 'LH O2 Sensor Lean'},
            {'dtc_number': 65, 'offset': 5, 'bit': 0, 'type': 'Process', 'title': 'LH O2 Sensor Rich'},
            {'dtc_number': 66, 'offset': 6, 'bit': 7, 'type': 'Process', 'title': '3-2 DS QDM2/Solenoid Failure'},
            {'dtc_number': 67, 'offset': 6, 'bit': 6, 'type': 'Process', 'title': 'TCC QDM2/Solenoid Failure'},
            {'dtc_number': 68, 'offset': 6, 'bit': 5, 'type': 'Process', 'title': 'Trans. Component Slipping'},
            {'dtc_number': 69, 'offset': 6, 'bit': 4, 'type': 'Process', 'title': 'TCC Stuck On'},
            {'dtc_number': 72, 'offset': 6, 'bit': 2, 'type': 'Process', 'title': 'VSS Output Speed Loss (Auto)'},
            {'dtc_number': 73, 'offset': 6, 'bit': 1, 'type': 'Process', 'title': 'Force Motor Current'},
            {'dtc_number': 75, 'offset': 7, 'bit': 7, 'type': 'Process', 'title': 'Voltage Low'},
            {'dtc_number': 76, 'offset': 7, 'bit': 6, 'type': 'Process', 'title': 'STFT Delta Integrator High'},
            {'dtc_number': 78, 'offset': 7, 'bit': 4, 'type': 'Process', 'title': 'LTFT Delta BLM High'},
            {'dtc_number': 79, 'offset': 7, 'bit': 3, 'type': 'Process', 'title': 'Transmission Hot'},
            {'dtc_number': 81, 'offset': 7, 'bit': 2, 'type': 'Process', 'title': 'Solenoid B Failure (2-3)'},
            {'dtc_number': 82, 'offset': 7, 'bit': 1, 'type': 'Process', 'title': 'Solenoid A Failure (1-2)'},
            {'dtc_number': 83, 'offset': 7, 'bit': 0, 'type': 'Process', 'title': 'TCC Solenoid Failure'},
            {'dtc_number': 84, 'offset': 8, 'bit': 7, 'type': 'Process', 'title': 'QDM2 Failure'},
            {'dtc_number': 86, 'offset': 8, 'bit': 5, 'type': 'Process', 'title': 'Solenoid B Stuck On'},
            {'dtc_number': 87, 'offset': 8, 'bit': 4, 'type': 'Process', 'title': 'Solenoid B Stuck Off'},
            {'dtc_number': 91, 'offset': 8, 'bit': 1, 'type': 'Process', 'title': 'QDM Failure'},
            {'dtc_number': 92, 'offset': 8, 'bit': 0, 'type': 'Process', 'title': 'Low Speed Fan Comms'},
            {'dtc_number': 93, 'offset': 9, 'bit': 7, 'type': 'Process', 'title': 'RH ESC Failure (Knock Circuit)'},
            {'dtc_number': 94, 'offset': 9, 'bit': 6, 'type': 'Process', 'title': 'Loss of PWM from ASR (VSS Manual)'},
            {'dtc_number': 95, 'offset': 9, 'bit': 5, 'type': 'Process', 'title': 'Loss of Serial Data from ASR'},
            {'dtc_number': 96, 'offset': 9, 'bit': 4, 'type': 'Process', 'title': 'A/C Pressure Transducer'},
            {'dtc_number': 97, 'offset': 9, 'bit': 3, 'type': 'Process', 'title': 'Purge Valve Continuity'},
            {'dtc_number': 98, 'offset': 9, 'bit': 2, 'type': 'Process', 'title': 'Purge Valve Function Test'},
            {'dtc_number': 13, 'offset': 10, 'bit': 7, 'type': 'Engine MIL', 'title': 'RH O2 Sensor Open'},
            {'dtc_number': 14, 'offset': 10, 'bit': 6, 'type': 'Engine MIL', 'title': 'Coolant High Temp'},
            {'dtc_number': 15, 'offset': 10, 'bit': 5, 'type': 'Engine MIL', 'title': 'Coolant Low Temp'},
            {'dtc_number': 16, 'offset': 10, 'bit': 4, 'type': 'Engine MIL', 'title': 'Coolant Sensor Unstable'},
            {'dtc_number': 17, 'offset': 10, 'bit': 3, 'type': 'Engine MIL', 'title': 'Coolant Pull-up Failure'},
            {'dtc_number': 18, 'offset': 10, 'bit': 2, 'type': 'Engine MIL', 'title': 'Linear EGR Flow Check'},
            {'dtc_number': 19, 'offset': 10, 'bit': 1, 'type': 'Engine MIL', 'title': 'TPS Sensor Stuck'},
            {'dtc_number': 21, 'offset': 10, 'bit': 0, 'type': 'Engine MIL', 'title': 'TPS Sensor High'},
            {'dtc_number': 22, 'offset': 11, 'bit': 7, 'type': 'Engine MIL', 'title': 'TPS Sensor Low'},
            {'dtc_number': 23, 'offset': 11, 'bit': 6, 'type': 'Engine MIL', 'title': 'IAT Sensor Low'},
            {'dtc_number': 24, 'offset': 11, 'bit': 5, 'type': 'Engine MIL', 'title': 'Vehicle Speed Sensor'},
            {'dtc_number': 25, 'offset': 11, 'bit': 4, 'type': 'Engine MIL', 'title': 'IAT Sensor High'},
            {'dtc_number': 26, 'offset': 11, 'bit': 3, 'type': 'Engine MIL', 'title': 'IAT Sensor Unstable'},
            {'dtc_number': 27, 'offset': 11, 'bit': 2, 'type': 'Engine MIL', 'title': 'PSM Open'},
            {'dtc_number': 28, 'offset': 11, 'bit': 1, 'type': 'Engine MIL', 'title': 'PSM'},
            {'dtc_number': 29, 'offset': 11, 'bit': 0, 'type': 'Engine MIL', 'title': 'EGR Pintle Position'},
            {'dtc_number': 31, 'offset': 12, 'bit': 7, 'type': 'Engine MIL', 'title': 'Theft Deterrent Missing'},
            {'dtc_number': 32, 'offset': 12, 'bit': 6, 'type': 'Engine MIL', 'title': 'MAF Out of Range'},
            {'dtc_number': 33, 'offset': 12, 'bit': 5, 'type': 'Engine MIL', 'title': 'BAP High'},
            {'dtc_number': 34, 'offset': 12, 'bit': 4, 'type': 'Engine MIL', 'title': 'BAP Low'},
            {'dtc_number': 35, 'offset': 12, 'bit': 3, 'type': 'Engine MIL', 'title': 'IAC Failure'},
            {'dtc_number': 36, 'offset': 12, 'bit': 2, 'type': 'Engine MIL', 'title': 'Vacuum Leak'},
            {'dtc_number': 39, 'offset': 13, 'bit': 7, 'type': 'Engine MIL', 'title': 'TCC Off'},
            {'dtc_number': 41, 'offset': 13, 'bit': 6, 'type': 'Engine MIL', 'title': 'EST Open / Shorted'},
            {'dtc_number': 42, 'offset': 13, 'bit': 5, 'type': 'Engine MIL', 'title': 'Bypass Open / Shorted'},
            {'dtc_number': 43, 'offset': 13, 'bit': 4, 'type': 'Engine MIL', 'title': 'LH ESC Failure'},
            {'dtc_number': 44, 'offset': 13, 'bit': 3, 'type': 'Engine MIL', 'title': 'RH O2 Sensor Lean'},
            {'dtc_number': 45, 'offset': 13, 'bit': 2, 'type': 'Engine MIL', 'title': 'RH O2 Sensor Rich'},
            {'dtc_number': 46, 'offset': 13, 'bit': 1, 'type': 'Engine MIL', 'title': 'Crank Reference Pulses'},
            {'dtc_number': 47, 'offset': 13, 'bit': 0, 'type': 'Engine MIL', 'title': 'No 18x Signal'},
            {'dtc_number': 48, 'offset': 14, 'bit': 7, 'type': 'Engine MIL', 'title': 'Cam Signal Missing / Grounded'},
            {'dtc_number': 49, 'offset': 14, 'bit': 6, 'type': 'Engine MIL', 'title': 'Cam / Crank Signal Error'},
            {'dtc_number': 51, 'offset': 14, 'bit': 5, 'type': 'Engine MIL', 'title': 'Prom Checksum Error'},
            {'dtc_number': 52, 'offset': 14, 'bit': 4, 'type': 'Engine MIL', 'title': 'Voltage High - Long Test'},
            {'dtc_number': 53, 'offset': 14, 'bit': 3, 'type': 'Engine MIL', 'title': 'Voltage High'},
            {'dtc_number': 54, 'offset': 14, 'bit': 2, 'type': 'Engine MIL', 'title': 'Voltage Unstable'},
            {'dtc_number': 55, 'offset': 14, 'bit': 1, 'type': 'Engine MIL', 'title': 'A/D Conversion Error'},
            {'dtc_number': 57, 'offset': 15, 'bit': 7, 'type': 'Engine MIL', 'title': 'Injector Monitor Failure'},
            {'dtc_number': 58, 'offset': 15, 'bit': 6, 'type': 'Engine MIL', 'title': 'Trans. Temp. High'},
            {'dtc_number': 59, 'offset': 15, 'bit': 5, 'type': 'Engine MIL', 'title': 'Trans. Temp. Low'},
            {'dtc_number': 63, 'offset': 15, 'bit': 2, 'type': 'Engine MIL', 'title': 'LH O2 Sensor Open'},
            {'dtc_number': 64, 'offset': 15, 'bit': 1, 'type': 'Engine MIL', 'title': 'LH O2 Sensor Lean'},
            {'dtc_number': 65, 'offset': 15, 'bit': 0, 'type': 'Engine MIL', 'title': 'LH O2 Sensor Rich'},
            {'dtc_number': 66, 'offset': 16, 'bit': 7, 'type': 'Engine MIL', 'title': '3-2 DS QDM2/Solenoid Failure'},
            {'dtc_number': 67, 'offset': 16, 'bit': 6, 'type': 'Engine MIL', 'title': 'TCC QDM2/Solenoid Failure'},
            {'dtc_number': 68, 'offset': 16, 'bit': 5, 'type': 'Engine MIL', 'title': 'Trans. Component Slipping'},
            {'dtc_number': 69, 'offset': 16, 'bit': 4, 'type': 'Engine MIL', 'title': 'TCC Stuck On'},
            {'dtc_number': 72, 'offset': 16, 'bit': 2, 'type': 'Engine MIL', 'title': 'VSS Output Speed Loss (Auto)'},
            {'dtc_number': 73, 'offset': 16, 'bit': 1, 'type': 'Engine MIL', 'title': 'Force Motor Current'},
            {'dtc_number': 75, 'offset': 17, 'bit': 7, 'type': 'Engine MIL', 'title': 'Voltage Low'},
            {'dtc_number': 76, 'offset': 17, 'bit': 6, 'type': 'Engine MIL', 'title': 'STFT Delta Integrator High'},
            {'dtc_number': 78, 'offset': 17, 'bit': 4, 'type': 'Engine MIL', 'title': 'LTFT Delta BLM High'},
            {'dtc_number': 79, 'offset': 17, 'bit': 3, 'type': 'Engine MIL', 'title': 'Transmission Hot'},
            {'dtc_number': 81, 'offset': 17, 'bit': 2, 'type': 'Engine MIL', 'title': 'Solenoid B Failure (2-3)'},
            {'dtc_number': 82, 'offset': 17, 'bit': 1, 'type': 'Engine MIL', 'title': 'Solenoid A Failure (1-2)'},
            {'dtc_number': 83, 'offset': 17, 'bit': 0, 'type': 'Engine MIL', 'title': 'TCC Solenoid Failure'},
            {'dtc_number': 84, 'offset': 18, 'bit': 7, 'type': 'Engine MIL', 'title': 'QDM2 Failure'},
            {'dtc_number': 86, 'offset': 18, 'bit': 5, 'type': 'Engine MIL', 'title': 'Solenoid B Stuck On'},
            {'dtc_number': 87, 'offset': 18, 'bit': 4, 'type': 'Engine MIL', 'title': 'Solenoid B Stuck Off'},
            {'dtc_number': 91, 'offset': 18, 'bit': 1, 'type': 'Engine MIL', 'title': 'QDM Failure'},
            {'dtc_number': 92, 'offset': 18, 'bit': 0, 'type': 'Engine MIL', 'title': 'Low Speed Fan Comms'},
            {'dtc_number': 93, 'offset': 19, 'bit': 7, 'type': 'Engine MIL', 'title': 'RH ESC Failure (Knock Circuit)'},
            {'dtc_number': 94, 'offset': 19, 'bit': 6, 'type': 'Engine MIL', 'title': 'Loss of PWM from ASR (VSS Manual)'},
            {'dtc_number': 95, 'offset': 19, 'bit': 5, 'type': 'Engine MIL', 'title': 'Loss of Serial Data from ASR'},
            {'dtc_number': 96, 'offset': 19, 'bit': 4, 'type': 'Engine MIL', 'title': 'A/C Pressure Transducer'},
            {'dtc_number': 97, 'offset': 19, 'bit': 3, 'type': 'Engine MIL', 'title': 'Purge Valve Continuity'},
            {'dtc_number': 98, 'offset': 19, 'bit': 2, 'type': 'Engine MIL', 'title': 'Purge Valve Function Test'},
            {'dtc_number': 13, 'offset': 31, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'RH O2 Sensor Open'},
            {'dtc_number': 14, 'offset': 31, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'Coolant High Temp'},
            {'dtc_number': 15, 'offset': 31, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Coolant Low Temp'},
            {'dtc_number': 16, 'offset': 31, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'Coolant Sensor Unstable'},
            {'dtc_number': 17, 'offset': 31, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'Coolant Pull-up Failure'},
            {'dtc_number': 18, 'offset': 31, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'Linear EGR Flow Check'},
            {'dtc_number': 19, 'offset': 31, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'TPS Sensor Stuck'},
            {'dtc_number': 21, 'offset': 31, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'TPS Sensor High'},
            {'dtc_number': 22, 'offset': 32, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'TPS Sensor Low'},
            {'dtc_number': 23, 'offset': 32, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'IAT Sensor Low'},
            {'dtc_number': 24, 'offset': 32, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Vehicle Speed Sensor'},
            {'dtc_number': 25, 'offset': 32, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'IAT Sensor High'},
            {'dtc_number': 26, 'offset': 32, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'IAT Sensor Unstable'},
            {'dtc_number': 27, 'offset': 32, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'PSM Open'},
            {'dtc_number': 28, 'offset': 32, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'PSM'},
            {'dtc_number': 29, 'offset': 32, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'EGR Pintle Position'},
            {'dtc_number': 31, 'offset': 33, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'Theft Deterrent Missing'},
            {'dtc_number': 32, 'offset': 33, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'MAF Out of Range'},
            {'dtc_number': 33, 'offset': 33, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'BAP High'},
            {'dtc_number': 34, 'offset': 33, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'BAP Low'},
            {'dtc_number': 35, 'offset': 33, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'IAC Failure'},
            {'dtc_number': 36, 'offset': 33, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'Vacuum Leak'},
            {'dtc_number': 39, 'offset': 34, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'TCC Off'},
            {'dtc_number': 41, 'offset': 34, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'EST Open / Shorted'},
            {'dtc_number': 42, 'offset': 34, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Bypass Open / Shorted'},
            {'dtc_number': 43, 'offset': 34, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'LH ESC Failure'},
            {'dtc_number': 44, 'offset': 34, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'RH O2 Sensor Lean'},
            {'dtc_number': 45, 'offset': 34, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'RH O2 Sensor Rich'},
            {'dtc_number': 46, 'offset': 34, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'Crank Reference Pulses'},
            {'dtc_number': 47, 'offset': 34, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'No 18x Signal'},
            {'dtc_number': 48, 'offset': 35, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'Cam Signal Missing / Grounded'},
            {'dtc_number': 49, 'offset': 35, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'Cam / Crank Signal Error'},
            {'dtc_number': 51, 'offset': 35, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Prom Checksum Error'},
            {'dtc_number': 52, 'offset': 35, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'Voltage High - Long Test'},
            {'dtc_number': 53, 'offset': 35, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'Voltage High'},
            {'dtc_number': 54, 'offset': 35, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'Voltage Unstable'},
            {'dtc_number': 55, 'offset': 35, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'A/D Conversion Error'},
            {'dtc_number': 56, 'offset': 35, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'Fuel Starvation Under Load (Lean)'},
            {'dtc_number': 57, 'offset': 36, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'Injector Monitor Failure'},
            {'dtc_number': 58, 'offset': 36, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'Trans. Temp. High'},
            {'dtc_number': 59, 'offset': 36, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Trans. Temp. Low'},
            {'dtc_number': 63, 'offset': 36, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'LH O2 Sensor Open'},
            {'dtc_number': 64, 'offset': 36, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'LH O2 Sensor Lean'},
            {'dtc_number': 65, 'offset': 36, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'LH O2 Sensor Rich'},
            {'dtc_number': 66, 'offset': 37, 'bit': 7, 'type': 'Powertrain MIL', 'title': '3-2 DS QDM2/Solenoid Failure'},
            {'dtc_number': 67, 'offset': 37, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'TCC QDM2/Solenoid Failure'},
            {'dtc_number': 68, 'offset': 37, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Trans. Component Slipping'},
            {'dtc_number': 69, 'offset': 37, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'TCC Stuck On'},
            {'dtc_number': 72, 'offset': 37, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'VSS Output Speed Loss (Auto)'},
            {'dtc_number': 73, 'offset': 37, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'Force Motor Current'},
            {'dtc_number': 75, 'offset': 38, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'Voltage Low'},
            {'dtc_number': 76, 'offset': 38, 'bit': 6, 'type': 'Powertrain MIL', 'title': 'STFT Delta Integrator High'},
            {'dtc_number': 78, 'offset': 38, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'LTFT Delta BLM High'},
            {'dtc_number': 79, 'offset': 38, 'bit': 3, 'type': 'Powertrain MIL', 'title': 'Transmission Hot'},
            {'dtc_number': 81, 'offset': 38, 'bit': 2, 'type': 'Powertrain MIL', 'title': 'Solenoid B Failure (2-3)'},
            {'dtc_number': 82, 'offset': 38, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'Solenoid A Failure (1-2)'},
            {'dtc_number': 83, 'offset': 38, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'TCC Solenoid Failure'},
            {'dtc_number': 84, 'offset': 39, 'bit': 7, 'type': 'Powertrain MIL', 'title': 'QDM2 Failure'},
            {'dtc_number': 86, 'offset': 39, 'bit': 5, 'type': 'Powertrain MIL', 'title': 'Solenoid B Stuck On'},
            {'dtc_number': 87, 'offset': 39, 'bit': 4, 'type': 'Powertrain MIL', 'title': 'Solenoid B Stuck Off'},
            {'dtc_number': 91, 'offset': 39, 'bit': 1, 'type': 'Powertrain MIL', 'title': 'QDM Failure'},
            {'dtc_number': 92, 'offset': 39, 'bit': 0, 'type': 'Powertrain MIL', 'title': 'Low Speed Fan Comms'},
        ]
        # Create UI components
        self.create_widgets()
        
    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top frame for viewers
        top_frame = tk.Frame(main_frame)
        top_frame.pack(fill=tk.BOTH, expand=True)
        
        # Bin viewer frame - fixed width (at least 50% of window)
        bin_frame = tk.Frame(top_frame)
        bin_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=False, padx=(0, 5))
        
        tk.Label(bin_frame, text="BIN File Hex Viewer").pack()
        self.bin_text = scrolledtext.ScrolledText(bin_frame, height=20, width=80, font=("Courier", 10))
        self.bin_text.pack(fill=tk.BOTH, expand=True)
        
        # XDF viewer frame - expands to fill available space
        xdf_frame = tk.Frame(top_frame)
        xdf_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        tk.Label(xdf_frame, text="XDF File Viewer").pack()
        self.xdf_text = scrolledtext.ScrolledText(xdf_frame, height=20, width=50, font=("Courier", 10))
        self.xdf_text.pack(fill=tk.BOTH, expand=True)
        
        # Buttons frame
        buttons_frame = tk.Frame(main_frame)
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        self.load_bin_button = tk.Button(buttons_frame, text="Load BIN File", command=self.load_bin)
        self.load_bin_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.load_xdf_button = tk.Button(buttons_frame, text="Load XDF File", command=self.load_xdf)
        self.load_xdf_button.pack(side=tk.LEFT, padx=(0, 10))
        
        self.search_button = tk.Button(buttons_frame, text="Search DTCs", command=self.search_dtcs)
        self.search_button.pack(side=tk.LEFT, padx=(0, 10))
        self.search_button.config(state=tk.DISABLED)
        
        self.update_xdf_button = tk.Button(buttons_frame, text="Update XDF", command=self.update_xdf)
        self.update_xdf_button.pack(side=tk.LEFT, padx=(0, 10))
        self.update_xdf_button.config(state=tk.DISABLED)
        
        self.save_xdf_button = tk.Button(buttons_frame, text="Save XDF", command=self.save_xdf)
        self.save_xdf_button.pack(side=tk.LEFT, padx=(0, 10))
        self.save_xdf_button.config(state=tk.DISABLED)

        self.about_button = tk.Button(buttons_frame, text="About", command=self.show_about)
        self.about_button.pack(side=tk.LEFT, padx=(0,10))
        
        # Log area
        log_frame = tk.Frame(main_frame)
        log_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Label(log_frame, text="Log Messages").pack()
        self.log_text = scrolledtext.ScrolledText(log_frame, height=10)
        self.log_text.pack(fill=tk.X)
        
    def log_message(self, message):
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)

    def show_about(self):
        messagebox.showinfo(title="About", message="This tool can find DTCs in most Holden Commodore\nALDL PCM bin files.It will replace any XDF category\nwith 'DTC' in the category name or create a new category.\n\nBy Antus/PCMHacking.net (C)2026")

    def load_bin(self):
        filename = filedialog.askopenfilename(
            title="Select BIN File",
            filetypes=[("BIN files", "*.bin"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, "rb") as f:
                    self.bin_data = f.read()
                self.bin_filename = filename
                self.display_hex()
                self.log_message(f"Loaded BIN file: {os.path.basename(filename)}")
                self.search_button.config(state=tk.NORMAL)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load BIN file:\n{str(e)}")
    
    def display_hex(self):
        if not self.bin_data:
            return
            
        formatted_hex = ""
        for i in range(0, len(self.bin_data), 16):
            line = self.bin_data[i:i+16]
            hex_part = " ".join(f"{b:02x}" for b in line)
            ascii_part = "".join(chr(b) if 32 <= b <= 126 else "." for b in line)
            
            # Format with proper alignment
            formatted_hex += f"{i:05x}: {hex_part:<50} |{ascii_part}|\n"
            
        self.bin_text.delete(1.0, tk.END)
        self.bin_text.insert(1.0, formatted_hex)
        
    def load_xdf(self):
        filename = filedialog.askopenfilename(
            title="Select XDF File",
            filetypes=[("XDF files", "*.xdf"), ("XML files", "*.xml"), ("All files", "*.*")]
        )

        if not filename:
            return

        try:
            # Read a small chunk first to detect format
            with open(filename, "r", encoding="utf-8", errors="ignore") as f:
                header = f.read(4096)

            version = None
            xdf_type = None

            # ---- XML XDF ----
            xml_match = re.search(r'<XDFFORMAT\s+version="([\d.]+)"', header, re.IGNORECASE)
            if xml_match:
                xdf_type = "xml"
                version = xml_match.group(1)
                self.log_message(f"XDF version is {version}")
            # ---- Legacy XDF ----
            elif header.lstrip().startswith("XDF"):
                lines = header.splitlines()
                if len(lines) >= 2:
                    version = lines[1].strip()
                    xdf_type = "legacy"
                    self.log_message(
                        f"XDF version {version} detected. This file must be loaded and re-saved in TunerPro to be compatible."
                    )
            else:
                self.log_message(f"XDF Version unrecognized. Is it encrypted? XDF files must not be encrypted to be used with this app.")
                return

            # ---- Load full file now that format is known ----
            with open(filename, "r", encoding="utf-8", errors="ignore") as f:
                self.xdf_data = f.read()

            self.xdf_filename = filename
            self.xdf_version = version
            self.xdf_type = xdf_type

            self.display_xdf()
            self.update_xdf_button.config(state=tk.NORMAL)
            self.save_xdf_button.config(state=tk.NORMAL)

            self.log_message(f"Loaded XDF file: {os.path.basename(filename)}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load XDF file:\n{str(e)}")

    def display_xdf(self):
        if not self.xdf_data:
            return
            
        self.xdf_text.delete(1.0, tk.END)
        self.xdf_text.insert(1.0, self.xdf_data)
        
    def search_dtcs(self):
        if not self.bin_data:
            self.log_message("No BIN file loaded")
            return
            
        try:
            # Find the pattern with at least 50% match
            pattern_length = len(self.search_pattern)
            match_threshold = pattern_length // 3
            
            found = False
            for i in range(len(self.bin_data) - pattern_length):
                # Check if we have at least 50% match
                matches = 0
                for j in range(pattern_length):
                    if i + j < len(self.bin_data) and self.bin_data[i + j] == self.search_pattern[j]:
                        matches += 1
                
                # If we have enough matches, check for BB pattern within next 200 bytes.
                # The BBs do not appear to be present on an 06a Manual bin. If you have this problem remove this check and validate the match by eye.
                if matches >= match_threshold:
                    # Check for BB pattern within next 200 bytes
                    bb_pattern = bytes([0xBB] * 8)  # 8 consecutive BB bytes
                    end_check = min(i + pattern_length + 200, len(self.bin_data))
                    
                    # Search for BB pattern in the next 200 bytes
                    for j in range(i + pattern_length, end_check - 7):
                        if self.bin_data[j:j+8] == bb_pattern:
                            self.log_message(f"DTC pattern found at position: {i:#08x} (matched {matches}/{pattern_length} bytes)")
                            self.last_match_position = i
                            self.highlight_hex(i, pattern_length)
                            self.update_xdf_button.config(state=tk.NORMAL)
                            # Set window position to the first line of the match
                            self.set_window_position(i)
                            found = True
                            break
                    
                    if found:
                        break
            
            if not found:
                self.log_message("DTC pattern not found in BIN file")
                self.update_xdf_button.config(state=tk.DISABLED)
                
        except Exception as e:
            self.log_message(f"Search error: {str(e)}")
    
    def highlight_hex(self, start_pos, length):
        # Clear previous highlights
        self.bin_text.tag_remove("highlight", "1.0", tk.END)
        
        # Highlight only the specific bytes, not entire rows
        start_line = start_pos // 16
        end_line = (start_pos + length - 1) // 16
        
        # Calculate byte positions within the line
        start_byte_in_line = start_pos % 16
        end_byte_in_line = (start_pos + length - 1) % 16
        
        # Highlight the specific bytes
        if start_line == end_line:
            # Same line
            start_char = 7 + (start_byte_in_line * 3)  # 7 = address + space + colon + space
            end_char = start_char + (length * 3) - 1
            self.bin_text.tag_add("highlight", f"{start_line + 1}.{start_char}", f"{start_line + 1}.{end_char}")
        else:
            # Multiple lines - highlight first line
            start_char = 7 + (start_byte_in_line * 3)
            first_line_end = 7 + 48  # 48 = 16 bytes * 3 chars each (2 hex + 1 space)
            self.bin_text.tag_add("highlight", f"{start_line + 1}.{start_char}", f"{start_line + 1}.{first_line_end}")
            
            # Highlight middle lines completely
            for line in range(start_line + 1, end_line):
                self.bin_text.tag_add("highlight", f"{line + 1}.7", f"{line + 1}.55")  # 55 = 7 + 48
            
            # Highlight last line
            last_line_start = 7
            last_line_end = 7 + (end_byte_in_line * 3) + 2  # +2 for the last byte's hex chars
            self.bin_text.tag_add("highlight", f"{end_line + 1}.{last_line_start}", f"{end_line + 1}.{last_line_end}")
        
        self.bin_text.tag_config("highlight", background="yellow")
        
    def set_window_position(self, position):
        # Set the window to show the first line of the match
        line_number = position // 16
        # Scroll to the line (but not too far)
        self.bin_text.see(f"{line_number + 1}.0")
        
    def update_xdf(self):
        if not self.xdf_data or not self.last_match_position:
            self.log_message("No valid match found or no XDF file loaded")
            return
            
        try:
            # Parse the XDF XML
            root = ET.fromstring(self.xdf_data)
            
            # Find the DTC category index. Tunerpro starts at index 0, off-by-one correction
            category_index = self.find_or_create_dtc_category_index(root) + 1

            # Get the category name from XDFHEADER for the dialog
            category_name_elem = root.find(f'.//CATEGORY[@index="0x{category_index - 1:X}"]')
            category_name = category_name_elem.get('name') if category_name_elem is not None else f"Category {category_index}"

            xdf_header = root.find("XDFHEADER")
            if xdf_header is not None:
                author_elem = xdf_header.find("author")

                if author_elem is None:
                    author_elem = ET.SubElement(xdf_header, "author")
                    author_elem.text = "Others, Antus XDF DTC Tool"
                else:
                    # Append credits
                    author_text = author_elem.text or ""
                    if "antus" not in author_text.lower():
                        author_elem.text = author_text.rstrip() + ", Antus XDF DTC Tool"

            # Check if there are any existing XDFFLAGs in this category
            existing_flags = [
                xdf_flag for xdf_flag in root.findall('.//XDFFLAG')
                if xdf_flag.find('CATEGORYMEM') is not None and xdf_flag.find('CATEGORYMEM').get('category') == str(category_index)
            ]

            if existing_flags:
                num_flags = len(existing_flags)
                # Ask user whether to replace or retain
                continue_op = messagebox.askyesno(
                    title="Existing Flags Detected",
                    message=f"Category {category_name} has {num_flags} existing DTC flag{'s' if num_flags != 1 else ''}.\n"
                             "Do you want to replace them and proceed?"
                )

                if not continue_op:
                    # User chose No → abort the update
                    self.log_message("Operation cancelled by user due to existing flags.")
                    return

                # User chose No → remove the existing
                for xdf_flag in existing_flags:
                    parent = xdf_flag.getparent() if hasattr(xdf_flag, "getparent") else None

                    if parent is None:
                        # xml.etree.ElementTree fallback
                        for p in root.iter():
                            if xdf_flag in list(p):
                                parent = p
                                break

                    if parent is not None:
                        parent.remove(xdf_flag)

                self.log_message(
                    f"Removed {num_flags} existing XDFFLAG(s) from category {category_name}."
                )

            # Generate multiple XDFFLAG stanzas for each DTC
            flags_added = []
            for dtc in self.dtcs:
                # Calculate actual address with offset from match
                address = self.last_match_position + dtc["offset"]
                
                # Calculate mask based on bit number
                mask = 1 << dtc["bit"]
                
                # Create unique ID
                unique_id = f"0x{address:04X}_{dtc['bit']}"
                
                # Create the XDFFLAG element with proper formatting
                xdf_flag = ET.Element("XDFFLAG")
                xdf_flag.set("uniqueid", unique_id)
                
                # Add title
                title = ET.SubElement(xdf_flag, "title")
                type_prefix = {
                    "Process": "Process DTC",
                    "Engine MIL": "Engine MIL DTC",
                    "Powertrain MIL": "Powertrain MIL DTC",
                }.get(dtc["type"], "DTC")
                title.text = f"{type_prefix} {dtc['dtc_number']} {dtc['title']}"

                # Add description
                description = ET.SubElement(xdf_flag, "description")
                type_prefix = {
                    "Process": "process DTC",
                    "Engine MIL": "enable engine MIL DTC",
                    "Powertrain MIL": "enable powertrain MIL DTC",
                }.get(dtc["type"], "DTC")
                description.text = f"Set to {type_prefix} {dtc['dtc_number']}"
                
                # Add CATEGORYMEM
                category_mem = ET.SubElement(xdf_flag, "CATEGORYMEM")
                category_mem.set("index", "0")
                category_mem.set("category", str(category_index))
                
                # Add EMBEDDEDDATA
                embedded_data = ET.SubElement(xdf_flag, "EMBEDDEDDATA")
                embedded_data.set("mmedaddress", f"0x{address:04X}")
                embedded_data.set("mmedelementsizebits", "8")
                embedded_data.set("mmedmajorstridebits", "0")
                embedded_data.set("mmedminorstridebits", "0")
                
                # Add mask
                mask_elem = ET.SubElement(xdf_flag, "mask")
                mask_elem.text = f"0x{mask:02X}"
                
                flags_added.append(xdf_flag)
            
            # Find the XDFHEADER section
            xdf_header = root.find('.//XDFHEADER')
            if xdf_header is None:
                raise ValueError("XDFHEADER not found in XDF file")

            # Insert the XDFFLAGs **after XDFHEADER**, as children of root
            # Find the position of XDFHEADER under root
            header_index = list(root).index(xdf_header)

            for i, flag in enumerate(flags_added):
                # Insert each flag immediately after XDFHEADER (maintain order)
                root.insert(header_index + 1 + i, flag)

            # Pretty-print with indentation (4 spaces)
            ET.indent(root, space="    ", level=0)

            # Convert back to string
            self.updated_xdf_data = ET.tostring(root, encoding="unicode")
            
            # Display updated XDF in the text box
            self.xdf_text.delete(1.0, tk.END)
            self.xdf_text.insert(1.0, self.updated_xdf_data)
            
            self.log_message(f"XDF updated with {len(flags_added)} DTC flags at position: {self.last_match_position:#08x}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update XDF file:\n{str(e)}")
    
    def find_or_create_dtc_category_index(self, root):
        # Look for existing DTC category (case insensitive)
        for category in root.findall('.//CATEGORY'):
            name = category.get('name', '').lower()
            if 'dtc' in name:
                return int(category.get('index', '0'), 16)
        
        # If no DTC category found, find the highest existing index and add 1
        max_index = 0
        for category in root.findall('.//CATEGORY'):
            index = int(category.get('index', '0'), 16)
            if index > max_index:
                max_index = index
        
        # Append new CATEGORY at the end
        new_category = ET.Element('CATEGORY', attrib={
            'index': f'0x{max_index + 1:X}',
            'name': 'MALF DTCs'
        })
        
        root.find('XDFHEADER').append(new_category)

        return max_index + 1

    def save_xdf(self):
        if not self.xdf_filename or not self.updated_xdf_data:
            self.log_message("No updated XDF data to save")
            return
        
        try:
            # Create default filename with "_DTCs" suffix
            base, ext = os.path.splitext(self.xdf_filename)
            default_filename = f"{base}_DTCs{ext}"

            # Show save dialog to allow user to customize filename
            new_filename = filedialog.asksaveasfilename(
                title="Save XDF File",
                defaultextension=ext,
                initialfile=os.path.basename(default_filename),
                filetypes=[("XDF files", "*.xdf"), ("All files", "*.*")]
            )

            # If user cancels the dialog, new_filename will be empty
            if not new_filename:
                self.log_message("Save cancelled by user")
                return

            # Write the updated data to the selected file
            with open(new_filename, "w") as f:
                f.write(self.updated_xdf_data)

            self.log_message(f"XDF saved as: {os.path.basename(new_filename)}")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to save XDF file:\n{str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = PCMHackingApp(root)
    root.mainloop()
