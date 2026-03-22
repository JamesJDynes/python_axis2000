import numpy as np
import struct
import os
from tkinter import filedialog

def xm1_load(file=None, nof=False, **kwargs):
    """
    Loads a 2D image from the XM-1 microscope format.
    
    The format is a simple binary file:
    - 4 bytes: width (integer)
    - 4 bytes: height (integer)
    - data: width * height * 2 bytes (unsigned 16-bit integers)
    """
    if not file:
        fltr = "*.*"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select XM-1 Image File",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # Read header: width and height
            width, height = struct.unpack('<2i', f.read(8))
            
            # Read data
            # Data type is unsigned 16-bit integer
            count = width * height
            data_flat = np.fromfile(f, dtype=np.uint16, count=count)
            
            # Reshape data
            # The order of reshape depends on how the data was written.
            # IDL is column-major, so if written from IDL, we might need order='F'.
            # If written from C/Python, it's likely row-major (order='C').
            # Let's assume row-major for now, as it's more common.
            # This would mean the array is (height, width).
            data = data_flat.reshape((height, width))

        # Create aXis structure
        # aXis uses (nx, ny) convention, so we need to transpose
        x = np.arange(width, dtype=np.float32)
        y = np.arange(height, dtype=np.float32)
        
        s = {
            't': '2d',
            'x': x,
            'y': y,
            'd': data.T, # Transpose from (height, width) to (width, height)
            'xl': 'X',
            'yl': 'Y',
            'dl': os.path.basename(file)
        }
        
        print(f"XM-1 image read from: {file}")
        return s

    except Exception as e:
        print(f"Error reading XM-1 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing xm1_load ---")

    # Create a dummy file
    dummy_file = "test_xm1.dat"
    width, height = 10, 20
    
    with open(dummy_file, "wb") as f:
        # Write header
        f.write(struct.pack('<2i', width, height))
        # Write data
        test_data = np.arange(width * height, dtype=np.uint16)
        f.write(test_data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = xm1_load()

    if result:
        print("\nSuccessfully loaded XM-1 file.")
        print(f"  Data shape: {result['d'].shape}")
        
        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (width, height)
        
        # Check if data is correct after transpose
        # Original flat data was 0, 1, 2...
        # Reshaped to (20, 10) -> result['d'][0,0] should be data[0,0] which is 0
        # Transposed to (10, 20) -> result['d'][0,0] is still 0.
        # result['d'][1,0] should be data[0,1] which is 1.
        assert result['d'][1, 0] == 1
        
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
