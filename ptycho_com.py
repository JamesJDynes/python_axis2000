# ptycho_com.py
# Converted from ptycho_com.pro
# This file defines a shared state dictionary for ptychography data,
# mimicking the IDL COMMON block 'ptycho_com'.

PTYCHO_STATE = {
    # Labels for events
    'display_ptycho_par': None,
    
    # A long integer value (purpose unclear)
    'ptycho_long': 0,
    
    # Folder containing ptychography data
    'ptycho_data_folder': '',
    
    # Dimensions in pixels
    'x_pixels': 0,
    'y_pixels': 0,
    
    # Size of pixels (e.g., in nm)
    'pixel_size': 0.0,
    
    # Log display flag
    'ptycho_log': False,
    
    # Zoom factor
    'ptycho_zoom': 1.0,
    
    # Background data
    'ptycho_bgnd': None,
    
    # Subtraction flag or data
    'ptycho_sub': None,
    
    # Mask data
    'ptycho_mask': None,
    
    # Rate or count rate
    'ptycho_rate': 0.0,
    
    # Plotting flags
    'ptycho_STXM_plot': False,
    'ptycho_diffract_plot': False,
    
    # File information
    'ptycho_filename_list': [],
    'ptycho_fileshort': '',
    'ptycho_root': '',
    'ptycho_ext': '',
    'ptycho_names': [],
    
    # Bright field data
    'bf_loaded': False,
    'ptycho_xy_num': 0,
    'ptycho_bf': None,
    
    # Control flags
    'from_axis': False,
    
    # Color table and graphics state
    'initial_colors': None,
    'oldgraph': None,
    'xlo': 0,
    'xhi': 0,
    'ylo': 0,
    'yhi': 0,
    'ptycho_UserR': None,
    'ptycho_UserG': None,
    'ptycho_UserB': None
}

if __name__ == "__main__":
    print("--- PTYCHO_STATE Initial Values ---")
    for key, value in PTYCHO_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    PTYCHO_STATE['ptycho_data_folder'] = '/data/ptycho/run2'
    PTYCHO_STATE['x_pixels'] = 512
    PTYCHO_STATE['y_pixels'] = 512
    
    print("\n--- PTYCHO_STATE Modified Values ---")
    print(f"ptycho_data_folder: {PTYCHO_STATE['ptycho_data_folder']}")
    print(f"x_pixels: {PTYCHO_STATE['x_pixels']}")
    print(f"y_pixels: {PTYCHO_STATE['y_pixels']}")
