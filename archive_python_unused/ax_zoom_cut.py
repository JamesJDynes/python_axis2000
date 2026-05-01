import numpy as np
import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def SetGraf(window_name):
    """Placeholder for SetGraf."""
    # print(f"Setting graphics context to: {window_name}")
    pass

def DIndex(x, y, data_struct):
    """
    Placeholder for IDL's DIndex.
    Finds the index of the data point closest to the given coordinates.
    """
    x_coords = np.asarray(data_struct['x'])
    y_coords = np.asarray(data_struct['y'])
    
    x_idx = np.abs(x_coords - x).argmin()
    y_idx = np.abs(y_coords - y).argmin()
    
    return [x_idx, y_idx]

def get_num(prompt='', val=0, group=None):
    """Mock input dialog."""
    # In a real app, this would use simpledialog.askfloat
    # For testing without interaction, we might want to mock this or use defaults
    # Here we use the provided 'val' as default if user cancels or for testing
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_interp(data_struct, mesh=None):
    """Placeholder for ax_interp."""
    print("Interpolating data (mock)...")
    return data_struct

def PlotBuf(buf_num, Zvalues=None):
    """Placeholder for PlotBuf."""
    print(f"Plotting buffer {buf_num}")

def axis_log(message):
    print(f"LOG: {message}")

def ax_zoom_cut(mode, limits=None, mesh=None, no_plot=False):
    """
    Cuts out a region from an AXIS image based on numerical limits.
    
    Args:
        mode (str): 'data' or 'pixels' to define units.
        limits (list, optional): [xmin, xmax, ymin, ymax] in data or pixel units.
        mesh (list, optional): [x-pixels, y-pixels] to ensure equal size outputs.
        no_plot (bool, optional): If True, do not plot the result.
    """
    
    # Get current buffer data
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE['Data'][cur_buf_idx]
    
    if tmp is None:
        return

    if tmp.get('t') != '2d':
        print('Zoom.images: not for spectra')
        # WIDGET_CONTROL, Uprompt, SET_VALUE='Zoom.images: not for spectra'
        return

    SetGraf('MainImg')

    # Initialize state variables if not present
    if 'cll' not in AXIS_STATE: AXIS_STATE['cll'] = [0.0, 0.0]
    if 'cur' not in AXIS_STATE: AXIS_STATE['cur'] = [0.0, 0.0]
    if 'pll' not in AXIS_STATE: AXIS_STATE['pll'] = [0, 0]
    if 'pur' not in AXIS_STATE: AXIS_STATE['pur'] = [0, 0]

    # Use limits if provided
    if limits:
        AXIS_STATE['cll'][0] = limits[0]
        AXIS_STATE['cll'][1] = limits[2]
        AXIS_STATE['cur'][0] = limits[1]
        AXIS_STATE['cur'][1] = limits[3]

    zoom_tag = ''
    Ilo = [0, 0]
    Ihi = [0, 0]

    if mode == 'data':
        # Set limits in DATA UNITS
        ll = [0.0, 0.0]
        ur = [0.0, 0.0]
        
        ll[0] = get_num(prompt='X-min', val=AXIS_STATE['cll'][0], group=AXIS_STATE.get('Axis_ID'))
        ur[0] = get_num(prompt='X-max', val=AXIS_STATE['cur'][0], group=AXIS_STATE.get('Axis_ID'))
        ll[1] = get_num(prompt='Y-min', val=AXIS_STATE['cll'][1], group=AXIS_STATE.get('Axis_ID'))
        ur[1] = get_num(prompt='Y-max', val=AXIS_STATE['cur'][1], group=AXIS_STATE.get('Axis_ID'))
        
        # Save limits
        AXIS_STATE['cll'][0] = ll[0]
        AXIS_STATE['cll'][1] = ll[1]
        AXIS_STATE['cur'][0] = ur[0]
        AXIS_STATE['cur'][1] = ur[1]
        
        Ilo = DIndex(ll[0], ll[1], tmp)
        Ihi = DIndex(ur[0], ur[1], tmp)
        zoom_tag = ' Zd'

    elif mode == 'pixels':
        # Set limits in PIXELS
        Ilo[0] = int(get_num(prompt='pixel-X-min', val=AXIS_STATE['pll'][0], group=AXIS_STATE.get('Axis_ID')))
        Ihi[0] = int(get_num(prompt='pixel-X-max', val=AXIS_STATE['pur'][0], group=AXIS_STATE.get('Axis_ID')))
        Ilo[1] = int(get_num(prompt='pixel-Y-min', val=AXIS_STATE['pll'][1], group=AXIS_STATE.get('Axis_ID')))
        Ihi[1] = int(get_num(prompt='pixel-Y-max', val=AXIS_STATE['pur'][1], group=AXIS_STATE.get('Axis_ID')))
        
        # Save pixel limits
        AXIS_STATE['pll'][0] = Ilo[0]
        AXIS_STATE['pll'][1] = Ilo[1]
        AXIS_STATE['pur'][0] = Ihi[0]
        AXIS_STATE['pur'][1] = Ihi[1]
        zoom_tag = ' Zp'
        
    else:
        axis_log('Please choose either "data" or "pixels"')
        return

    # Ensure indices are ordered and within bounds
    x_start, x_end = sorted([Ilo[0], Ihi[0]])
    y_start, y_end = sorted([Ilo[1], Ihi[1]])
    
    # Clip to array bounds
    x_start = max(0, x_start)
    x_end = min(len(tmp['x']) - 1, x_end)
    y_start = max(0, y_start)
    y_end = min(len(tmp['y']) - 1, y_end)

    # Cut out the zoomed data
    xn = tmp['x'][x_start : x_end + 1]
    yn = tmp['y'][y_start : y_end + 1]
    dn = tmp['d'][x_start : x_end + 1, y_start : y_end + 1]
    
    # Create new data structure
    new_tmp = {
        't': '2d',
        'x': xn,
        'y': yn,
        'd': dn,
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': tmp.get('dl', '') + zoom_tag,
        'E': tmp.get('E', 0.0)
    }
    
    if mesh:
        new_tmp = ax_interp(new_tmp, mesh=mesh)
        
    # Write to buffer 0
    AXIS_STATE['CurBuf'] = 0
    AXIS_STATE['Data'][0] = new_tmp
    # AXIS_STATE['Label'][0] = new_tmp['dl']
    
    if not no_plot:
        PlotBuf(0, Zvalues=AXIS_STATE.get('Zrng'))

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    # Setup dummy data
    x_data = np.linspace(0, 10, 11)
    y_data = np.linspace(0, 10, 11)
    d_data = np.zeros((11, 11))
    d_data[5, 5] = 100 # Peak in center
    
    AXIS_STATE['Data'][1] = {'t': '2d', 'x': x_data, 'y': y_data, 'd': d_data, 'dl': 'Test Image'}
    AXIS_STATE['CurBuf'] = 1
    
    print("--- Testing ax_zoom_cut (Pixels) ---")
    # Mock user input for pixels: cut center 3x3
    # We can't easily mock simpledialog without monkeypatching, so we rely on defaults or manual input
    # For automated test, we can pass limits directly if the function supported it fully without dialogs
    # But the function logic prioritizes dialogs if limits aren't passed in a specific way for 'pixels' mode?
    # Actually, for 'pixels', it ignores the 'limits' keyword for setting initial values? 
    # No, it uses pll/pur which are set from limits if provided?
    # Wait, the IDL code sets cll/cur from limits, but for 'pixels' mode it uses pll/pur.
    # So passing limits keyword only affects 'data' mode defaults in the original code logic?
    # Let's check:
    # if keyword_set(limits) then begin cll=... cur=... end
    # CASE mode OF 'pixels': Ilo = get_num(val=pll...)
    # So yes, 'limits' keyword doesn't directly set pixel limits in the original code logic!
    # It only sets the defaults for data mode.
    
    # However, for testing, we can manually set pll/pur in state before calling.
    AXIS_STATE['pll'] = [4, 4]
    AXIS_STATE['pur'] = [6, 6]
    
    # To test without GUI interaction, we'd need to mock get_num.
    # Let's just run it and expect dialogs.
    print("Please enter 4, 6, 4, 6 in the dialogs to cut the center peak.")
    ax_zoom_cut(mode='pixels')
    
    res = AXIS_STATE['Data'][0]
    if res:
        print("Result shape:", res['d'].shape)
        print("Result data:\n", res['d'])
