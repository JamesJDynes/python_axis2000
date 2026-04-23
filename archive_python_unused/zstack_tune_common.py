# zstack_tune_common.py
# Converted from zstack_tune_common.pro
# This file defines a shared state dictionary for the Z-stack tune tool,
# mimicking the IDL COMMON block 'zstack_tune_common'.

ZSTACK_TUNE_STATE = {
    # Widget IDs
    'zstack_tune_par': None,
    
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
    
    # Tune specific data
    'x_shift': None,
    'y_shift': None,
    'ref_image_index': 0,
    'current_image_index': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_TUNE_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_TUNE_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_TUNE_STATE['img_zoom'] = 1.2
    ZSTACK_TUNE_STATE['ref_image_index'] = 5
    
    print("\n--- ZSTACK_TUNE_STATE Modified Values ---")
    print(f"img_zoom: {ZSTACK_TUNE_STATE['img_zoom']}")
    print(f"ref_image_index: {ZSTACK_TUNE_STATE['ref_image_index']}")
    
    # Verification
    assert ZSTACK_TUNE_STATE['img_zoom'] == 1.2
    assert ZSTACK_TUNE_STATE['ref_image_index'] == 5
    
    print("\nTest passed.")
