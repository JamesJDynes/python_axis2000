import numpy as np
import h5py
import os
from tkinter import filedialog, simpledialog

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

def read_pynx_stack(file=None, nof=False, **kwargs):
    """
    Reads a pynx ptychography reconstruction from an HDF5 file.
    Allows the user to select which result to load (object/probe, amp/phase).
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select pynx HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    # --- Let user choose which data to load ---
    options = [
        'object_amp',
        'object_phase',
        'probe_amp',
        'probe_phase'
    ]
    prompt = "Select data to load:\n\n" + "\n".join(f"{i+1}. {name}" for i, name in enumerate(options))
    
    choice_idx = simpledialog.askinteger(
        "Select Data",
        prompt,
        minvalue=1,
        maxvalue=len(options)
    )
    
    if choice_idx is None:
        print("Read cancelled.")
        return 0
        
    selected_data_name = options[choice_idx - 1]

    try:
        with h5py.File(file, 'r') as hf:
            # --- Read the selected dataset ---
            data_path = f'/entry_1/pynx/{selected_data_name}'
            
            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found in HDF5 file.")
            
            # Data is stored as (ny, nx)
            data_from_h5 = hf[data_path][:]
            ny, nx = data_from_h5.shape
            
            # Transpose to aXis convention (nx, ny)
            d = data_from_h5.T
            
    except Exception as e:
        print(f"Error reading pynx HDF5 file {file}: {e}")
        return 0

    # --- Create Axes and Structure ---
    x_axis = np.arange(nx)
    y_axis = np.arange(ny)
    
    fileshort = ax_name(file)[1]

    s = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': d.astype(float),
        'xl': 'x-pixels',
        'yl': 'y-pixels',
        'dl': f"{fileshort} - {selected_data_name}"
    }
    
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_pynx_stack ---")

    # Create a dummy HDF5 file
    dummy_file = "test_pynx.h5"
    with h5py.File(dummy_file, 'w') as hf:
        pynx_grp = hf.create_group('/entry_1/pynx')
        pynx_grp.create_dataset('object_amp', data=np.ones((50, 60)))
        pynx_grp.create_dataset('object_phase', data=np.full((50, 60), 2.0))
        pynx_grp.create_dataset('probe_amp', data=np.full((50, 60), 3.0))
        pynx_grp.create_dataset('probe_phase', data=np.full((50, 60), 4.0))

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    # Simulate user choosing option 2 ('object_phase')
    simpledialog.askinteger = lambda *args, **kwargs: 2

    # Run the function
    result = read_pynx_stack()

    if result:
        print("\nSuccessfully read pynx HDF5 file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Label: {result['dl']}")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (60, 50) # nx, ny
        assert "object_phase" in result['dl']
        # Check if the correct data was loaded
        assert np.all(result['d'] == 2.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
