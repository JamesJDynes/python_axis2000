import numpy as np
import os
from tkinter import filedialog, simpledialog, messagebox, Tk
import scipy.ndimage

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_rb(file, **kwargs):
    """Placeholder for reading a binary stack."""
    print(f"Reading stack from: {file}")
    # Simulate reading a stack
    nx, ny, nz = 50, 50, 10
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(280, 290, nz)
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0.0, 10.0
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0.0, 10.0
    return

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def stack_rotate(file=None, angle=None, pixelsize=None, maxDist=None, minval=None):
    """
    Rotates each image of a stack.
    """
    # --- Select File ---
    if not file:
        file = filedialog.askopenfilename(
            title="Select stack to rotate",
            filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
        )
    if not file:
        return

    t = ax_name(file)
    fileshort = t[1]
    
    # Read the stack into global state
    stack_rb(file)
    
    image_stack = AXIS_STATE.get('image_stack')
    ev = AXIS_STATE.get('ev')
    n_cols = AXIS_STATE.get('n_cols')
    n_rows = AXIS_STATE.get('n_rows')
    x_start = AXIS_STATE.get('x_start')
    x_stop = AXIS_STATE.get('x_stop')
    y_start = AXIS_STATE.get('y_start')
    y_stop = AXIS_STATE.get('y_stop')
    
    if image_stack is None:
        print("Error: Failed to load stack.")
        return

    n_imgs = image_stack.shape[2]
    print(f"Stack parameters: n_cols={n_cols}, n_rows={n_rows}, n_imgs={n_imgs}")

    # --- Calculate Pixel Size ---
    pix_siz_x = (x_stop - x_start) / n_cols
    pix_siz_y = (y_stop - y_start) / n_rows
    pix_avg = (pix_siz_x + pix_siz_y) / 2.0
    
    axis_log(f"x-pixel_size (nm) = {1000.*pix_siz_x:.2f}")
    axis_log(f"y-pixel_size (nm) = {1000.*pix_siz_y:.2f}")
    axis_log(f"RATIO x/y = {pix_siz_x/pix_siz_y:.2f}")
    axis_log(f"average pixel_size = {1000*pix_avg:.2f}")

    if pixelsize is None:
        t_size = 1000 * pix_avg
        t_siz = get_num(prompt='pixel size (nm)', val=t_size)
        if t_siz is None: return
        pix_siz = t_siz / 1000.0
    else:
        pix_siz = pixelsize

    # --- Get Rotation Angle ---
    if angle is None:
        angle = get_num(prompt='Angle (deg)', val=0.0)
        if angle is None: return

    # --- Determine Rotation Center and Max Distance ---
    xc = (x_stop - x_start) / 2.0
    yc = (y_stop - y_start) / 2.0
    centre = [xc, yc]

    if maxDist is None:
        # Calculate max distance from center to corners
        # Coordinates relative to center
        corners = np.array([
            [x_start - xc, y_start - yc],
            [x_stop - xc, y_start - yc],
            [x_start - xc, y_stop - yc],
            [x_stop - xc, y_stop - yc]
        ])
        dists = np.linalg.norm(corners, axis=1)
        maxDist = np.max(dists)
        
        maxDist = get_num(prompt='maxDist from rotation centre', val=maxDist)
        if maxDist is None: return

    npix = int(2 * maxDist / pix_siz) + 1
    
    # --- Determine Fill Value ---
    if minval is None:
        val_extend = np.min(image_stack)
    else:
        val_extend = minval

    print(f"Center (x,y) = {centre}")
    print(f"maxDist = {maxDist}")
    print(f"Pixel size (nm) = {1000.*pix_siz}")
    print(f"fill boundaries with {val_extend}")

    # --- Rotate Stack ---
    image_stack2 = np.full((npix, npix, n_imgs), val_extend, dtype=float)
    
    # Calculate offset to place original image in the center of the new larger canvas
    # The new canvas is centered at (0,0) relative to rotation center
    # Original image starts at (x_start, y_start) relative to (0,0) absolute
    # So relative to center, it starts at (x_start - xc, y_start - yc)
    # In the new pixel grid, (0,0) corresponds to (-maxDist, -maxDist)
    
    # Let's simplify: Place original image into a larger array, then rotate
    # Offset in pixels
    x_offset_pix = int((maxDist - (xc - x_start)) / pix_siz)
    y_offset_pix = int((maxDist - (yc - y_start)) / pix_siz)
    
    print("Rotating images...")
    for i in range(n_imgs):
        # Create padded image
        img_d = np.full((npix, npix), val_extend, dtype=float)
        
        # Insert original image
        # Ensure indices are within bounds
        x_end = min(x_offset_pix + n_cols, npix)
        y_end = min(y_offset_pix + n_rows, npix)
        w = x_end - x_offset_pix
        h = y_end - y_offset_pix
        
        if w > 0 and h > 0:
            img_d[x_offset_pix:x_offset_pix+w, y_offset_pix:y_offset_pix+h] = \
                image_stack[:w, :h, i]
        
        # Rotate
        # scipy.ndimage.rotate rotates counter-clockwise by default.
        # IDL ROT rotates clockwise. So we use -angle.
        # reshape=False keeps the size same as input (npix, npix)
        rotated_img = scipy.ndimage.rotate(img_d, -angle, reshape=False, 
                                           order=1, cval=val_extend, prefilter=False)
        
        image_stack2[:, :, i] = rotated_img

    # --- Update Global State ---
    AXIS_STATE['image_stack'] = image_stack2
    
    # Update axes
    img_x = -maxDist + pix_siz * np.arange(npix)
    img_y = -maxDist + pix_siz * np.arange(npix)
    
    AXIS_STATE['x_start'] = img_x[0]
    AXIS_STATE['x_stop'] = img_x[-1]
    AXIS_STATE['y_start'] = img_y[0]
    AXIS_STATE['y_stop'] = img_y[-1]
    AXIS_STATE['n_cols'] = npix
    AXIS_STATE['n_rows'] = npix

    # --- Save Result ---
    file_out = filedialog.asksaveasfilename(
        title="Name of rotated stack",
        initialfile=f"{fileshort}_rot.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if file_out:
        stack_wb(file_out)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack_rotate ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "test_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack_rot.ncb"
    
    # Mock user input
    # pixel size (nm), angle (deg), maxDist
    user_inputs = iter([50.0, 45.0, 10.0])
    simpledialog.askfloat = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    stack_rotate()
    
    # Verify results in global state
    final_stack = AXIS_STATE.get('image_stack')
    print(f"\nFinal stack shape: {final_stack.shape}")
    
    # Original 50x50, 10x10 units. Center at 5,5.
    # MaxDist 10.0 -> Width 20.0. Pixel size 0.05.
    # npix approx 20/0.05 = 400.
    assert final_stack.shape[0] > 300
    assert final_stack.shape[1] > 300
    
    print("Test passed.")
