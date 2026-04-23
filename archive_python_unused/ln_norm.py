import numpy as np
import tkinter as tk
from tkinter import simpledialog, messagebox
from scipy.interpolate import interp1d

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def buffer(**kwargs):
    return simpledialog.askinteger("Input", "Enter buffer number for normalization vector")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def SetGraf(window_name): pass
def axis_log(message): print(f"LOG: {message}")

def ln_norm(vertical=False, horizontal=False):
    """
    Normalizes each line of a linescan or image.
    
    - Default: Normalizes to Io (converts to absorbance).
    - vertical=True: Normalizes each column by a 1D vertical profile.
    - horizontal=True: Normalizes each row by a 1D horizontal profile.
    """
    
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf)
    
    if not tmp or tmp.get('t') != '2d':
        print("Linescan.normalize - only for images")
        return

    # --- Get Normalization Vector ---
    if vertical:
        axis_log("Line normalize VERTICAL: avg * (image / V-line)")
    elif horizontal:
        axis_log("Line normalize HORIZONTAL: avg * (image / H-line)")
    else:
        axis_log("Linescan normalize: -ln(IMAGE / Io)")
        
    SetGraf('MainImg')
    
    bt = buffer()
    if bt is None or bt < 0: return
    
    tmp2 = AXIS_STATE.get('Data', {}).get(bt)
    if not tmp2 or tmp2.get('t') != '1d':
        print("Selected buffer does not contain a 1D spectrum/profile.")
        return
        
    # --- Interpolate Normalization Vector ---
    # Determine the common range and interpolate tmp2 onto the image's axis
    
    if vertical:
        img_axis = tmp['y']
        norm_axis = tmp2['x']
    else: # Horizontal or Io
        img_axis = tmp['x']
        norm_axis = tmp2['x']
        
    # Find common range
    xmin = max(np.min(img_axis), np.min(norm_axis))
    xmax = min(np.max(img_axis), np.max(norm_axis))
    
    if xmin >= xmax:
        axis_log("No common range between image and normalization vector.")
        return
        
    # Create interpolation function for the normalization vector
    f_interp = interp1d(norm_axis, tmp2['d'], bounds_error=False, fill_value=np.nan)
    
    # Create new common axis and interpolated normalization vector
    common_axis_mask = (img_axis >= xmin) & (img_axis <= xmax)
    new_axis = img_axis[common_axis_mask]
    y2 = f_interp(new_axis)
    
    # --- Prepare New Data Structure ---
    if vertical:
        new_data = tmp['d'][:, common_axis_mask]
        new_struct = {'t': '2d', 'x': tmp['x'], 'y': new_axis, 'd': new_data, 'dl': tmp.get('dl', '')}
    else:
        new_data = tmp['d'][common_axis_mask, :]
        new_struct = {'t': '2d', 'x': new_axis, 'y': tmp['y'], 'd': new_data, 'dl': tmp.get('dl', '')}
        
    # --- Apply Normalization ---
    if horizontal or vertical:
        if messagebox.askyesno("Question", "Normalize to mean value of line?"):
            y2_mean = np.nanmean(y2)
            if y2_mean != 0:
                y2 /= y2_mean
                
        if vertical:
            # Normalize each column by the vertical profile y2
            # new_data shape is (nx, ny_new). y2 shape is (ny_new,).
            new_struct['d'] = new_struct['d'] / (y2[np.newaxis, :] + 1e-9)
            new_struct['dl'] += ' Vnorm'
        else: # Horizontal
            # Normalize each row by the horizontal profile y2
            # new_data shape is (nx_new, ny). y2 shape is (nx_new,).
            new_struct['d'] = new_struct['d'] / (y2[:, np.newaxis] + 1e-9)
            new_struct['dl'] += ' Hnorm'
            
    else: # Io normalization (absorbance)
        # new_data shape is (nx_new, ny). y2 shape is (nx_new,).
        with np.errstate(divide='ignore', invalid='ignore'):
            absorbance = -np.log(new_struct['d'] / (y2[:, np.newaxis] + 1e-9))
        absorbance[np.isinf(absorbance)] = 0 # Clean up infs
        absorbance = np.nan_to_num(absorbance)
        new_struct['d'] = absorbance
        new_struct['dl'] += ' Abs'
        
    # --- Store Result ---
    HANDLE_VALUE(0, new_struct, set_val=True)
    AXIS_STATE['CurBuf'] = 0
    PlotBuf(0)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ln_norm ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['CurBuf'] = 0
    
    # Create a dummy linescan image
    x = np.linspace(280, 300, 101)
    y = np.linspace(0, 10, 51)
    xx, yy = np.meshgrid(x, y, indexing='ij')
    d = (yy + 1) * np.exp(-((xx - 290)**2) / 5**2)
    AXIS_STATE['Data'][0] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Linescan'}
    
    # Create a dummy Io spectrum for normalization
    io_spec = 1.0 - 0.5 * np.exp(-((x - 285)**2) / 10**2)
    AXIS_STATE['Data'][1] = {'t': '1d', 'x': x, 'd': io_spec, 'dl': 'Io Spectrum'}
    
    # Mock user input
    simpledialog.askinteger = lambda *args, **kwargs: 1 # Select buffer 1
    
    # --- Test Io normalization ---
    print("\n1. Testing Io normalization (absorbance)...")
    ln_norm(vertical=False, horizontal=False)
    
    # Verification
    result = AXIS_STATE['Data'][0]
    print(f"Result label: {result['dl']}")
    assert 'Abs' in result['dl']
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5), sharey=True)
        ax1.imshow(d.T, aspect='equal', origin='lower')
        ax1.set_title("Original")
        im = ax2.imshow(result['d'].T, aspect='equal', origin='lower')
        ax2.set_title("Normalized (Absorbance)")
        fig.colorbar(im, ax=ax2)
        plt.show()
    except ImportError:
        pass
        
    print("\nTest complete.")
