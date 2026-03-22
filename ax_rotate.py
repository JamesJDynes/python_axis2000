import numpy as np
import tkinter as tk
from tkinter import simpledialog, messagebox
from scipy.ndimage import rotate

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

def ax_rotate(tmp=None, angle=None, centre=None, pixelsize=None, maxdist=None, minval=False):
    """
    Rotates a 2D image about a user-defined point.
    """
    
    if tmp is None:
        cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
        tmp = AXIS_STATE.get('Data', {}).get(cur_buf_idx)
    
    if not tmp or tmp.get('t') != '2d':
        print("Rotate: only for images")
        return

    # --- Get rotation center ---
    if centre is None:
        if messagebox.askyesno("Question", "Define center numerically?"):
            xc = get_num(prompt='X_centre', val=tmp['x'][len(tmp['x'])//2])
            yc = get_num(prompt='Y_centre', val=tmp['y'][len(tmp['y'])//2])
        else:
            # In a real app, this would get coordinates from a cursor click
            print("Simulating cursor click for center...")
            xc, yc = tmp['x'][len(tmp['x'])//2], tmp['y'][len(tmp['y'])//2]
        centre = [xc, yc]
    else:
        xc, yc = centre
        
    AXIS_STATE['ax_centre'] = centre

    # --- Get rotation angle ---
    if angle is None:
        angle = get_num(prompt='Angle (deg)', val=AXIS_STATE.get('ax_angle', 0))
    if angle is None: return
    AXIS_STATE['ax_angle'] = angle

    # --- Determine new canvas size ---
    if maxdist is None:
        x0, x1 = tmp['x'][0], tmp['x'][-1]
        y0, y1 = tmp['y'][0], tmp['y'][-1]
        corners = np.array([[x0, y0], [x1, y0], [x0, y1], [x1, y1]])
        distances = np.sqrt(np.sum((corners - np.array(centre))**2, axis=1))
        maxdist = np.max(distances)
        maxdist = get_num(prompt='Max distance from rotation centre', val=maxdist)
    if maxdist is None: return

    # --- Determine pixel size ---
    if pixelsize is None:
        pixelsize = tmp['x'][1] - tmp['x'][0] # Assumes square pixels
        pixelsize = get_num(prompt='pixel size (um)', val=pixelsize)
    if pixelsize is None: return
    
    npix = int(2 * maxdist / pixelsize) + 1

    # --- Determine value for extended regions ---
    val_extend = 0
    if minval:
        val_extend = np.min(tmp['d'])
    else:
        choice = get_num(prompt='Extend value: 0=min, 1=avg, 2=min-10%', val=0)
        if choice == 1:
            val_extend = np.mean(tmp['d'])
        elif choice == 2:
            d_min, d_max = np.min(tmp['d']), np.max(tmp['d'])
            val_extend = d_min - 0.1 * (d_max - d_min)
        else:
            val_extend = np.min(tmp['d'])
            
    # --- Create new canvas and place image on it ---
    # This part is tricky. The IDL code manually creates a larger array.
    # A more robust Pythonic way is to let scipy.ndimage.rotate handle it.
    
    # Calculate rotation center in pixel coordinates
    center_px_x = (xc - tmp['x'][0]) / (tmp['x'][1] - tmp['x'][0])
    center_px_y = (yc - tmp['y'][0]) / (tmp['y'][1] - tmp['y'][0])
    
    # Scipy's rotate function handles the canvas expansion automatically.
    # The `center` argument is in pixels of the input array.
    # Note: scipy rotates counter-clockwise, IDL's ROT is clockwise.
    rotated_data = rotate(
        tmp['d'], 
        angle=-angle, # Use negative angle for clockwise
        center=(center_px_y, center_px_x), # (row, col)
        reshape=True, # Let scipy expand the array to fit the rotated image
        order=3, # Cubic interpolation, similar to cubic=-0.5
        cval=val_extend # Value for outside pixels
    )
    
    # --- Create new axes for the rotated image ---
    # This is also complex. The new axes depend on the rotation.
    # For simplicity, we'll create axes centered at 0.
    new_ny, new_nx = rotated_data.shape
    new_x = (np.arange(new_nx) - new_nx // 2) * pixelsize
    new_y = (np.arange(new_ny) - new_ny // 2) * pixelsize
    
    # --- Create output structure ---
    text = f"R {angle:.1f} {tmp.get('dl', '')}"
    rotated_struct = {
        't': '2d',
        'x': new_x,
        'y': new_y,
        'e': tmp.get('e', 0.0),
        'd': rotated_data,
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': text
    }
    
    # --- Output to buffer 0 ---
    cur_buf = 0
    HANDLE_VALUE(cur_buf, rotated_struct, set_val=True)
    AXIS_STATE['Label'][cur_buf] = text
    PlotBuf(cur_buf)

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_rotate ---")
    
    # Create a dummy image (a rectangle)
    data = np.zeros((50, 100))
    data[10:40, 20:80] = 1.0
    x_axis = np.arange(100) * 0.1
    y_axis = np.arange(50) * 0.1
    
    test_image = {'t': '2d', 'x': x_axis, 'y': y_axis, 'd': data, 'dl': 'Test Rectangle'}
    
    # Mock the state
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['CurBuf'] = 1
    AXIS_STATE['Data'][1] = test_image
    
    # Mock user input
    simpledialog.askfloat = lambda *args, **kwargs: 30.0 # Rotate by 30 degrees
    messagebox.askyesno = lambda *args, **kwargs: True # Define center numerically
    
    ax_rotate()
    
    print("\nTest complete. Check buffer 0 (simulated).")
    print("Rotated image label:", AXIS_STATE['Label'][0])
    
    # Optional: Display with matplotlib
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        ax1.imshow(test_image['d'])
        ax1.set_title("Original")
        ax2.imshow(AXIS_STATE['Data'][0]['d'])
        ax2.set_title("Rotated")
        plt.show()
    except (ImportError, KeyError):
        pass
