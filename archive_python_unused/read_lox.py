import numpy as np
import os
from tkinter import filedialog
from PIL import Image

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_lox(file=None, nof=False, **kwargs):
    """
    Reads a LOX file, which consists of a .lox metadata file and an
    associated .tif file containing 16-bit data encoded in R and G channels.
    """
    if not file:
        fltr = "*.lox"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select LOX file",
            filetypes=[("LOX files", fltr)]
        )
    if not file:
        return 0

    t = ax_name(file)
    base_file_path = os.path.join(t[0], t[1])
    fileshort = t[1]

    # --- Read the TIFF file to get the image data ---
    tif_file = base_file_path + '.tif'
    try:
        with Image.open(tif_file) as img:
            # Convert to a numpy array
            img_arr = np.array(img)
            
            # Data is stored as 16-bit, with low byte in R and high byte in G
            r_ch = img_arr[:, :, 0].astype(np.uint16)
            g_ch = img_arr[:, :, 1].astype(np.uint16)
            
            data_16bit = r_ch + 256 * g_ch
            
            # IDL code reverses vertically
            flipped_data = np.flipud(data_16bit)
            
            # Transpose to match aXis convention (nx, ny)
            d = flipped_data.T
            nx, ny = d.shape

    except Exception as e:
        print(f"Error reading associated TIFF file {tif_file}: {e}")
        return 0

    # --- Read the .lox file for metadata ---
    metadata = {}
    try:
        with open(file, 'r') as f:
            for line in f:
                if ':' in line:
                    key, value = line.split(':', 1)
                    metadata[key.strip().lower()] = value.strip()
    except Exception as e:
        print(f"Warning: Could not read metadata file {file}. Using defaults. Error: {e}")

    # --- Extract metadata and create axes ---
    x_start = float(metadata.get('x_start', 0.0))
    x_step = float(metadata.get('x_step', 1.0))
    y_start = float(metadata.get('y_start', 0.0))
    y_step = float(metadata.get('y_step', 1.0))
    energy = float(metadata.get('energy', 0.0))
    dwell = float(metadata.get('dwell', 0.0))

    x_axis = x_start + np.arange(nx) * x_step
    y_axis = y_start + np.arange(ny) * y_step

    # --- Create aXis Structure ---
    xl = f"X (um)  E={energy:.2f} eV, dwell={dwell:.2f} ms"
    
    s = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': d.astype(float),
        'e': energy,
        'xl': xl,
        'yl': 'Y (um)',
        'dl': fileshort
    }

    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_lox ---")

    # --- Create dummy files ---
    lox_file = "test.lox"
    tif_file = "test.tif"
    
    # Create .lox metadata file
    with open(lox_file, "w") as f:
        f.write("x_start: 10.0\n")
        f.write("x_step: 0.5\n")
        f.write("y_start: 20.0\n")
        f.write("y_step: 1.0\n")
        f.write("energy: 500.0\n")
        f.write("dwell: 10.0\n")

    # Create a 16-bit data array (4x3 image)
    nx, ny = 4, 3
    data_16bit = np.arange(nx * ny, dtype=np.uint16).reshape(ny, nx)
    
    # Encode into R and G channels
    r_channel = (data_16bit % 256).astype(np.uint8)
    g_channel = (data_16bit // 256).astype(np.uint8)
    b_channel = np.zeros_like(r_channel) # Blue channel is unused
    
    # Stack channels to create an RGB image array
    rgb_array = np.stack([r_channel, g_channel, b_channel], axis=-1)
    
    # Save as a TIFF file
    Image.fromarray(rgb_array, 'RGB').save(tif_file)

    # --- Mock file dialog and run ---
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: lox_file

    result = read_lox()

    if result:
        print("\nSuccessfully read LOX file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  X-axis start: {result['x'][0]}")
        
        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (nx, ny)
        assert np.isclose(result['x'][0], 10.0)
        assert np.isclose(result['y'][0], 20.0)
        
        # Check if data was reconstructed correctly (after flip and transpose)
        # Original data_16bit: [[0,1,2,3],[4,5,6,7],[8,9,10,11]]
        # Flipped: [[8,9,10,11],[4,5,6,7],[0,1,2,3]]
        # Transposed: [[8,4,0],[9,5,1],[10,6,2],[11,7,3]]
        assert np.allclose(result['d'][:, 0], [8, 9, 10, 11])
        print("  Data reconstruction verified.")
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    for f in [lox_file, tif_file]:
        if os.path.exists(f):
            os.remove(f)

    print("\nTest complete.")
