import numpy as np
import h5py
import os
from tkinter import filedialog

def soleil_ptycho_bgnd(file=None, nof=False, **kwargs):
    """
    Reads a SOLEIL HERMES ptychography background file from an HDF5 file.
    (This is functionally identical to read_soleil_ptycho_bgnd).
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select SOLEIL Ptycho Background HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # Find the main entry group (e.g., 'entry_0000')
            entry_key = next(iter(hf.keys()))
            
            data_path = f'/{entry_key}/measurement/pilatus_1/data'

            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found.")
            
            # The background is expected to be a 2D image
            background_data = hf[data_path][:]
            
            if background_data.ndim != 2:
                print(f"Warning: Expected a 2D background image, but data has {background_data.ndim} dimensions. Using the first slice.")
                background_data = background_data[0, :, :]

        return background_data.astype(float)

    except Exception as e:
        print(f"Error reading SOLEIL Ptycho Background file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing soleil_ptycho_bgnd ---")

    # Create a dummy HDF5 file
    dummy_file = "test_soleil_bgnd.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry_0000')
        meas = entry.create_group('measurement')
        # Create a 2D background image
        meas.create_dataset('pilatus_1/data', data=np.arange(64 * 64).reshape(64, 64))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = soleil_ptycho_bgnd()

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read SOLEIL Ptycho Background file.")
        print(f"  Data shape: {result.shape}")
        
        # Verification
        assert result.shape == (64, 64)
        # Check a value
        assert result[1, 1] == 64 + 1
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
