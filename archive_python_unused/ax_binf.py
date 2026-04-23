import numpy as np
import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axis_log(message):
    print(f"LOG: {message}")

def rebin(a, new_shape):
    """
    Resizes a 2D array to a new shape by averaging (binning).
    This mimics IDL's rebin which resamples data.
    """
    shape = (new_shape[0], a.shape[0] // new_shape[0],
             new_shape[1], a.shape[1] // new_shape[1])
    return a.reshape(shape).mean(-1).mean(1)

def ax_binf(image, silent=False, axis=False, bin_factor=None):
    """
    Bins an image provided as an aXis2000 2d structure.
    
    Args:
        image (dict): aXis2000 2d structure.
        silent (bool): If True, do not print tracking comments.
        axis (bool): Flag to identify called from AXIS.
        bin_factor (int): Number of pixels to average.
        
    Returns:
        dict: The binned image structure, or 0 on failure.
    """
    
    # Determine if AXIS is running
    axis_on = axis or (AXIS_STATE.get('Axis_ID') is not None)
    
    if bin_factor is None:
        bin_factor = 2
        if axis_on:
            bin_factor = int(get_num(prompt='bin factor ', val=bin_factor, group=AXIS_STATE.get('Axis_ID')))
        else:
            bin_factor = int(get_num(prompt='bin factor ', val=bin_factor))
            
    if not isinstance(image, dict):
        axis_log('ax_bin: data provided is not an aXis2000 structure')
        return 0
        
    if image.get('t') != '2d':
        axis_log('ax_bin: aXis2000 structure is not 2d')
        return 0
        
    n_cols = len(image['x'])
    n_rows = len(image['y'])
    
    # Truncate if needed
    xtra_c = 0
    xtra_r = 0
    tmp2 = image['d']
    
    if n_cols % bin_factor != 0 or n_rows % bin_factor != 0:
        nct = (n_cols // bin_factor) * bin_factor
        nrt = (n_rows // bin_factor) * bin_factor
        
        xtra_c = n_cols - nct
        xtra_r = n_rows - nrt
        
        if not silent:
            print(f'truncate image to {nct}, {nrt}')
            
        # Force size to integer multiple of bin
        # IDL: tmp2 = tmp(0:n_cols-xtra_c, 0:n_rows-xtra_r) -> inclusive end?
        # IDL array slicing is inclusive. n_cols-xtra_c is the index of the last element to keep?
        # If n_cols=10, bin=3 -> nct=9, xtra=1. Keep 0..8. n_cols-xtra = 9.
        # So tmp(0:9) has 10 elements? No, 0:8 has 9 elements.
        # IDL: 0 : n_cols - xtra_c -> 0 : 9 (length 10) if xtra=1?
        # Wait, n_cols - xtra_c = nct.
        # tmp(0:nct) has length nct+1.
        # We want length nct. So indices 0 to nct-1.
        # The IDL code says: tmp(0:n_cols-xtra_c, ...)
        # If n_cols=10, xtra=1, nct=9. Range 0:9 -> 10 elements.
        # This seems to imply it keeps one extra? Or my understanding of IDL slicing is off.
        # IDL: arr[0:4] has 5 elements.
        # If we want 9 elements, we need 0:8.
        # So we should slice up to nct.
        
        # Python slicing is exclusive. data[:nct] gives nct elements.
        tmp2 = image['d'][:nct, :nrt]
        
    else:
        nct = n_cols
        nrt = n_rows
        
    new_n_cols = nct // bin_factor
    new_n_rows = nrt // bin_factor
    
    if not silent:
        print(f'bin image {bin_factor} times,  to {new_n_cols} x {new_n_rows}')
        print(f'in process the x-axis loses {xtra_c} points')
        print(f'           the y-axis loses {xtra_r} points')
        
    # Bin the image
    # Using the rebin helper which averages blocks
    tmp = rebin(tmp2, (new_n_cols, new_n_rows))
    
    # Generate binned x, y arrays
    # x_step = (image.x(end - xtra - 1) - image.x(0)) / n_cols
    # Note: IDL n_elements(x) - xtra_c - 1 is the index of the last valid point used.
    
    # Python:
    # last_x = image['x'][nct - 1] # Last point included
    # first_x = image['x'][0]
    # x_step = (last_x - first_x) / (new_n_cols - 1) ?
    # IDL code divides by n_cols (the new count).
    # This implies the step size covers the range, but usually step = range / (N-1).
    # Unless it's pixel centers?
    # Let's follow the formula:
    
    # IDL: image.x(n_elements(image.x)-xtra_c-1) -> index of last used point
    last_idx_x = len(image['x']) - xtra_c - 1
    # Wait, if xtra=0, last index is len-1. Correct.
    # If xtra=1, last index is len-2. Correct.
    
    x_range = image['x'][last_idx_x] - image['x'][0]
    x_step = x_range / new_n_cols
    
    last_idx_y = len(image['y']) - xtra_r - 1
    y_range = image['y'][last_idx_y] - image['y'][0]
    y_step = y_range / new_n_rows
    
    # Generate new axes
    # x = start + i * step
    # This places the new points starting at the old start.
    # Binning usually shifts the center? (0,1) -> 0.5
    # The IDL code doesn't seem to shift the start.
    
    x = image['x'][0] + np.arange(new_n_cols) * x_step
    y = image['y'][0] + np.arange(new_n_rows) * y_step
    
    dl = f"{image.get('dl', '')} bin-{bin_factor}"
    
    new_struct = {
        't': '2d',
        'd': tmp,
        'x': x,
        'y': y,
        'e': image.get('e', 0.0),
        'xl': image.get('xl', ''),
        'yl': image.get('yl', ''),
        'dl': dl
    }
    
    return new_struct

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_binf ---")
    
    # Create dummy image structure
    nx, ny = 10, 10
    x = np.arange(nx, dtype=float)
    y = np.arange(ny, dtype=float)
    d = np.ones((nx, ny))
    
    img = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test'}
    
    # Bin by 2
    res = ax_binf(img, bin_factor=2)
    
    if res != 0:
        print("Binning successful")
        print(f"Original shape: {d.shape}")
        print(f"New shape: {res['d'].shape}")
        print(f"New X: {res['x']}")
    else:
        print("Binning failed")
        
    # Test with truncation (11x11 bin 2)
    nx, ny = 11, 11
    x = np.arange(nx, dtype=float)
    y = np.arange(ny, dtype=float)
    d = np.ones((nx, ny))
    img2 = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test2'}
    
    print("\n--- Testing truncation ---")
    res2 = ax_binf(img2, bin_factor=2)
    if res2 != 0:
        print(f"Original shape: {d.shape}")
        print(f"New shape: {res2['d'].shape}")
