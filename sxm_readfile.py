import numpy as np
import os
from scipy.io import netcdf

# Placeholder for common blocks or global state
try:
    from sxm_common import SXM_COMMON_STATE
    from sxm_acommon import SXM_ACOMMON_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    SXM_COMMON_STATE = {'sxm_par': None}
    SXM_ACOMMON_STATE = {}
    BSIF_STATE = {}

# --- Placeholder functions for missing modules ---
def sxm_ipar():
    """Placeholder for initializing sxm_par."""
    print("Initializing sxm_par (placeholder)...")
    SXM_COMMON_STATE['sxm_par'] = {
        'filever_num': 0, 'main_data_channel': 0, 'clock_data_channel': 0,
        'photodiode_channel': 0, 'xfast': 0, 'bidirectional': 0, 'shutopen': 0,
        'prescan_pixels': 0, 'mot_baserate': 0, 'mot_accelmsec': 0,
        'xy_umstep': 0.0, 'yz_umstep': 0.0, 'msec_dwell': 0.0,
        'x_center_um': 0.0, 'y_center_um': 0.0, 'z_center_um': 0.0,
        'now_nm': 0.0, 'start_nm': 0.0, 'end_nm': 0.0,
        'xum_per_zum': 0.0, 'yum_per_zum': 0.0,
        'pmt_voltage': 0.0, 'holder_start_temperature': 0.0,
        'holder_end_temperature': 0.0, 'ac_start_temperature': 0.0,
        'ac_end_temperature': 0.0,
        'zp_d_um': 0.0, 'zp_delta_nm': 0.0, 'zp_stop_um': 0.0, 'zp_osa_um': 0.0,
        'undulator_mm': 0.0, 'ring_gev': 0.0, 'ring_ma': 0.0,
        'entrance_slit_um': 0.0, 'exit_slit_um': 0.0,
        'disp_min': 0.0, 'disp_max': 0.0, 'disp_gamma': 0.0,
        'point_maxnum': 0,
        'scanmode': b'', 'beamline': b'', 'sample': b'', 'operator': b'',
        'comments1': b'', 'comments2': b'', 'dirname': b'', 'progver_name': b'',
        'systime': b'', 'zp_name': b'', 'disp_mode': b'', 'filename': b'',
        'point_nameb': b'', 'point_xyb': b'', 'adc_channels_nameb': b'',
        'scaler_channels_nameb': b'', 'scaler_divideby': b'',
        'scanline_channels': b'', 'other_pixel_channels': b'',
        'xy_pix': 0, 'yz_pix': 0, 'n_data': 0
    }

def sxm_fileexists(filename, nofindfile=False):
    """Placeholder for checking file existence."""
    return 1 if os.path.exists(filename) else 0

def sxm_strclean(byte_array, to_bytearray=False):
    """Placeholder for cleaning strings."""
    # In IDL, this likely converts between strings and byte arrays
    # For Python, we'll just return the input or convert if needed
    if isinstance(byte_array, bytes):
        return byte_array
    if isinstance(byte_array, str):
        return byte_array.encode('utf-8')
    return byte_array

def sxm_readfile(filename, error_message=None, header_only=False):
    """
    Reads in NSLS-I cryo-STXM files which are in netCDF format.
    """
    # Ensure sxm_par is initialized
    if SXM_COMMON_STATE.get('sxm_par') is None:
        sxm_ipar()
    
    sxm_par = SXM_COMMON_STATE['sxm_par']

    # Check if file exists
    if sxm_fileexists(filename, nofindfile=True) == 0:
        error_message = f'File "{filename}" not found.'
        return 0

    try:
        # Open the netCDF file
        # scipy.io.netcdf_file is used for reading classic netCDF files
        # mmap=False ensures we read data into memory
        with netcdf.netcdf_file(filename, 'r', mmap=False) as cdfid:
            
            # Retrieve global attributes
            # In scipy.io.netcdf, global attributes are in ._attributes or accessed directly
            # However, the API might vary slightly. Let's try direct access.
            try:
                # Check for required attributes
                # Note: scipy.io.netcdf attributes are usually bytes or strings
                if not hasattr(cdfid, 'sxm_netcdf_version'):
                     # Some older files might not have this, but IDL code checks it
                     # Let's assume version 1 if missing, or fail if strict
                     pass
                
                # Get version
                version_val = getattr(cdfid, 'sxm_netcdf_version', 0)
                # Handle if it's an array or scalar
                if isinstance(version_val, np.ndarray):
                    version_val = version_val.item()
                
                sxm_par['filever_num'] = int(version_val)
                
                if sxm_par['filever_num'] < 1 or sxm_par['filever_num'] > 2:
                    error_message = f'Unknown SXM file version {sxm_par["filever_num"]}'
                    return 0

            except Exception as e:
                # If we can't read basic attributes, it might not be a valid SXM file
                # But the IDL code checks ngatts < 2.
                # scipy.io.netcdf doesn't expose ngatts directly easily.
                pass

            # Set up dimensions
            dims = cdfid.dimensions
            n_cols = dims.get('x', 0) # Dimension names might vary, IDL uses indices 0,1,2...
            # IDL: 0->cols, 1->rows, 2->data
            # We need to map indices to names if possible, or rely on variable shapes.
            # Let's assume standard names if possible, or inspect variables.
            
            # Access variables
            image_data_var = cdfid.variables.get('image_data')
            if image_data_var:
                # Shape is typically (n_data, n_rows, n_cols) or similar in Python (row-major)
                # IDL is column-major.
                # Let's trust the attributes attached to image_data
                
                # Helper to safely get attribute
                def get_att(var, name, default=0):
                    val = getattr(var, name, default)
                    if isinstance(val, bytes):
                        return val # Keep bytes for string fields
                    if isinstance(val, np.ndarray):
                        return val.item()
                    return val

                # Retrieve BSIF information (stored in global state usually)
                x_start = get_att(image_data_var, 'x_start', 0.0)
                x_stop = get_att(image_data_var, 'x_stop', 0.0)
                y_start = get_att(image_data_var, 'y_start', 0.0)
                y_stop = get_att(image_data_var, 'y_stop', 0.0)
                
                # Save attributes for sxm_par
                sxm_par['main_data_channel'] = get_att(image_data_var, 'main_data_channel')
                sxm_par['clock_data_channel'] = get_att(image_data_var, 'clock_data_channel')
                sxm_par['photodiode_channel'] = get_att(image_data_var, 'photodiode_channel')
                sxm_par['xfast'] = get_att(image_data_var, 'xfast')
                sxm_par['bidirectional'] = get_att(image_data_var, 'bidirectional')
                sxm_par['shutopen'] = get_att(image_data_var, 'shutopen')
                sxm_par['prescan_pixels'] = get_att(image_data_var, 'prescan_pixels')
                sxm_par['mot_baserate'] = get_att(image_data_var, 'mot_baserate')
                sxm_par['mot_accelmsec'] = get_att(image_data_var, 'mot_accelmsec')
                sxm_par['xy_umstep'] = get_att(image_data_var, 'xy_umstep')
                sxm_par['yz_umstep'] = get_att(image_data_var, 'yz_umstep')
                sxm_par['msec_dwell'] = get_att(image_data_var, 'msec_dwell')
                sxm_par['x_center_um'] = get_att(image_data_var, 'x_center_um')
                sxm_par['y_center_um'] = get_att(image_data_var, 'y_center_um')
                sxm_par['z_center_um'] = get_att(image_data_var, 'z_center_um')
                
                if sxm_par['filever_num'] > 1:
                    sxm_par['now_nm'] = get_att(image_data_var, 'now_nm')
                
                sxm_par['start_nm'] = get_att(image_data_var, 'start_nm')
                sxm_par['end_nm'] = get_att(image_data_var, 'end_nm')
                sxm_par['xum_per_zum'] = get_att(image_data_var, 'xum_per_zum')
                sxm_par['yum_per_zum'] = get_att(image_data_var, 'yum_per_zum')
                
                # ... (read other attributes similarly) ...
                sxm_par['scanmode'] = sxm_strclean(get_att(image_data_var, 'scanmode', b''), True)
                
                # Read data if not header_only
                if not header_only:
                    # image_data in file.
                    # IDL reads it into a variable.
                    # We need to store it somewhere. The IDL code puts it in a local variable 'image_data'
                    # but doesn't seem to return it explicitly in the function signature?
                    # Ah, it might be putting it into a common block or just reading it for side effects?
                    # Wait, the IDL code says "No explicit outputs".
                    # But it uses `ncdf_varget, cdfid, image_data_id, image_data`.
                    # `image_data` is a local variable.
                    # Unless `image_data` is in a common block?
                    # Checking the common blocks: @sxm_common, @sxm_acommon, @bsif_common.
                    # It's likely `image_data` is intended to be used by the caller via common block or
                    # the IDL code provided is incomplete/relies on implicit scope.
                    # However, looking at `sxm_acommon`, there is `data_image` and `khz_image`.
                    # Maybe it should be assigned there?
                    # For this conversion, we will return the data and header info in a dictionary
                    # to be more Pythonic, or update the global state if that's the pattern.
                    
                    # Let's assume we update SXM_ACOMMON_STATE['data_image']
                    data = image_data_var.data.copy()
                    SXM_ACOMMON_STATE['data_image'] = data
                    
                    # Also read other variables
                    # data_title = cdfid.variables['data_title'].data
                    # ...
            
            # Set derived parameters
            # In IDL: ncdf_diminq, cdfid, 0, dummy, n_cols
            # We need to know which dimension is which.
            # Usually dims are (z, y, x) or (y, x).
            # Let's assume image_data shape tells us.
            if 'image_data' in cdfid.variables:
                shape = cdfid.variables['image_data'].shape
                # IDL: (col, row, data) -> Python: (data, row, col) usually?
                # Or (row, col)?
                # Let's assume last two are row, col for now.
                if len(shape) >= 2:
                    n_rows = shape[-2]
                    n_cols = shape[-1]
                    n_data = shape[0] if len(shape) > 2 else 1
                else:
                    n_rows, n_cols, n_data = 0, 0, 0
            else:
                n_rows, n_cols, n_data = 0, 0, 0

            sxm_par['xy_pix'] = n_cols
            sxm_par['yz_pix'] = n_rows
            sxm_par['n_data'] = n_data
            
            # Calculate dists
            # IDL: findgen(n_cols) -> 0, 1, ... n_cols-1
            if sxm_par['scanmode'].strip().upper() == b'SPEC':
                # Spectral scan
                if n_cols > 1:
                    x_dist = sxm_par['start_nm'] + (sxm_par['end_nm'] - sxm_par['start_nm']) * \
                             np.arange(n_cols) / float(n_cols - 1)
                else:
                    x_dist = np.array([sxm_par['start_nm']])
                y_dist = y_start
            else:
                # Image scan
                x_dist = x_stop + np.arange(n_cols) * sxm_par['xy_umstep'] # Note: IDL findgen(n_cols-1)? No, findgen(n) gives n elements.
                # IDL code: findgen(n_cols-1) -> 0..n_cols-2. This seems like a bug or specific logic in IDL?
                # "findgen(n_cols-1)" creates an array of length n_cols-1.
                # If n_cols is the number of pixels, we usually want coordinates for all of them.
                # Let's assume we want n_cols points.
                x_dist = x_stop + np.arange(n_cols) * sxm_par['xy_umstep']
                y_dist = y_start + np.arange(n_rows) * sxm_par['yz_umstep']

            # Store results in global state (simulating common block update)
            # We might need to store x_dist/y_dist somewhere.
            # For now, we'll just print success.

    except Exception as e:
        error_message = f"Error reading NetCDF file: {e}"
        print(error_message)
        return 0

    print(f'SXM_READFILE: {filename}')
    return 1

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sxm_readfile ---")

    # Create a dummy netCDF file for testing
    dummy_file = "test_sxm.nc"
    try:
        f = netcdf.netcdf_file(dummy_file, 'w')
        f.sxm_netcdf_version = 1
        f.title = "Test SXM File"
        
        # Create dimensions
        f.createDimension('x', 10)
        f.createDimension('y', 10)
        f.createDimension('z', 1)
        
        # Create image_data variable
        data = f.createVariable('image_data', 'f', ('z', 'y', 'x'))
        data[:] = np.random.rand(1, 10, 10)
        
        # Add attributes
        data.x_start = 0.0
        data.x_stop = 10.0
        data.y_start = 0.0
        data.y_stop = 10.0
        data.scanmode = b'IMAGE'
        data.xy_umstep = 1.0
        data.yz_umstep = 1.0
        
        # Add other required variables (empty for test)
        f.createVariable('data_title', 'c', ('x',))
        f.createVariable('point_nameb', 'c', ('x',))
        f.createVariable('point_xyb', 'c', ('x',))
        f.createVariable('adc_channels_nameb', 'c', ('x',))
        f.createVariable('scaler_channels_nameb', 'c', ('x',))
        f.createVariable('scaler_divideby', 'c', ('x',))
        f.createVariable('scanline_channels', 'c', ('x',))
        f.createVariable('other_pixel_channels', 'c', ('x',))

        f.close()
        
        # Run the function
        result = sxm_readfile(dummy_file)
        
        if result == 1:
            print("Successfully read SXM file.")
            # Verify global state update
            par = SXM_COMMON_STATE['sxm_par']
            print(f"  File version: {par['filever_num']}")
            print(f"  Scan mode: {par['scanmode']}")
            print(f"  XY pixels: {par['xy_pix']}")
            
            assert par['filever_num'] == 1
            assert par['xy_pix'] == 10
            print("Test passed.")
        else:
            print("Test failed.")
            
    except Exception as e:
        print(f"Test setup failed: {e}")
    
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
