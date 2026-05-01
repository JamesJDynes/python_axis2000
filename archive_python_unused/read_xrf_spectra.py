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

def read_xrf_spectra(file=None, nof=False, **kwargs):
    """
    Reads XRF spectra from an HDF5 file (likely APS format).
    Sums data from multiple detector channels if present.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select XRF Spectra HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Define data paths ---
            base_path = '/MAPS/'
            energy_path = base_path + 'energy'
            mca_arr_path = base_path + 'mca_arr'

            if energy_path not in hf or mca_arr_path not in hf:
                raise ValueError("Required datasets for XRF spectra not found.")

            # --- Read Data ---
            x_axis = hf[energy_path][:]
            mca_arr = hf[mca_arr_path][:]

            # The IDL code checks dimensions to see if it needs to sum detectors.
            # if t(0) eq 3 then mca_arr = total(mca_arr,1)
            # This means if it's 3D, sum along the first dimension.
            if mca_arr.ndim == 3:
                print("Summing data from multiple detector channels...")
                y_axis = np.sum(mca_arr, axis=0)
            else:
                y_axis = mca_arr
            
            # The result should be a 2D array (num_spectra, num_channels)
            # For a single spectrum, we'll take the first one.
            if y_axis.ndim > 1:
                print(f"Warning: Data contains {y_axis.shape[0]} spectra. Using the first one.")
                y_axis = y_axis[0, :]

        # --- Create aXis Structure ---
        fileshort = ax_name(file)[1]

        s = {
            't': '1d',
            'x': x_axis,
            'd': y_axis,
            'dn': y_axis.copy(),
            'xl': 'Energy (keV)',
            'yl': 'Counts',
            'dl': fileshort
        }
        
        return s

    except Exception as e:
        print(f"Error reading XRF spectra file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_xrf_spectra ---")

    # Create a dummy HDF5 file with 3 detector channels
    dummy_file = "test_xrf_spec.h5"
    with h5py.File(dummy_file, 'w') as hf:
        maps = hf.create_group('MAPS')
        maps.create_dataset('energy', data=np.linspace(0, 20, 2048))
        # Create 3D data: (n_detectors, n_spectra, n_channels)
        # We'll simulate 3 detectors, 1 spectrum, 2048 channels
        data = np.ones((3, 1, 2048))
        data[0,:,:] = 10 # Detector 1
        data[1,:,:] = 20 # Detector 2
        data[2,:,:] = 30 # Detector 3
        maps.create_dataset('mca_arr', data=data)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_xrf_spectra()

    if result:
        print("\nSuccessfully read XRF spectra file.")
        print(f"  Data points: {len(result['d'])}")
        
        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 2048
        # Check if the sum is correct (10 + 20 + 30 = 60)
        assert np.all(result['d'] == 60)
        print("  Summation verified.")
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
