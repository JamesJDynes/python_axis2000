# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
from tkinter import simpledialog, messagebox

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {
        'CurBuf': 0,
        'Data': [None] * 10,
        'factor': [1.0, 1.0]
    }

# --- Placeholder functions for missing modules ---
def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def buffer(group=None):
    """Prompts user to select a buffer."""
    res = simpledialog.askinteger("Select Buffer", "Enter buffer number (1-9):")
    return [res] if res is not None else -1

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting buffer {buf_num}")

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"Data updated in buffer {handle}.")

def ax_mesh(s1, s2):
    """
    Placeholder for interpolating s2 onto s1's x-axis.
    In a real implementation, this would be more robust.
    """
    print("Interpolating spectrum 2 onto spectrum 1's axis...")
    s2['d'] = np.interp(s1['x'], s2['x'], s2['d'])
    s2['x'] = s1['x']
    return 1 # Return 1 for success

def axis_add():
    """
    Performs a weighted sum of two 1D spectra from different buffers.
    """
    # Get the first spectrum from the current buffer
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp1 = AXIS_STATE['Data'][cur_buf]

    if not isinstance(tmp1, dict) or tmp1.get('t') != '1d':
        messagebox.showerror("Error", "Add Buffers: Current buffer is not a 1D spectrum.")
        return

    # Get scaling factor for the first buffer
    s1 = get_num('Scale for first buffer', val=AXIS_STATE.get('factor', [1.0, 1.0])[0])
    if s1 is None: return
    AXIS_STATE['factor'][0] = s1

    # Get the second buffer
    b = buffer()
    if b == -1: return
    
    buf2_idx = b[0]
    PlotBuf(buf2_idx) # Show the selected buffer

    # Get scaling factor for the second buffer
    s2 = get_num('Scale for second buffer', val=AXIS_STATE.get('factor', [1.0, 1.0])[1])
    if s2 is None: return
    AXIS_STATE['factor'][1] = s2

    # Get the second spectrum
    tmp2 = AXIS_STATE['Data'][buf2_idx]
    if not isinstance(tmp2, dict) or tmp2.get('t') != '1d':
        messagebox.showerror("Error", "Add Buffers: Selected buffer is not a 1D spectrum.")
        return

    # Interpolate tmp2 onto tmp1's x-axis
    if ax_mesh(tmp1, tmp2) == 1:
        # Perform weighted addition
        y1 = tmp1['d']
        y2 = tmp2['d'] # This is now the interpolated data
        d = s1 * y1 + s2 * y2
        
        # Create new label
        dl = f"{s1:.2g}*({tmp1.get('dl', '')}) + {s2:.2g}*({tmp2.get('dl', '')})"
        
        # Create new aXis structure
        result_s = {
            't': '1d',
            'x': tmp1['x'],
            'd': d,
            'xl': tmp1.get('xl', ''),
            'dn': d, # Assuming dn is the same as d
            'dl': dl
        }
        
        # Store result in buffer 0 and plot
        HANDLE_VALUE(0, result_s, set_val=True)
        PlotBuf(0)
    else:
        messagebox.showerror("Error", "Buffers do not overlap. Add not performed.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing axis_add ---")

    # Setup dummy state
    AXIS_STATE['CurBuf'] = 1
    # Spectrum 1
    AXIS_STATE['Data'][1] = {
        't': '1d', 'x': np.array([1, 2, 3, 4]), 'd': np.array([10, 20, 30, 40]), 'dl': 'Spec1'
    }
    # Spectrum 2 on a different x-axis
    AXIS_STATE['Data'][2] = {
        't': '1d', 'x': np.array([1.5, 2.5, 3.5, 4.5]), 'd': np.array([5, 5, 5, 5]), 'dl': 'Spec2'
    }
    AXIS_STATE['factor'] = [1.0, 1.0]

    # Mock user dialogs
    # Scale 1=2.0, Buffer=2, Scale 2=0.5
    user_inputs = iter([2.0, 2, 0.5])
    def mock_dialog(*args, **kwargs):
        return next(user_inputs)
    
    simpledialog.askfloat = mock_dialog
    simpledialog.askinteger = mock_dialog

    # Run the function
    axis_add()

    # Verification
    print("\nVerifying result in buffer 0...")
    result = AXIS_STATE['Data'][0]
    if result:
        print(f"  Result label: {result['dl']}")
        print(f"  Result data: {result['d']}")
        
        # Expected result:
        # s1=2, s2=0.5
        # tmp1.d = [10, 20, 30, 40]
        # tmp2 is interpolated onto tmp1's x-axis. Since it's constant at 5, it will be [5,5,5,5]
        # result = 2.0 * [10,20,30,40] + 0.5 * [5,5,5,5]
        #        = [20,40,60,80] + [2.5, 2.5, 2.5, 2.5]
        #        = [22.5, 42.5, 62.5, 82.5]
        expected_data = np.array([22.5, 42.5, 62.5, 82.5])
        assert np.allclose(result['d'], expected_data)
        print("Test passed.")
    else:
        print("Test failed: No result in buffer 0.")

    print("\nTest complete.")
