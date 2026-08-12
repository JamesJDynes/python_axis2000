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

# zstack_common.py
# Converted from zstack_common.pro
# This file defines a shared state dictionary for the Z-stack analysis tools,
# mimicking the IDL COMMON block 'zstack_common'.

ZSTACK_STATE = {
    # Widget IDs
    'zstack_par': None,
    
    # Data
    'image_stack': None,
    'x_shift': None,
    'y_shift': None,
    
    # File and path information
    'filename_list': [],
    'shift_filename': '',
    
    # Parameters
    'img_zoom': 1.0,
    'realign': 0,
    'sa_debug': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_STATE['img_zoom'] = 2.0
    ZSTACK_STATE['shift_filename'] = 'shifts.map'
    
    print("\n--- ZSTACK_STATE Modified Values ---")
    print(f"img_zoom: {ZSTACK_STATE['img_zoom']}")
    print(f"shift_filename: '{ZSTACK_STATE['shift_filename']}'")
    
    # Verification
    assert ZSTACK_STATE['img_zoom'] == 2.0
    assert ZSTACK_STATE['shift_filename'] == 'shifts.map'
    
    print("\nTest passed.")
