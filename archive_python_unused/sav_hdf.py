import numpy as np
import h5py
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def sav_hdf(s=None, file=None):
    """
    Saves the current data set in HDF5 format.

    This is a Python conversion of the IDL procedure SAV_HDF. It saves
    the data in the HDF5 format, which is more modern than the original HDF4.

    Args:
        s (dict, optional): An aXis data structure. If not provided,
                            the current buffer is used.
        file (str, optional): The path to the output file. If not provided,
                              a dialog is opened.
    """
    if not isinstance(s, dict) or 't' not in s:
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        try:
            s = AXIS_STATE.get('Data', [])[cur_buf]
        except (IndexError, TypeError):
            s = None
        
        if not isinstance(s, dict) or 't' not in s:
            print("Error: No valid data structure provided or in current buffer.")
            return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save HDF5 file",
            initialdir=defpath,
            defaultextension=".hdf",
            filetypes=[("HDF5 files", "*.hdf *.h5"), ("All files", "*.*")]
        )
    
    if not file:
        axis_log("file name of zero length. Save aborted")
        return

    try:
        with h5py.File(file, 'w') as hf:
            # Create a main group
            entry = hf.create_group('aXis_data')
            
            # --- Write main data and its attributes ---
            data_dset = entry.create_dataset('data', data=s.get('d'))
            data_dset.attrs['title'] = s.get('dl', '')
            data_dset.attrs['signal_units'] = s.get('yl', '') # 'yl' is intensity units
            
            # --- Write axes and their attributes ---
            if 'x' in s:
                x_dset = entry.create_dataset('x_axis', data=s['x'])
                x_dset.attrs['label'] = s.get('xl', 'X')
            
            if 'y' in s and s.get('t') != '1d': # y-axis for 2D/3D data
                y_dset = entry.create_dataset('y_axis', data=s['y'])
                y_dset.attrs['label'] = s.get('yl', 'Y')

            if 'z' in s and s.get('t') == '3d': # z-axis for 3D data
                z_dset = entry.create_dataset('z_axis', data=s['z'])
                z_dset.attrs['label'] = s.get('zl', 'Z')

        print(f"Data successfully saved in HDF5 format to '{file}'")

    except Exception as e:
        print(f"Error writing HDF5 file '{file}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sav_hdf ---")

    # Create a dummy 2D aXis structure
    dummy_s = {
        't': '2d',
        'dl': 'Test HDF Image',
        'xl': 'X-Axis (pixels)',
        'yl': 'Y-Axis (pixels)',
        'x': np.arange(10),
        'y': np.arange(5),
        'd': np.random.rand(10, 5) # (nx, ny)
    }
    dummy_file = "test_save.hdf"

    # Mock the file dialog
    original_asksaveasfilename = filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    sav_hdf(dummy_s)
    
    # Restore the original function
    filedialog.asksaveasfilename = original_asksaveasfilename

    # Verification
    print("\nVerifying output file...")
    try:
        with h5py.File(dummy_file, 'r') as hf:
            assert 'aXis_data' in hf
            entry = hf['aXis_data']
            
            # Check data and attributes
            assert 'data' in entry
            assert entry['data'].shape == (10, 5)
            assert entry['data'].attrs['title'] == 'Test HDF Image'
            
            # Check axes
            assert 'x_axis' in entry
            assert len(entry['x_axis']) == 10
            assert entry['x_axis'].attrs['label'] == 'X-Axis (pixels)'
            
            assert 'y_axis' in entry
            assert len(entry['y_axis']) == 5
            
            print("Output file content is correct.")
            print("Test passed.")

    except (FileNotFoundError, KeyError, AssertionError) as e:
        print(f"Test failed: HDF5 file content is incorrect. Error: {e}")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
