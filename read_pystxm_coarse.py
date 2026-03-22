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

def read_pystxm_coarse(file=None, nof=False, **kwargs):
    """
    Reads a pySTXM coarse scan from an HDF5 file.
    This is typically a 1D scan (e.g., spectrum or line scan).
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select pySTXM Coarse Scan HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Define data paths ---
            # The main entry is usually 'entry1'
            entry_key = next(iter(hf.keys()))
            base_path = f'/{entry_key}/measurement/'

            # The X-axis could be 'samx' (for a spatial scan) or 'energy'
            if base_path + 'samx' in hf:
                x_axis_path = base_path + 'samx'
                xl = 'Position'
            elif base_path + 'energy' in hf:
                x_axis_path = base_path + 'energy'
                xl = 'Energy (eV)'
            else:
                raise ValueError("Could not find a valid X-axis dataset ('samx' or 'energy').")

            intensity_path = base_path + 'sdd_sum'
            if intensity_path not in hf:
                raise ValueError(f"Intensity dataset '{intensity_path}' not found.")

            # --- Read Data ---
            x_axis = hf[x_axis_path][:]
            y_axis = hf[intensity_path][:]

        # --- Create aXis Structure ---
        fileshort = ax_name(file)[1]

        s = {
            't': '1d',
            'x': x_axis,
            'd': y_axis,
            'dn': y_axis.copy(),
            'xl': xl,
            'yl': 'Intensity',
            'dl': fileshort
        }
        
        return s

    except Exception as e:
        print(f"Error reading pySTXM coarse scan file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_pystxm_coarse ---")

    # Create a dummy HDF5 file for a coarse energy scan
    dummy_file = "test_pystxm_coarse.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        meas.create_dataset('energy', data=np.linspace(280, 290, 101))
        meas.create_dataset('sdd_sum', data=np.sin(np.linspace(0, 2*np.pi, 101)))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_pystxm_coarse()

    if result:
        print("\nSuccessfully read pySTXM coarse scan.")
        print(f"  Data points: {len(result['d'])}")
        print(f"  X-axis label: {result['xl']}")

        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 101
        assert result['xl'] == 'Energy (eV)'
        assert np.isclose(result['x'][0], 280.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
