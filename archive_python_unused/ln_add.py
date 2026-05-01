import numpy as np
import tkinter as tk
from tkinter import simpledialog, messagebox
import matplotlib.pyplot as plt

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt, val, **kwargs):
    return simpledialog.askfloat("Input", prompt, initialvalue=val)

def get_text(prompt, val, **kwargs):
    return simpledialog.askstring("Input", prompt, initialvalue=val)

def buffer(**kwargs):
    return simpledialog.askinteger("Input", "Enter destination buffer number (0-9)")

def DIndex(x, y, struct):
    x_idx = np.argmin(np.abs(struct['x'] - x))
    y_idx = np.argmin(np.abs(struct['y'] - y))
    return (x_idx, y_idx)

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def SetGraf(window_name): pass

def ln_add(vertical=False):
    """
    Sums lines from a 2D image (linescan) to generate a 1D spectrum or profile.
    
    Args:
        vertical (bool): If True, sums vertical lines (columns).
                         If False (default), sums horizontal lines (rows).
    """
    
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE.get('Data', {}).get(cur_buf)
    
    if not tmp or tmp.get('t') != '2d':
        print("Linescan.Add - only for linescans or images")
        return

    # --- Get integration range from user ---
    if messagebox.askyesno("Question", "Define lines numerically?"):
        # Numerical input
        cll = AXIS_STATE.get('cll', [0, 0])
        lower = get_num(prompt='lower', val=cll[0])
        upper = get_num(prompt='upper', val=cll[1])
        
        if lower is None or upper is None: return
        
        # Convert physical coords to indices
        if vertical:
            ind1 = DIndex(lower, 0, tmp)[0]
            ind2 = DIndex(upper, 0, tmp)[0]
        else:
            ind1 = DIndex(0, lower, tmp)[1]
            ind2 = DIndex(0, upper, tmp)[1]
    else:
        # Interactive input using matplotlib
        print("Select start and end points on the plot.")
        
        fig, ax = plt.subplots()
        ax.imshow(tmp['d'].T, aspect='equal', origin='lower', 
                  extent=[tmp['x'][0], tmp['x'][-1], tmp['y'][0], tmp['y'][-1]])
        ax.set_title("Click to select start and end of integration range")
        
        pts = plt.ginput(2, timeout=-1)
        plt.close(fig)
        
        if len(pts) < 2:
            print("Selection cancelled.")
            return
            
        if vertical:
            ind1 = DIndex(pts[0][0], 0, tmp)[0]
            ind2 = DIndex(pts[1][0], 0, tmp)[0]
        else:
            ind1 = DIndex(0, pts[0][1], tmp)[1]
            ind2 = DIndex(0, pts[1][1], tmp)[1]
            
    # Ensure indices are ordered
    idx1 = min(ind1, ind2)
    idx2 = max(ind1, ind2)
    
    # --- Perform Summation ---
    data = tmp['d'] # Assumes (nx, ny) shape
    
    if vertical:
        # Sum columns from idx1 to idx2
        spec = np.mean(data[idx1:idx2+1, :], axis=0)
        x_axis = tmp['y']
        x_label = f"Position (um) sum: {tmp['x'][idx1]:.2f} to {tmp['x'][idx2]:.2f} eV"
    else:
        # Sum rows from idx1 to idx2
        spec = np.mean(data[:, idx1:idx2+1], axis=1)
        x_axis = tmp['x']
        x_label = f"Energy (eV) sum: {tmp['y'][idx1]:.2f} to {tmp['y'][idx2]:.2f} um"
        
    print(f"Summed lines from index {idx1} to {idx2}")
    
    # --- Store Result ---
    bt = buffer()
    if bt is not None and 0 <= bt <= 9:
        tlbl = get_text(prompt='Label', val=tmp.get('dl', ''))
        
        tsp = {
            't': '1d',
            'x': x_axis,
            'd': spec,
            'xl': x_label,
            'dn': spec,
            'dl': tlbl
        }
        
        HANDLE_VALUE(bt, tsp, set_val=True)
        AXIS_STATE['Label'][bt] = tsp['dl']
        CurBuf = bt
        PlotBuf(CurBuf)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ln_add ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['CurBuf'] = 0
    
    # Create a dummy linescan image
    x = np.linspace(280, 300, 101)
    y = np.linspace(0, 10, 51)
    xx, yy = np.meshgrid(x, y, indexing='ij')
    # Data is a peak centered at x=290, whose height increases with y
    d = (yy + 1) * np.exp(-((xx - 290)**2) / 5**2)
    
    AXIS_STATE['Data'][0] = {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': 'Test Linescan'}
    
    # Mock user input
    messagebox.askyesno = lambda *args, **kwargs: True # Use numerical input
    inputs = iter([2.0, 4.0, 9]) # lower, upper, buffer
    simpledialog.askfloat = lambda *args, **kwargs: next(inputs)
    simpledialog.askinteger = lambda *args, **kwargs: next(inputs)
    simpledialog.askstring = lambda *args, **kwargs: "Summed Profile"
    
    # --- Test horizontal sum ---
    print("\n1. Testing horizontal sum...")
    ln_add(vertical=False)
    
    # Verification
    result = AXIS_STATE['Data'][9]
    print(f"Result stored in buffer 9. Label: {result['dl']}")
    assert result['t'] == '1d'
    assert len(result['d']) == 101 # Length of energy axis
    
    # Optional: Visual test
    try:
        plt.figure()
        plt.plot(result['x'], result['d'])
        plt.title(result['dl'])
        plt.xlabel(result['xl'])
        plt.show()
    except ImportError:
        pass
        
    print("\nTest complete.")
