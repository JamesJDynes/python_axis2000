import numpy as np
import h5py
import os
from tkinter import filedialog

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

def read_nanomax_image(file=None, nof=False, **kwargs):
    """
    Reads a MAX IV NanoMAX beamline image from an HDF5 file.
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
            data_from_h5 = hf[data_path][:]
            ny, nx = data_from_h5.shape
            
            # Transpose to aXis convention (nx, ny)
            d = data_from_h5.T
            
            # Read energy
            energy = 0.0
            if energy_path in hf:
                energy = hf[energy_path][()] # [()] reads scalar dataset

        # --- Create Axes and Structure ---
        x_axis = np.arange(nx)
        y_axis = np.arange(ny)
        
        fileshort = ax_name(file)[1]

        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d.astype(float),
            'e': energy,
            'xl': 'x-pixels',
            'yl': 'y-pixels',
            'dl': fileshort
        }
        
        return s

    except Exception as e:
        print(f"Error reading NanoMAX HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nanomax_image ---")

    # Create a dummy HDF5 file
    dummy_file = "test_nanomax.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        # Create data with shape (ny, nx)
        meas.create_dataset('pilatus', data=np.arange(25 * 50).reshape(25, 50))
        
        inst = hf.create_group('/entry1/instrument/monochromator')
        inst.create_dataset('energy', data=712.5)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_nanomax_image()

    if result:
        print("\nSuccessfully read NanoMAX HDF5 file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']}")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (50, 25) # nx, ny
        assert np.isclose(result['e'], 712.5)
        # Check if transpose was correct
        # Original data at (y=24, x=49) is the last value.
        # After transpose, this is at (x=49, y=24).
        assert result['d'][49, 24] == (25 * 50) - 1
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
