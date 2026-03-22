import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def img_load(file, elmitec=False, **kwargs):
    """Placeholder for loading an image file."""
    print(f"Loading image: {file} (Elmitec: {elmitec})")
    # Simulate loading a tif and returning an aXis structure
    d = np.random.rand(128, 128)
    return {'t': '2d', 'd': d, 'x': np.arange(128), 'y': np.arange(128)}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def rd_peem(file=None, nof=False, stack=False, **kwargs):
    """
    Reads PEEM data from Elmitec format files (.tif or .hdr for stacks).
    """
    if not file:
        if stack:
            filter_str = "*.hdr"
            title = "Select PEEM stack header file"
        else:
            filter_str = "*.tif"
            title = "Select PEEM image file"
        
        file = filedialog.askopenfilename(
            title=title,
            filetypes=[("PEEM files", filter_str), ("All files", "*.*")]
        )
    
    if not file:
        return 0

    # --- Single Image Mode ---
    if not stack:
        return img_load(file=file, elmitec=True)

    # --- Stack Mode ---
    t = ax_name(file)
    fileshort = t[1]
    data_path = t[0]

    # Read header file
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
            nx = int(lines[0].strip())
            ny = int(lines[1].strip())
            n_images = int(lines[2].strip())
            energy_start = float(lines[3].strip())
            energy_step = float(lines[4].strip())
    except (IOError, ValueError, IndexError) as e:
        print(f"Error reading header file {file}: {e}")
        return 0

    # --- Construct file list and load stack ---
    image_stack = np.zeros((nx, ny, n_images))
    filename_ev_msec_list = []
    ev = energy_start + np.arange(n_images) * energy_step

    print(f"Assembling stack of {n_images} images...")
    for i in range(n_images):
        # Assumes tif files are named like 'basename_0001.tif'
        tif_name = f"{fileshort}_{i+1:04d}.tif"
        tif_path = os.path.join(data_path, tif_name)
        
        if not os.path.exists(tif_path):
            print(f"Warning: File not found, skipping: {tif_path}")
            continue

        tmp = img_load(file=tif_path, elmitec=True)
        if tmp and tmp.get('t') == '2d':
            # Ensure data is resized to match header dimensions if necessary
            if tmp['d'].shape != (nx, ny):
                # This part is tricky without knowing the exact format.
                # A simple resize might be needed, but for now we'll assume they match.
                print(f"Warning: Image size {tmp['d'].shape} does not match header ({nx},{ny}).")
            
            image_stack[:, :, i] = tmp['d']
            filename_ev_msec_list.append(f"{tif_name} {ev[i]:.2f} eV")

    # --- Save the stack ---
    # Populate global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    # Other necessary state variables for stack_wb would go here...

    output_filename = filedialog.asksaveasfilename(
        title="Save Binary Stack As...",
        initialfile=f"{fileshort}.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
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
    print("--- Testing rd_peem ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()

    # --- Test 1: Single Image Mode ---
    print("\n1. Testing Single Image Mode...")
    filedialog.askopenfilename = lambda **kwargs: "single_peem.tif"
    result_single = rd_peem(stack=False)
    if result_single:
        assert result_single['t'] == '2d'
        print("  Single image mode test passed.")

    # --- Test 2: Stack Mode ---
    print("\n2. Testing Stack Mode...")
    # Create dummy header and files
    os.makedirs("test_peem_stack", exist_ok=True)
    hdr_file = os.path.join("test_peem_stack", "stack_root.hdr")
    with open(hdr_file, "w") as f:
        f.write("128\n128\n3\n280.0\n0.5\n")
    
    # Create dummy tif files that the loader will look for
    for i in range(1, 4):
        tif_path = os.path.join("test_peem_stack", f"stack_root_{i:04d}.tif")
        with open(tif_path, "w") as f: f.write("dummy tif")

    filedialog.askopenfilename = lambda **kwargs: hdr_file
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"

    result_stack = rd_peem(stack=True)
    if result_stack:
        final_stack = AXIS_STATE.get('image_stack')
        print(f"  Final stack shape: {final_stack.shape}")
        assert final_stack.shape == (128, 128, 3)
        print("  Stack mode test passed.")

    # Cleanup
    import shutil
    if os.path.exists("test_peem_stack"):
        shutil.rmtree("test_peem_stack")
    
    print("\nTest complete.")
