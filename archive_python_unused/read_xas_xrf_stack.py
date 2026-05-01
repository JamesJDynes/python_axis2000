import numpy as np
import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def read_cls_sgm_xrf(file, **kwargs):
    """Placeholder for the CLS SGM XRF reader."""
    print(f"Reading XRF file: {os.path.basename(file)}")
    # Simulate returning a 3D XRF cube (x, y, energy_channels)
    return {
        't': '3d',
        'x': np.arange(60),
        'y': np.arange(50),
        'z': np.arange(256) * 10.0, # Energy axis
        'd': np.random.rand(60, 50, 256)
    }

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def read_xas_xrf_stack():
    """
    Assembles an energy stack from a series of XRF HDF5 files.
    For each file, it sums the XRF cube over a user-defined energy ROI
    to create a 2D image.
    """
    
    # --- Get HDF5 files ---
    files = filedialog.askopenfilenames(
        title="Select HDF5 files for the XAS-XRF stack",
        filetypes=[("HDF5 files", "*.h5")]
    )
    if not files:
        return ''
    
    filename_list = sorted(list(files))
    n_files = len(filename_list)
    
    # --- Get ROI from user ---
    # This needs to happen after reading the first file to know the energy range,
    # but for simplicity, we'll ask first as in the IDL code.
    print("Define the energy ROI for the elemental map.")
    ch_start = get_num(prompt='Start channel of ROI', val=0)
    ch_stop = get_num(prompt='End channel of ROI', val=255)
    if ch_start is None or ch_stop is None or ch_start > ch_stop:
        print("Invalid ROI selected. Aborting.")
        return ''

    # --- Process files and build stack ---
    ev = np.zeros(n_files)
    image_stack = None
    
    for i, f in enumerate(filename_list):
        print(f"Processing file {i+1}/{n_files}: {os.path.basename(f)}")
        
        # Read the XRF data cube for this file
        tmp = read_cls_sgm_xrf(file=f)
        
        if tmp and tmp.get('t') == '3d':
            # Sum along the 3rd dimension (energy) over the selected ROI
            # Ensure ROI is within the bounds of the data
            max_ch = tmp['d'].shape[2] - 1
            roi_start = min(ch_start, max_ch)
            roi_stop = min(ch_stop, max_ch)
            
            img_2d = np.sum(tmp['d'][:, :, roi_start:roi_stop+1], axis=2)
            
            # Initialize the stack on the first loop
            if image_stack is None:
                nx, ny = img_2d.shape
                image_stack = np.zeros((nx, ny, n_files))
            
            image_stack[:, :, i] = img_2d
            # The 'energy' of each slice is the main energy of the incident beam
            # This would typically be read from the file's metadata.
            # For now, we'll just use the index.
            ev[i] = i 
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
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, AXIS_STATE['n_cols'] - 1
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, AXIS_STATE['n_rows'] - 1
    AXIS_STATE['filename_ev_msec_list'] = [f"{os.path.basename(f)}" for f in filename_list]

    output_filename = filedialog.asksaveasfilename(
        title="Save XAS-XRF Stack As...",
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
    print("--- Testing read_xas_xrf_stack ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    dummy_files = ["file1.h5", "file2.h5", "file3.h5"]
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"
    
    # Mock user ROI input
    user_inputs = iter([10, 20]) # ch_start, ch_stop
    simpledialog.askinteger = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    result = read_xas_xrf_stack()

    if result:
        final_stack = AXIS_STATE.get('image_stack')
        
        print(f"\nFinal stack shape: {final_stack.shape}")

        # Verification
        # Placeholder read_cls_sgm_xrf returns a 60x50x256 cube.
        # After summing, each image is 60x50. We have 3 files.
        assert final_stack.shape == (60, 50, 3)
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
