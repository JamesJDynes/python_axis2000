import numpy as np
import tkinter as tk
from tkinter import simpledialog
from scipy.ndimage import zoom

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def DIndex(x, y, struct):
    """Placeholder for DIndex, finds closest pixel index."""
    x_idx = np.argmin(np.abs(struct['x'] - x))
    y_idx = np.argmin(np.abs(struct['y'] - y))
    return (x_idx, y_idx)

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def SetGraf(window_name):
    pass

def CURSOR(x_var, y_var, UP=False, Data=False, down=False):
    """Placeholder for CURSOR, simulates user clicks."""
    # In a real app, this would block until a click.
    # For simulation, we'll return dummy values.
    if not hasattr(CURSOR, "click_count"):
        CURSOR.click_count = 0
    
    if CURSOR.click_count == 0:
        x_var[0], y_var[0] = 10.0, 10.0
        CURSOR.click_count = 1
    else:
        x_var[0], y_var[0] = 90.0, 90.0
        CURSOR.click_count = 0
    return x_var, y_var

def ax_xycal(one=False):
    """
    Calibrates the XY-values of the currently displayed image.
    """
    
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf_idx)
    
    if not tmp or tmp.get('t') != '2d':
        print("Calib XY: only for images")
        return

    SetGraf('MainImg')
    
    # --- Point 1 ---
    print("Calib XY: select 1st point")
    x1_list, y1_list = [0.0], [0.0]
    CURSOR(x1_list, y1_list, down=True, Data=True)
    x1, y1 = x1_list[0], y1_list[0]
    
    # Get new coordinates for point 1
    # Using global state to persist defaults (xlock, ylock)
    xlock = AXIS_STATE.get('xlock', [0.0, 0.0])
    ylock = AXIS_STATE.get('ylock', [0.0, 0.0])
    
    xn1 = get_num(prompt='new X1-value', val=xlock[0])
    yn1 = get_num(prompt='new Y1-value', val=ylock[0])
    
    if xn1 is None or yn1 is None: return
    
    xlock[0] = xn1
    ylock[0] = yn1
    AXIS_STATE['xlock'] = xlock
    AXIS_STATE['ylock'] = ylock
    
    # --- Point 2 (if not one-point calibration) ---
    xslope = 1.0
    yslope = 1.0
    
    if not one:
        print("Calib XY: select 2nd point")
        x2_list, y2_list = [0.0], [0.0]
        CURSOR(x2_list, y2_list, down=True, Data=True)
        x2, y2 = x2_list[0], y2_list[0]
        
        xn2 = get_num(prompt='new X2-value', val=xlock[1])
        yn2 = get_num(prompt='new Y2-value', val=ylock[1])
        
        if xn2 is None or yn2 is None: return
        
        xlock[1] = xn2
        ylock[1] = yn2
        AXIS_STATE['xlock'] = xlock
        AXIS_STATE['ylock'] = ylock
        
        # Calculate slopes
        # Avoid division by zero
        if x1 != x2: xslope = (xn1 - xn2) / (x1 - x2)
        if y1 != y2: yslope = (yn1 - yn2) / (y1 - y2)

    # Calculate intercepts
    xint = xn1 - xslope * x1
    yint = yn1 - yslope * y1
    
    # Apply calibration to axes
    # Note: We are creating a new structure, not modifying in place, to be safe
    new_x = xslope * tmp['x'] + xint
    new_y = yslope * tmp['y'] + yint
    
    # --- Interpolate to standard mesh ---
    # Calculate current pixel size in nm (assuming um units originally)
    orig_pix_size = 1000.0 * abs(tmp['x'][1] - tmp['x'][0])
    
    new_pix_size_nm = get_num(prompt='Pixels (nm)', val=orig_pix_size)
    if new_pix_size_nm is None: return
    
    new_pix_size = new_pix_size_nm * 0.001 # Convert back to um
    
    # Calculate new dimensions
    nx = int(abs(new_x[-1] - new_x[0]) / new_pix_size)
    ny = int(abs(new_y[-1] - new_y[0]) / new_pix_size)
    
    print(f"Resampling data to {nx} x {ny}")
    
    # Use scipy.ndimage.zoom for interpolation (congrid equivalent)
    # Calculate zoom factors
    zoom_x = nx / len(tmp['x'])
    zoom_y = ny / len(tmp['y'])
    
    # Zoom the data array
    # Note: zoom expects (zoom_row, zoom_col) -> (zoom_y, zoom_x)
    dn = zoom(tmp['d'], (zoom_y, zoom_x), order=1) # Linear interpolation
    
    # Create new axes for the zoomed data
    xn = np.linspace(new_x[0], new_x[-1], nx)
    yn = np.linspace(new_y[0], new_y[-1], ny)
    
    # --- Cut image to standard size ---
    # Get crop limits from state or defaults
    cll = AXIS_STATE.get('cll', [np.min(xn), np.min(yn)])
    cur = AXIS_STATE.get('cur', [np.max(xn), np.max(yn)])
    
    print("Select data range.")
    cll[0] = get_num(prompt='X-min', val=cll[0])
    cur[0] = get_num(prompt='X-max', val=cur[0])
    cll[1] = get_num(prompt='Y-min', val=cll[1])
    cur[1] = get_num(prompt='Y-max', val=cur[1])
    
    if any(v is None for v in cll + cur): return
    
    AXIS_STATE['cll'] = cll
    AXIS_STATE['cur'] = cur
    
    # Find indices for cropping
    # Using searchsorted for efficiency
    ix_start = np.searchsorted(xn, cll[0])
    ix_end = np.searchsorted(xn, cur[0])
    iy_start = np.searchsorted(yn, cll[1])
    iy_end = np.searchsorted(yn, cur[1])
    
    # Crop data
    xn_crop = xn[ix_start:ix_end]
    yn_crop = yn[iy_start:iy_end]
    dn_crop = dn[iy_start:iy_end, ix_start:ix_end] # (rows, cols)
    
    # Create final structure
    new_struct = {
        't': '2d',
        'x': xn_crop,
        'y': yn_crop,
        'd': dn_crop,
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': tmp.get('dl', '') + ' xyCal',
        'e': tmp.get('e', 0.0)
    }
    
    # Output to buffer 0
    cur_buf = 0
    HANDLE_VALUE(cur_buf, new_struct, set_val=True)
    AXIS_STATE['Label'][cur_buf] = new_struct['dl']
    PlotBuf(cur_buf)
    
    print(f"Calibrate XY results:")
    print(f"X: slope={xslope:.3f}, int={xint:.3f}")
    print(f"Y: slope={yslope:.3f}, int={yint:.3f}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_xycal ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['CurBuf'] = 1
    
    # Create a dummy image
    x = np.linspace(0, 100, 100)
    y = np.linspace(0, 100, 100)
    d = np.zeros((100, 100))
    d[20:80, 20:80] = 1.0
    
    AXIS_STATE['Data'][1] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Image'}
    
    # Mock user input
    # 1. New X1, Y1
    # 2. New X2, Y2
    # 3. Pixel size (nm)
    # 4. X-min, X-max, Y-min, Y-max
    inputs = [5.0, 5.0, 95.0, 95.0, 1000.0, 0.0, 100.0, 0.0, 100.0]
    input_iter = iter(inputs)
    simpledialog.askfloat = lambda *args, **kwargs: next(input_iter)
    
    ax_xycal(one=False)
    
    print("\nTest complete. Check buffer 0.")
    res = AXIS_STATE['Data'][0]
    print(f"Result shape: {res['d'].shape}")
    print(f"Result label: {res['dl']}")
