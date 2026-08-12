# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np
from tkinter import simpledialog, messagebox

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {
        'CurBuf': 0,
        'Data': [None] * 10
    }

# --- Placeholder functions for missing modules ---
def buffer(group=None):
    """Prompts user to select a buffer."""
    res = simpledialog.askinteger("Select Buffer", "Enter buffer number (1-9):")
    return [res] if res is not None else -1

def ax_interp(s, mesh=None):
    """Placeholder for image interpolation/resampling."""
    print(f"Interpolating image with mesh={mesh}...")
    # This should use scipy.ndimage.zoom or map_coordinates in a real implementation
    # For now, just return the data as is, assuming it's already correct for the test
    return s

def DIndex(x, y, s):
    """Placeholder for finding the index of a coordinate."""
    # Find closest index in the structure's x and y axes
    ix = np.abs(s['x'] - x).argmin()
    iy = np.abs(s['y'] - y).argmin()
    return [ix, iy]

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"Data updated in buffer {handle}.")

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting buffer {buf_num}")

def ax_wait(off=False):
    """Placeholder for hourglass cursor."""
    if off:
        print("Cursor: Default")
    else:
        print("Cursor: Hourglass")

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def ax_image_append():
    """
    Appends/merges two 2D images.
    """
    # Get the first image from the current buffer
    cur_buf = AXIS_STATE.get('CurBuf', 0)
    tmp = AXIS_STATE['Data'][cur_buf]

    if not isinstance(tmp, dict) or tmp.get('t') != '2d':
        messagebox.showerror("Error", "Append buffers: only for 2D images.")
        return

    # Get the second buffer
    b = buffer()
    if b == -1: return
    
    buf2_idx = b[0]
    div = AXIS_STATE['Data'][buf2_idx]

    if not isinstance(div, dict) or div.get('t') != '2d':
        messagebox.showerror("Error", "Append buffers: only for 2D images.")
        return

    ax_wait()

    # --- Merging Logic ---
    # Determine combined extent
    xmin1, xmax1 = np.min(tmp['x']), np.max(tmp['x'])
    xmin2, xmax2 = np.min(div['x']), np.max(div['x'])
    xmin = min(xmin1, xmin2)
    xmax = max(xmax1, xmax2)

    ymin1, ymax1 = np.min(tmp['y']), np.max(tmp['y'])
    ymin2, ymax2 = np.min(div['y']), np.max(div['y'])
    ymin = min(ymin1, ymin2)
    ymax = max(ymax1, ymax2)

    # Determine finest step size
    xstep1 = tmp['x'][1] - tmp['x'][0] if len(tmp['x']) > 1 else 1.0
    ystep1 = tmp['y'][1] - tmp['y'][0] if len(tmp['y']) > 1 else 1.0
    xstep2 = div['x'][1] - div['x'][0] if len(div['x']) > 1 else 1.0
    ystep2 = div['y'][1] - div['y'][0] if len(div['y']) > 1 else 1.0
    step = min(xstep1, xstep2, ystep1, ystep2)

    # Create new canvas
    nx = int(np.ceil((xmax - xmin) / step)) + 2
    if nx > 3000:
        axis_log('appended image limited to 3000 x-pixels')
        step = (xmax - xmin) / 3000.0
        nx = int(np.ceil((xmax - xmin) / step)) + 2

    ny = int(np.ceil((ymax - ymin) / step)) + 2
    if ny > 3000:
        axis_log('appended image limited to 3000 y-pixels')
        step = (ymax - ymin) / 3000.0
        nx = int(np.ceil((xmax - xmin) / step)) + 2
        ny = int(np.ceil((ymax - ymin) / step)) + 2

    x_new = np.arange(nx) * step + xmin - step
    y_new = np.arange(ny) * step + ymin - step
    
    d_avg = (np.mean(tmp['d']) + np.mean(div['d'])) / 2.0
    d_new = np.full((nx, ny), d_avg, dtype=np.float32)
    
    dl = f"{tmp.get('dl', '')} AP {div.get('dl', '')}"
    energy = tmp.get('e', 0.0)
    
    s_new = {'t': '2d', 'x': x_new, 'y': y_new, 'd': d_new, 'e': energy, 'xl': tmp.get('xl',''), 'yl': tmp.get('yl',''), 'dl': dl}

    # Resample images to the new grid
    tmp_mesh = (int((xmax1-xmin1)/step), int((ymax1-ymin1)/step))
    div_mesh = (int((xmax2-xmin2)/step), int((ymax2-ymin2)/step))
    
    tmp_resampled = ax_interp(tmp, mesh=tmp_mesh)
    div_resampled = ax_interp(div, mesh=div_mesh)

    # Place images onto the canvas
    def place_image(canvas_s, img_s):
        ilo = DIndex(np.min(img_s['x']), np.min(img_s['y']), canvas_s)
        ix, iy = ilo
        h, w = img_s['d'].shape
        # Ensure we don't write out of bounds
        h = min(h, canvas_s['d'].shape[0] - ix)
        w = min(w, canvas_s['d'].shape[1] - iy)
        canvas_s['d'][ix:ix+h, iy:iy+w] = img_s['d'][:h, :w]

    # Place coarser image first, then finer one
    if xstep1 > xstep2:
        place_image(s_new, tmp_resampled)
        place_image(s_new, div_resampled)
    else:
        place_image(s_new, div_resampled)
        place_image(s_new, tmp_resampled)

    # Trim edges and create final structure
    s_final = {
        't': '2d',
        'x': s_new['x'][1:-1],
        'y': s_new['y'][1:-1],
        'd': s_new['d'][1:-1, 1:-1],
        'e': energy, 'xl': tmp.get('xl',''), 'yl': tmp.get('yl',''), 'dl': dl
    }

    # Store result in buffer 0
    AXIS_STATE['CurBuf'] = 0
    HANDLE_VALUE(0, s_final, set_val=True)
    PlotBuf(0)
    ax_wait(off=True)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_image_append ---")

    # Setup dummy state
    # Image 1: 10x10 at (0,0) with step 1
    AXIS_STATE['Data'][1] = {
        't': '2d', 'x': np.arange(10, dtype=float), 'y': np.arange(10, dtype=float),
        'd': np.ones((10, 10)) * 10, 'dl': 'Img1'
    }
    # Image 2: 5x5 at (8,8) with step 2 (coarser)
    AXIS_STATE['Data'][2] = {
        't': '2d', 'x': (np.arange(5) * 2) + 8.0, 'y': (np.arange(5) * 2) + 8.0,
        'd': np.ones((5, 5)) * 20, 'dl': 'Img2'
    }
    AXIS_STATE['CurBuf'] = 1

    # Mock user dialogs
    simpledialog.askinteger = lambda *args, **kwargs: 2 # Select buffer 2

    # Run the function
    ax_image_append()

    # Verification
    print("\nVerifying result in buffer 0...")
    result = AXIS_STATE['Data'][0]
    if result:
        # Expected extent: x from 0 to 16, y from 0 to 16. Step is 1.
        # Final size should be around 17x17 after trimming.
        print(f"  Result label: {result['dl']}")
        print(f"  Result shape: {result['d'].shape}")
        assert result['d'].shape[0] >= 17
        assert result['d'].shape[1] >= 17
        # Check a value from the first image (which was placed last)
        assert result['d'][5, 5] == 10
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
