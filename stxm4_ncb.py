import numpy as np
import os
from tkinter import filedialog, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from stack_process_com import STACK_PROCESS_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    AXIS_STATE = {}
    STACK_PROCESS_STATE = {}
    BSIF_STATE = {'sd': {}}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def stack_readlist(list_filename):
    """Placeholder for reading a list of filenames."""
    print(f"Reading file list from: {list_filename}")
    # Simulate a list of files
    return [f"image_{i:03d}.sm" for i in range(5)]

def get_path(file):
    """Placeholder for getting the correct path."""
    print(f"Checking path for: {file}")
    return os.path.dirname(os.path.abspath(file)) + os.sep

def read_stxm4(file, silent=False):
    """Placeholder for reading a STXM4 file."""
    if not silent: print(f"Reading STXM4 file: {file}")
    # Simulate reading data
    nx, ny = 50, 50
    x = np.linspace(0, 10, nx)
    y = np.linspace(0, 10, ny)
    d = np.random.rand(nx, ny)
    e = 280.0 + np.random.rand() * 10
    
    # Update BSIF state as the original function does
    BSIF_STATE['sd']['dwell_time'] = 2.0
    
    return {'x': x, 'y': y, 'd': d, 'e': e}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def stxm4_ncb(group_leader=None):
    """
    Converts a series of NSLS STXM IV image files into a binary stack file.
    """
    # --- Select List File ---
    defpath = AXIS_STATE.get('DefPath', '')
    listfile = filedialog.askopenfilename(
        title="Select NSLS STXM IV stack list file",
        initialdir=defpath,
        filetypes=[("Stack List", "*.sl"), ("All files", "*.*")]
    )
    if not listfile:
        return 0

    # --- Read File List ---
    filename_list = stack_readlist(listfile)
    n_files = len(filename_list)
    
    if n_files == 0:
        print("No files found in list.")
        return 0

    # --- Clean up filenames (remove alignment values) ---
    cleaned_list = []
    for fname in filename_list:
        if ',' in fname:
            fname = fname.split(',')[0]
        cleaned_list.append(fname)
    filename_list = cleaned_list

    # --- Verify Path ---
    # In a real scenario, get_path might prompt the user.
    # Here we assume the files are in the same dir as the list or current dir.
    # The IDL logic tries to find the first file.
    file1 = filename_list[0]
    # For simulation, we'll just use the current directory if get_path returns valid
    new_path = get_path(file1)
    
    if not new_path:
        return 0 # User cancelled

    # Update filenames with the correct path
    # Note: IDL code reconstructs the filename from parts.
    # We'll just join the path and basename.
    for i in range(n_files):
        t = ax_name(filename_list[i])
        # t[1] is filename no ext, t[2] is ext
        filename_list[i] = os.path.join(new_path, f"{t[1]}.{t[2]}")

    print(f"First file to process is {filename_list[0]}")

    # --- Read First File for Dimensions ---
    tmp = read_stxm4(file=filename_list[0], silent=True)
    if not tmp:
        print("Failed to read first file.")
        return 0
        
    nx = len(tmp['x'])
    ny = len(tmp['y'])
    x = tmp['x']
    y = tmp['y']
    
    # Initialize stack arrays
    image_stack = np.zeros((nx, ny, n_files))
    energy = np.zeros(n_files)
    filename_ev_msec_list = []

    # --- Read All Files ---
    print("Reading stack images...")
    # widget_control, hourglass=1 (simulated by print)
    
    for i in range(n_files):
        tmp = read_stxm4(file=filename_list[i], silent=True)
        image_stack[:, :, i] = tmp['d']
        energy[i] = tmp['e']
        
        dwell = BSIF_STATE['sd'].get('dwell_time', 0.0)
        label = f"stxmIV {energy[i]:7.2f}  {dwell:5.2f}"
        filename_ev_msec_list.append(label)

    # --- Save Binary Stack ---
    filename = filedialog.asksaveasfilename(
        title="binary stack file",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if not filename:
        return 0

    # Ensure extension
    t = ax_name(filename)
    filename = os.path.join(t[0], t[1] + '.ncb')

    # Update global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = energy
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = x[0]
    AXIS_STATE['x_stop'] = x[-1]
    AXIS_STATE['y_start'] = y[0]
    AXIS_STATE['y_stop'] = y[-1]
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list

    print("Writing binary stack...")
    stack_wb(filename)
    
    print(f"Binary stack file derived from STXM IV data written as {filename}")
    return filename

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stxm4_ncb ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    # Mock inputs
    filedialog.askopenfilename = lambda **kwargs: "test_list.sl"
    filedialog.asksaveasfilename = lambda **kwargs: "output_stack.ncb"
    
    # Run the function
    result = stxm4_ncb()
    
    if result:
        print(f"\nSuccess! Output file: {result}")
        
        # Verify global state
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"  Stack shape: {stack.shape}")
            assert stack.shape == (50, 50, 5) # 5 files from mock list
            print("Test passed.")
        else:
            print("Test failed: Stack not in global state.")
    else:
        print("Test failed or cancelled.")

    print("\nTest complete.")
