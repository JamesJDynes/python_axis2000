import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Create dummy data
    n_cols, n_rows, n_energies = 50, 60, 10
    stack = np.random.rand(n_cols, n_rows, n_energies)
    
    # Simulate loading metadata into global state
    AXIS_STATE['image_stack'] = stack
    AXIS_STATE['n_cols'] = n_cols
    AXIS_STATE['n_rows'] = n_rows
    AXIS_STATE['x_start'] = 1.0
    AXIS_STATE['x_stop'] = 6.0
    AXIS_STATE['y_start'] = 1.0
    AXIS_STATE['y_stop'] = 7.0

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing expanded stack to file: {filename}")
    # In a real app, this would save AXIS_STATE['image_stack'] and other metadata.

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_stack_expand(group=None):
    """
    Reads a stack, expands its canvas to a user-defined size, centers the
    original stack within the new canvas, and saves the result.
    """
    
    # --- Read in stack ---
    file = filedialog.askopenfilename(
        title="Select Stack File to Expand",
        filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
    )
    if not file:
        print("File selection cancelled.")
        return
        
    stack_rb(file)
    image_stack = AXIS_STATE.get('image_stack')
    if image_stack is None:
        print("Failed to load stack.")
        return
        
    n_cols, n_rows, n_ev = image_stack.shape
    x_start, x_stop = AXIS_STATE.get('x_start', 0), AXIS_STATE.get('x_stop', n_cols)
    y_start, y_stop = AXIS_STATE.get('y_start', 0), AXIS_STATE.get('y_stop', n_rows)
    
    # --- Get new canvas dimensions from user ---
    x_pixel_size = (x_stop - x_start) / n_cols
    y_pixel_size = (y_stop - y_start) / n_rows
    
    print(f"Original Pixel sizes - X: {x_pixel_size:.3f}, Y: {y_pixel_size:.3f}")
    
    # Get new physical boundaries
    x_min_new = get_num(prompt='Expand: X-min', val=x_start - 1.0, group=group)
    x_max_new = get_num(prompt='Expand: X-max', val=x_stop + 1.0, group=group)
    y_min_new = get_num(prompt='Expand: Y-min', val=y_start - 1.0, group=group)
    y_max_new = get_num(prompt='Expand: Y-max', val=y_stop + 1.0, group=group)
    
    if any(v is None for v in [x_min_new, x_max_new, y_min_new, y_max_new]):
        print("Expansion cancelled.")
        return
        
    # --- Construct new image_stack array ---
    nx_new = int(round((x_max_new - x_min_new) / x_pixel_size))
    ny_new = int(round((y_max_new - y_min_new) / y_pixel_size))
    
    # Create the new canvas, filled with the minimum value of the original stack
    fill_value = np.min(image_stack)
    expanded_stack = np.full((nx_new, ny_new, n_ev), fill_value, dtype=image_stack.dtype)
    
    # --- Calculate placement offset ---
    # nxs, nys are the starting pixel indices in the new canvas
    nxs = int(round((x_start - x_min_new) / x_pixel_size))
    nys = int(round((y_start - y_min_new) / y_pixel_size))
    
    # Check if the original image fits
    if (nxs + n_cols > nx_new) or (nys + n_rows > ny_new):
        print("Error: New canvas is too small to contain the original image.")
        return
        
    # Place the original stack into the expanded canvas
    expanded_stack[nxs : nxs + n_cols, nys : nys + n_rows, :] = image_stack
    
    # --- Update global state with the new, expanded stack ---
    AXIS_STATE['image_stack'] = expanded_stack
    AXIS_STATE['n_cols'] = nx_new
    AXIS_STATE['n_rows'] = ny_new
    AXIS_STATE['x_start'] = x_min_new
    AXIS_STATE['x_stop'] = x_max_new
    AXIS_STATE['y_start'] = y_min_new
    AXIS_STATE['y_stop'] = y_max_new
    
    # --- Write expanded stack ---
    base, ext = os.path.splitext(file)
    default_new_name = base + 'e' + ext
    
    outfile = filedialog.asksaveasfilename(
        title="Save Expanded Stack As...",
        initialfile=default_new_name,
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if outfile:
        stack_wb(outfile)

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_stack_expand ---")
    
    # This function is highly interactive.
    # We will mock the dialogs for an automated test.
    
    # Mock file dialogs
    filedialog.askopenfilename = lambda **kwargs: "dummy_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "dummy_stack_expanded.ncb"
    
    # Mock numerical input
    def mock_get_num(prompt, val, **kwargs):
        if 'X-min' in prompt: return 0.0
        if 'X-max' in prompt: return 7.0
        if 'Y-min' in prompt: return 0.0
        if 'Y-max' in prompt: return 8.0
        return val
    get_num = mock_get_num
    
    ax_stack_expand()
    
    # Verify the new stack dimensions in the global state
    print("\n--- Verification ---")
    new_stack = AXIS_STATE.get('image_stack')
    if new_stack is not None:
        print(f"Original stack shape: (50, 60, 10)")
        print(f"New stack shape: {new_stack.shape}")
        # Expected new shape: nx_new = (7-0)/0.1 = 70, ny_new = (8-0)/0.1 = 80
        assert new_stack.shape == (70, 80, 10)
        print("Test passed.")
    else:
        print("Test failed: New stack not created.")
        
    root.destroy()
