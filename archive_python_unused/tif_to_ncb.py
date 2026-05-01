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

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def spc_load(file, **kwargs):
    """Placeholder for loading spectrum."""
    print(f"Loading spectrum: {file}")
    return {'x': np.linspace(280, 290, 10)}

def img_load(file, tif=False, values=False, silent=False):
    """Placeholder for loading image."""
    if not silent: print(f"Loading image: {file}")
    # Simulate reading an image of varying size
    nx = 100 - np.random.randint(0, 5)
    ny = 100 - np.random.randint(0, 5)
    return {
        'x': np.arange(nx),
        'y': np.arange(ny),
        'd': np.random.rand(nx, ny)
    }

def stack_wb(filename, real=False, silent=False):
    """Placeholder for writing binary stack."""
    print(f"Writing stack to file: {filename} (real={real}, silent={silent})")

def tif_to_ncb(file=None, group_leader=None):
    """
    Converts a series of TIFF files into a binary stack file (*.ncb).
    """
    # --- Select Input Files ---
    if file:
        defpath = os.path.dirname(file)
    else:
        defpath = AXIS_STATE.get('DefPath', '')

    filename_list = filedialog.askopenfilenames(
        title="Select all the tif files in the stack",
        initialdir=defpath,
        filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")]
    )
    
    if not filename_list:
        return 0

    filename_list = sorted(list(filename_list))
    n_files = len(filename_list)
    
    # Set DefPath to the selected folder
    defpath = os.path.dirname(filename_list[0])
    AXIS_STATE['DefPath'] = defpath

    # --- Get Energies ---
    energy_list_file = filedialog.askopenfilename(
        title="Select axis format file with energy list",
        initialdir=defpath,
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    
    if not energy_list_file:
        axis_log("no energy file - use index integer")
        energy = np.arange(n_files)
    else:
        te = spc_load(file=energy_list_file)
        energy = te['x']

    # --- Read First File to Define Stack Dimensions ---
    print(f"First file to process is {filename_list[0]}")
    tmp = img_load(file=filename_list[0], tif=True, values=True, silent=True)
    nx = len(tmp['x'])
    ny = len(tmp['y'])
    
    # --- Read All Files and Find Minimum Dimensions ---
    min_nx, min_ny = nx, ny
    for file_path in filename_list:
        tmp = img_load(file=file_path, tif=True, values=True, silent=True)
        min_nx = min(min_nx, len(tmp['x']))
        min_ny = min(min_ny, len(tmp['y']))
    
    print(f"All images will be truncated to the smallest size: {min_nx}x{min_ny}")
    nx, ny = min_nx, min_ny
    
    # Initialize stack
    image_stack = np.zeros((nx, ny, n_files), dtype=np.float32)
    filename_ev_msec_list = []

    # --- Read and Process Images ---
    print("Reading and building stack...")
    for i, file_path in enumerate(filename_list):
        tmp = img_load(file=file_path, tif=True, values=True, silent=True)
        
        if tmp and 'd' in tmp:
            # Truncate to smallest size
            image_stack[:, :, i] = tmp['d'][:nx, :ny]
            
            # Create label
            fileshort = ax_name(file_path)[1]
            dwell = BSIF_STATE.get('sd', {}).get('dwell_time', 1.0)
            label = f"{fileshort} {energy[i]:7.2f}    {dwell:5.2f}"
            filename_ev_msec_list.append(label)
            axis_log(f"{fileshort} nx={len(tmp['x'])} ny={len(tmp['y'])}")
    
    # --- Save Binary Stack ---
    filename = filedialog.asksaveasfilename(
        title="binary stack file",
        initialdir=defpath,
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if not filename:
        return 0

    t = ax_name(filename)
    filename = os.path.join(t[0], t[1] + '.ncb')

    # Update global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = energy
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = 0
    AXIS_STATE['x_stop'] = nx - 1
    AXIS_STATE['y_start'] = 0
    AXIS_STATE['y_stop'] = ny - 1
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list

    stack_wb(filename, real=True, silent=True)
    axis_log(f"Binary stack of tif files written as {ax_name(filename)[1]}")
    
    return filename

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing tif_to_ncb ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    # Simulate user selecting files
    dummy_files = ["test1.tif", "test2.tif"]
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.askopenfilename = lambda **kwargs: "energies.txt"
    filedialog.asksaveasfilename = lambda **kwargs: "output_stack.ncb"

    # Run the function
    result = tif_to_ncb()
    
    if result:
        print(f"\nSuccess! Output file: {result}")
        
        # Verify global state
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"  Stack shape: {stack.shape}")
            # Based on mock img_load, size will be around 95-100
            assert stack.shape[0] > 90
            assert stack.shape[1] > 90
            assert stack.shape[2] == 2 # 2 files
            print("Test passed.")
        else:
            print("Test failed: Stack not in global state.")
    else:
        print("Test failed or cancelled.")

    print("\nTest complete.")
