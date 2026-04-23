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

def read_nanomax_spectrum(file=None, nof=False, **kwargs):
    """
    Reads a MAX IV NanoMAX beamline spectrum from an HDF5 file.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select NanoMAX HDF5 Spectrum file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Define data paths ---
            energy_path = '/entry1/measurement/energy'
            intensity_path = '/entry1/measurement/sdd_sum'

            # --- Read Data ---
            if energy_path not in hf or intensity_path not in hf:
                raise ValueError("Required datasets for spectrum not found in HDF5 file.")
            
            x_axis = hf[energy_path][:]
            y_axis = hf[intensity_path][:]

        # --- Create aXis Structure ---
        fileshort = ax_name(file)[1]

        s = {
            't': '1d',
            'x': x_axis,
            'd': y_axis,
            'dn': y_axis.copy(),
            'xl': 'Energy (eV)',
            'yl': 'Intensity',
            'dl': fileshort
        }
        
        return s

    except Exception as e:
        print(f"Error reading NanoMAX HDF5 spectrum file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nanomax_spectrum ---")

    # Create a dummy HDF5 file
    dummy_file = "test_nanomax_spec.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        meas.create_dataset('energy', data=np.linspace(280, 290, 101))
        meas.create_dataset('sdd_sum', data=np.exp(-((np.linspace(280, 290, 101) - 285)**2) / 4))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_nanomax_spectrum()

    if result:
        print("\nSuccessfully read NanoMAX HDF5 spectrum.")
        print(f"  Data points: {len(result['d'])}")
        print(f"  Energy range: {result['x'][0]:.1f} to {result['x'][-1]:.1f}")

        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 101
        assert np.isclose(result['x'][0], 280.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
