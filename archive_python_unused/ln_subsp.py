import numpy as np
import tkinter as tk
from tkinter import simpledialog
from scipy.interpolate import interp1d

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def buffer(**kwargs):
    return simpledialog.askinteger("Input", "Enter buffer number for reference spectrum")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def SetGraf(window_name): pass

def ln_subsp():
    """
    Subtracts a reference spectrum from a linescan image.
    """
    
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf)
    
    if not tmp or tmp.get('t') != '2d':
        print("Linescans: subtract reference - only for linescans or images.")
        return

    SetGraf('MainImg')
    
    # --- Get Reference Spectrum ---
    bt = buffer()
    if bt is None or bt < 0: return
    
    tmp2 = AXIS_STATE.get('Data', {}).get(bt)
    if not tmp2 or tmp2.get('t') != '1d':
        print("Selected buffer does not contain a 1D reference spectrum.")
        return
        
    # --- Interpolate Reference to Linescan Energy Axis ---
    img_axis = tmp['x']
    ref_axis = tmp2['x']
    
    # Find common range
    xmin = max(np.min(img_axis), np.min(ref_axis))
    xmax = min(np.max(img_axis), np.max(ref_axis))
    
    if xmin >= xmax:
        print("No common energy values between linescan and reference.")
        return
        
    # Create interpolation function for the reference spectrum
    f_interp = interp1d(ref_axis, tmp2['d'], bounds_error=False, fill_value=0.0)
    
    # Create new common energy axis and interpolated reference
    common_axis_mask = (img_axis >= xmin) & (img_axis <= xmax)
    new_x_axis = img_axis[common_axis_mask]
    y2 = f_interp(new_x_axis)
    
    # --- Prepare New Data Structure ---
    # Trim the original data to the common energy range
    new_data = tmp['d'][common_axis_mask, :]
    
    # --- Subtract Reference from Each Line ---
    # new_data shape is (nx_new, ny). y2 shape is (nx_new,).
    # We need to subtract the 1D array y2 from each column of new_data.
    # Broadcasting (y2[:, np.newaxis]) makes it a column vector that can be
    # subtracted from the 2D data array.
    
    subtracted_data = new_data - y2[:, np.newaxis]
    
    # --- Create and Store Result ---
    new_struct = {
        't': '2d',
        'x': new_x_axis,
        'y': tmp['y'],
        'd': subtracted_data,
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': tmp.get('dl', '') + '- ref.'
    }
    
    # Store result in buffer 0
    HANDLE_VALUE(0, new_struct, set_val=True)
    AXIS_STATE['CurBuf'] = 0
    PlotBuf(0)
    
    print("Reference spectrum subtracted.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ln_subsp ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['CurBuf'] = 0
    
    # Create a dummy linescan image
    x = np.linspace(280, 300, 101)
    y = np.linspace(0, 10, 51)
    xx, yy = np.meshgrid(x, y, indexing='ij')
    
    # Data is a peak plus a background that is the same for all lines
    background = 0.5 * np.exp(-((xx - 285)**2) / 10**2)
    peak = (yy + 1) * np.exp(-((xx - 290)**2) / 2**2)
    d = peak + background
    
    AXIS_STATE['Data'][0] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Linescan'}
    
    # Create a dummy reference spectrum (the background)
    ref_spec = 0.5 * np.exp(-((x - 285)**2) / 10**2)
    AXIS_STATE['Data'][1] = {'t': '1d', 'x': x, 'd': ref_spec, 'dl': 'Reference'}
    
    # Mock user input
    simpledialog.askinteger = lambda *args, **kwargs: 1 # Select buffer 1
    
    # Run the function
    ln_subsp()
    
    # --- Verification ---
    result = AXIS_STATE['Data'][0]
    print(f"Result label: {result['dl']}")
    
    # The result should be just the peak data, without the background.
    # Let's check the value at a point far from the peak (e.g., x=280)
    # It should be close to zero.
    
    val_at_280 = result['d'][0, 25] # x=280, y=5
    print(f"Value at (280, 5) after subtraction: {val_at_280:.4f}")
    assert np.isclose(val_at_280, 0.0)
    
    print("Test passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        ax1.imshow(d.T, aspect='equal', origin='lower')
        ax1.set_title("Original Linescan")
        im = ax2.imshow(result['d'].T, aspect='equal', origin='lower')
        ax2.set_title("After Background Subtraction")
        fig.colorbar(im, ax=ax2)
        plt.show()
    except ImportError:
        pass
