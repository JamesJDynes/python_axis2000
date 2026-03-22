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

def sav_hdfm(s=None, file=None):
    """
    Saves the current 3D data stack in HDF5 format, with each image
    slice as a separate dataset.

    This is a Python conversion of the IDL procedure SAV_HDFM. It uses
    the modern HDF5 format.

    Args:
        s (dict, optional): An aXis 3D data structure. If not provided,
                            the current buffer is used.
        file (str, optional): The path to the output file. If not provided,
                              a dialog is opened.
    """
    if not isinstance(s, dict) or s.get('t') != '3d':
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        try:
            s = AXIS_STATE.get('Data', [])[cur_buf]
        except (IndexError, TypeError):
            s = None
        
        if not isinstance(s, dict) or s.get('t') != '3d':
            print("Error: No valid 3D data structure provided or in current buffer.")
            return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save Multi-Image HDF5 file",
            initialdir=defpath,
            defaultextension=".hdf",
            filetypes=[("HDF5 files", "*.hdf *.h5"), ("All files", "*.*")]
        )
    
    if not file:
        axis_log("file name of zero length. Save aborted")
        return

    try:
        with h5py.File(file, 'w') as hf:
            # Create a main group for the stack
            entry = hf.create_group('aXis_stack')
            entry.attrs['title'] = s.get('dl', '')
            
            # --- Write Axes ---
            entry.create_dataset('x_axis', data=s.get('x', []))
            entry.create_dataset('y_axis', data=s.get('y', []))
            
            # --- Write each image slice as a separate dataset ---
            data_cube = s.get('d')
            z_axis = s.get('z', [])
            nx, ny, nz = data_cube.shape
            
            data_group = entry.create_group('data')
            data_group.attrs['z_axis_label'] = s.get('zl', 'Z')
            data_group.attrs['z_axis_values'] = z_axis

            for i in range(nz):
                # Get the 2D slice. Data is (nx, ny, nz)
                image_slice = data_cube[:, :, i]
                
                # Create a dataset for this slice
                dset_name = f'image_{i:04d}'
                img_dset = data_group.create_dataset(dset_name, data=image_slice)
                
                # Attach the z-value as an attribute to the slice
                if i < len(z_axis):
                    img_dset.attrs[s.get('zl', 'z_value')] = z_axis[i]

        print(f"Data successfully saved as multi-image HDF5 to '{file}'")

    except Exception as e:
        print(f"Error writing HDF5 file '{file}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sav_hdfm ---")

    # Create a dummy 3D aXis structure
    dummy_s = {
        't': '3d',
        'dl': 'Test HDF Stack',
        'xl': 'X', 'yl': 'Y', 'zl': 'Energy (eV)',
        'x': np.arange(10),
        'y': np.arange(5),
        'z': np.array([280.0, 281.0, 282.0]),
        'd': np.random.rand(10, 5, 3) # (nx, ny, nz)
    }
    dummy_file = "test_save_multi.hdf"

    # Mock the file dialog
    original_asksaveasfilename = filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    sav_hdfm(dummy_s)
    
    # Restore the original function
    filedialog.asksaveasfilename = original_asksaveasfilename

    # Verification
    print("\nVerifying output file...")
    try:
        with h5py.File(dummy_file, 'r') as hf:
            entry = hf['aXis_stack']
            assert entry.attrs['title'] == 'Test HDF Stack'
            
            data_group = entry['data']
            assert len(data_group.keys()) == 3 # Should be 3 images
            
            # Check one of the images
            img2 = data_group['image_0001']
            assert img2.shape == (10, 5)
            assert np.isclose(img2.attrs['Energy (eV)'], 281.0)
            
            print("Output file structure and metadata are correct.")
            print("Test passed.")

    except (FileNotFoundError, KeyError, AssertionError) as e:
        print(f"Test failed: HDF5 file content is incorrect. Error: {e}")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
