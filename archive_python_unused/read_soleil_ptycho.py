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

def read_soleil_ptycho(file=None, nof=False, **kwargs):
    """
    Reads a SOLEIL HERMES ptychography data cube from an HDF5 file.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select SOLEIL Ptycho HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Define data paths ---
            # The main entry is usually 'entry_0000' or similar
            entry_key = next(iter(hf.keys()))
            
            data_path = f'/{entry_key}/measurement/pilatus_1/data'
            energy_path = f'/{entry_key}/instrument/monochromator/energy'
            samx_path = f'/{entry_key}/measurement/sam_x'
            samy_path = f'/{entry_key}/measurement/sam_y'

            # --- Read Data ---
            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found.")
            
            # Data shape is (num_scans, y_pixels, x_pixels)
            data = hf[data_path][:]
            
            # --- Read Metadata and Axes ---
            x_axis_scan = hf[samx_path][:] if samx_path in hf else np.array([])
            y_axis_scan = hf[samy_path][:] if samy_path in hf else np.array([])
            
            num_scans = data.shape[0]
            z_axis = np.arange(num_scans)
            
            energy = hf[energy_path][()] if energy_path in hf else 0.0

            # --- Reshape and Transpose Data ---
            nz, ny, nx = data.shape
            
            # Transpose from (scan, y, x) to aXis convention (x, y, scan)
            d_transposed = data.transpose(2, 1, 0)
            
            x_axis_det = np.arange(nx)
            y_axis_det = np.arange(ny)

            # --- Create aXis Structure ---
            fileshort = ax_name(file)[1]
            
            s = {
                't': '3d',
                'x': x_axis_det,
                'y': y_axis_det,
                'z': z_axis, # Scan number
                'd': d_transposed.astype(float),
                'e': energy,
                'xl': 'Detector X (pixels)',
                'yl': 'Detector Y (pixels)',
                'zl': 'Scan Number',
                'dl': f"{fileshort} - Ptycho Cube",
                # Store scan positions as extra data
                'scan_x': x_axis_scan,
                'scan_y': y_axis_scan
            }
        
        return s

    except Exception as e:
        print(f"Error reading SOLEIL Ptycho HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_soleil_ptycho ---")

    # Create a dummy HDF5 file
    dummy_file = "test_soleil_ptycho.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry_0000')
        meas = entry.create_group('measurement')
        # Create data with shape (num_scans, y_pixels, x_pixels)
        meas.create_dataset('pilatus_1/data', data=np.random.rand(10, 64, 64))
        meas.create_dataset('sam_x', data=np.linspace(0, 1, 10))
        meas.create_dataset('sam_y', data=np.linspace(0, 1, 10))
        
        inst = entry.create_group('instrument/monochromator')
        inst.create_dataset('energy', data=950.0)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_soleil_ptycho()

    if result:
        print("\nSuccessfully read SOLEIL Ptycho HDF5 file.")
        print(f"  Result type: {result['t']}")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (64, 64, 10) # (nx, ny, nz)
        assert np.isclose(result['e'], 950.0)
        assert len(result['scan_x']) == 10
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
