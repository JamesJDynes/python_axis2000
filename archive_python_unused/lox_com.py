# lox_com.py
# Converted from lox_com.pro
# This file defines a shared state dictionary for the AX_LOX read-in widget,
# mimicking the IDL COMMON block 'lox_EVENT'.

LOX_STATE = {
    # Main lox data structure or widget ID
    'lox': None,
    
    # Top-level widget ID
    'lox_ID': None,
    
    # List of available channels
    'lox_Channel_List': [],
    
    # List of available images
    'lox_Image_list': [],
    
    # List of available regions
    'lox_Region_List': [],
    
    # Currently selected channel
    'lox_ch': None,
    
    # Currently selected region
    'lox_region': None,
    
    # Current path
    'lox_path': '',
    
    # Last file accessed
    'lox_lastfile': ''
}

# To use this shared state in other modules, import the dictionary:
# from lox_com import LOX_STATE
#
# Example of accessing a value:
# path = LOX_STATE['lox_path']
#
# Example of setting a value:
# LOX_STATE['lox_path'] = '/new/path/'

if __name__ == "__main__":
    print("--- LOX_STATE Initial Values ---")
    for key, value in LOX_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    LOX_STATE['lox_path'] = '/data/lox_files/'
    LOX_STATE['lox_lastfile'] = 'run_001.lox'
    LOX_STATE['lox_Channel_List'] = ['TEY', 'Diode']
    
    print("\n--- LOX_STATE Modified Values ---")
    print(f"lox_path: {LOX_STATE['lox_path']}")
    print(f"lox_lastfile: {LOX_STATE['lox_lastfile']}")
    print(f"lox_Channel_List: {LOX_STATE['lox_Channel_List']}")
