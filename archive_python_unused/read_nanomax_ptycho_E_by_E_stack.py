import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
# In a real application, these would be imported from their respective files.
def read_nanomax_ptycho(file, **kwargs):
    """Placeholder for the ptycho reader."""
    print(f"Reading ptycho file: {os.path.basename(file)}")
    # Simulate returning a 3D stack of diffraction patterns (x, y, scan_num)
    return {
        't': '3d',
        'x': np.arange(64),
        'y': np.arange(64),
        'z': np.arange(10),
        'd': np.random.rand(64, 64, 10)
    }

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_nanomax_ptycho_E_by_E_stack():
    """
    Assembles an energy stack from a series of NanoMAX ptycho HDF5 files.
    For each file, it sums the diffraction patterns to create a 2D image.
    """
    
    # --- Get HDF5 files ---
    files = filedialog.askopenfilenames(
        title="Select HDF5 files for the energy stack",
        filetypes=[("HDF5 files", "*.h5")]
    )
    if not files:
        return ''
    
    # Sort files to ensure correct energy order
    filename_list = sorted(list(files))
    n_files = len(filename_list)
    
    # --- Extract energy from filenames and process files ---
    ev = np.zeros(n_files)
    image_stack = None
    
    for i, f in enumerate(filename_list):
        print(f"Processing file {i+1}/{n_files}: {os.path.basename(f)}")
        
        # Parse energy from filename (e.g., ..._energy_...h5)
        try:
            name_no_ext = ax_name(f)[1]
            last_underscore = name_no_ext.rfind('_')
            n2 = name_no_ext[:last_underscore]
            second_last_underscore = n2.rfind('_')
            ev[i] = float(n2[second_last_underscore + 1:])
        except (ValueError, IndexError):
            print(f"Warning: Could not parse energy from filename: {f}")
            ev[i] = 0.0
            
        # Read the ptycho data cube for this energy
        tmp = read_nanomax_ptycho(file=f)
        
        if tmp and tmp.get('t') == '3d':
            # Sum along the 3rd dimension (scan number) to get a 2D image
            # This creates a bright-field like image.
            img_2d = np.sum(tmp['d'], axis=2)
            
            # Initialize the stack on the first loop
            if image_stack is None:
                nx, ny = img_2d.shape
                image_stack = np.zeros((nx, ny, n_files))
            
            image_stack[:, :, i] = img_2d
        else:
            print(f"Warning: Failed to read or process file {f}")

    if image_stack is None:
        print("No data was processed. Aborting.")
        return ''

    # --- Save the final stack ---
    # Populate global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'], AXIS_STATE['n_rows'], _ = image_stack.shape
    # Create dummy axes if needed for stack_wb
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, AXIS_STATE['n_cols'] - 1
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, AXIS_STATE['n_rows'] - 1
    AXIS_STATE['filename_ev_msec_list'] = [f"{os.path.basename(f)} E={e:.2f}" for f, e in zip(filename_list, ev)]

    output_filename = filedialog.asksaveasfilename(
        title="Save Energy Stack As...",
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
    print("--- Testing read_nanomax_ptycho_E_by_E_stack ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    dummy_files = [
        "/fake/path/scan_280.5_img.h5",
        "/fake/path/scan_281.5_img.h5",
        "/fake/path/scan_282.5_img.h5",
    ]
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the function
    result = read_nanomax_ptycho_E_by_E_stack()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        final_ev = AXIS_STATE.get('ev')
        
        print(f"\nFinal stack shape: {final_stack.shape}")
        print(f"Parsed energies: {final_ev}")

        # Verification
        # Placeholder read_nanomax_ptycho returns a 64x64x10 cube.
        # After summing, each image is 64x64. We have 3 files.
        assert final_stack.shape == (64, 64, 3)
        assert np.allclose(final_ev, [280.5, 281.5, 282.5])
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
