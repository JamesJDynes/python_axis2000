# zstack_align_common.py
# Converted from zstack_align_common.pro
# This file defines a shared state dictionary for the Z-stack alignment tool,
# mimicking the IDL COMMON block 'zstack_align_common'.

ZSTACK_ALIGN_STATE = {
    # Widget IDs
    'zstack_align_par': None,
    
    # Display parameters
    'img_zoom': 1.0,
    'plot_rows': 200,
    'plot_cols': 300,
    
    # Color indices
    'x_shift_color_index': 0,
    'y_shift_color_index': 0,
    'white_color_index': 255,
    'x_shift_plot_index': 0,
    'y_shift_plot_index': 0,
    'white_plot_index': 255,
    'top_color_index': 255,
    
    # Color tables
    'r': [],
    'g': [],
    'b': [],
    
    # Image display settings
    'disp_min': 0.0,
    'disp_max': 255.0,
    'disp_gamma': 1.0,
    
    # Shift data
    'x_shift': None,
    'y_shift': None,
    'shift_file': '',
    'maxshift': 10,
    
    # File list
    'filename_info_list': []
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_ALIGN_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_ALIGN_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_ALIGN_STATE['img_zoom'] = 2.0
    ZSTACK_ALIGN_STATE['maxshift'] = 20
    
    print("\n--- ZSTACK_ALIGN_STATE Modified Values ---")
    print(f"img_zoom: {ZSTACK_ALIGN_STATE['img_zoom']}")
    print(f"maxshift: {ZSTACK_ALIGN_STATE['maxshift']}")
    
    # Verification
    assert ZSTACK_ALIGN_STATE['img_zoom'] == 2.0
    assert ZSTACK_ALIGN_STATE['maxshift'] == 20
    
    print("\nTest passed.")
