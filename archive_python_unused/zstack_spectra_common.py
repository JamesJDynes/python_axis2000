# zstack_spectra_common.py
# Converted from zstack_spectra_common.pro
# This file defines a shared state dictionary for the Z-stack spectra tool,
# mimicking the IDL COMMON block 'zstack_spectra_common'.

ZSTACK_SPECTRA_STATE = {
    # Widget IDs
    'zstack_spectra_par': None,
    
    # Display parameters
    'img_zoom': 1.0,
    'plot_rows': 200,
    'plot_cols': 300,
    
    # Color indices
    'roi_color_index': [],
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
    'roi': [], # List of ROIs
    'spectrum': [], # List of spectra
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
    'sa_debug': 0,
    'n_roi': 0
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- ZSTACK_SPECTRA_STATE Initial Values ---")
    import json
    print(json.dumps(ZSTACK_SPECTRA_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    ZSTACK_SPECTRA_STATE['n_roi'] = 3
    ZSTACK_SPECTRA_STATE['sa_debug'] = 1
    
    print("\n--- ZSTACK_SPECTRA_STATE Modified Values ---")
    print(f"n_roi: {ZSTACK_SPECTRA_STATE['n_roi']}")
    print(f"sa_debug: {ZSTACK_SPECTRA_STATE['sa_debug']}")
    
    # Verification
    assert ZSTACK_SPECTRA_STATE['n_roi'] == 3
    assert ZSTACK_SPECTRA_STATE['sa_debug'] == 1
    
    print("\nTest passed.")
