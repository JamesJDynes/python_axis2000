import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def sav_nsls(s=None, file=None):
    """
    Saves the current data set in NSLS STXM IV ASCII format (*.sm).

    This is a Python conversion of the IDL procedure SAV_NSLS.

    Args:
        s (dict, optional): An aXis data structure. If not provided,
                            the current buffer is used.
        file (str, optional): The path to the output file. If not provided,
                              a dialog is opened.
    """
    if not isinstance(s, dict) or 't' not in s:
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        try:
            s = AXIS_STATE.get('Data', [])[cur_buf]
        except (IndexError, TypeError):
            s = None
        
        if not isinstance(s, dict) or 't' not in s:
            print("Error: No valid data structure provided or in current buffer.")
            return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save NSLS STXM IV file",
            initialdir=defpath,
            defaultextension=".sm",
            filetypes=[("SM files", "*.sm"), ("All files", "*.*")]
        )
    
    if not file:
        axis_log("file name of zero length. Save aborted")
        return

    try:
        with open(file, 'w') as f:
            # --- Write Header ---
            f.write(f"image_title = {s.get('dl', 'Unknown')}\n")
            
            if s.get('t') == '2d':
                # --- 2D Image ---
                nx, ny = s['d'].shape
                f.write(f"n_cols = {nx}\n")
                f.write(f"n_rows = {ny}\n")
                f.write(f"start_ev = {s.get('e', 0.0)}\n")
                f.write("dwell_msec = 0.0\n") # Placeholder
                
                # Write axes data
                f.write("\ncolumn um\n")
                np.savetxt(f, s['x'], fmt='%f')
                
                f.write("\nrow um\n")
                np.savetxt(f, s['y'], fmt='%f')
                
                # Write image data (flattened column-major)
                f.write("\ncounts in kHz\n")
                np.savetxt(f, s['d'].flatten(order='F'), fmt='%f')

            elif s.get('t') == '1d':
                # --- 1D Spectrum ---
                n_pts = len(s['x'])
                f.write(f"n_cols = {n_pts}\n")
                f.write("n_rows = 1\n") # Key indicator for a spectrum
                f.write("start_ev = 0.0\n") # Not applicable for spectrum
                f.write("dwell_msec = 0.0\n") # Placeholder
                
                # Write X-axis (convert eV to nm for this format)
                x_nm = 1239.8 / s['x']
                f.write("\ncolumn um\n") # Label is um, but data is nm
                np.savetxt(f, x_nm, fmt='%f')
                
                # Write dummy Y-axis
                f.write("\nrow um\n")
                f.write("0.0\n")
                
                # Write intensity data
                f.write("\ncounts in kHz\n")
                np.savetxt(f, s['d'], fmt='%f')

        print(f"Data successfully saved to '{file}'")

    except Exception as e:
        print(f"Error writing file '{file}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sav_nsls ---")
    
    original_asksaveasfilename = filedialog.asksaveasfilename

    # --- Test 1: Save 2D Image ---
    print("\n1. Testing 2D Image Save...")
    dummy_s_2d = {
        't': '2d', 'dl': 'Test_Image', 'e': 285.0,
        'x': np.array([0.0, 0.1]),
        'y': np.array([0.0, 0.2, 0.4]),
        'd': np.array([[1, 2, 3], [4, 5, 6]]) # nx=2, ny=3
    }
    dummy_file_2d = "test_save_2d.sm"
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file_2d
    sav_nsls(dummy_s_2d)
    
    # Verification
    with open(dummy_file_2d, 'r') as f:
        content = f.read()
    assert "n_cols = 2" in content
    assert "n_rows = 3" in content
    # Check for flattened data: 1, 4, 2, 5, 3, 6
    assert "1.000000\n4.000000\n2.000000" in content
    print("  2D save test passed.")
    os.remove(dummy_file_2d)

    # --- Test 2: Save 1D Spectrum ---
    print("\n2. Testing 1D Spectrum Save...")
    dummy_s_1d = {
        't': '1d', 'dl': 'Test_Spectrum',
        'x': np.array([280.0, 285.0, 290.0]),
        'd': np.array([100, 200, 150])
    }
    dummy_file_1d = "test_save_1d.sm"
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file_1d
    sav_nsls(dummy_s_1d)
    
    # Verification
    with open(dummy_file_1d, 'r') as f:
        content = f.read()
    assert "n_cols = 3" in content
    assert "n_rows = 1" in content
    # Check for wavelength conversion: 1239.8 / 280.0 = 4.4278...
    assert "4.4278" in content
    assert "200.000000" in content
    print("  1D save test passed.")
    os.remove(dummy_file_1d)

    # Restore original function
    filedialog.asksaveasfilename = original_asksaveasfilename
    print("\nTest complete.")
