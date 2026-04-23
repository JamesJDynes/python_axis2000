import numpy as np
import h5py
import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def get_string(prompt, val, **kwargs):
    """Gets a string from the user."""
    return simpledialog.askstring(prompt, prompt, initialvalue=val)

def read_xrf_stack_hdf5(file=None, nof=False, x_path=None, y_path=None, z_path=None, data_path=None, **kwargs):
    """
    Reads a generic XRF stack from an HDF5 file, with user-specified dataset paths.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Generic HDF5 Stack file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    # --- Get dataset paths from user if not provided ---
    if x_path is None:
        x_path = get_string(prompt='HDF5 path to X-axis data', val='/entry/data/X')
    if y_path is None:
        y_path = get_string(prompt='HDF5 path to Y-axis data', val='/entry/data/Y')
    if z_path is None:
        z_path = get_string(prompt='HDF5 path to Z-axis (Energy) data', val='/entry/data/Z')
    if data_path is None:
        data_path = get_string(prompt='HDF5 path to 3D Data Cube', val='/entry/data/data')

    if any(p is None for p in [x_path, y_path, z_path, data_path]):
        print("Cancelled.")
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Read Data and Axes from specified paths ---
            if x_path not in hf or y_path not in hf or z_path not in hf or data_path not in hf:
                raise ValueError("One or more specified HDF5 dataset paths were not found.")

            x_axis = hf[x_path][:]
            y_axis = hf[y_path][:]
            z_axis = hf[z_path][:]
            data_cube = hf[data_path][:]
            
            # --- Transpose data to aXis convention ---
            # Assume data is stored as (z, y, x) and needs to be (x, y, z)
            if data_cube.ndim == 3:
                d_transposed = data_cube.transpose(2, 1, 0)
            else:
                raise ValueError(f"Data at '{data_path}' is not 3-dimensional.")

        # --- Create aXis Structure ---
        s = {
            't': '3d',
            'x': x_axis,
            'y': y_axis,
            'z': z_axis,
            'd': d_transposed,
            'xl': 'X',
            'yl': 'Y',
            'zl': 'Energy',
            'dl': f"HDF5 Stack: {os.path.basename(file)}"
        }
        
        return s

    except Exception as e:
        print(f"Error reading generic HDF5 stack file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_xrf_stack_hdf5 ---")

    # Create a dummy HDF5 file
    dummy_file = "test_generic_stack.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry')
        data_grp = entry.create_group('data')
        # Create data with shape (z, y, x)
        data_grp.create_dataset('data', data=np.random.rand(10, 25, 50))
        data_grp.create_dataset('X', data=np.linspace(0, 10, 50))
        data_grp.create_dataset('Y', data=np.linspace(0, 5, 25))
        data_grp.create_dataset('Z', data=np.linspace(280, 290, 10))

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Simulate user entering dataset paths
    paths = iter(['/entry/data/X', '/entry/data/Y', '/entry/data/Z', '/entry/data/data'])
    simpledialog.askstring = lambda *args, **kwargs: next(paths)

    # Run the function
    result = read_xrf_stack_hdf5()

    if result:
        print("\nSuccessfully read generic HDF5 stack.")
        print(f"  Data shape: {result['d'].shape}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (50, 25, 10) # (nx, ny, nz)
        assert len(result['x']) == 50
        assert len(result['y']) == 25
        assert len(result['z']) == 10
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
