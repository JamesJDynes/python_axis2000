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
def read_nanomax_image(file, **kwargs):
    """Placeholder for the NanoMAX image reader."""
    print(f"Reading image file: {os.path.basename(file)}")
    # Simulate reading an image and returning an aXis 2D structure
    # Extract a fake energy from the filename for testing
    try:
        energy = float(os.path.basename(file).split('_')[1])
    except (ValueError, IndexError):
        energy = 0.0
    return {
        't': '2d',
        'x': np.arange(64),
        'y': np.arange(64),
        'd': np.random.rand(64, 64),
        'e': energy
    }

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_nanomax_stack_E_by_E():
    """
    Assembles an energy stack from a series of NanoMAX HDF5 image files.
    """
    
    # --- Get HDF5 files ---
    files = filedialog.askopenfilenames(
        title="Select HDF5 files for the energy stack",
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
    x_axis, y_axis = None, None
    
    for i, f in enumerate(filename_list):
        print(f"Processing file {i+1}/{n_files}: {os.path.basename(f)}")
        
        # Read the image data for this energy
        tmp = read_nanomax_image(file=f)
        
        if tmp and tmp.get('t') == '2d':
            # Initialize the stack on the first loop
            if image_stack is None:
                nx, ny = tmp['d'].shape
                x_axis, y_axis = tmp['x'], tmp['y']
                image_stack = np.zeros((nx, ny, n_files))
            
            # Add image to the stack
            image_stack[:, :, i] = tmp['d']
            ev[i] = tmp.get('e', 0.0)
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
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = x_axis[0], x_axis[-1]
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = y_axis[0], y_axis[-1]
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
    print("--- Testing read_nanomax_stack_E_by_E ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    dummy_files = [
        "/fake/path/img_280.5_data.h5",
        "/fake/path/img_281.5_data.h5",
        "/fake/path/img_282.5_data.h5",
    ]
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    # Run the function
    result = read_nanomax_stack_E_by_E()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        final_ev = AXIS_STATE.get('ev')
        
        print(f"\nFinal stack shape: {final_stack.shape}")
        print(f"Parsed energies: {final_ev}")

        # Verification
        # Placeholder read_nanomax_image returns a 64x64 image.
        # We have 3 files.
        assert final_stack.shape == (64, 64, 3)
        assert np.allclose(final_ev, [280.5, 281.5, 282.5])
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
