import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    AXIS_STATE = {}
    BSIF_STATE = {'sd': {}}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_sm(file, **kwargs):
    """
    Placeholder for the low-level SM file reader.
    This function needs to be implemented based on the actual .sm file format.
    It should return sm_par (dict), khz (data), col_um (x-axis), row_um (y-axis).
    """
    print(f"Reading SM file (placeholder): {file}")
    # Simulate reading a 2D image
    sm_par = {
        'col_pixel_um': 0.1, 'row_pixel_um': 0.1,
        'start_ev': 285.5, 'dwell_msec': 2.0
    }
    n_cols, n_rows = 100, 80
    khz = np.random.rand(n_cols, n_rows) * 1000
    col_um = np.arange(n_cols) * sm_par['col_pixel_um']
    row_um = np.arange(n_rows) * sm_par['row_pixel_um']
    image_title = os.path.basename(file)
    
    # To simulate a spectrum, row_um would have only one element
    # if 'spectrum' in file:
    #     row_um = np.array([0.0])
    #     khz = np.random.rand(n_cols) * 1000
    
    return sm_par, khz, col_um, row_um, image_title, n_cols, n_rows

def read_stxm4(file=None, silent=False, **kwargs):
    """
    Reads a STXM IV image or spectrum file (*.sm) and converts it to an
    aXis data structure.
    """
    if not file:
        file = filedialog.askopenfilename(
            title="Select STXM IV file",
            filetypes=[("SM files", "*.sm"), ("All files", "*.*")]
        )
    if not file:
        return None

    # --- Read the .sm file using the low-level reader ---
    try:
        sm_par, khz, col_um, row_um, image_title, n_cols, n_rows = read_sm(file)
    except Exception as e:
        print(f"Failed to read SM file '{file}': {e}")
        return None

    # --- Generate aXis structure ---
    dl = ax_name(image_title)[1]

    if len(row_um) > 1:
        # --- 2D Image ---
        energy = sm_par.get('start_ev', 0.0)
        dwell = sm_par.get('dwell_msec', 0.0)
        
        xl = f"x (um)     E = {energy:.3f} eV     dwell = {dwell:.2f} ms"
        s = {
            't': '2d', 'x': col_um, 'y': row_um, 'e': energy,
            'd': khz, 'xl': xl, 'yl': 'y (um)', 'dl': dl
        }

        # Update BSIF common block state
        sd = BSIF_STATE.get('sd', {})
        sd['wavelength'] = 12398.0 / energy if energy != 0 else 0
        sd['dwell_time'] = dwell
        sd['x_start'], sd['x_stop'] = col_um[0], col_um[-1]
        sd['y_start'], sd['y_stop'] = row_um[0], row_um[-1]
        BSIF_STATE['sd'] = sd
        
        if not silent:
            print(f"{file} read as NSLS X1A STXM IV image. {n_cols} x {n_rows} pixels; "
                  f"Energy = {energy} eV; dwell = {dwell} msec")
    else:
        # --- 1D Spectrum ---
        # For spectra, col_um is wavelength in nm, needs conversion to eV
        x = 1239.8 / col_um if np.all(col_um > 0) else col_um
        dwell = sm_par.get('dwell_msec', 0.0)
        
        xl = f"E (eV).   dwell = {dwell:.2f} ms"
        s = {
            't': '1d', 'x': x, 'd': khz, 'xl': xl,
            'dn': khz.copy(), 'yl': 'counts per sec (kHz)', 'dl': dl
        }
        
        if not silent:
            print(f"{file} read as NSLS X1A STXM IV spectrum.")
            
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_stxm4 ---")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "dummy_image.sm"

    # Run the function for an image
    print("\n1. Testing image read...")
    result_img = read_stxm4()
    if result_img:
        assert result_img['t'] == '2d'
        assert result_img['d'].shape == (100, 80)
        assert 'E = 285.500 eV' in result_img['xl']
        print("  Image test passed.")

    # --- To test the spectrum case, we would need to modify the read_sm mock ---
    def read_sm_spectrum(file, **kwargs):
        print(f"Reading SM file (spectrum placeholder): {file}")
        sm_par = {'dwell_msec': 5.0}
        n_pts = 200
        # Wavelength in nm for spectra
        col_um = np.linspace(4.0, 4.5, n_pts) # ~310 to 275 eV
        row_um = np.array([0.0]) # Single row indicates a spectrum
        khz = np.random.rand(n_pts) * 500
        image_title = os.path.basename(file)
        return sm_par, khz, col_um, row_um, image_title, n_pts, 1

    # Temporarily replace the mock function
    original_read_sm = read_sm
    read_sm = read_sm_spectrum
    
    print("\n2. Testing spectrum read...")
    filedialog.askopenfilename = lambda **kwargs: "dummy_spectrum.sm"
    result_spec = read_stxm4()
    if result_spec:
        assert result_spec['t'] == '1d'
        assert len(result_spec['d']) == 200
        assert np.isclose(result_spec['x'][0], 1239.8 / 4.0)
        print("  Spectrum test passed.")
        
    # Restore original mock
    read_sm = original_read_sm

    print("\nTest complete.")
