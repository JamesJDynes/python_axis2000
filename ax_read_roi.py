import struct
import numpy as np
from tkinter import filedialog

def ax_read_roi(filename=None, silent=False):
    """
    Reads a binary aXis2000 ROI file (*.roi).
    
    The file format is:
    - 4 bytes: long integer for n_i_roi (number of main ROI indices)
    - 4 bytes: long integer for n_i0_roi (number of background ROI indices)
    - n_i_roi * 4 bytes: array of main ROI indices
    - n_i0_roi * 4 bytes: array of background ROI indices
    
    Args:
        filename (str, optional): The path to the .roi file. If not provided,
                                  a file dialog is opened.
        silent (bool): If True, suppress print statements.
        
    Returns:
        tuple: A tuple containing (i_roi, i0_roi), where each element is a
               NumPy array of indices. Returns (None, None) on failure.
    """
    
    if not filename:
        filename = filedialog.askopenfilename(
            title="Select ROI file",
            filetypes=[("ROI files", "*.roi"), ("All files", "*.*")]
        )
        
    if not filename:
        if not silent:
            print("ROI file selection cancelled.")
        return None, None

    try:
        with open(filename, 'rb') as f:
            # Read the header (two 4-byte integers)
            # The '<' specifies little-endian byte order, common for IDL on x86.
            # '2i' specifies two signed integers.
            header = f.read(8)
            if len(header) < 8:
                if not silent:
                    print("Error: ROI file is too small to contain a valid header.")
                return None, None
                
            n_i_roi, n_i0_roi = struct.unpack('<2i', header)
            
            if not silent:
                print(f"n_i_roi: {n_i_roi}, n_i0_roi: {n_i0_roi}")
            
            # Read the main ROI indices
            i_roi = None
            if n_i_roi > 0:
                i_roi = np.fromfile(f, dtype=np.int32, count=n_i_roi)
                # Note: IDL on Windows might use a different byte order.
                # If data looks wrong, try changing dtype to '>i4' for big-endian.
            
            # Read the background ROI indices
            i0_roi = None
            if n_i0_roi > 0:
                i0_roi = np.fromfile(f, dtype=np.int32, count=n_i0_roi)
                
            # If i_roi was read and i0_roi was not, i0_roi defaults to i_roi
            if i_roi is not None and i0_roi is None and n_i0_roi == 0:
                i0_roi = i_roi
                
            return i_roi, i0_roi
            
    except Exception as e:
        if not silent:
            print(f"An error occurred while reading the ROI file: {e}")
        return None, None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_read_roi ---")
    
    # 1. Create a dummy ROI file
    dummy_roi_file = "test.roi"
    n1, n2 = 5, 3
    roi1_data = np.arange(n1, dtype=np.int32)
    roi2_data = np.arange(n2, dtype=np.int32) * 10
    
    try:
        with open(dummy_roi_file, 'wb') as f:
            # Write header
            f.write(struct.pack('<2i', n1, n2))
            # Write data
            f.write(roi1_data.tobytes())
            f.write(roi2_data.tobytes())
            
        print(f"Created dummy file '{dummy_roi_file}' for testing.")
        
        # 2. Test the function
        # Mock the file dialog to return our dummy file
        filedialog.askopenfilename = lambda **kwargs: dummy_roi_file
        
        i_roi, i0_roi = ax_read_roi()
        
        # 3. Verify the results
        if i_roi is not None and i0_roi is not None:
            print("\nSuccessfully read ROI data:")
            print(f"  i_roi: {i_roi}")
            print(f"  i0_roi: {i0_roi}")
            
            assert np.array_equal(i_roi, roi1_data)
            assert np.array_equal(i0_roi, roi2_data)
            
            print("\nTest passed.")
        else:
            print("\nTest failed.")
            
    finally:
        # 4. Cleanup
        import os
        if os.path.exists(dummy_roi_file):
            os.remove(dummy_roi_file)
