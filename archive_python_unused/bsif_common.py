# bsif_common.py
# Converted from bsif_common.pro
# This file defines a shared state dictionary for BSIF (Binary Standard Image Format) data,
# mimicking the IDL COMMON block 'BSIF'.
# This is the longname version of bsif_com.py

BSIF_STATE = {
    # BSIF file format version number
    'version': 0,
    
    # First data record in file
    'first_data_record': 0,
    
    # Number of rows and columns in image
    'n_rows': 0,
    'n_cols': 0,
    
    # Number of data values at each pixel
    'n_data': 0,
    
    # Flags signaling top/bottom, left/right order (True/False)
    'x_normal': True,
    'y_normal': True,
    
    # Flag signaling 90 degree rotation (True/False)
    'rotated': False,
    
    # X range coordinates in user units
    'x_start': 0.0,
    'x_stop': 0.0,
    
    # Y range in user units
    'y_start': 0.0,
    'y_stop': 0.0,
    
    # Arrays with calibrated units (numpy arrays expected)
    'x_dist': None,
    'y_dist': None,
    
    # Data type
    'data_type': 0,
    
    # Data compression type (0 = No compression)
    'compression_type': 0,
    
    # Range of data (arrays of size n_data)
    'data_min': None,
    'data_max': None,
    
    # Title of image
    'image_title': '',
    
    # Title of X axis
    'x_title': '',
    
    # Title of Y axis
    'y_title': '',
    
    # Titles of data values (array of strings)
    'data_title': [],
    
    # User defined buffer
    'user_buffer': None,
    
    # The image data (n_cols, n_rows, n_data)
    'image_data': None
}

# To use this shared state in other modules, import the dictionary:
# from bsif_common import BSIF_STATE
#
# Example of accessing a value:
# rows = BSIF_STATE['n_rows']
#
# Example of setting a value:
# BSIF_STATE['n_rows'] = 100

if __name__ == "__main__":
    print("--- BSIF_STATE Initial Values ---")
    for key, value in BSIF_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    BSIF_STATE['n_rows'] = 256
    BSIF_STATE['n_cols'] = 256
    BSIF_STATE['image_title'] = "Test Image"
    
    print("\n--- BSIF_STATE Modified Values ---")
    print(f"n_rows: {BSIF_STATE['n_rows']}")
    print(f"n_cols: {BSIF_STATE['n_cols']}")
    print(f"image_title: {BSIF_STATE['image_title']}")
