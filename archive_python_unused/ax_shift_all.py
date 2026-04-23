import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_shift_all():
    """
    Applies an X-axis (energy) shift to all spectra currently loaded
    in the data buffers.
    """
    
    # Get the shift value from the user
    shift_val = get_num(prompt='Energy shift to apply to all spectra', val=0.0)
    
    if shift_val is None:
        print("Shift operation cancelled.")
        return
        
    print(f"Applying shift of {shift_val} to all spectra...")
    
    # Iterate through all possible data buffers (assuming 10)
    for i in range(10):
        # Get the data structure from the buffer
        data_struct = AXIS_STATE.get('Data', {}).get(i)
        
        # Check if it's a valid 1D spectrum
        if isinstance(data_struct, dict) and data_struct.get('t') == '1d':
            # Apply the shift to the x-axis
            data_struct['x'] += shift_val
            
            # Update the label to reflect the shift
            if 'dl' in data_struct:
                # Avoid adding multiple shift indicators
                if 'S-' not in data_struct['dl']:
                    data_struct['dl'] += ' S-'
            
            print(f"Shifted spectrum in buffer {i}")
            
            # In a real application, you would likely want to trigger a replot
            # of this buffer. For this conversion, we'll just modify the data.
            # PlotBuf(i) 
            
    print("Shift operation complete.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_shift_all ---")
    
    # 1. Setup a dummy AXIS_STATE with some spectra
    AXIS_STATE['Data'] = [None] * 10
    
    # Spectrum in buffer 1
    AXIS_STATE['Data'][1] = {
        't': '1d',
        'x': np.array([10.0, 11.0, 12.0]),
        'd': np.array([1, 2, 1]),
        'dl': 'Spectrum 1'
    }
    
    # Spectrum in buffer 3
    AXIS_STATE['Data'][3] = {
        't': '1d',
        'x': np.array([20.0, 21.0, 22.0]),
        'd': np.array([5, 8, 5]),
        'dl': 'Spectrum 3'
    }
    
    # An image in buffer 5 (should be ignored)
    AXIS_STATE['Data'][5] = {'t': '2d', 'd': [[1]]}
    
    print("\nOriginal Data:")
    print(f"Buffer 1 X-axis: {AXIS_STATE['Data'][1]['x']}")
    print(f"Buffer 3 X-axis: {AXIS_STATE['Data'][3]['x']}")
    
    # 2. Mock the user input dialog
    test_shift = -2.5
    simpledialog.askfloat = lambda **kwargs: test_shift
    
    # 3. Run the function
    ax_shift_all()
    
    # 4. Verify the results
    print("\nShifted Data:")
    print(f"Buffer 1 X-axis: {AXIS_STATE['Data'][1]['x']}")
    print(f"Buffer 3 X-axis: {AXIS_STATE['Data'][3]['x']}")
    
    expected_x1 = np.array([7.5, 8.5, 9.5])
    expected_x3 = np.array([17.5, 18.5, 19.5])
    
    assert np.allclose(AXIS_STATE['Data'][1]['x'], expected_x1)
    assert np.allclose(AXIS_STATE['Data'][3]['x'], expected_x3)
    assert 'S-' in AXIS_STATE['Data'][1]['dl']
    
    # Verify that the image was not affected
    assert 'x' not in AXIS_STATE['Data'][5]
    
    print("\nTest passed.")
