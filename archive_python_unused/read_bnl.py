import numpy as np
import os
from scipy.io import netcdf_file
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_bnl(file=None, list_file=None, **kwargs):
    """
    Reads a BNL/NSLS NetCDF format file (*.nc).
    """
    if not file:
        file = filedialog.askopenfilename(
            title="Select BNL NetCDF file",
            filetypes=[("NetCDF files", "*.nc"), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with netcdf_file(file, 'r') as nc:
            # --- Read global attributes and metadata ---
            scan_type = getattr(nc, 'scan_type', b'').decode('utf-8')
            
            # The IDL code populates a 'sd' structure from 'scan_data'.
            # We'll read the 'scan_data' variable and store it.
            if 'scan_data' in nc.variables:
                # This might be a structured array, which is fine.
                sd_data = nc.variables['scan_data'][:]
                # For simplicity, we'll just store the raw data. A full conversion
                # would map this to a dictionary.
                AXIS_STATE['sd'] = sd_data

            # --- Read data based on scan type ---
            if 'Image' in scan_type or 'Line Scan' in scan_type:
                # --- 2D Data ---
                image_data = nc.variables['image_data'][:]
                x_pos = nc.variables['x_position'][:]
                y_pos = nc.variables['y_position'][:]
                
                # IDL code uses reform(image_data(0,*,*)) and rotate(...,4)
                # This implies data is (1, ny, nx) and needs to be (nx, ny)
                # Squeeze removes the first dimension, .T transposes.
                d = np.squeeze(image_data).T
                
                s = {
                    't': '2d',
                    'x': x_pos,
                    'y': y_pos,
                    'd': d.astype(float),
                    'e': getattr(nc, 'energy', 0.0),
                    'xl': getattr(nc, 'x_label', b'').decode('utf-8'),
                    'yl': getattr(nc, 'y_label', b'').decode('utf-8'),
                    'dl': getattr(nc, 'comment', b'').decode('utf-8') or os.path.basename(file)
                }

            elif 'Point Scan' in scan_type or 'Spectrum' in scan_type:
                # --- 1D Data ---
                image_data = nc.variables['image_data'][:]
                x_pos = nc.variables['x_position'][:] # Energy axis for spectra
                
                # IDL code uses image_data(0,0,*), implying shape (1,1,n)
                d = np.squeeze(image_data)
                
                s = {
                    't': '1d',
                    'x': x_pos,
                    'd': d.astype(float),
                    'dn': d.astype(float).copy(),
                    'xl': getattr(nc, 'x_label', b'Energy (eV)').decode('utf-8'),
                    'dl': getattr(nc, 'comment', b'').decode('utf-8') or os.path.basename(file)
                }
            else:
                raise ValueError(f"Unsupported scan type: {scan_type}")

        return s

    except Exception as e:
        print(f"Error reading NetCDF file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_bnl ---")

    # Create a dummy NetCDF file
    dummy_file = "test.nc"
    with netcdf_file(dummy_file, 'w') as nc:
        # Global attributes
        nc.scan_type = 'Image'
        nc.comment = 'Test BNL Image'
        nc.x_label = 'X (um)'
        nc.y_label = 'Y (um)'
        
        # Dimensions
        nc.createDimension('nx', 50)
        nc.createDimension('ny', 25)
        nc.createDimension('nz', 1) # For image plane
        
        # Variables
        x_var = nc.createVariable('x_position', 'f4', ('nx',))
        x_var[:] = np.linspace(0, 10, 50)
        
        y_var = nc.createVariable('y_position', 'f4', ('ny',))
        y_var[:] = np.linspace(0, 5, 25)
        
        # Image data with shape (1, ny, nx)
        img_var = nc.createVariable('image_data', 'i2', ('nz', 'ny', 'nx'))
        dummy_data = np.arange(25 * 50).reshape(1, 25, 50)
        img_var[:] = dummy_data

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_bnl()

    if result:
        print("\nSuccessfully read BNL NetCDF file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Label: {result['dl']}")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (50, 25) # nx, ny
        assert result['dl'] == 'Test BNL Image'
        # Check if transpose was correct
        # The value at (x=49, y=24) should be the last value in the original array
        assert result['d'][49, 24] == (25 * 50) - 1
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
