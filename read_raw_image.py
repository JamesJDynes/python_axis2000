# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
import os
from tkinter import filedialog, simpledialog

def read_raw_image(**kwargs):
    """
    Loads raw binary pixel data from a file and converts it into an aXis2000 2d data structure.
    The user must provide the image dimensions.
    """
    file_path = filedialog.askopenfilename(
        title="Select Raw Binary Image File",
        filetypes=[("Binary files", "*.bin"), ("All files", "*.*")]
    )
    
    if not file_path:
        print("File selection cancelled.")
        return 0

    try:
        # Get image dimensions from the user
        width = simpledialog.askinteger("Input", "Enter image width (X pixels):", minvalue=1)
        if width is None: return 0
        
        height = simpledialog.askinteger("Input", "Enter image height (Y pixels):", minvalue=1)
        if height is None: return 0
        
        # Ask for data type, default to float32
        # In IDL, a standard float is 32-bit.
        dtype_map = {'float32': np.float32, 'int16': np.int16, 'uint8': np.uint8}
        dtype_str = simpledialog.askstring("Input", "Enter data type (float32, int16, uint8):", initialvalue='float32')
        if dtype_str not in dtype_map:
            print(f"Invalid data type: {dtype_str}")
            return 0
        
        # Read the raw binary data from the file
        data_array = np.fromfile(file_path, dtype=dtype_map[dtype_str])
        
        # Check if the number of elements matches the expected size
        expected_elements = width * height
        if data_array.size != expected_elements:
            print(f"Warning: File size ({data_array.size} elements) does not match specified dimensions ({width}x{height}={expected_elements}).")
            # Truncate or pad if necessary, or just reshape and let it fail if sizes don't match
            data_array = data_array[:expected_elements]
            if data_array.size < expected_elements:
                data_array = np.pad(data_array, (0, expected_elements - data_array.size), 'constant')

        # Reshape the array. IDL's WRITEU writes in Fortran (column-major) order.
        data_array = data_array.reshape((width, height), order='F')

        x_axis = np.arange(width)
        y_axis = np.arange(height)
        
        # Create the aXis2000 structure
        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': data_array.astype(np.float32),
            'e': 0.0,
            'dl': os.path.basename(file_path),
            'xl': 'X-pixels',
            'yl': 'Y-pixels'
        }
        
        print(f"Loaded {width}x{height} raw image from: {os.path.basename(file_path)}")
        return s

    except Exception as e:
        print(f"Error loading raw image file: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing read_raw_image ---")
    
    # Create a dummy binary file for testing
    test_filename = "test_raw.bin"
    w, h = 10, 20
    # Create data in Fortran order to simulate IDL's WRITEU
    test_data = np.arange(w * h, dtype=np.float32).reshape((w, h), order='F')
    
    with open(test_filename, "wb") as f:
        f.write(test_data.tobytes(order='F'))
        
    print(f"Created dummy test file: {test_filename}")
    
    # Mock the dialogs for automated testing
    original_filedialog = filedialog.askopenfilename
    original_simpledialog_int = simpledialog.askinteger
    original_simpledialog_str = simpledialog.askstring
    
    filedialog.askopenfilename = lambda **kwargs: test_filename
    simpledialog.askinteger = lambda title, prompt, **kwargs: w if 'width' in prompt else h
    simpledialog.askstring = lambda title, prompt, **kwargs: 'float32'
    
    # Run the function
    loaded_data = read_raw_image()
    
    # Restore original functions
    filedialog.askopenfilename = original_filedialog
    simpledialog.askinteger = original_simpledialog_int
    simpledialog.askstring = original_simpledialog_str
    
    if loaded_data:
        print("\nSuccessfully loaded raw image data structure:")
        print(f"  Shape: {loaded_data['d'].shape}")
        assert loaded_data['d'].shape == (w, h)
        assert np.allclose(loaded_data['d'], test_data)
        print("Test passed.")
    else:
        print("Test failed.")
        
    os.remove(test_filename)
    print("\nTest complete.")
