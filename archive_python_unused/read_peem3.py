import numpy as np
import os
import struct
from tkinter import filedialog, simpledialog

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

def ax_cimage(data):
    """Placeholder for a custom image cleaning function."""
    print("Applying ax_cimage (placeholder)...")
    return data

def read_p3b_internal(file):
    """
    Internal function to read the PEEM3 binary format (.p3b).
    Returns the data array and a dictionary of tags.
    """
    with open(file, 'rb') as f:
        # --- Read Header ---
        # The header structure is complex and seems to be a series of key-value pairs.
        # The IDL Read_P3B seems to be a custom function. We'll simulate a simplified
        # version based on the context in read_peem3.pro.
        
        # Let's assume a simple header structure for this conversion:
        # 4 bytes: nx (int), 4 bytes: ny (int), 4 bytes: exposure (int), 4 bytes: energy (float)
        header_fmt = '<iiif'
        header_size = struct.calcsize(header_fmt)
        header_data = f.read(header_size)
        nx, ny, exposure, energy = struct.unpack(header_fmt, header_data)
        
        tags = {
            'dimx': nx,
            'dimy': ny,
            'exposuretime': exposure,
            'xvalue': energy,
            'ringcurrent': 400.0 # Default value
        }
        
        # --- Read Data ---
        # Assuming 16-bit unsigned integer data
        num_pixels = nx * ny
        data_fmt = f'<{num_pixels}H'
        data_size = struct.calcsize(data_fmt)
        pixel_values = struct.unpack(data_fmt, f.read(data_size))
        
        # Reshape to (ny, nx) and then transpose to (nx, ny)
        data = np.array(pixel_values).reshape(ny, nx).T
        
    return data, tags, nx, ny

def read_peem3(file=None, bin_factor=None, scale=None, group=None, nof=False, **kwargs):
    """
    Reads an ALS PEEM3 format image (*.p3b) and stores it in an aXis 2D structure.
    """
    if not file:
        fltr = "*.P3B"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title='ALS PEEM-3 image',
            filetypes=[("P3B files", fltr)]
        )
    if not file:
        return ''

    try:
        # Read the binary data and tags
        tmp_data, tags, nx, ny = read_p3b_internal(file)
        
        # Apply custom image cleaning
        tmp_data = ax_cimage(tmp_data)
        nx, ny = tmp_data.shape # Update dimensions after cleaning

        # --- Get Scale ---
        if scale is None:
            pix_siz = AXIS_STATE.get('pix_siz', 0.02) # Default pixel size
            scale = get_num(prompt='image scale (um/pixel)', val=pix_siz)
            if scale is None or scale == 0: scale = 1.0
        
        x = scale * np.arange(nx)
        y = scale * np.arange(ny)
        energy = tags.get('xvalue', 0.0)

        # --- Ring Current Normalization ---
        norm = 1.0
        yl = 'y'
        if AXIS_STATE.get('norm_flag', False):
            ring_current = tags.get('ringcurrent', tags.get('beamcurrent', 0.0))
            if ring_current > 1.0:
                norm = 400.0 / ring_current
                yl = 'y     N-400 uA'
        
        # --- Create initial structure ---
        dl = f"P3B {ax_name(file)[1]}"
        xl = f"x  E = {energy:.3f} dwell = {tags.get('exposuretime', 0)} (ms)"
        
        tmp = {
            't': '2d', 'x': x, 'y': y, 'd': tmp_data * norm,
            'xl': xl, 'E': energy, 'yl': yl, 'dl': dl
        }

        # --- Binning ---
        if bin_factor is not None and bin_factor > 1:
            d = tmp['d']
            h, w = d.shape
            
            # Truncate to be divisible by bin_factor
            new_h = (h // bin_factor) * bin_factor
            new_w = (w // bin_factor) * bin_factor
            d_trunc = d[:new_h, :new_w]
            
            # Reshape and mean to bin
            # This is equivalent to IDL's rebin
            bin_data = d_trunc.reshape(new_h // bin_factor, bin_factor, 
                                       new_w // bin_factor, bin_factor).mean(3).mean(1)
            
            # Update axes and structure
            new_x = np.linspace(tmp['x'][0], tmp['x'][new_h-1], bin_data.shape[0])
            new_y = np.linspace(tmp['y'][0], tmp['y'][new_w-1], bin_data.shape[1])
            
            tmp['x'], tmp['y'], tmp['d'] = new_x, new_y, bin_data
            tmp['dl'] += f' bin{bin_factor}'

        return tmp

    except Exception as e:
        print(f"Error reading PEEM3 file {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_peem3 ---")

    # Create a dummy .p3b file
    dummy_file = "test.p3b"
    with open(dummy_file, "wb") as f:
        # Header: nx, ny, exposure, energy
        nx, ny, exposure, energy = 100, 80, 1000, 712.0
        f.write(struct.pack('<iiif', nx, ny, exposure, energy))
        # Data: 100x80 image, 16-bit
        data = np.arange(nx * ny, dtype=np.uint16).reshape(ny, nx)
        f.write(data.tobytes())

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askfloat = lambda *args, **kwargs: 0.05 # 50 nm/pixel

    # Run the function
    result = read_peem3()

    if result:
        print("\nSuccessfully read PEEM3 file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['E']}")
        
        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (100, 80)
        assert np.isclose(result['E'], 712.0)
        assert np.isclose(result['x'][1], 0.05) # Check scale
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
