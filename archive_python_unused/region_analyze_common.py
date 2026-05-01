# region_analyze_common.py
# Converted from region_analyze_common.pro
# This file defines a shared state dictionary for the region analysis tool,
# mimicking the IDL COMMON block.

RA_STATE = {
    # The main widget ID for the base
    'ra_base': None,
    
    # Widget IDs for various buttons and controls
    'ra_done': None,
    'ra_draw': None,
    'ra_list': None,
    'ra_total': None,
    'ra_load': None,
    'ra_save': None,
    'ra_help': None,
    
    # State variables
    'n_regions': 0,
    'x_size': 0,
    'y_size': 0,
    
    # Arrays to hold ROI data
    'x_roi': [],
    'y_roi': [],
    'roi_ptr': [],
    'roi_color': [],
    
    # File and path information
    'roi_file': '',
    'roi_path': '',
    
    # Drawing area widget ID
    'draw_wid': None
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- RA_STATE Initial Values ---")
    # Pretty print the dictionary
    import json
    print(json.dumps(RA_STATE, indent=2))
        
    # Demonstrate modifying the state
    RA_STATE['n_regions'] = 2
    RA_STATE['x_roi'] = [[10, 20, 15], [30, 40, 35]]
    RA_STATE['roi_file'] = 'my_rois.dat'
    
    print("\n--- RA_STATE Modified Values ---")
    print(f"n_regions: {RA_STATE['n_regions']}")
    print(f"x_roi: {RA_STATE['x_roi']}")
    print(f"roi_file: '{RA_STATE['roi_file']}'")
    
    # Verification
    assert RA_STATE['n_regions'] == 2
    assert len(RA_STATE['x_roi']) == 2
    
    print("\nTest passed.")
