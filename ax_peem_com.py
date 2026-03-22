# ax_peem_com.py
# Converted from ax_peem_com.pro
# This file defines a shared state dictionary for PEEM data processing,
# mimicking the IDL COMMON block 'AX_PEEM_COM'.

AX_PEEM_STATE = {
    # ID of the main widget
    'ax_peem_id': None,
    
    # Filename of the PEEM data
    'ax_peem_file': '',
    
    # Energy value
    'ax_peem_energy': 0.0,
    
    # Data array
    'ax_peem_data': None,
    
    # Header information
    'header': '',
    
    # Dismiss flag/widget ID
    'ax_peem_dismiss': None,
    
    # Wait flag/widget ID
    'ax_peem_wait': None,
    
    # Auto flag
    'ax_peem_auto': False,
    
    # Threshold value
    'ax_peem_threshold': 0.0,
    
    # Number of pixels
    'ax_peem_npixels': 0,
    
    # X size of the image
    'ax_peem_xsize': 0,
    
    # Y size of the image
    'ax_peem_ysize': 0
}

# To use this shared state in other modules, import the dictionary:
# from ax_peem_com import AX_PEEM_STATE
#
# Example of accessing a value:
# filename = AX_PEEM_STATE['ax_peem_file']
#
# Example of setting a value:
# AX_PEEM_STATE['ax_peem_threshold'] = 128.0

if __name__ == "__main__":
    print("--- AX_PEEM_STATE Initial Values ---")
    for key, value in AX_PEEM_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    AX_PEEM_STATE['ax_peem_file'] = 'peem_data.tif'
    
    print("\n--- AX_PEEM_STATE Modified Values ---")
    print(f"ax_peem_file: {AX_PEEM_STATE['ax_peem_file']}")
