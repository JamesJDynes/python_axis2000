# zstack_profile_common.py
# Converted from zstack_profile_common.pro
# This file defines a shared state dictionary for the Z-stack profile tool,
# mimicking the IDL COMMON block 'zstack_profile_common'.

ZSTACK_PROFILE_STATE = {
    # Widget IDs
    'zstack_profile_par': None,
    
    # Display parameters
    'img_zoom': 1.0,
    'plot_rows': 200,
    'plot_cols': 300,
    
    # Color indices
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
    'sa_debug': 0,
    
    # Profile specific data
    'focus_pos': None,
    'focus_val': None,
    'focus_fit': None
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_PROFILE_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_PROFILE_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_PROFILE_STATE['img_zoom'] = 1.2
    ZSTACK_PROFILE_STATE['sa_debug'] = 1
    
    print("\n--- ZSTACK_PROFILE_STATE Modified Values ---")
    print(f"img_zoom: {ZSTACK_PROFILE_STATE['img_zoom']}")
    print(f"sa_debug: {ZSTACK_PROFILE_STATE['sa_debug']}")
    
    # Verification
    assert ZSTACK_PROFILE_STATE['img_zoom'] == 1.2
    assert ZSTACK_PROFILE_STATE['sa_debug'] == 1
    
    print("\nTest passed.")
