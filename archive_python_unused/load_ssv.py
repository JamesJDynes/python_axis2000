import numpy as np
import os
import re
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def ax_strmid(text, start_str, end_str):
    """Extracts a substring between two other strings."""
    try:
        start_idx = text.index(start_str) + len(start_str)
        end_idx = text.index(end_str, start_idx)
        return text[start_idx:end_idx].strip()
    except ValueError:
        return ""

def get_num(prompt, val, **kwargs):
    return simpledialog.askfloat("Input", prompt, initialvalue=val)

def get_text(prompt, val, **kwargs):
    return simpledialog.askstring("Input", prompt, initialvalue=val)

def load_ssv(file=None, nof=False, group=None, silent=False, 
             type=None, param=False, verbose=False, **kwargs):
    """
    Reads a Twinmic format image (*.ssv) and its associated parameter file.
    """
    
    if not file:
        fltr = "*.ssv"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Twinmic SSV file",
            filetypes=[("SSV files", fltr), ("All files", "*.*")]
        )
    if not file: return ''
    
    # --- Parse Filename ---
    t = ax_name(file)
    base_name = t[1]
    
    try:
        # yymmdd_hhmmss_(type).ssv
        parts = base_name.split('_')
        fileshort = f"{parts[0]}_{parts[1]}"
        ssv_type = parts[2] if len(parts) > 2 else "unknown"
    except IndexError:
        fileshort = base_name
        ssv_type = "unknown"
        
    filep = os.path.join(t[0], fileshort + '.prm')
    
    if verbose:
        print(f"fileshort = {fileshort}")
        print(f"parameter file = {filep}")
        print(f"type of image = {ssv_type}")
        
    # --- Read SSV Data File ---
    try:
        # SSV is space-separated values
        data = np.loadtxt(file)
        # IDL code reads line by line, suggesting a text format.
        # Then it reforms and rotates.
        # reform(dt,nx,ny) -> reshape
        # rotate(d,4) -> transpose
        # This implies the saved data is (ny, nx) and needs to be (nx, ny) for aXis.
        d = data.T
        ny, nx = data.shape
        
    except Exception as e:
        print(f"Error reading SSV data file {file}: {e}")
        return ''
        
    # --- Read Parameter File ---
    x_mid, y_mid, x_range, y_range, dwell = 0.0, 0.0, 0.0, 0.0, 0.0
    try:
        with open(filep, 'r') as f:
            all_text = f.read()
            
        x_mid = float(ax_strmid(all_text, 'X center of image (micron) =', 'Y'))
        y_mid = float(ax_strmid(all_text, 'Y center of image (micron) =', 'X'))
        x_range = float(ax_strmid(all_text, 'X scan range (micron) =', 'Y'))
        y_range = float(ax_strmid(all_text, 'Y scan range (micron) =', 'No'))
        dwell = float(ax_strmid(all_text, 'Dwell time (ms) =', 'Total'))
        
    except (IOError, ValueError) as e:
        print(f"Warning: Could not read or parse parameter file {filep}. Using defaults. Error: {e}")

    # --- Create Axes ---
    x_step = x_range / nx if nx > 0 else 1.0
    y_step = y_range / ny if ny > 0 else 1.0
    
    x = (x_mid - 0.5 * x_range) + np.arange(nx) * x_step
    y = (y_mid - 0.5 * y_range) + np.arange(ny) * y_step
    
    # --- Get Additional Parameters if Requested ---
    energy = 0.0
    dl = fileshort
    
    if param:
        energy = get_num(prompt='Photon energy (eV)', val=energy, group=group)
        dl = get_text(prompt='Header', val=dl, group=group)
        
    # --- Create aXis Structure ---
    if dwell > 1000:
        xl = f"x (um)     E = {energy:.3f} eV     dwell = {dwell/1000.0:.2f} sec"
    else:
        xl = f"x (um)     E = {energy:.3f} eV     dwell = {dwell:.2f} ms"
        
    yl = f"Twinmic image type: {ssv_type}"
    
    if not silent:
        log_msg = (f"{nx} x{ny} Twinmic image read from {fileshort}.   "
                   f"E ={energy:.2f} eV. Dwell ={dwell:.6g} ms.")
        axis_log(log_msg)
        
    s = {
        't': '2d', 'x': x, 'y': y, 'd': d, 'e': energy,
        'xl': xl, 'yl': yl, 'dl': dl
    }
    
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing load_ssv ---")
    
    # Create dummy files
    os.makedirs("test_ssv", exist_ok=True)
    
    ssv_file = os.path.join("test_ssv", "240101_120000_trans.ssv")
    prm_file = os.path.join("test_ssv", "240101_120000.prm")
    
    # Create SSV data (10x5 image)
    dummy_data = np.arange(50).reshape(5, 10)
    np.savetxt(ssv_file, dummy_data, fmt='%d')
    
    # Create PRM file
    with open(prm_file, "w") as f:
        f.write("X center of image (micron) = 100.0 Y\n")
        f.write("Y center of image (micron) = 200.0 X\n")
        f.write("X scan range (micron) = 20.0 Y\n")
        f.write("Y scan range (micron) = 10.0 No\n")
        f.write("Dwell time (ms) = 5.0 Total\n")
        
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: ssv_file
    
    # Run the function
    result = load_ssv(verbose=True)
    
    if result:
        print("\nSuccessfully loaded SSV file.")
        print(f"  Label: {result['dl']}")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  X-axis range: {result['x'][0]:.1f} to {result['x'][-1]:.1f}")
        
        # Verification
        assert result['d'].shape == (10, 5) # nx, ny
        assert np.isclose(result['x'][0], 90.0) # 100 - 20/2
        assert np.isclose(result['y'][0], 195.0) # 200 - 10/2
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    import shutil
    if os.path.exists("test_ssv"):
        shutil.rmtree("test_ssv")
        
    print("\nTest complete.")
