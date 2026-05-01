# zstack_analyze_common.py
# Converted from zstack_analyze_common.pro
# This file defines a shared state dictionary for the Z-stack analysis tool,
# mimicking the IDL COMMON block 'zstack_analyze_common'.

ZSTACK_ANALYZE_STATE = {
    # Widget IDs
    'zstack_analyze_par': None,
    
    # Display parameters
    'img_zoom': 1.0,
    'plot_rows': 200,
    'plot_cols': 300,
    
    # Color indices
    'roi_color_index': 0,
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
    
    # ROI data
    'roi': None,
    'spectrum': None,
    'spectrum_title': '',
    
    # File and path information
    'filename_list': [],
    'displayed_file_index': 0,
    'filesave': '',
    'filename_header': '',
    
    # Flags and control variables
    'stop_flag': 0,
    'add_pix': 0,
    'is_roi': 0,
    'sa_debug': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_ANALYZE_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_ANALYZE_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_ANALYZE_STATE['img_zoom'] = 1.5
    ZSTACK_ANALYZE_STATE['sa_debug'] = 1
    
    print("\n--- ZSTACK_ANALYZE_STATE Modified Values ---")
    print(f"img_zoom: {ZSTACK_ANALYZE_STATE['img_zoom']}")
    print(f"sa_debug: {ZSTACK_ANALYZE_STATE['sa_debug']}")
    
    # Verification
    assert ZSTACK_ANALYZE_STATE['img_zoom'] == 1.5
    assert ZSTACK_ANALYZE_STATE['sa_debug'] == 1
    
    print("\nTest passed.")
