# tif_convert_com.py
# Converted from tif_convert_com.pro
# This file defines a shared state dictionary for the TIF conversion tool,
# mimicking the IDL COMMON block 'tif_convert_common'.

import os

TIF_CONVERT_STATE = {
    # Structure to hold widget IDs and parameters
    'tif_convert_par': None,
    
    # Path separator
    'pathsep': os.sep,
    
    # Conversion parameters
    'bits12': 0,          # 1 = 12bit, 0 = 16bit
    'ccd_bgnd': 0.0,      # CCD background counts
    'smth': 0,            # 1 = median smooth
    'bin': 1,             # nxn binning
    'white': '',          # File for CCD pattern correction
    'start': 0,           # (Purpose unclear from original code)
    'ncb_switch': 1,      # 1 = store as binary, 0 = separate *.nc files
    'pix_siz_nm': 60.0,   # nm/pixel
    'tif_signed': 0,      # 1 = signed, 0 = unsigned
    'tif_region': [0, 1024, 0, 1024], # [xmin, xmax, ymin, ymax] pixel limits
    
    # File list and path information
    'gotalist': 0,        # Flag indicating a set of files has been selected
    'filename_list2': [], # List of output files
    'spectrum_path': '',
    'spectrum_file': '',
    'spectrum_flag': 0,   # 1 = spectrum read, 0 = not read
    'n_tif_files': 0,
    'tif_path': '',
    'nc_filebase': '',
    'nc_path': '',
    
    # Microscope type
    'lox_flag': 0,        # 1 = Lox, 0 = other
    'microscope': 'Other',
    'microscope_num': 6
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- TIF_CONVERT_STATE Initial Values ---")
    import json
    print(json.dumps(TIF_CONVERT_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    TIF_CONVERT_STATE['microscope'] = 'Lox'
    TIF_CONVERT_STATE['bin'] = 2
    
    print("\n--- TIF_CONVERT_STATE Modified Values ---")
    print(f"microscope: '{TIF_CONVERT_STATE['microscope']}'")
    print(f"bin: {TIF_CONVERT_STATE['bin']}")
    
    # Verification
    assert TIF_CONVERT_STATE['microscope'] == 'Lox'
    assert TIF_CONVERT_STATE['bin'] == 2
    
    print("\nTest passed.")
