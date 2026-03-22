import numpy as np
import os

# Placeholder for common blocks or global state
try:
    from bsif_com import BSIF_STATE
    from sxm_common import SXM_COMMON_STATE
except ImportError:
    BSIF_STATE = {}
    SXM_COMMON_STATE = {}

# --- Placeholder functions for missing modules ---
def write_ncdf(filename, image_data, data_title, image_title):
    """Placeholder for writing a NetCDF file."""
    print(f"Called write_ncdf() to save to {filename}")

def wrstx_ax(filename):
    """
    Wrapper to save a 2D image from global state to a NetCDF file.

    This is a Python conversion of the IDL procedure WRSTX_AX.
    """
    # Get data from global state
    image_data = BSIF_STATE.get('image_data')
    data_title = BSIF_STATE.get('data_title', b'').decode('utf-8')
    image_title = BSIF_STATE.get('image_title', b'').decode('utf-8')

    if image_data is None:
        print("Error: No image_data found in global state.")
        return

    # The IDL code uses image_data(*,*,0) which implies it's taking the first plane
    # of a potentially 3D array.
    if image_data.ndim == 3:
        img_to_write = image_data[:, :, 0]
    else:
        img_to_write = image_data

    # Call the actual writer
    write_ncdf(filename, img_to_write, data_title, image_title)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing wrstx_ax ---")

    # Setup dummy state
    BSIF_STATE['image_data'] = np.random.rand(50, 50, 2)
    BSIF_STATE['data_title'] = b'Test Data Title'
    BSIF_STATE['image_title'] = b'Test Image Title'
    
    dummy_file = "test_output.nc"

    # Run the function
    wrstx_ax(dummy_file)

    # Verification is done by checking the print output from the mock write_ncdf.
    print("\nTest complete. Check console for 'Called write_ncdf...' message.")
