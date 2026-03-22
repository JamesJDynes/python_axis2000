import numpy as np
import os
from tkinter import filedialog, messagebox, Tk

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
    nx, ny, nz = 50, 50, 10
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(280, 290, nz)
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    return

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def stack_transform(file=None, flip=False, mirror=False, axisID=None):
    """
    Transforms each image of a stack by flipping (vertical) or mirroring (horizontal).
    """
    # --- Select File ---
    if not file:
        file = filedialog.askopenfilename(
            title="Select STACK to be transformed",
            filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
        )
    if not file:
        return

    t = ax_name(file)
    fileshort = t[1]
    
    # Read the stack into global state
    stack_rb(file)
    
    image_stack = AXIS_STATE.get('image_stack')
    if image_stack is None:
        print("Error: Failed to load stack.")
        return

    nx, ny, nz = image_stack.shape
    print(f"Stack parameters: n_cols={nx}, n_rows={ny}, n_imgs={nz}")

    # --- Define Modification ---
    # IDL rotate(arr, 7) -> X1 = X0, Y1 = -Y0 (Vertical Flip)
    # IDL rotate(arr, 5) -> X1 = -X0, Y1 = Y0 (Horizontal Flip)
    # Note: IDL arrays are (col, row). Python/NumPy are typically (row, col) or (y, x).
    # However, aXis convention in Python seems to be (x, y) or (col, row) based on previous conversions.
    # Let's assume image_stack is (nx, ny, nz).
    
    # Flip Vertical (Y-axis): flip along axis 1
    # Flip Horizontal (X-axis): flip along axis 0
    
    if flip:
        print("Applying Vertical Flip (Y -> -Y)...")
        # In IDL: rotate(arr, 7)
        # In NumPy for (nx, ny): flip along axis 1
        image_stack = np.flip(image_stack, axis=1)
        suffix = "_f"
        
    elif mirror:
        print("Applying Horizontal Mirror (X -> -X)...")
        # In IDL: rotate(arr, 5)
        # In NumPy for (nx, ny): flip along axis 0
        image_stack = np.flip(image_stack, axis=0)
        suffix = "_m"
    else:
        print("No transformation specified.")
        return

    # Update global state
    AXIS_STATE['image_stack'] = image_stack

    # --- Save Result ---
    file_out = filedialog.asksaveasfilename(
        title="Name of modified stack",
        initialfile=f"{fileshort}{suffix}.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if file_out:
        stack_wb(file_out)

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_transform ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "test_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack_trans.ncb"
    
    # --- Test 1: Vertical Flip ---
    print("\n1. Testing Vertical Flip...")
    # Setup dummy stack with gradient
    nx, ny, nz = 4, 4, 2
    # Create data where y-values increase
    data = np.zeros((nx, ny, nz))
    for y in range(ny):
        data[:, y, :] = y
        
    AXIS_STATE['image_stack'] = data
    
    # Run transform
    # We need to bypass the stack_rb call which resets the data
    # So we'll mock stack_rb to do nothing
    original_stack_rb = stack_rb
    def mock_stack_rb(file, **kwargs): pass
    stack_rb = mock_stack_rb # Override
    
    stack_transform(file="test_stack.ncb", flip=True)
    
    # Verify
    res_stack = AXIS_STATE['image_stack']
    # Original col 0: [0, 1, 2, 3]
    # Flipped col 0: [3, 2, 1, 0]
    print(f"Original col 0: {data[0,:,0]}")
    print(f"Flipped col 0:  {res_stack[0,:,0]}")
    assert res_stack[0, 0, 0] == 3
    assert res_stack[0, 3, 0] == 0
    print("Vertical flip passed.")

    # --- Test 2: Horizontal Mirror ---
    print("\n2. Testing Horizontal Mirror...")
    # Create data where x-values increase
    data = np.zeros((nx, ny, nz))
    for x in range(nx):
        data[x, :, :] = x
        
    AXIS_STATE['image_stack'] = data
    
    stack_transform(file="test_stack.ncb", mirror=True)
    
    # Verify
    res_stack = AXIS_STATE['image_stack']
    # Original row 0: [0, 1, 2, 3]
    # Mirrored row 0: [3, 2, 1, 0]
    print(f"Original row 0: {data[:,0,0]}")
    print(f"Mirrored row 0: {res_stack[:,0,0]}")
    assert res_stack[0, 0, 0] == 3
    assert res_stack[3, 0, 0] == 0
    print("Horizontal mirror passed.")
    
    # Restore
    stack_rb = original_stack_rb

    print("\nTest complete.")
