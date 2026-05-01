# ax_rgb_com.py
# Converted from ax_rgb_com.pro
# This file defines a shared state dictionary for the RGB composite widget,
# mimicking the IDL COMMON block 'AX_RGB_COM'.

AX_RGB_STATE = {
    # ID of the main widget
    'ax_rgb_id': None,
    
    # Buffer number for the Red channel
    'ax_rgb_red_ch': -1,
    
    # Buffer number for the Green channel
    'ax_rgb_green_ch': -1,
    
    # Buffer number for the Blue channel
    'ax_rgb_blue_ch': -1,
    
    # The resulting RGB image data (e.g., a numpy array)
    'ax_rgb_image': None,
    
    # Dismiss flag/widget ID
    'ax_rgb_dismiss': None
}

# To use this shared state in other modules, import the dictionary:
# from ax_rgb_com import AX_RGB_STATE
#
# Example of accessing a value:
# red_buffer = AX_RGB_STATE['ax_rgb_red_ch']
#
# Example of setting a value:
# AX_RGB_STATE['ax_rgb_red_ch'] = 1

if __name__ == "__main__":
    print("--- AX_RGB_STATE Initial Values ---")
    for key, value in AX_RGB_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    AX_RGB_STATE['ax_rgb_red_ch'] = 1
    AX_RGB_STATE['ax_rgb_green_ch'] = 2
    AX_RGB_STATE['ax_rgb_blue_ch'] = 3
    
    print("\n--- AX_RGB_STATE Modified Values ---")
    print(f"Red Channel Buffer: {AX_RGB_STATE['ax_rgb_red_ch']}")
    print(f"Green Channel Buffer: {AX_RGB_STATE['ax_rgb_green_ch']}")
    print(f"Blue Channel Buffer: {AX_RGB_STATE['ax_rgb_blue_ch']}")
