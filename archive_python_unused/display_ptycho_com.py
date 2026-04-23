# display_ptycho_com.py
# Converted from display_ptycho_com.pro
# This file defines a shared state dictionary for ptychography display data,
# mimicking the IDL COMMON block 'ptycho_com'.

PTYCHO_STATE = {
    # Labels for events
    'display_ptycho_par': None,
    
    # Folder containing ptychography data
    'ptycho_data_folder': '',
    
    # A long integer value (purpose unclear from context)
    'ptycho_long': 0,
    
    # Dimensions in pixels
    'x_pixels': 0,
    'y_pixels': 0,
    
    # Size of pixels (e.g., in nm)
    'pixel_size': 0.0
}

# To use this shared state in other modules, import the dictionary:
# from display_ptycho_com import PTYCHO_STATE
#
# Example of accessing a value:
# x_dim = PTYCHO_STATE['x_pixels']
#
# Example of setting a value:
# PTYCHO_STATE['x_pixels'] = 512

if __name__ == "__main__":
    print("--- PTYCHO_STATE Initial Values ---")
    for key, value in PTYCHO_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    PTYCHO_STATE['ptycho_data_folder'] = '/data/ptycho/run1'
    PTYCHO_STATE['x_pixels'] = 1024
    PTYCHO_STATE['y_pixels'] = 1024
    PTYCHO_STATE['pixel_size'] = 5.0
    
    print("\n--- PTYCHO_STATE Modified Values ---")
    print(f"ptycho_data_folder: {PTYCHO_STATE['ptycho_data_folder']}")
    print(f"x_pixels: {PTYCHO_STATE['x_pixels']}")
    print(f"y_pixels: {PTYCHO_STATE['y_pixels']}")
    print(f"pixel_size: {PTYCHO_STATE['pixel_size']}")
