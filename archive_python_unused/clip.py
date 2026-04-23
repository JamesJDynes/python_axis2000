import numpy as np
import tkinter as tk
from tkinter import simpledialog
import matplotlib.pyplot as plt

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def spc_save(data):
    print("Saving histogram data (placeholder)...")
    return "hist.txt"

def clip(tmp, save_hist=False, numeric=False):
    """
    Selects a subset of intensities of an image by clipping values outside a range.
    
    Args:
        tmp (dict): An AXIS 2d structure (image).
        save_hist (bool): If True, write out histogram.
        numeric (bool): If True, use numerical input for limits instead of cursor.
        
    Returns:
        dict: The result is an AXIS 2d structure with modified intensities.
    """
    
    if not isinstance(tmp, dict) or 'd' not in tmp:
        print("Error: Input must be a valid data structure.")
        return tmp

    dt = np.array(tmp['d'], dtype=float)
    n_bins = 400
    
    # Calculate histogram
    # Ignoring NaNs for min/max calculation
    xmn = np.nanmin(dt)
    xmx = np.nanmax(dt)
    
    if np.isnan(xmn) or np.isnan(xmx):
        print("Error: Image contains only NaNs.")
        return tmp
        
    # Create bins
    bins = np.linspace(xmn, xmx, n_bins + 1)
    # Calculate histogram
    hist, bin_edges = np.histogram(dt[~np.isnan(dt)], bins=bins)
    
    # Bin centers for plotting
    xt = (bin_edges[:-1] + bin_edges[1:]) / 2
    
    if save_hist:
        tmph = {
            't': '1d', 
            'x': xt, 
            'd': hist, 
            'dn': hist, 
            'xl': 'value', 
            'yl': 'number', 
            'dl': 'hist ' + tmp.get('dl', '')
        }
        spc_save(tmph)

    clo = xmn
    chi = xmx
    
    # Retrieve last used values from global state if available
    # IDL uses xlock(1) and ylock(1)
    xlock = AXIS_STATE.get('xlock', [0.0, 0.0])
    ylock = AXIS_STATE.get('ylock', [0.0, 0.0])
    
    if numeric:
        # Use last values if they are non-zero/valid, otherwise default to min/max
        # IDL logic: clo = xlock(1) & chi = ylock(1)
        # But we should probably default to current range if lock is 0?
        # The IDL code sets clo=min, then overwrites with xlock(1).
        # Let's assume xlock has meaningful defaults or 0.
        
        default_clo = xlock[1] if xlock[1] != 0 else xmn
        default_chi = ylock[1] if ylock[1] != 0 else xmx
        
        clo = get_num(prompt='lower limit', val=default_clo)
        chi = get_num(prompt='upper limit', val=default_chi)
        
        if clo is None or chi is None: return tmp
        
    else:
        # Interactive selection using matplotlib
        print("Clip: Select lower and upper limits on the histogram.")
        
        fig, ax = plt.subplots()
        ax.plot(xt, hist)
        ax.set_title("Select Lower and Upper Limits")
        ax.set_xlabel("Intensity")
        ax.set_ylabel("Count")
        
        # Use ginput to get 2 clicks
        pts = plt.ginput(2, timeout=-1)
        plt.close(fig)
        
        if len(pts) < 2:
            print("Selection cancelled.")
            return tmp
            
        x_clicks = [p[0] for p in pts]
        clo = min(x_clicks)
        chi = max(x_clicks)

    # Save values to global state
    xlock[1] = clo
    ylock[1] = chi
    AXIS_STATE['xlock'] = xlock
    AXIS_STATE['ylock'] = ylock

    # Perform clipping
    # Replace values < clo with clo
    # Replace values > chi with chi
    
    # Count replacements for reporting
    n_low = np.sum(dt < clo)
    n_high = np.sum(dt > chi)
    n_total = dt.size
    n_kept = n_total - n_low - n_high
    
    dt = np.clip(dt, clo, chi)
    
    # Handle NaNs: replace with minimum (clo)
    nan_mask = np.isnan(dt)
    if np.any(nan_mask):
        dt[nan_mask] = np.nanmin(dt)
        
    print(f"CLIP kept {n_kept} values between {clo:.2g} and {chi:.2g}")
    print(f" and replaced {n_low + n_high} points with limits")
    
    # Create new structure
    tmpN = tmp.copy()
    tmpN['d'] = dt
    
    # Update label
    # IDL: tmp.dl = tmp.dl + ' Cl '+ strcompress(...)
    label_suffix = f" Cl {clo:.2g}-{chi:.2g}"
    tmpN['dl'] = tmp.get('dl', '') + label_suffix
    
    # Ensure 'e' tag exists
    if 'e' not in tmpN:
        tmpN['e'] = 0.0
        
    return tmpN

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing clip ---")
    
    # Setup dummy state
    root = tk.Tk()
    root.withdraw()
    AXIS_STATE['xlock'] = [0.0, 0.0]
    AXIS_STATE['ylock'] = [0.0, 0.0]
    
    # Create a dummy image with a wide range of values
    # 100x100 image with values from 0 to 100
    img_data = np.random.rand(100, 100) * 100
    # Add some outliers
    img_data[0, 0] = -50
    img_data[0, 1] = 150
    
    tmp = {
        't': '2d',
        'x': np.arange(100),
        'y': np.arange(100),
        'd': img_data,
        'dl': 'Test Image'
    }
    
    # Test numerical clipping
    print("\nTesting numerical clipping (0 to 100)...")
    # Mock user input
    inputs = [0.0, 100.0]
    input_iter = iter(inputs)
    simpledialog.askfloat = lambda *args, **kwargs: next(input_iter)
    
    result = clip(tmp, numeric=True)
    
    print(f"Result min: {np.min(result['d']):.2f}")
    print(f"Result max: {np.max(result['d']):.2f}")
    print(f"Result label: {result['dl']}")
    
    assert np.min(result['d']) >= 0.0
    assert np.max(result['d']) <= 100.0
    
    print("\nTest complete.")
