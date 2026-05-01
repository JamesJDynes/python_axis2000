import numpy as np
import os
from tkinter import filedialog, simpledialog
from PIL import Image

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def read_png(file=None, bin_factor=None, scale=None, group=None, nof=False, **kwargs):
    """
    Reads a PNG format image and stores it in an aXis 2D structure.
    """
    if not file:
        fltr = "*.png"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title='PNG image',
            filetypes=[("PNG files", fltr), ("All files", "*.*")]
        )
    if not file:
        return ''

    try:
        # --- Read Image using Pillow ---
        with Image.open(file) as img:
            # Convert to grayscale if it's a color image
            if img.mode in ['RGB', 'RGBA']:
                img = img.convert('L')
            
            # Convert to numpy array. Shape will be (height, width)
            data = np.array(img)
            
        ny, nx = data.shape
        
        # Transpose to aXis convention (width, height)
        tmp_data = data.T

        # --- Get Scale ---
        if scale is None:
            pix_siz = AXIS_STATE.get('pix_siz', 1.0) # Default pixel size
            scale = get_num(prompt='image scale (um/pixel)', val=pix_siz)
            if scale is None or scale == 0: scale = 1.0
        
        x = scale * np.arange(nx)
        y = scale * np.arange(ny)
        energy = 0.0

        # --- Create initial structure ---
        dl = f"PNG {ax_name(file)[1]}"
        xl = 'x'
        yl = 'y'
        
        tmp = {
            't': '2d', 'x': x, 'y': y, 'd': tmp_data.astype(float),
            'xl': xl, 'E': energy, 'yl': yl, 'dl': dl
        }

        # --- Binning ---
        if bin_factor is not None and bin_factor > 1:
            image_data = tmp['d']
            n_cols, n_rows = image_data.shape
            
            # Truncate to be divisible by bin_factor
            new_n_cols = (n_cols // bin_factor) * bin_factor
            new_n_rows = (n_rows // bin_factor) * bin_factor
            
            if new_n_cols == 0 or new_n_rows == 0:
                raise ValueError("Bin factor is larger than image dimensions.")

            image_data_trunc = image_data[:new_n_cols, :new_n_rows]
            
            # Reshape and mean to bin
            bin_data = image_data_trunc.reshape(
                new_n_cols // bin_factor, bin_factor,
                new_n_rows // bin_factor, bin_factor
            ).mean(axis=3).mean(axis=1)
            
            # Update axes and structure
            x_start, x_stop = tmp['x'][0], tmp['x'][new_n_cols - 1]
            y_start, y_stop = tmp['y'][0], tmp['y'][new_n_rows - 1]
            
            new_x = np.linspace(x_start, x_stop, bin_data.shape[0])
            new_y = np.linspace(y_start, y_stop, bin_data.shape[1])
            
            tmp['x'], tmp['y'], tmp['d'] = new_x, new_y, bin_data
            tmp['dl'] += f' bin{bin_factor}'

        return tmp

    except Exception as e:
        print(f"Error reading PNG file {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_png ---")

    # Create a dummy PNG file
    dummy_file = "test.png"
    dummy_data = np.arange(2500, dtype=np.uint8).reshape(50, 50)
    Image.fromarray(dummy_data, 'L').save(dummy_file)

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askfloat = lambda *args, **kwargs: 0.1 # 0.1 um/pixel

    # --- Test 1: Standard Read ---
    print("\n1. Testing standard read...")
    result = read_png()
    if result:
        assert result['t'] == '2d'
        assert result['d'].shape == (50, 50)
        assert np.isclose(result['x'][-1], 4.9) # 49 * 0.1
        print("  Test 1 passed.")

    # --- Test 2: Binned Read ---
    print("\n2. Testing binned read (bin=2)...")
    result_binned = read_png(bin_factor=2)
    if result_binned:
        assert result_binned['d'].shape == (25, 25)
        # Check a binned value. The first 2x2 block is [[0,50],[1,51]].
        # Transposed in aXis struct: [[0,1],[50,51]].
        # Mean should be (0+1+50+51)/4 = 25.5
        assert np.isclose(result_binned['d'][0, 0], 25.5)
        print("  Test 2 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
