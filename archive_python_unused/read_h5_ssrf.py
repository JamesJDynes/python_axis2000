import numpy as np
import h5py
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_h5_ssrf(file=None, nof=False, **kwargs):
    """
    Reads SSRF HDF5 data files, which can be 2D images or 3D stacks.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select SSRF HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Find the main data entry ---
            # The structure is typically /entry/data/data
            data_path = '/entry/data/data'
            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found in HDF5 file.")
            
            data_dset = hf[data_path]
            data = data_dset[:]
            
            # --- Determine if it's a 2D or 3D scan ---
            if data.ndim == 3:
                # --- 3D Stack ---
                # Data shape is (z, y, x)
                nz, ny, nx = data.shape
                
                # Get axes
                x_axis = hf['/entry/data/X'][:]
                y_axis = hf['/entry/data/Y'][:]
                z_axis = hf['/entry/data/Z'][:]
                
                # Transpose to aXis convention (x, y, z)
                d_transposed = data.transpose(2, 1, 0)
                
                s = {
                    't': '3d',
                    'x': x_axis,
                    'y': y_axis,
                    'z': z_axis,
                    'd': d_transposed.astype(float),
                    'xl': hf['/entry/data/X'].attrs.get('units', b'').decode('utf-8'),
                    'yl': hf['/entry/data/Y'].attrs.get('units', b'').decode('utf-8'),
                    'zl': hf['/entry/data/Z'].attrs.get('units', b'').decode('utf-8'),
                    'dl': hf['/entry'].attrs.get('title', b'').decode('utf-8') or os.path.basename(file)
                }

            elif data.ndim == 2:
                # --- 2D Image ---
                # Data shape is (y, x)
                ny, nx = data.shape
                
                # Get axes
                x_axis = hf['/entry/data/X'][:]
                y_axis = hf['/entry/data/Y'][:]
                
                # Transpose to aXis convention (x, y)
                d_transposed = data.T
                
                s = {
                    't': '2d',
                    'x': x_axis,
                    'y': y_axis,
                    'd': d_transposed.astype(float),
                    'xl': hf['/entry/data/X'].attrs.get('units', b'').decode('utf-8'),
                    'yl': hf['/entry/data/Y'].attrs.get('units', b'').decode('utf-8'),
                    'dl': hf['/entry'].attrs.get('title', b'').decode('utf-8') or os.path.basename(file)
                }
            else:
                raise ValueError(f"Unsupported data dimension: {data.ndim}")

        return s

    except Exception as e:
        print(f"Error reading SSRF HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_h5_ssrf ---")

    # --- Test 1: 3D Stack ---
    print("\n1. Testing 3D Stack file...")
    dummy_file_3d = "test_ssrf_3d.h5"
    with h5py.File(dummy_file_3d, 'w') as hf:
        entry = hf.create_group('entry')
        entry.attrs['title'] = 'Test 3D Stack'
        data_grp = entry.create_group('data')
        
        data_grp.create_dataset('data', data=np.random.rand(10, 25, 50)) # z, y, x
        x_dset = data_grp.create_dataset('X', data=np.linspace(0, 10, 50))
        x_dset.attrs['units'] = 'um'
        y_dset = data_grp.create_dataset('Y', data=np.linspace(0, 5, 25))
        y_dset.attrs['units'] = 'um'
        z_dset = data_grp.create_dataset('Z', data=np.linspace(280, 290, 10))
        z_dset.attrs['units'] = 'eV'

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file_3d

    result_3d = read_h5_ssrf()
    if result_3d:
        assert result_3d['t'] == '3d'
        assert result_3d['d'].shape == (50, 25, 10) # nx, ny, nz
        assert result_3d['xl'] == 'um'
        print("  Test 1 passed.")

    # --- Test 2: 2D Image ---
    print("\n2. Testing 2D Image file...")
    dummy_file_2d = "test_ssrf_2d.h5"
    with h5py.File(dummy_file_2d, 'w') as hf:
        entry = hf.create_group('entry')
        entry.attrs['title'] = 'Test 2D Image'
        data_grp = entry.create_group('data')
        
        data_grp.create_dataset('data', data=np.random.rand(25, 50)) # y, x
        x_dset = data_grp.create_dataset('X', data=np.linspace(0, 10, 50))
        y_dset = data_grp.create_dataset('Y', data=np.linspace(0, 5, 25))

    filedialog.askopenfilename = lambda **kwargs: dummy_file_2d
    result_2d = read_h5_ssrf()
    if result_2d:
        assert result_2d['t'] == '2d'
        assert result_2d['d'].shape == (50, 25) # nx, ny
        print("  Test 2 passed.")

    # Cleanup
    for f in [dummy_file_3d, dummy_file_2d]:
        if os.path.exists(f):
            os.remove(f)

    print("\nTest complete.")
