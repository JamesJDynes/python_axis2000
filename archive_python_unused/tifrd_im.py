import numpy as np
from tkinter import filedialog
from scipy.ndimage import zoom, median_filter

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    AXIS_STATE = {}
    BSIF_STATE = {'sd': {}}

# --- Placeholder functions for missing modules ---
def rd_peem(file, **kwargs):
    """Placeholder for reading PEEM images."""
    print(f"Reading PEEM image: {file}")
    # Simulate reading an image and returning a structure
    nx, ny = 1024, 1024
    scale = kwargs.get('scale', 1.0)
    x = np.arange(nx) * scale
    y = np.arange(ny) * scale
    d = np.random.rand(nx, ny)
    return {'x': x, 'y': y, 'd': d}

def tifrd_im(file=None, bin_factor=1, energy=0.0, white=None, ccd_bgnd=0.0,
             smth=False, bits12=False, region=None, scale=1.0, 
             aoi_box=None, aoi_data=None, aoi_gain=None, aoi_dark=None,
             help=False, **kwargs):
    """
    Reads a TIFF image file and prepares it for conversion to NetCDF.
    """
    if help or not file:
        print("Usage: tifrd_im(file, bin=1, energy=0.0, ...)")
        return

    # --- Read Image ---
    # The IDL code calls rd_peem, which does the heavy lifting.
    # We'll simulate this call.
    tmp = rd_peem(file, energy=energy, bits12=bits12, white=white, 
                  ccd_bgnd=ccd_bgnd, smth=smth, region=region, scale=scale, 
                  aoi_box=aoi_box, aoi_data=aoi_data, aoi_gain=aoi_gain, 
                  aoi_dark=aoi_dark, **kwargs)

    # --- Process Data ---
    x_start = np.min(tmp['x'])
    x_step = tmp['x'][1] - tmp['x'][0] if len(tmp['x']) > 1 else 1.0
    y_start = np.min(tmp['y'])
    y_step = tmp['y'][1] - tmp['y'][0] if len(tmp['y']) > 1 else 1.0
    
    n_cols = len(tmp['x'])
    n_rows = len(tmp['y'])
    
    x_stop = x_start + x_step * n_cols
    y_stop = y_start + y_step * n_rows
    
    print(f"      Image size: {n_cols} x {n_rows}")
    
    # Update BSIF state
    dwell = 1000.0
    BSIF_STATE['sd']['dwell_time'] = dwell / 1000.0
    if energy != 0:
        BSIF_STATE['sd']['wavelength'] = 12398.0 / energy
    
    # Prepare image_data array (2 planes)
    n_data = 2
    image_data = np.zeros((n_cols, n_rows, n_data), dtype=np.float32)
    image_data[:, :, 0] = tmp['d']
    image_data[:, :, 1] = 1.0 # Second plane is 1

    # --- Binning ---
    if bin_factor > 1:
        # Truncate to be divisible by bin_factor
        new_cols = (n_cols // bin_factor) * bin_factor
        new_rows = (n_rows // bin_factor) * bin_factor
        
        if new_cols != n_cols or new_rows != n_rows:
            x_stop = x_start + x_step * new_cols
            y_stop = y_start + y_step * new_rows
            image_data = image_data[:new_cols, :new_rows, :]
        
        # Reshape for binning (averaging)
        # Reshape to (new_cols, bin, new_rows, bin, n_data) and take mean
        binned_shape = (new_cols // bin_factor, bin_factor, 
                        new_rows // bin_factor, bin_factor, n_data)
        
        image_data = image_data.reshape(binned_shape).mean(axis=(1, 3))
        
        n_cols = image_data.shape[0]
        n_rows = image_data.shape[1]
        print(f"Binned image to {n_cols} x {n_rows}")

    # Update global state (simulating common block update)
    BSIF_STATE['image_data'] = image_data
    BSIF_STATE['x_start'] = x_start
    BSIF_STATE['x_stop'] = x_stop
    BSIF_STATE['y_start'] = y_start
    BSIF_STATE['y_stop'] = y_stop
    BSIF_STATE['n_cols'] = n_cols
    BSIF_STATE['n_rows'] = n_rows

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing tifrd_im ---")

    # Create a dummy file to pass
    dummy_file = "test_image.tif"
    with open(dummy_file, "w") as f:
        f.write("dummy")

    # Run the function with binning
    print("\n1. Testing with binning...")
    tifrd_im(file=dummy_file, bin_factor=2)
    
    # Verification
    binned_data = BSIF_STATE.get('image_data')
    if binned_data is not None:
        print(f"  Binned data shape: {binned_data.shape}")
        # Original is 1024x1024, binned by 2 should be 512x512
        assert binned_data.shape == (512, 512, 2)
        print("  Binning test passed.")
    else:
        print("  Binning test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
