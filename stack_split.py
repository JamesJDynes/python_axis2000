import numpy as np
import os
from tkinter import filedialog, simpledialog, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_rb(file, **kwargs):
    """Placeholder for reading a binary stack."""
    print(f"Reading stack from: {file}")
    # Simulate reading a stack
    nx, ny, nz = 50, 50, 20
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(280, 290, nz)
    AXIS_STATE['filename_list'] = [f"file_{i}" for i in range(nz)]
    AXIS_STATE['filename_ev_msec_list'] = [f"file_{i} {e}eV" for i, e in enumerate(AXIS_STATE['ev'])]
    return

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def stack_split(number=None):
    """
    Splits one stack into several smaller stacks.
    """
    # --- Select Input File ---
    defpath = AXIS_STATE.get('DefPath', '')
    file0 = filedialog.askopenfilename(
        title="Select STACK to split",
        initialdir=defpath,
        filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
    )
    if not file0:
        return

    # --- Read Stack ---
    stack_rb(file0)
    
    stack0 = AXIS_STATE.get('image_stack')
    if stack0 is None:
        print("Error: Failed to load stack.")
        return

    nz = stack0.shape[2]
    axis_log(f"number of images in the input stack = {nz}")
    
    ev0 = AXIS_STATE.get('ev')
    filename_list0 = AXIS_STATE.get('filename_list')
    filename_ev_msec_list0 = AXIS_STATE.get('filename_ev_msec_list')

    # --- Determine Split Parameters ---
    if number is None:
        stack_images_n = get_num(prompt='number of images in each sub-stack', val=10)
        if stack_images_n is None or stack_images_n <= 0:
            return
        n_sub = int(nz / stack_images_n)
    else:
        n_sub = number
        stack_images_n = int(nz / n_sub)

    # --- Select Output Base Filename ---
    file = filedialog.asksaveasfilename(
        title="Extracted stack base filename",
        initialdir=defpath,
        initialfile=os.path.basename(file0),
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    if not file:
        return

    t = ax_name(file)
    base_path = t[0]
    base_name = t[1]

    # --- Split and Save ---
    for i in range(n_sub):
        start_idx = i * stack_images_n
        end_idx = start_idx + stack_images_n
        
        # Handle the last chunk potentially being smaller or larger?
        # The IDL code assumes equal chunks: a = fix(t0(3)/n_sub)
        # b = a*i, c = a + a*i -1
        # This implies it might drop the last few frames if nz is not divisible by n_sub.
        # Let's stick to the IDL logic.
        
        print(f"Indices for sub-stack {i}: {start_idx} to {end_idx-1}")
        
        # Slice data
        sub_stack = stack0[:, :, start_idx:end_idx]
        
        # Slice metadata
        sub_ev = ev0[start_idx:end_idx]
        sub_filename_list = filename_list0[start_idx:end_idx]
        sub_filename_ev_msec_list = filename_ev_msec_list0[start_idx:end_idx]
        
        # Update global state for stack_wb
        AXIS_STATE['image_stack'] = sub_stack
        AXIS_STATE['ev'] = sub_ev
        # Note: stack_wb might use other globals like x_start, y_start which remain unchanged
        
        # Construct filename
        filename = os.path.join(base_path, f"{base_name}_{i}.ncb")
        
        # Write
        stack_wb(filename)
        axis_log(f"sub-stack {i} saved to {filename}")

    # Restore original stack to state? 
    # The IDL code leaves the last sub-stack in the common block.
    # We will do the same.

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_split ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "test_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "split_stack.ncb"
    
    # Mock user input (split into stacks of 5 images)
    simpledialog.askinteger = lambda *args, **kwargs: 5

    # Run the function
    stack_split()
    
    # Verify results
    # stack_rb creates a stack of 20 images.
    # We split into chunks of 5. So there should be 4 sub-stacks.
    # The last one left in AXIS_STATE should have 5 images.
    final_stack = AXIS_STATE.get('image_stack')
    print(f"\nFinal sub-stack shape: {final_stack.shape}")
    
    assert final_stack.shape[2] == 5
    
    print("Test passed.")
