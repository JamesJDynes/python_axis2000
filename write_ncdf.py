import numpy as np
import os
from scipy.io import netcdf

# Placeholder for common blocks or global state
try:
    from bsif_com import BSIF_STATE
    from sxm_common import SXM_COMMON_STATE
except ImportError:
    BSIF_STATE = {'sd': {}}
    SXM_COMMON_STATE = {'sxm_par': {}}

def write_ncdf(filename, image_data, data_title, image_title):
    """
    Writes a 2D image to a NetCDF file in NSLS STXM format.

    This is a Python conversion of the IDL procedure WRITE_NCDF.
    """
    if not filename:
        print("Error: No filename provided.")
        return

    # Get parameters from global state
    sd = BSIF_STATE.get('sd', {})
    sxm_par = SXM_COMMON_STATE.get('sxm_par', {})

    try:
        with netcdf.netcdf_file(filename, 'w') as f:
            # --- Write Global Attributes ---
            f.title = image_title.encode('utf-8')
            f.sxm_netcdf_version = sxm_par.get('filever_num', 1)

            # --- Create Dimensions ---
            n_rows, n_cols = image_data.shape
            f.createDimension('x', n_cols)
            f.createDimension('y', n_rows)
            f.createDimension('n_chars', 128) # Standard string length

            # --- Create Variables ---
            img_var = f.createVariable('image_data', 'f', ('y', 'x'))
            title_var = f.createVariable('data_title', 'c', ('n_chars',))

            # --- Write Data ---
            img_var[:] = image_data.astype(np.float32)
            
            # Write title string (padded)
            title_bytes = data_title.encode('utf-8')
            padded_title = np.zeros(128, dtype='c')
            padded_title[:len(title_bytes)] = list(title_bytes)
            title_var[:] = padded_title

            # --- Write Attributes to image_data variable ---
            img_var.x_normal = sd.get('x_normal', 1)
            img_var.y_normal = sd.get('y_normal', 1)
            img_var.rotated = sd.get('rotated', 0)
            img_var.x_start = sd.get('x_start', 0.0)
            img_var.x_stop = sd.get('x_stop', n_cols - 1.0)
            img_var.y_start = sd.get('y_start', 0.0)
            img_var.y_stop = sd.get('y_stop', n_rows - 1.0)
            img_var.x_title = sd.get('x_title', 'X').encode('utf-8')
            img_var.y_title = sd.get('y_title', 'Y').encode('utf-8')
            
            # Add sxm_par attributes
            for key, value in sxm_par.items():
                if key not in ['filever_num']: # Skip global attributes
                    # Convert strings to bytes for netCDF attributes
                    if isinstance(value, str):
                        value = value.encode('utf-8')
                    setattr(img_var, key, value)

        print(f"Successfully wrote NetCDF file: {filename}")

    except Exception as e:
        print(f"Error writing NetCDF file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_ncdf ---")

    # Setup dummy state
    BSIF_STATE['sd'] = {
        'x_start': 0.0, 'x_stop': 99.0,
        'y_start': 0.0, 'y_stop': 99.0,
        'x_title': 'X-Axis', 'y_title': 'Y-Axis'
    }
    SXM_COMMON_STATE['sxm_par'] = {
        'filever_num': 2,
        'msec_dwell': 5.0
    }

    # Create dummy data
    dummy_file = "test_output.nc"
    dummy_image = np.arange(10000, dtype=np.float32).reshape(100, 100)
    dummy_title = "Test Image Title"

    # Run the function
    write_ncdf(dummy_file, dummy_image, dummy_title, "Global Title")

    # Verification
    if os.path.exists(dummy_file):
        print(f"File '{dummy_file}' created.")
        
        # Read back and verify
        try:
            with netcdf.netcdf_file(dummy_file, 'r') as f:
                assert f.dimensions['x'] == 100
                assert f.dimensions['y'] == 100
                
                img_var = f.variables['image_data']
                assert img_var.shape == (100, 100)
                assert np.allclose(img_var.data, dummy_image)
                
                # Check an attribute
                assert getattr(img_var, 'msec_dwell').item() == 5.0
                
            print("Test passed.")
        except Exception as e:
            print(f"Verification failed: {e}")
            
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: File not created.")

    print("\nTest complete.")
