import numpy as np
import h5py
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_h5_ptycho(file=None, nof=False, **kwargs):
    """
    Reads a ptychography data cube from an HDF5 file.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Ptychography HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # Find the main entry group (e.g., 'entry1')
            entry_key = next(iter(hf.keys()))
            
            # --- Read Data ---
            # Data shape is (num_scans, y_pixels, x_pixels)
            data = hf[f'/{entry_key}/data/data'][:]
            
            # --- Read Metadata and Axes ---
            # Scan positions (x, y) for each scan point
            positions = hf[f'/{entry_key}/instrument/positioner/translation'][:]
            x_axis = positions[:, 0]
            y_axis = positions[:, 1]
            
            # The third axis is the scan number
            num_scans = data.shape[0]
            z_axis = np.arange(num_scans)
            
            # Get energy and dwell time from attributes
            energy = hf[f'/{entry_key}/instrument/monochromator'].attrs.get('energy', 0.0)
            dwell = hf[f'/{entry_key}/measurement'].attrs.get('preset', 0.0) # Or 'live_time'

            # --- Reshape and Transpose Data ---
            # The IDL code reshapes the data. Let's analyze:
            # reform(data, n_elements(x), n_elements(y), n_elements(z))
            # This implies the final shape should be (nx, ny, nz).
            # However, ptycho data is typically (num_scans, y_pixels, x_pixels).
            # Let's assume the goal is to create a stack of diffraction patterns.
            # The axes would be detector_x, detector_y, and scan_number.
            
            # For this conversion, let's match the likely intent of creating
            # a standard aXis 3D stack.
            # Hyperspy loads as (scan_y, scan_x, det_y, det_x) if it's a 4D-STEM dataset.
            # This file seems to be a series of 2D patterns.
            # Let's assume the axes are (scan_number, detector_y, detector_x)
            
            nz, ny, nx = data.shape
            
            # Transpose to aXis convention (x, y, z)
            d_transposed = data.transpose(2, 1, 0)
            
            # The x and y axes should be detector pixel coordinates
            x_axis_det = np.arange(nx)
            y_axis_det = np.arange(ny)

            # --- Create aXis Structure ---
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
                'dl': f"{os.path.basename(file)} - Ptycho Cube",
                # Store scan positions as extra data
                'scan_x': x_axis,
                'scan_y': y_axis
            }
        
        return s

    except Exception as e:
        print(f"Error reading Ptycho HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_h5_ptycho ---")

    # Create a dummy HDF5 file
    dummy_file = "test_ptycho.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry1')
        data_grp = entry.create_group('data')
        # Create data with shape (num_scans, y_pixels, x_pixels)
        data_grp.create_dataset('data', data=np.random.rand(10, 64, 64))
        
        inst_grp = entry.create_group('instrument')
        pos_grp = inst_grp.create_group('positioner')
        pos_grp.create_dataset('translation', data=np.random.rand(10, 2)) # 10 (x,y) pairs
        
        mono = inst_grp.create_group('monochromator')
        mono.attrs['energy'] = 500.0
        
        meas = entry.create_group('measurement')
        meas.attrs['preset'] = 0.1 # dwell time

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_h5_ptycho()

    if result:
        print("\nSuccessfully read Ptycho HDF5 file.")
        print(f"  Result type: {result['t']}")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (64, 64, 10) # (nx, ny, nz)
        assert np.isclose(result['e'], 500.0)
        assert len(result['scan_x']) == 10
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
