# ax_is_com.py
# Converted from ax_is_com.pro
# This file defines a shared state dictionary for the AX_ISEELS_DISPLAY widget,
# mimicking the IDL COMMON block 'AX_IS_COM'.

AX_IS_STATE = {
    # Placeholder for the main SDF structure
    'sdf': None,
    
    # ID of the ax_is_display widget
    'ax_is_id': None,
    
    # Filename
    'ax_is_file': '',
    
    # Energy array
    'ax_is_energy': None,
    
    # Data array
    'ax_is_data': None,
    
    # Raw data (before processing)
    'ax_is_raw': None,
    
    # Optical scattering data
    'ax_is_os': None,
    
    # Shell information
    'ax_is_shell': '',
    
    # Header information
    'header': '',
    
    # Dismiss flag/widget ID
    'ax_is_dismiss': None,
    
    # Wait flag/widget ID
    'ax_is_wait': None,
    
    # Auto flag
    'ax_is_auto': False
}

# To use this shared state in other modules, import the dictionary:
# from ax_is_com import AX_IS_STATE
#
# Example of accessing a value:
# filename = AX_IS_STATE['ax_is_file']
#
# Example of setting a value:
# AX_IS_STATE['ax_is_auto'] = True

if __name__ == "__main__":
    print("--- AX_IS_STATE Initial Values ---")
    for key, value in AX_IS_STATE.items():
        # Don't print large array placeholders
        if value is None or isinstance(value, (bool, int, float, str)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    AX_IS_STATE['ax_is_file'] = 'test.sdf'
    
    print("\n--- AX_IS_STATE Modified Values ---")
    print(f"ax_is_file: {AX_IS_STATE['ax_is_file']}")
