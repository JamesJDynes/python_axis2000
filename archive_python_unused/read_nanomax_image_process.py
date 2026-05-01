import numpy as np
import h5py
import os
import matplotlib.pyplot as plt
from tkinter import filedialog, simpledialog, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def read_nanomax_image_process(file=None, nof=False, **kwargs):
    """
    Reads a MAX IV NanoMAX beamline image, selects an ROI, and applies a threshold.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select NanoMAX HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Read Data and Metadata ---
            data_path = '/entry1/measurement/pilatus'
            energy_path = '/entry1/instrument/monochromator/energy'

            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found in HDF5 file.")
            
            # Data is stored as (ny, nx)
            data_full = hf[data_path][:]
            ny_full, nx_full = data_full.shape
            
            # Read energy
            energy = 0.0
            if energy_path in hf:
                energy = hf[energy_path][()]

        # --- Display Image and Select ROI ---
        print("Displaying full image. Please click top-left and bottom-right of ROI.")
        
        fig, ax = plt.subplots()
        # Transpose for display to match aXis convention (nx, ny)
        ax.imshow(data_full.T, origin='lower', aspect='equal')
        ax.set_title("Click Top-Left and Bottom-Right of ROI")
        
        points = plt.ginput(2, timeout=-1)
        plt.close(fig)
        
        if len(points) < 2:
            print("ROI selection cancelled. Using full image.")
            x1, y1 = 0, 0
            x2, y2 = nx_full - 1, ny_full - 1
        else:
            x1, y1 = points[0]
            x2, y2 = points[1]
            
            # Ensure coordinates are ordered and within bounds
            ix1 = int(max(0, min(x1, x2)))
            ix2 = int(min(nx_full - 1, max(x1, x2)))
            iy1 = int(max(0, min(y1, y2)))
            iy2 = int(min(ny_full - 1, max(y1, y2)))
            
            print(f"Selected ROI: X[{ix1}:{ix2}], Y[{iy1}:{iy2}]")

        # --- Extract ROI ---
        # data_full is (ny, nx). We need to slice [iy1:iy2+1, ix1:ix2+1]
        # Then transpose to (nx, ny) for aXis convention
        data_roi = data_full[iy1:iy2+1, ix1:ix2+1].T
        
        # --- Apply Threshold ---
        threshold = get_num(prompt="Enter threshold value (counts)", val=10.0)
        if threshold is not None:
            data_roi[data_roi < threshold] = 0.0
            print(f"Applied threshold: < {threshold} set to 0.")

        # --- Create Axes and Structure ---
        nx_roi, ny_roi = data_roi.shape
        x_axis = np.arange(nx_roi)
        y_axis = np.arange(ny_roi)
        
        fileshort = ax_name(file)[1]

        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': data_roi.astype(float),
            'e': energy,
            'xl': 'x-pixels',
            'yl': 'y-pixels',
            'dl': f"{fileshort} ROI"
        }
        
        return s

    except Exception as e:
        print(f"Error reading/processing NanoMAX file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nanomax_image_process ---")

    # Create a dummy HDF5 file
    dummy_file = "test_nanomax_proc.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        # Create 100x100 data with a gradient
        data = np.arange(10000).reshape(100, 100)
        meas.create_dataset('pilatus', data=data)
        
        inst = hf.create_group('/entry1/instrument/monochromator')
        inst.create_dataset('energy', data=712.5)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Mock user input
    # 1. ROI selection: (10, 10) to (20, 20)
    # 2. Threshold: 150.0
    
    # Mock plt.ginput to return fixed points
    original_ginput = plt.ginput
    plt.ginput = lambda *args, **kwargs: [(10, 10), (20, 20)]
    
    # Mock simpledialog to return threshold
    simpledialog.askfloat = lambda *args, **kwargs: 150.0

    # Run the function
    result = read_nanomax_image_process()
    
    # Restore mocks
    plt.ginput = original_ginput

    if result:
        print("\nSuccessfully processed NanoMAX image.")
        print(f"  ROI Data shape: {result['d'].shape}")
        
        # Verification
        # ROI is 10 to 20 inclusive -> 11 pixels
        assert result['d'].shape == (11, 11)
        
        # Check thresholding
        # The data in the ROI (transposed) corresponds to original data[10:21, 10:21]
        # Original values around (10,10) are ~1010.
        # Wait, data is arange(10000).reshape(100,100).
        # row 10 starts at 1000. So data[10,10] is 1010.
        # All values in this ROI are > 150, so none should be zeroed.
        # Let's try a higher threshold to verify zeroing.
        
        # Re-run with higher threshold
        simpledialog.askfloat = lambda *args, **kwargs: 1200.0
        result2 = read_nanomax_image_process()
        
        # data[10,10] is 1010. Threshold is 1200. Should be 0.
        # In result (transposed), this is at [0,0]
        print(f"  Value at [0,0] with threshold 1200: {result2['d'][0,0]}")
        assert result2['d'][0, 0] == 0.0
        
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
