import numpy as np
import h5py
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_nanomax_stack(file=None, nof=False, **kwargs):
    """
    Reads a stack of images from a single NanoMAX HDF5 file and saves it
    as an aXis binary stack (.ncb).
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select NanoMAX stack file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return ''

    try:
        with h5py.File(file, 'r') as hf:
            # --- Read Data and Axes ---
            # The original IDL code is a bit confusing, but the intent seems to be
            # to read a 3D data cube from a single HDF5 file.
            data_path = '/entry1/measurement/pilatus'
            energy_path = '/entry1/instrument/monochromator/energy'

            if data_path not in hf or energy_path not in hf:
                raise ValueError("Required stack datasets not found in HDF5 file.")

            # Data is likely stored as (n_energies, ny, nx)
            data_cube = hf[data_path][:]
            ev = hf[energy_path][:]
            
            n_files, ny, nx = data_cube.shape

            # Transpose from (nE, nY, nX) to aXis convention (nX, nY, nE)
            image_stack = data_cube.transpose(2, 1, 0)

            # Create pixel axes
            x_axis = np.arange(nx)
            y_axis = np.arange(ny)

    except Exception as e:
        print(f"Error reading NanoMAX HDF5 stack file {file}: {e}")
        return ''

    # --- Prepare data for stack_wb ---
    fileshort = ax_name(file)[1]
    filename_ev_msec_list = [f"{fileshort} image {i}" for i in range(n_files)]

    # Populate global state
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = x_axis[0], x_axis[-1]
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = y_axis[0], y_axis[-1]
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list

    # --- Save the final stack ---
    output_filename = filedialog.asksaveasfilename(
        title="Save Binary Stack As...",
        initialfile=f"{fileshort}.ncb",
        defaultextension=".ncb"
    )

    if output_filename:
        stack_wb(output_filename)
        return output_filename
    else:
        print("Stack saving cancelled.")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_nanomax_stack ---")

    # Create a dummy HDF5 file
    dummy_file = "test_nanomax_stack.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        # Create data with shape (nE, nY, nX)
        meas.create_dataset('pilatus', data=np.random.rand(10, 25, 50))
        
        inst = hf.create_group('/entry1/instrument/monochromator')
        inst.create_dataset('energy', data=np.linspace(280, 290, 10))

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the function
    result = read_nanomax_stack()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        final_ev = AXIS_STATE.get('ev')
        
        print(f"\nFinal stack shape: {final_stack.shape}")
        print(f"Energy axis length: {len(final_ev)}")

        # Verification
        # Expected shape is (nx, ny, nE)
        assert final_stack.shape == (50, 25, 10)
        assert len(final_ev) == 10
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
