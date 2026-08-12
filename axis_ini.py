# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import os
import platform

# This dictionary simulates the 'axis_com' and 'sdf_com' common blocks.
# In a larger application, this might be a class instance passed around.
AXIS_CONFIG = {}

def ax_name(path):
    """
    Helper function to get the directory path from a full file path.
    """
    return os.path.dirname(path)

def axis_ini_save(config_to_save, filename=None):
    """
    Saves the configuration to a file, mimicking the IDL behavior.
    The file will contain one value per line, in a specific order.
    """
    if filename is None:
        # Determine default filename based on OS and CodePath from config
        codepath = config_to_save.get('CodePath', '.')
        if platform.system() == 'Windows':
            filename = os.path.join(codepath, 'axis_win.ini')
        else:
            filename = os.path.join(codepath, 'axis_unix.ini')

    print(f"Attempting to save configuration to {filename}")

    # The order of keys is critical for the reader to work, matching the IDL version
    keys_in_order = [
        'CodePath', 'Gr_Dev', 'Print_Dev', 'DefPath', 'gr_scale', 'ColTbl',
        'location', 'Print_file', 'BufLblFont', 'Pr_Command', 'Help_cmd', 'Net_command'
    ]
    
    try:
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'w') as f:
            for key in keys_in_order:
                value = config_to_save.get(key, '')
                f.write(str(value) + '\n')
        print(f"Successfully wrote initialization file: {filename}")
        return filename
    except IOError as e:
        print(f"Error: Could not write to {filename}. Check path and permissions.")
        print(f"Original error: {e}")
        return ''


def axis_ini(file=None, out=False, set_defaults=False, config_to_save=None):
    """
    Reads and manages the aXis2000 INI file.
    A Python conversion of the IDL program AXIS_INI.PRO.

    :param file: Specific initialization file to read or write.
    :param out: If True, writes the configuration file.
    :param set_defaults: If True, prints instructions for manual editing.
    :param config_to_save: The configuration dictionary to save when out=True.
    :return: The path of the file that was read or written, or '' on failure.
    """
    global AXIS_CONFIG

    if set_defaults:
        os_type = 'Windows' if platform.system() == 'Windows' else 'UNIX'
        ini_filename = 'axis_win.ini' if os_type == 'Windows' else 'axis_unix.ini'
        print(f" {os_type}: Please open the text file {ini_filename}")
        print("in the aXis2000 source folder and modify to suit your environment.")
        return ''

    if out:
        # If a specific config is provided, use it. Otherwise, use the global one.
        current_config = config_to_save if config_to_save is not None else AXIS_CONFIG
        return axis_ini_save(current_config, filename=file)

    # --- Default Action: Read Configuration ---
    
    # 1. Predefine default values
    if platform.system() == 'Windows':
        defaults = {
            'LPath': '', 'CodePath': r'c:\aXis2000\\', 'Gr_Dev': 'WIN', 'Print_Dev': 'PS',
            'DefPath': r'c:\axis2000', 'gr_scale': 1.0, 'ColTbl': 0, 'location': 'mac',
            'Print_file': 'idl.ps', 'BufLblFont': 'Arial*14', 'Pr_Command': 'copy idl.win lpt1:',
            'Help_cmd': r'c:\progra~1\acrobat3\reader\acroRd32 c:\axis\axis.pdf',
            'Net_command': r'C:\Program Files (x86)\Google\Chrome\Application\chrome.exe'
        }
    else:  # Unix-like (Linux, macOS)
        defaults = {
            'LPath': '', 'CodePath': '/Users/aXis2000/', 'Gr_Dev': 'X', 'Print_Dev': 'PS',
            'DefPath': '/Users/aXis2000/', 'gr_scale': 1.2, 'ColTbl': 0, 'location': 'ALS',
            'Print_file': 'idl.win', 'BufLblFont': '6x10', 'Pr_Command': 'lpr ',
            'Help_cmd': '/Users/aXis2000/axis.pdf', 'Net_command': 'safari'
        }
    
    AXIS_CONFIG = defaults.copy()

    # 2. Find the INI file to read
    ini_file_path = file
    if ini_file_path is None:
        search_paths = ['axis_win.ini', 'axis.ini'] if platform.system() == 'Windows' else ['axis_unix.ini']
        for path in search_paths:
            if os.path.exists(path):
                ini_file_path = path
                break
    
    if not ini_file_path or not os.path.exists(ini_file_path):
        print('Cannot find an initialization file. Using predefined default values.')
        return ''

    # 3. Read and parse the INI file
    try:
        print(f"Initialization info taken from {ini_file_path}")
        with open(ini_file_path, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        # Define the expected order of values in the file
        keys_in_order = [
            'CodePath', 'Gr_Dev', 'Print_Dev', 'DefPath', 'gr_scale', 'ColTbl',
            'location', 'Print_file', 'BufLblFont', 'Pr_Command', 'Help_cmd', 'Net_command'
        ]
        
        # Update config with values read from file, with type conversion
        for i, key in enumerate(keys_in_order):
            if i < len(lines):
                value = lines[i]
                if key == 'gr_scale':
                    AXIS_CONFIG[key] = float(value)
                elif key == 'ColTbl':
                    AXIS_CONFIG[key] = int(value)
                else:
                    AXIS_CONFIG[key] = value

        # Per original logic, CodePath is determined by the ini file's location
        AXIS_CONFIG['CodePath'] = ax_name(os.path.abspath(ini_file_path))

        # --- Report to User ---
        print('\n--- Configuration Report ---')
        print(f"Ini_file = {ini_file_path}")
        for key, value in AXIS_CONFIG.items():
            if key not in ['LPath']: # LPath is internal, not reported in original
                print(f"{key} = {value}")
        print('______________________________________________________\n')
        
        # Sync paths as in original IDL code
        AXIS_CONFIG['LPath'] = AXIS_CONFIG['DefPath']
        AXIS_CONFIG['WritePath'] = AXIS_CONFIG['DefPath']
        
        return ini_file_path

    except Exception as e:
        print(f"Error: Unsuccessful read of initialization file '{ini_file_path}'.")
        print(f"Original error: {e}")
        return ''

if __name__ == '__main__':
    # This block demonstrates how to use the converted functions and allows for testing.
    
    print("--- 1. Creating a dummy 'axis_win.ini' for demonstration ---")
    dummy_config_win = {
        'CodePath': './', 'Gr_Dev': 'WIN', 'Print_Dev': 'PS', 'DefPath': './data', 
        'gr_scale': 1.5, 'ColTbl': 5, 'location': 'test', 'Print_file': 'test.ps', 
        'BufLblFont': 'Helvetica*12', 'Pr_Command': 'echo', 'Help_cmd': 'help.html', 
        'Net_command': 'firefox'
    }
    axis_ini(out=True, config_to_save=dummy_config_win, file='axis_win.ini')
    
    print("\n--- 2. Reading configuration from the new file ---")
    # This will read 'axis_win.ini' on Windows if it exists in the current directory
    axis_ini()
    
    print("\n--- 3. Accessing the global config dictionary after reading ---")
    if AXIS_CONFIG:
        print(f"Read CodePath: {AXIS_CONFIG.get('CodePath')}")
        print(f"Read gr_scale: {AXIS_CONFIG.get('gr_scale')}")

    print("\n--- 4. Simulating the 'set' command ---")
    axis_ini(set_defaults=True)
