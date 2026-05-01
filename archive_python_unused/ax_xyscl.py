import numpy as np
import tkinter as tk
from tkinter import simpledialog, messagebox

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
    if not hasattr(CURSOR, "click_count"):
        CURSOR.click_count = 0
    
    if CURSOR.click_count == 0:
        x_var[0], y_var[0] = 10.0, 10.0
        CURSOR.click_count = 1
    else:
        x_var[0], y_var[0] = 90.0, 90.0
        CURSOR.click_count = 0
    return x_var, y_var

def ax_xyscl():
    """
    Sets the (x,y) scales of images based on a user-defined distance between two points.
    """
    
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf_idx)
    
    if not tmp or tmp.get('t') != '2d':
        print("XY-scale: only for images")
        return

    # --- Check for existing calibration values ---
    # Using global state to persist values
    xrf_cols_start = AXIS_STATE.get('xrf_cols_start')
    xrf_rows_start = AXIS_STATE.get('xrf_rows_start')
    xrf_cols_stop = AXIS_STATE.get('xrf_cols_stop')
    xrf_rows_stop = AXIS_STATE.get('xrf_rows_stop')
    xrf_energy = AXIS_STATE.get('xrf_energy') # Used for distance
    
    use_existing = False
    if xrf_cols_start is not None:
        if messagebox.askyesno("Question", "Set X,Y-scale with existing values?"):
            x1, y1 = xrf_cols_start, xrf_rows_start
            x2, y2 = xrf_cols_stop, xrf_rows_stop
            dist_new = xrf_energy
            use_existing = True
            
    if not use_existing:
        SetGraf('MainImg')
        
        # --- Point 1 ---
        print("Set XY scale: select 1st point")
        x1_list, y1_list = [0.0], [0.0]
        CURSOR(x1_list, y1_list, down=True, Data=True)
        x1, y1 = x1_list[0], y1_list[0]
        
        # Save for later
        AXIS_STATE['xrf_cols_start'] = x1
        AXIS_STATE['xrf_rows_start'] = y1
        
        # --- Point 2 ---
        print("Set XY scale: select 2nd point")
        x2_list, y2_list = [0.0], [0.0]
        CURSOR(x2_list, y2_list, down=True, Data=True)
        x2, y2 = x2_list[0], y2_list[0]
        
        # Save for later
        AXIS_STATE['xrf_cols_stop'] = x2
        AXIS_STATE['xrf_rows_stop'] = y2
        
        # --- Get Distance ---
        dist_new = get_num(prompt='Distance (um)')
        if dist_new is None: return
        
        AXIS_STATE['xrf_energy'] = dist_new

    # --- Calculate Scaling ---
    # Calculate current distance between points
    dist_current = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
    
    if dist_current == 0:
        print("Error: Points are identical. Cannot scale.")
        return
        
    slope = dist_new / dist_current
    
    # --- Apply Scaling ---
    # The IDL code does: tmp.x = slope*(tmp.x - x1(0))
    # This effectively sets the first selected point as the new origin (0,0)
    # and scales everything relative to it.
    
    new_struct = tmp.copy()
    new_struct['x'] = slope * (tmp['x'] - x1)
    new_struct['y'] = slope * (tmp['y'] - y1)
    new_struct['dl'] = tmp.get('dl', '') + ' scl'
    
    # --- Output to buffer 0 ---
    cur_buf = 0
    HANDLE_VALUE(cur_buf, new_struct, set_val=True)
    AXIS_STATE['Label'][cur_buf] = new_struct['dl']
    PlotBuf(cur_buf)
    
    print(f"XY scale stretched by {slope:.4f}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_xyscl ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['CurBuf'] = 1
    
    # Create a dummy image
    x = np.linspace(0, 100, 100)
    y = np.linspace(0, 100, 100)
    d = np.zeros((100, 100))
    
    AXIS_STATE['Data'][1] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Image'}
    
    # Mock user input
    # Distance = 200.0 (doubling the scale if points are 100 apart)
    simpledialog.askfloat = lambda *args, **kwargs: 200.0
    messagebox.askyesno = lambda *args, **kwargs: False # Don't use existing
    
    ax_xyscl()
    
    # Verify results
    res = AXIS_STATE['Data'][0]
    print("\nVerification:")
    # Points selected by mock CURSOR are (10,10) and (90,90)
    # Current dist = sqrt(80^2 + 80^2) = 113.137
    # New dist = 200.0
    # Slope = 200 / 113.137 = 1.7677
    
    # New X range:
    # x_new = slope * (x_old - 10)
    # x[0]=0 -> 1.7677 * -10 = -17.677
    # x[-1]=100 -> 1.7677 * 90 = 159.09
    
    print(f"New X range: {res['x'][0]:.3f} to {res['x'][-1]:.3f}")
    assert np.isclose(res['x'][0], -17.677, atol=0.1)
    
    print("Test passed.")
