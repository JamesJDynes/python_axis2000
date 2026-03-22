import numpy as np
import os
import h5py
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

def read_pty_pie_stack():
    """
    Assembles an energy stack from a series of PIE ptychography HDF5 files.
    It reads the reconstructed phase image from each file.
    """
    
    # --- Get HDF5 files ---
    files = filedialog.askopenfilenames(
        title="Select HDF5 files for the PIE stack",
        filetypes=[("HDF5 files", "*.h5")]
    )
    if not files:
        return ''
    
    # Sort files to ensure correct energy order (assuming filenames sort correctly)
    filename_list = sorted(list(files))
    n_files = len(filename_list)
    
    # --- Process files and build stack ---
    ev = np.zeros(n_files)
    image_stack = None
    
    for i, f in enumerate(filename_list):
        print(f"Processing file {i+1}/{n_files}: {os.path.basename(f)}")
        
        # Parse energy from filename (e.g., ...E=285.5eV...)
        try:
            name = os.path.basename(f)
            start_idx = name.find("E=") + 2
            end_idx = name.find("eV", start_idx)
            ev[i] = float(name[start_idx:end_idx])
        except (ValueError, IndexError):
            print(f"Warning: Could not parse energy from filename: {f}")
            ev[i] = 0.0
            
        # Read the reconstructed phase image from the HDF5 file
        try:
            with h5py.File(f, 'r') as hf:
                # The phase data is at /reconstruction/p
                phase_data = hf['/reconstruction/p'][:]
                
                # Initialize the stack on the first loop
                if image_stack is None:
                    ny, nx = phase_data.shape
                    image_stack = np.zeros((nx, ny, n_files))
                
                # Add image to the stack (transposing to aXis convention)
                image_stack[:, :, i] = phase_data.T
        except Exception as e:
            print(f"Warning: Failed to read HDF5 file {f}. Error: {e}")

    if image_stack is None:
        print("No data was processed. Aborting.")
        return ''

    # --- Save the final stack ---
    # Populate global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'], AXIS_STATE['n_rows'], _ = image_stack.shape
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, AXIS_STATE['n_cols'] - 1
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, AXIS_STATE['n_rows'] - 1
    AXIS_STATE['filename_ev_msec_list'] = [f"{os.path.basename(f)} E={e:.2f}" for f, e in zip(filename_list, ev)]

    output_filename = filedialog.asksaveasfilename(
        title="Save PIE Stack As...",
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
    print("--- Testing read_pty_pie_stack ---")

    # Create dummy HDF5 files
    dummy_files = []
    for energy in [280.0, 281.0, 282.0]:
        fname = f"pie_recon_E={energy:.1f}eV_data.h5"
        dummy_files.append(fname)
        with h5py.File(fname, 'w') as hf:
            hf.create_dataset('/reconstruction/p', data=np.full((50, 60), energy))

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the function
    result = read_pty_pie_stack()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        final_ev = AXIS_STATE.get('ev')
        
        print(f"\nFinal stack shape: {final_stack.shape}")
        print(f"Parsed energies: {final_ev}")

        # Verification
        assert final_stack.shape == (60, 50, 3) # nx, ny, n_files
        assert np.allclose(final_ev, [280.0, 281.0, 282.0])
        # Check that the data was stacked correctly
        assert np.all(final_stack[:, :, 1] == 281.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    for f in dummy_files:
        if os.path.exists(f):
            os.remove(f)

    print("\nTest complete.")
