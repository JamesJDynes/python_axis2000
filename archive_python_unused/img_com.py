# img_com.py
# Converted from img_com.pro
# This file defines a shared state dictionary for SPEM image display data,
# mimicking the IDL COMMON block 'IMG_COM'.

IMG_STATE = {
    # Size of image window
    'display_width': 0,
    'display_height': 0,
    
    # Size of image
    'image_width': 0,
    'image_height': 0,
    
    # Display level limits
    'black_level': 0.0,
    'white_level': 0.0,
    
    # Device coordinates of center of image
    'x_cent_d': 0.0,
    'y_cent_d': 0.0,
    
    # Zoom factors
    'x_zoom': 1.0,
    'y_zoom': 1.0,
    
    # 0=replicate (nearest), 1=interpolate (linear, etc.)
    'zoom_mode': 0,
    
    # Raw data being displayed (numpy array expected)
    'raw_data': None,
    
    # Scaled byte array of data to display (numpy array expected)
    'display_buff': None
}

# To use this shared state in other modules, import the dictionary:
# from img_com import IMG_STATE
#
# Example of accessing a value:
# width = IMG_STATE['image_width']
#
# Example of setting a value:
# IMG_STATE['image_width'] = 512

if __name__ == "__main__":
    print("--- IMG_STATE Initial Values ---")
    for key, value in IMG_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    IMG_STATE['image_width'] = 1024
    IMG_STATE['image_height'] = 1024
    IMG_STATE['x_zoom'] = 2.0
    
    print("\n--- IMG_STATE Modified Values ---")
    print(f"image_width: {IMG_STATE['image_width']}")
    print(f"image_height: {IMG_STATE['image_height']}")
    print(f"x_zoom: {IMG_STATE['x_zoom']}")
