import numpy as np
import os
from tkinter import filedialog

# Astropy is the standard library for reading FITS files in Python.
# It needs to be installed: pip install astropy
try:
    from astropy.io import fits
except ImportError:
    print("This script requires Astropy: 'pip install astropy'")
    fits = None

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

def read_txm_alba(file=None, nof=False, **kwargs):
    """
    Reads an ALBA TXM image file in FITS format (*.fits).
    """
    if fits is None:
        print("Astropy library not found. Cannot read .fits files.")
        return 0
        
    if not file:
        fltr = "*.fits"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select ALBA TXM FITS file",
            filetypes=[("FITS files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with fits.open(file) as hdul:
            # The primary HDU contains the image data and header
            primary_hdu = hdul[0]
            header = primary_hdu.header
            
            # Data is usually (ny, nx) in FITS
            data = primary_hdu.data.astype(np.float32)
            ny, nx = data.shape
            
            # Transpose to aXis convention (nx, ny)
            d = data.T
            
            # --- Extract metadata from header ---
            energy = header.get('ENERGY', 0.0)
            x_step = header.get('X_STEP', 1.0)
            y_step = header.get('Y_STEP', 1.0)
            
            # Other potential keywords can be added here
            # dwell = header.get('DWELL', 0.0)

        # --- Create Axes and Structure ---
        x_axis = np.arange(nx) * x_step
        y_axis = np.arange(ny) * y_step
        
        fileshort = ax_name(file)[1]
        xl = f"x (um)     E = {energy:.3f} eV"
        yl = 'y (um)'

        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d,
            'e': energy,
            'xl': xl,
            'yl': yl,
            'dl': fileshort
        }
        
        return s

    except Exception as e:
        print(f"Error reading FITS file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_txm_alba ---")

    # Create a dummy FITS file
    dummy_file = "test_alba.fits"
    nx, ny = 60, 50
    dummy_data = np.arange(nx * ny, dtype=np.float32).reshape(ny, nx)
    
    hdu = fits.PrimaryHDU(dummy_data)
    hdu.header['ENERGY'] = 715.5
    hdu.header['X_STEP'] = 0.05
    hdu.header['Y_STEP'] = 0.05
    hdu.writeto(dummy_file, overwrite=True)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_txm_alba()

    if result:
        print("\nSuccessfully read ALBA FITS file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']:.1f} eV")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (nx, ny)
        assert np.isclose(result['e'], 715.5)
        assert np.isclose(result['x'][1], 0.05)
        # Check if data was transposed correctly
        # Original data at (y=1, x=0) is nx. After transpose, it's at (x=0, y=1).
        assert result['d'][0, 1] == nx
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
