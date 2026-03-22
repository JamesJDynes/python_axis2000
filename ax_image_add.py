import numpy as np
import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def Buffer(group=None):
    """Mock buffer selection dialog."""
    return simpledialog.askinteger("Input", "Select buffer to add:", initialvalue=1)

def get_num(prompt='', val=0, group=None):
    """Mock input dialog for getting a number."""
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def Ax_Mesh(img1, img2, mode):
    """
    Placeholder for Ax_Mesh.
    Interpolates img2 to img1's grid if necessary.
    Returns 1 on success, 0 on failure.
    """
    from scipy.ndimage import zoom
    
    try:
        if img1['d'].shape != img2['d'].shape:
            print("Meshing images of different sizes...")
            zoom_factors = np.array(img1['d'].shape) / np.array(img2['d'].shape)
            img2['d'] = zoom(img2['d'], zoom_factors, order=1) # Bilinear interpolation
            # Also update axes if necessary
            img2['x'] = img1['x']
            img2['y'] = img1['y']
        return 1
    except Exception as e:
        print(f"Error during meshing: {e}")
        return 0

def PlotBuf(buf_num):
    """Placeholder for PlotBuf."""
    print(f"Plotting buffer {buf_num}")

def axis_log(message):
    """Placeholder for logging."""
    print(f"LOG: {message}")

def ax_image_add():
    """
    Adds the currently displayed image to a user-selected second image
    with a user-selected scale factor.
    """
    
    cur_buf_idx = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE['Data'].get(cur_buf_idx)
    
    if tmp is None or tmp.get('t') != '2d':
        axis_log('Add buffers: only for images')
        return
        
    # Get second buffer from user
    bt = Buffer(group=AXIS_STATE.get('Axis_ID'))
    if bt is None or bt == -1:
        return # Abort if no buffer selected
        
    div = AXIS_STATE['Data'].get(bt)
    
    if div is None or div.get('t') != '2d':
        axis_log('Add buffers: only for 2 images')
        return
        
    # Check if meshing is needed
    t = 1
    if 'x' in tmp and 'x' in div and len(tmp['x']) > 1 and len(div['x']) > 1:
        tmp_step = tmp['x'][1] - tmp['x'][0]
        div_step = div['x'][1] - div['x'][0]
        delta = 0.001 * tmp_step
        
        if abs(tmp_step - div_step) > delta:
            axis_log('Step sizes of images differ - interpolating to common mesh')
            t = Ax_Mesh(tmp, div, 2)
    
    if t != 0:
        # Get scale factor
        scale_factor = get_num(prompt='scaled by?', val=AXIS_STATE.get('factor', [1.0])[0], group=AXIS_STATE.get('Axis_ID'))
        AXIS_STATE['factor'] = [scale_factor] # Update state
        
        # Perform addition
        # Ensure data are numpy arrays and create a copy to modify
        result_struct = tmp.copy()
        d1 = np.array(tmp['d'])
        d2 = np.array(div['d'])
        
        result_struct['d'] = d1 + scale_factor * d2
        
        # Update label
        result_struct['dl'] = f"{tmp.get('dl', '')} +{scale_factor:.2g} {div.get('dl', '')}"
        
        # Store result in buffer 0
        AXIS_STATE['CurBuf'] = 0
        AXIS_STATE['Data'][0] = result_struct
        AXIS_STATE['Label'][0] = result_struct['dl']
        
        PlotBuf(0)
    else:
        axis_log('Image addition: incompatible buffers')

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw() # Hide main window
    
    # Setup dummy state
    AXIS_STATE['CurBuf'] = 1
    AXIS_STATE['factor'] = [1.0]
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['Label'] = [''] * 10

    AXIS_STATE['Data'][1] = {'t': '2d', 'x': np.arange(10), 'd': np.ones((10, 10)), 'dl': 'Image1'}
    AXIS_STATE['Data'][2] = {'t': '2d', 'x': np.arange(10), 'd': np.ones((10, 10)) * 2, 'dl': 'Image2'}
    
    # Mock the Buffer function to return 2 for the test
    def mock_buffer(group=None):
        return 2
        
    Buffer = mock_buffer
    
    print("--- Running ax_image_add ---")
    ax_image_add()
    
    # Check result
    result = AXIS_STATE['Data'][0]
    if result:
        print(f"Resulting label: {result['dl']}")
        print(f"Resulting data (top-left corner): \n{result['d'][:3, :3]}")
        print(f"Current buffer is now: {AXIS_STATE['CurBuf']}")
    else:
        print("No result produced.")
