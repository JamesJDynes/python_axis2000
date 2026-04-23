import numpy as np
import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    """Simulates getting a number from the user."""
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_spec_delete(from_start=False):
    """
    Deletes a specified number of points from the beginning or end of a spectrum.
    
    Args:
        from_start (bool): If True, delete points from the start of the spectrum.
                           If False (default), delete from the end.
    """
    
    # Get the current spectrum from the global state
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    data_struct = AXIS_STATE.get('Data', {}).get(cur_buf_idx)
    
    if not isinstance(data_struct, dict) or data_struct.get('t') != '1d':
        print("Delete: This operation is only for 1D spectra.")
        return
        
    # Get the number of points to delete from the user
    prompt_text = "Number of points to delete from START" if from_start else "Number of points to delete from END"
    n_del = simpledialog.askinteger("Input", prompt_text, initialvalue=10)
    
    if n_del is None or n_del < 0:
        print("Delete operation cancelled or invalid number.")
        return
        
    # Get the data arrays
    x = data_struct['x']
    d = data_struct['d']
    
    if n_del >= len(x):
        print("Cannot delete all points in the spectrum.")
        return
        
    # Perform the deletion using array slicing
    if from_start:
        # Delete from the start
        new_x = x[n_del:]
        new_d = d[n_del:]
        op_str = f"Del-S {n_del}"
    else:
        # Delete from the end
        new_x = x[:-n_del]
        new_d = d[:-n_del]
        op_str = f"Del-E {n_del}"
        
    # Create a new data structure for the result
    # The result is typically placed in buffer 0
    new_struct = {
        't': '1d',
        'x': new_x,
        'd': new_d,
        'dn': new_d.copy(), # Also truncate the normalization reference
        'xl': data_struct.get('xl', ''),
        'yl': data_struct.get('yl', ''),
        'dl': f"{op_str} {data_struct.get('dl', '')}"
    }
    
    # Update buffer 0 with the new spectrum
    AXIS_STATE['Data'][0] = new_struct
    print(f"Deleted {n_del} points. Result is in buffer 0.")
    
    # In a real app, you would then plot buffer 0
    # PlotBuf(0)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_spec_delete ---")
    
    # 1. Setup a dummy AXIS_STATE
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['CurBuf'] = 1
    
    original_x = np.arange(100.0)
    original_d = np.sin(original_x / 10.0)
    
    AXIS_STATE['Data'][1] = {
        't': '1d',
        'x': original_x.copy(),
        'd': original_d.copy(),
        'dl': 'Original Spectrum'
    }
    
    # --- Test 1: Delete from END ---
    print("\n1. Deleting 20 points from the END...")
    # Mock the user input
    simpledialog.askinteger = lambda *args, **kwargs: 20
    
    ax_spec_delete(from_start=False)
    
    # Verify the result in buffer 0
    result_end = AXIS_STATE['Data'][0]
    print(f"  New length: {len(result_end['x'])}")
    assert len(result_end['x']) == 80
    assert result_end['x'][-1] == 79.0
    print("  Verification PASSED.")
    
    # --- Test 2: Delete from START ---
    print("\n2. Deleting 15 points from the START...")
    # Reset current buffer for the test
    AXIS_STATE['CurBuf'] = 1
    AXIS_STATE['Data'][1]['x'] = original_x.copy() # Restore original
    
    # Mock the user input
    simpledialog.askinteger = lambda *args, **kwargs: 15
    
    ax_spec_delete(from_start=True)
    
    # Verify the result in buffer 0
    result_start = AXIS_STATE['Data'][0]
    print(f"  New length: {len(result_start['x'])}")
    assert len(result_start['x']) == 85
    assert result_start['x'][0] == 15.0
    print("  Verification PASSED.")
    
    print("\nAll tests passed.")
