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

# stack_process_com.py
# Converted from stack_process_com.pro
# This file defines a shared state dictionary for the stack processing tool,
# mimicking the IDL COMMON block 'stack_process_common'.

STACK_PROCESS_STATE = {
    # Structure to hold widget IDs and parameters
    'stack_process_par': None,
    
    # ROI (Region of Interest) data
    'roi': None,
    'roi_filename': '',
    'n_roi': 0,
    'i_roi': None,  # Indices for I region
    'i0_roi': None, # Indices for I0 region
    
    # Signal data
    'i_signal': None,
    'i0_signal': None,
    'spectrum': None,
    'spectrum_title': '',
    'ref_spectrum': None,
    
    # File and path information
    'filename_list': [],
    'ev': [], # Energy values
    'filename_ev_list': [],
    'filename_ev_msec_list': [],
    'displayed_file_index': 0,
    'sp_fileshort': '',
    'filesave': '',
    'filename_header': '',
    
    # Display parameters
    'char_ypix': 16,
    'charsize': 1.0,
    'textregion_nlines': 5,
    'textregion_ypix': 80,
    'plot_rows': 200,
    'plot_cols': 300,
    'img_zoom': 1,
    
    # Color settings
    'r': [], 'g': [], 'b': [],
    'i_color_index': 0,
    'i0_color_index': 0,
    'white_color_index': 255,
    'top_color_index': 255,
    
    # Image display settings
    'disp_min': 0.0,
    'disp_max': 255.0,
    'disp_gamma': 1.0,
    'disp_xmin': 0.0,
    'disp_xmax': 0.0,
    'disp_ymin': 0.0,
    'disp_ymax': 0.0,
    'disp_zmin': 0.0,
    'disp_zmax': 0.0,
    'disp_emin': 0.0,
    'disp_emax': 0.0,
    'ixl': 0, 'ixh': 0, 'iyl': 0, 'iyh': 0,
    
    # Scale bar
    'bar_pixels': 0,
    'bar_string': '',
    'bar': None,
    
    # Flags and control variables
    'i0_read': 0,
    'i0_data': None,
    'OD_flag': 0,
    'rescale_flag': 1,
    'stop_flag': 0,
    'tey_flag': 0,
    'sub_flag': 0,
    'sa_debug': 0,
    
    # Movie control
    'moviestate': 0,
    'framenum': 0,
    'framerate': 0.1,
    
    # Plot scaling
    'spectrum_x_scale': None,
    'spectrum_y_scale': None,
    'scan_axis': None,
    
    # Mapping parameters
    'peak_img': 0,
    'bgnd_1': 0,
    'B1_wt': 1.0,
    'bgnd_2': 0,
    'B2_wt': 0.0,
    'limits': None
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- STACK_PROCESS_STATE Initial Values ---")
    # Pretty print the dictionary
    import json
    # Use a custom encoder or string conversion for non-serializable types if needed
    print(json.dumps(STACK_PROCESS_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    STACK_PROCESS_STATE['img_zoom'] = 2
    STACK_PROCESS_STATE['filename_list'] = ['file1.nc', 'file2.nc']
    STACK_PROCESS_STATE['ev'] = [280.0, 285.0]
    
    print("\n--- STACK_PROCESS_STATE Modified Values ---")
    print(f"img_zoom: {STACK_PROCESS_STATE['img_zoom']}")
    print(f"filename_list: {STACK_PROCESS_STATE['filename_list']}")
    print(f"ev: {STACK_PROCESS_STATE['ev']}")
    
    # Verification
    assert STACK_PROCESS_STATE['img_zoom'] == 2
    assert len(STACK_PROCESS_STATE['filename_list']) == 2
    
    print("\nTest passed.")
