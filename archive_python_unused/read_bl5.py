import numpy as np
import os
from tkinter import filedialog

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

def read_bl5(file=None, nof=False, **kwargs):
    """
    Reads data from the old BNL U4B format (.hdr and .dat files).
    """
    if not file:
        fltr = "*.hdr"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select BNL U4B Header file",
            filetypes=[("Header files", fltr)]
        )
    if not file:
        return 0

    # --- Parse Header File ---
    header = {}
    try:
        with open(file, 'r') as f:
            for line in f:
                if ':' in line:
                    key, value = line.split(':', 1)
                    header[key.strip()] = value.strip()
    except Exception as e:
        print(f"Error reading header file {file}: {e}")
        return 0

    # --- Extract Metadata ---
    scan_type = header.get('scan type', 'Unknown')
    nx = int(header.get('nx', 0))
    ny = int(header.get('ny', 0))
    x_start = float(header.get('x_start', 0.0))
    x_step = float(header.get('x_step', 1.0))
    y_start = float(header.get('y_start', 0.0))
    y_step = float(header.get('y_step', 1.0))
    energy = float(header.get('energy', 0.0))
    dwell = float(header.get('dwell', 0.0))
    dl = header.get('comment', os.path.basename(file))
    xl = header.get('xlabel', 'X')
    yl = header.get('ylabel', 'Y')

    # --- Read Data File ---
    t = ax_name(file)
    dat_file = os.path.join(t[0], t[1] + '.dat')
    try:
        data = np.loadtxt(dat_file)
    except Exception as e:
        print(f"Error reading data file {dat_file}: {e}")
        return 0

    # --- Create aXis Structure based on Scan Type ---
    if 'Image' in scan_type:
        # Reshape and transpose for aXis convention
        d = data.reshape(ny, nx).T
        x_axis = x_start + np.arange(nx) * x_step
        y_axis = y_start + np.arange(ny) * y_step
        
        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d,
            'e': energy,
            'xl': xl,
            'yl': yl,
            'dl': dl
        }
    elif 'Spectrum' in scan_type:
        # For spectra, data is typically 1D
        # Assuming the first column is the signal
        d = data[:, 0] if data.ndim > 1 else data
        x_axis = x_start + np.arange(len(d)) * x_step
        
        s = {
            't': '1d',
            'x': x_axis,
            'd': d,
            'dn': d.copy(),
            'xl': xl,
            'dl': dl
        }
    else:
        print(f"Unknown scan type: {scan_type}")
        return 0
        
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_bl5 ---")

    # Create dummy files for an Image scan
    hdr_file = "test.hdr"
    dat_file = "test.dat"
    
    with open(hdr_file, "w") as f:
        f.write("scan type: Image\n")
        f.write("nx: 3\n")
        f.write("ny: 2\n")
        f.write("x_start: 10.0\n")
        f.write("x_step: 1.0\n")
        f.write("y_start: 20.0\n")
        f.write("y_step: 2.0\n")
        f.write("comment: Test Image\n")

    # Data for a 3x2 image, written row by row
    np.savetxt(dat_file, np.arange(6).reshape(2, 3))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: hdr_file

    # Run the function
    result = read_bl5()

    if result:
        print("\nSuccessfully read BNL U4B file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Data at (0,1): {result['d'][0,1]}")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (3, 2)
        assert result['dl'] == 'Test Image'
        # Data is read row-wise, reshaped to (ny,nx), then transposed to (nx,ny)
        # Original: [[0,1,2],[3,4,5]] -> Reshaped(2,3) -> Transposed(3,2)
        # Final: [[0,3],[1,4],[2,5]]
        assert result['d'][0, 1] == 3
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(hdr_file): os.remove(hdr_file)
    if os.path.exists(dat_file): os.remove(dat_file)

    print("\nTest complete.")
