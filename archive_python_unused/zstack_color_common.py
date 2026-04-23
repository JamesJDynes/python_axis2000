# zstack_color_common.py
# Converted from zstack_color_common.pro
# This file defines a shared state dictionary for the Z-stack color tool,
# mimicking the IDL COMMON block 'zstack_color_common'.

ZSTACK_COLOR_STATE = {
    # Widget IDs
    'zstack_color_par': None,
    
    # Color indices
    'red_color_index': 0,
    'green_color_index': 0,
    'blue_color_index': 0,
    'white_color_index': 255,
    'top_color_index': 255,
    
    # Color tables
    'r': [],
    'g': [],
    'b': [],
    
    # Image display settings
    'disp_min': 0.0,
    'disp_max': 255.0,
    'disp_gamma': 1.0,
    
    # File and path information
    'filename_list': [],
    'displayed_file_index': 0,
    
    # Flags and control variables
    'stop_flag': 0,
    'sa_debug': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_COLOR_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_COLOR_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_COLOR_STATE['disp_gamma'] = 0.8
    ZSTACK_COLOR_STATE['sa_debug'] = 1
    
    print("\n--- ZSTACK_COLOR_STATE Modified Values ---")
    print(f"disp_gamma: {ZSTACK_COLOR_STATE['disp_gamma']}")
    print(f"sa_debug: {ZSTACK_COLOR_STATE['sa_debug']}")
    
    # Verification
    assert ZSTACK_COLOR_STATE['disp_gamma'] == 0.8
    assert ZSTACK_COLOR_STATE['sa_debug'] == 1
    
    print("\nTest passed.")
