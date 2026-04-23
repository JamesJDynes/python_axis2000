# nsrrc_peem_com.py
# Converted from nsrrc_peem_com.pro
# This file defines a shared state dictionary for the NSRRC SPEM/PEEM GUI,
# mimicking the IDL COMMON block 'PEEM_EVENT'.

PEEM_STATE = {
    # Top-level widget ID
    'PEEM_ID': None,
    
    # Main data structure or widget ID
    'NSRRC_PEEM': None,
    
    # Current path
    'PEEM_path': '',
    
    # Last file accessed
    'PEEM_lastfile': '',
    
    # Currently selected image index
    'PEEM_image': 0,
    
    # Image dimensions
    'PEEM_nx': 0,
    'PEEM_ny': 0,
    
    # Number of images in the stack
    'PEEM_nimg': 0,
    
    # Dark image data
    'PEEM_dark': None,
    
    # List of available gratings
    'PEEM_grating_list': [],
    
    # Currently selected grating
    'PEEM_grating': '',
    
    # Dwell time
    'PEEM_dwell': 0.0,
    
    # Pixel size
    'PEEM_pixel_size': 0.0,
    
    # Energy scan parameters
    'PEEM_E_step': 0.0,
    'PEEM_E_first': 0.0,
    'PEEM_E_last': 0.0
}

if __name__ == "__main__":
    print("--- PEEM_STATE Initial Values ---")
    for key, value in PEEM_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    PEEM_STATE['PEEM_path'] = '/data/nsrrc/'
    PEEM_STATE['PEEM_nimg'] = 100
    PEEM_STATE['PEEM_pixel_size'] = 20.0
    
    print("\n--- PEEM_STATE Modified Values ---")
    print(f"PEEM_path: {PEEM_STATE['PEEM_path']}")
    print(f"PEEM_nimg: {PEEM_STATE['PEEM_nimg']}")
    print(f"PEEM_pixel_size: {PEEM_STATE['PEEM_pixel_size']}")
