import numpy as np
import h5py
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_cls_sgm_xrf(file=None, nof=False, **kwargs):
    """
    Reads a full XRF data cube from a CLS SGM HDF5 file.
    It sums the data from all 4 SDD detectors.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select CLS SGM XRF HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # Find the main entry group (e.g., 'entry1', 'entry19')
            entry_key = next(iter(hf.keys()))
            data_group = hf[f'{entry_key}/data']

            # --- Read spatial axes ---
            x_axis = data_group['xp'][:]
            y_axis = data_group['yp'][:]
            nx, ny = len(x_axis), len(y_axis)

            # --- Read and sum all 4 SDD detectors ---
            # The shape of sdd data is (channels, y, x)
            # Initialize a sum array with the correct shape
            first_sdd = data_group['sdd1'][:]
            nz = first_sdd.shape[0]
            sdd_sum = np.zeros_like(first_sdd, dtype=np.float32)

            for i in range(1, 5):
                sdd_name = f'sdd{i}'
                if sdd_name in data_group:
                    print(f"Reading and adding {sdd_name}...")
                    sdd_sum += data_group[sdd_name][:]
                else:
                    print(f"Warning: {sdd_name} not found in HDF5 file.")

            # Transpose from (channels, y, x) to aXis convention (x, y, channels)
            # (nz, ny, nx) -> (nx, ny, nz)
            d_transposed = sdd_sum.transpose(2, 1, 0)

            # --- Create Z-axis (Energy) ---
            # The IDL code implies a fixed energy scale for the XRF channels.
            # Based on h5_read_cls_sgm.pro, it's 10 eV per channel.
            z_axis = np.arange(nz) * 10.0

            # --- Create aXis Structure ---
            s = {
                't': '3d',
                'x': x_axis,
                'y': y_axis,
                'z': z_axis,
                'd': d_transposed,
                'xl': 'X (um)',
                'yl': 'Y (um)',
                'zl': 'XRF Energy (eV)',
                'dl': f"{os.path.basename(file)} - Summed XRF Cube"
            }
        
        return s

    except Exception as e:
        print(f"Error reading CLS SGM XRF file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_cls_sgm_xrf ---")

    # Create a dummy HDF5 file
    dummy_file = "test_sgm_xrf.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry1')
        data = entry.create_group('data')
        data.create_dataset('xp', data=np.linspace(0, 10, 50))
        data.create_dataset('yp', data=np.linspace(0, 5, 25))
        
        # Create dummy SDD data with shape (channels, y, x)
        for i in range(1, 5):
            data.create_dataset(f'sdd{i}', data=np.full((10, 25, 50), float(i)))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_cls_sgm_xrf()

    if result:
        print("\nSuccessfully read and summed XRF data.")
        print(f"  Result type: {result['t']}")
        print(f"  Data shape: {result['d'].shape}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (50, 25, 10) # (nx, ny, nz)
        
        # Check if the sum is correct. Each SDD had value 1, 2, 3, 4. Sum = 10.
        assert np.allclose(result['d'], 10.0)
        print("  Summation verified.")
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
