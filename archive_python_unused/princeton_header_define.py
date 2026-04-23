# princeton_header_define.py
# Converted from princeton_header_define.pro

def princeton_header_define():
    """
    Returns a dictionary representing the Princeton Instruments header structure.
    
    This is a Python conversion of the IDL procedure that defines the
    princeton_header named structure.
    
    Returns:
        dict: A dictionary containing the header fields initialized to default values.
    """
    
    header = {
        'width': 0,
        'height': 0,
        'num_frames': 0,
        'exposure_time': 0.0,
        'color_mode': 0,
        'bits_per_pixel': 0,
        'image_format': 0,
        'shutter_mode': 0,
        'trig_mode': 0,
        'focus_mode': 0,
        'use_bkg': 0,
        'bkg_loc': "",
        'use_flat': 0,
        'flat_loc': "",
        'use_mask': 0,
        'mask_loc': "",
        'use_hot': 0,
        'hot_loc': "",
        'use_bias': 0,
        'bias_loc': "",
        'bias_level': 0.0,
        'use_dark': 0,
        'dark_loc': "",
        'dark_level': 0.0,
        'readout_mode': 0,
        'window_x': 0,
        'window_y': 0,
        'window_width': 0,
        'window_height': 0,
        'comment': ""
    }
    
    return header

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing princeton_header_define ---")
    
    # Call the function to get the initialized structure
    header_struct = princeton_header_define()
    
    # Verify a few key fields
    print(f"width: {header_struct['width']}")
    print(f"exposure_time: {header_struct['exposure_time']}")
    print(f"bkg_loc: '{header_struct['bkg_loc']}'")
    
    assert header_struct['width'] == 0
    assert header_struct['exposure_time'] == 0.0
    assert header_struct['bkg_loc'] == ""
    
    print("\nTest passed. Header structure initialized with default values.")
