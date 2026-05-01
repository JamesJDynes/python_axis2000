# ax_display_ptycho_com.py
# Converted from ax_display_ptycho_com.pro
# This file defines a shared state dictionary for the ptychography display widget,
# mimicking the IDL COMMON block.

PTYCHO_STATE = {
    # ID of the main widget base
    'display_ptycho_par': None,
    
    # Path to the folder containing ptychography images
    'ptycho_folder': '',
    
    # List of all .tif filenames in the folder
    'ptycho_names': [],
    
    # List of filenames selected for processing (long or short dwell)
    'ptycho_filename_list': [],
    
    # 2D array for the bright field mask
    'ptycho_mask': None,
    
    # 2D array for the background image
    'ptycho_bgnd': None,
    
    # 2D array for the bright field (STXM) image
    'ptycho_bf': None,
    
    # Flag: 1 for long dwell, 0 for short
    'ptycho_long': 1,
    
    # Flag: 1 to subtract background, 0 to not
    'ptycho_sub': 1,
    
    # Flag: 1 for log display, 0 for linear
    'ptycho_log': 1,
    
    # Playback rate for the movie
    'ptycho_rate': 2,
    
    # Currently selected [x, y] pixel number
    'ptycho_xy_num': [0, 0],
    
    # Photon energy
    'ptycho_e': 0.0,
    
    # Zoom factor for the bright field display
    'ptycho_zoom': 20.0,
    
    # Flag indicating if the bright field image has been loaded
    'bf_loaded': 0
}

# To use this shared state in other modules, import the dictionary:
# from ax_display_ptycho_com import PTYCHO_STATE
#
# Example of accessing a value:
# folder = PTYCHO_STATE['ptycho_folder']
#
# Example of setting a value:
# PTYCHO_STATE['ptycho_rate'] = 5

if __name__ == "__main__":
    print("--- PTYCHO_STATE Initial Values ---")
    for key, value in PTYCHO_STATE.items():
        # Don't print large array placeholders
        if isinstance(value, (list, type(None))) and key.endswith('_list'):
             print(f"{key}: []")
        elif value is None or isinstance(value, (int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Numpy Array or Other Object>")
            
    # Demonstrate modifying the state
    PTYCHO_STATE['ptycho_e'] = 285.5
    
    print("\n--- PTYCHO_STATE Modified Values ---")
    print(f"ptycho_e: {PTYCHO_STATE['ptycho_e']}")
