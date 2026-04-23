import numpy as np
import tkinter as tk
from tkinter import simpledialog
from scipy.ndimage import map_coordinates

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt, val, **kwargs):
    return simpledialog.askfloat("Input", prompt, initialvalue=val)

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
def ax_wait(off=False): pass
def axb_save(data, file, **kwargs): print(f"Saving AXB: {file}")

def CURSOR(x_var, y_var, **kwargs):
    """Placeholder for CURSOR, simulates user clicks."""
    if not hasattr(CURSOR, "click_count"): CURSOR.click_count = 0
    if CURSOR.click_count == 0:
        x_var[0], y_var[0] = 10.0, 10.0
        CURSOR.click_count = 1
    else:
        x_var[0], y_var[0] = 90.0, 90.0
        CURSOR.click_count = 0
    return x_var, y_var

def img_algn_fill(img, one_pt=False, expand=False):
    """
    Aligns an image and then inserts it into a predefined canvas.
    
    This is a simplified conversion of the complex IDL procedure img_algn_fill.
    """
    
    if not isinstance(img, dict) or img.get('t') != '2d':
        print("Input must be a 2D image structure.")
        return

    SetGraf('MainImg')
    ax_wait(off=True)
    
    fnm = img.get('dl', 'image')
    
    # --- Get Fiducial Points from User ---
    print("Click feature 1")
    x1_list, y1_list = [0.0], [0.0]
    CURSOR(x1_list, y1_list, up=True, data=True)
    x1, y1 = x1_list[0], y1_list[0]
    
    x2, y2 = x1, y1
    if not one_pt:
        print("Click feature 2")
        x2_list, y2_list = [0.0], [0.0]
        CURSOR(x2_list, y2_list, data=True)
        x2, y2 = x2_list[0], y2_list[0]
        
    # --- Get/Set Reference and Canvas Parameters (First Pass) ---
    first_pass = 'xlock' not in AXIS_STATE
    
    if first_pass:
        print("First pass: Setting reference points and canvas.")
        AXIS_STATE['xlock'] = [x1, x2]
        AXIS_STATE['ylock'] = [y1, y2]
        
        # Get canvas definition
        pix_siz = 1000 * abs(img['x'][1] - img['x'][0])
        
        if expand:
            print("Define expanded canvas:")
            cll0 = get_num(prompt='Expand: X-min', val=np.min(img['x']) - 10)
            cur0 = get_num(prompt='Expand: X-max', val=np.max(img['x']) + 10)
            cll1 = get_num(prompt='Expand: Y-min', val=np.min(img['y']) - 10)
            cur1 = get_num(prompt='Expand: Y-max', val=np.max(img['y']) + 10)
        else: # Truncate
            print("Define truncation area:")
            cll0 = get_num(prompt='Truncate: X-min', val=np.min(img['x']))
            cur0 = get_num(prompt='Truncate: X-max', val=np.max(img['x']))
            cll1 = get_num(prompt='Truncate: Y-min', val=np.min(img['y']))
            cur1 = get_num(prompt='Truncate: Y-max', val=np.max(img['y']))
            
        AXIS_STATE['cll'] = [cll0, cll1]
        AXIS_STATE['cur'] = [cur0, cur1]
        AXIS_STATE['pix_siz'] = pix_siz
        
        print("Reference and canvas set. Re-run on images to align and fill.")
        return

    # --- Subsequent Pass: Align and Fill ---
    xlock = AXIS_STATE['xlock']
    ylock = AXIS_STATE['ylock']
    cll = AXIS_STATE['cll']
    cur = AXIS_STATE['cur']
    pix_siz = AXIS_STATE['pix_siz']
    
    # Calculate transformation
    xslope, yslope = 1.0, 1.0
    if not one_pt:
        dx_ref = xlock[0] - xlock[1]
        dy_ref = ylock[0] - ylock[1]
        dx_curr = x1 - x2
        dy_curr = y1 - y2
        if dx_ref != 0: xslope = dx_curr / dx_ref
        if dy_ref != 0: yslope = dy_curr / dy_ref
        
    xint = xlock[0] - x1
    yint = ylock[0] - y1
    
    # --- Create Canvas ---
    nx_canvas = int(abs(1000 * (cur[0] - cll[0])) / pix_siz)
    ny_canvas = int(abs(1000 * (cur[1] - cll[1])) / pix_siz)
    
    canvas_x = np.linspace(cll[0], cur[0], nx_canvas)
    canvas_y = np.linspace(cll[1], cur[1], ny_canvas)
    canvas_d = np.zeros((ny_canvas, nx_canvas))
    
    # --- Map Aligned Image onto Canvas ---
    # For each pixel in the original image, find where it goes on the canvas
    
    # 1. Transform original image coordinates
    img_x_new = xslope * img['x'] + xint
    img_y_new = yslope * img['y'] + yint
    
    # 2. Find the indices where these new coords fall on the canvas grid
    # Using searchsorted for efficiency
    canvas_x_indices = np.searchsorted(canvas_x, img_x_new)
    canvas_y_indices = np.searchsorted(canvas_y, img_y_new)
    
    # 3. Create a mask for pixels that fall within the canvas
    x_valid = (canvas_x_indices > 0) & (canvas_x_indices < nx_canvas)
    y_valid = (canvas_y_indices > 0) & (canvas_y_indices < ny_canvas)
    
    # Create a 2D mask
    valid_mask = np.outer(y_valid, x_valid)
    
    # Get the valid original data and the canvas indices
    valid_orig_data = img['d'][valid_mask]
    valid_canvas_y = np.outer(canvas_y_indices, np.ones(len(canvas_x_indices)))[valid_mask]
    valid_canvas_x = np.outer(np.ones(len(canvas_y_indices)), canvas_x_indices)[valid_mask]
    
    # Place the data onto the canvas
    # This is a simple "nearest neighbor" placement. A more advanced version
    # would use interpolation (e.g., griddata).
    canvas_d[valid_canvas_y.astype(int), valid_canvas_x.astype(int)] = valid_orig_data
    
    # --- Create final structure and save ---
    final_struct = {
        't': '2d',
        'x': canvas_x,
        'y': canvas_y,
        'd': canvas_d,
        'e': img.get('e', 0.0),
        'dl': img.get('dl', '') + ' aligned_filled'
    }
    
    # Save file
    prefix = 't' if not one_pt else 's'
    out_fname = prefix + fnm + '.axb'
    write_path = AXIS_STATE.get('WritePath', '.')
    full_out_path = os.path.join(write_path, out_fname)
    
    axb_save(final_struct, file=full_out_path, silent=True)
    
    # Update buffers (simulated)
    HANDLE_VALUE(3, final_struct, set_val=True)
    PlotBuf(3)

if __name__ == "__main__":
    # Test harness
    print("--- Testing img_algn_fill ---")
    
    # This is a highly interactive and state-dependent function.
    # A full test harness would be very complex.
    # This serves as a basic execution check.
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 11
    
    # Create a reference image
    ref_img = {
        't': '2d', 'x': np.arange(50), 'y': np.arange(50),
        'd': np.random.rand(50, 50), 'dl': 'Reference'
    }
    
    # Mock user input
    click_points = iter([([10], [10]), ([40], [40])])
    def mock_cursor(x_var, y_var, **kwargs):
        x_var[0], y_var[0] = next(click_points)
    CURSOR = mock_cursor
    
    inputs = iter([-10, 60, -10, 60]) # Canvas expansion
    simpledialog.askfloat = lambda *args, **kwargs: next(inputs)
    
    # Run first pass
    img_algn_fill(ref_img, one_pt=False, expand=True)
    
    print("\nFirst pass complete. Reference and canvas defined.")
    print(f"  Reference points: xlock={AXIS_STATE['xlock']}")
    print(f"  Canvas X range: {AXIS_STATE['cll'][0]} to {AXIS_STATE['cur'][0]}")
    
    print("\nTest complete (flow check).")
