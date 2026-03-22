import numpy as np
import tkinter as tk
from tkinter import simpledialog
from scipy.ndimage import zoom

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, title="Input", group=None):
    res = simpledialog.askfloat(title, prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def axis_log(message):
    print(f"LOG: {message}")

def ax_xydis():
    """
    Modifies (x) and/or (y) pixel size based on user-defined multiplicative factors.
    This effectively stretches or shrinks the image along each axis.
    """
    
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf_idx)
    
    if not tmp or tmp.get('t') != '2d':
        axis_log('distort-XY: only for images')
        return

    # Get current dimensions
    xsz = len(tmp['x'])
    ysz = len(tmp['y'])
    
    # Get distortion factors from user
    # Using global state to persist defaults
    dist_xy = AXIS_STATE.get('dist_xy', [1.155, 1.0])
    
    dist_xy[0] = get_num(title='Distort image', prompt='X-axis factor', val=dist_xy[0])
    dist_xy[1] = get_num(title='Distort image', prompt='Y-axis factor', val=dist_xy[1])
    
    if dist_xy[0] is None or dist_xy[1] is None:
        return
        
    AXIS_STATE['dist_xy'] = dist_xy
    
    # --- Resample the image ---
    # The IDL code calculates new sizes: nxsz = fix(dist_xy(0)*xsz)
    # And then uses EXPAND (which is bilinear interpolation) to resize the data array.
    # It also resizes the axis arrays using CONGRID (nearest neighbor by default for 1D).
    # Finally, it scales the values in the axis arrays by the factors.
    
    nxsz = int(dist_xy[0] * xsz)
    nysz = int(dist_xy[1] * ysz)
    
    print(f"Resizing image from ({xsz}, {ysz}) to ({nxsz}, {nysz})")
    
    # Resize data array using bilinear interpolation (order=1)
    # scipy.ndimage.zoom expects zoom factors, not target sizes.
    # zoom factors are (new_height/old_height, new_width/old_width) -> (y, x)
    zoom_y = nysz / ysz
    zoom_x = nxsz / xsz
    
    td = zoom(tmp['d'], (zoom_y, zoom_x), order=1)
    
    # Resize axis arrays
    # We can just generate new linear arrays based on the new size and scaled range
    # Original range: min(x) to max(x)
    # New range: min(x)*factor to max(x)*factor
    
    # Note: IDL's congrid on the axis array just resamples the existing values.
    # Then it multiplies by the factor.
    # tx = congrid(tmp.x, nxsz) * dist_xy(0)
    
    # Let's replicate the logic:
    # 1. Resample the axis array to the new number of points
    tx_resampled = np.interp(np.linspace(0, len(tmp['x'])-1, nxsz), np.arange(len(tmp['x'])), tmp['x'])
    ty_resampled = np.interp(np.linspace(0, len(tmp['y'])-1, nysz), np.arange(len(tmp['y'])), tmp['y'])
    
    # 2. Scale the values
    tx = tx_resampled * dist_xy[0]
    ty = ty_resampled * dist_xy[1]
    
    # --- Create new structure ---
    new_struct = {
        't': '2d',
        'x': tx,
        'y': ty,
        'd': td,
        'e': tmp.get('e', 0.0),
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': tmp.get('dl', '') + ' xyF'
    }
    
    # --- Store in buffer 0 ---
    cur_buf = 0
    HANDLE_VALUE(cur_buf, new_struct, set_val=True)
    AXIS_STATE['Label'][cur_buf] = new_struct['dl']
    PlotBuf(cur_buf)
    
    axis_log('Distort XY scale')
    axis_log(f' X-factor {dist_xy[0]:.2f}')
    axis_log(f' Y-factor {dist_xy[1]:.2f}')

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_xydis ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['CurBuf'] = 1
    
    # Create a dummy image (10x10 square)
    x = np.arange(10) * 1.0
    y = np.arange(10) * 1.0
    d = np.zeros((10, 10))
    d[2:8, 2:8] = 1.0
    
    AXIS_STATE['Data'][1] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Image'}
    
    # Mock user input: Stretch X by 2.0, keep Y as 1.0
    inputs = [2.0, 1.0]
    input_iter = iter(inputs)
    simpledialog.askfloat = lambda *args, **kwargs: next(input_iter)
    
    ax_xydis()
    
    # Verify results
    res = AXIS_STATE['Data'][0]
    print("\nVerification:")
    print(f"Original shape: {d.shape}")
    print(f"New shape: {res['d'].shape}")
    print(f"Original X range: {x[0]} to {x[-1]}")
    print(f"New X range: {res['x'][0]} to {res['x'][-1]}")
    
    assert res['d'].shape == (10, 20) # Y=10, X=20
    assert np.isclose(res['x'][-1], x[-1] * 2.0, rtol=0.1)
    
    print("Test passed.")
