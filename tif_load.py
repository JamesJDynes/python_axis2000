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
from tkinter import filedialog
try:
    from PIL import Image
except ImportError:
    print("Pillow library not found. Please install it: pip install Pillow")
    Image = None

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def tif_load(values=False, **kwargs):
    """
    Loads a TIFF file and converts it into an aXis2000 2d data structure.
    
    Args:
        values (bool): If True, treats the file as raw data. If False,
                       it's treated as an image for display (not fully implemented).

    Returns:
        dict: An aXis '2d' data structure or 0 on failure.
    """
    if Image is None:
        print("Error: Pillow library is required to load TIFF files.")
        return 0

    file_path = filedialog.askopenfilename(
        title="Select TIFF file",
        filetypes=[("TIFF files", "*.tif *.tiff"), ("All files", "*.*")]
    )
    
    if not file_path:
        print("File selection cancelled.")
        return 0

    try:
        with Image.open(file_path) as img:
            # The user requested to "collapse the data back into the tif", meaning
            # an RGB graphics TIFF should just be treated as a standard 2D image.
            # Convert to 'L' (grayscale) to handle various modes like RGB, RGBA etc.
            if img.mode not in ('L', 'I', 'F'):
                 img = img.convert('L')

            data_array = np.array(img)

            # Transpose to match the (nx, ny) convention from the (rows, cols) of the image.
            data_array = data_array.T

        nx, ny = data_array.shape
        x_axis = np.arange(nx)
        y_axis = np.arange(ny)
        
        # Create the aXis2000 structure
        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': data_array.astype(np.float32),
            'e': 0.0, # Energy is unknown for a generic TIFF
            'dl': os.path.basename(file_path),
            'xl': 'X-pixels',
            'yl': 'Y-pixels'
        }
        
        print(f"Loaded {nx}x{ny} image from: {os.path.basename(file_path)}")
        return s

    except Exception as e:
        print(f"Error loading TIFF file: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    # This requires user interaction to select a file.
    print("--- Testing tif_load ---")

    # Create a dummy TIFF file for testing
    if Image:
        test_img_data = np.arange(256*256, dtype=np.uint16).reshape((256, 256))
        test_img = Image.fromarray(test_img_data)
        test_filename = "test_image.tif"
        test_img.save(test_filename)
        
        print(f"Created dummy test file: {test_filename}")
        print("Please select this file in the dialog to test the loader.")
        
        # To run the test, we need a Tkinter root window for the dialog
        root = tk.Tk()
        root.withdraw()
        
        loaded_data = tif_load()

        if loaded_data:
            print("\nSuccessfully loaded TIFF data structure:")
            print(f"  Type: {loaded_data['t']}")
            print(f"  Label: {loaded_data['dl']}")
            print(f"  Shape: {loaded_data['d'].shape}")
            assert loaded_data['d'].shape == (256, 256)
            print("Test passed.")
        else:
            print("Test failed or was cancelled.")

        root.destroy()
        os.remove(test_filename)
    else:
        print("Cannot run test because Pillow is not installed.")

    print("\nTest complete.")
