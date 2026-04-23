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

def read_iseels(file=None, nofilter=False, **kwargs):
    """
    Reads an Inner Shell Electron Energy Loss Spectra (ISEELS) file.
    The format is ASCII with a header line starting with 'E,'.
    """
    if not file:
        fltr = "*.dat"
        if nofilter:
            fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select ISEELS file",
            filetypes=[("DAT files", fltr), ("All files", "*.*")]
        )
    if not file:
        print('File name of zero length. Read aborted')
        return 0

    try:
        with open(file, 'r') as f:
            lines = f.readlines()

        # --- Find header and data ---
        header_info = None
        data_start_line = -1

        for i, line in enumerate(lines):
            if line.strip().upper().startswith('E,'):
                parts = line.strip().split(',')
                # E, npts, estart, estep
                if len(parts) >= 4:
                    header_info = {
                        'npts': int(parts[1]),
                        'estart': float(parts[2]),
                        'estep': float(parts[3])
                    }
                    data_start_line = i + 1
                    break
        
        if header_info is None:
            raise ValueError("ISEELS header line (starting with 'E,') not found.")

        # --- Read data points ---
        # Use numpy.loadtxt for efficiency on the remaining lines
        y = np.loadtxt(lines[data_start_line:])
        
        # Verify number of points
        if len(y) != header_info['npts']:
            print(f"Warning: Header specified {header_info['npts']} points, but {len(y)} were found.")
            # Adjust npts to match actual data found
            header_info['npts'] = len(y)

        # --- Create axes and structure ---
        x = header_info['estart'] + np.arange(header_info['npts']) * header_info['estep']
        
        fileshort = ax_name(file)[1]
        
        s = {
            't': '1d',
            'd': y,
            'x': x,
            'xl': 'Energy Loss (eV)',
            'dn': y.copy(),
            'dl': fileshort
        }
        
        print(f"{len(y)} point ISEELS file: {file}")
        return s

    except Exception as e:
        print(f"Error reading ISEELS file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_iseels ---")

    # Create a dummy ISEELS .dat file
    dummy_file = "test_iseels.dat"
    with open(dummy_file, "w") as f:
        f.write("Some initial comment lines\n")
        f.write("E,4,280.0,0.5\n") # npts=4, estart=280, estep=0.5
        f.write("100\n")
        f.write("150\n")
        f.write("120\n")
        f.write("80\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_iseels()

    if result:
        print("\nSuccessfully read ISEELS file.")
        print(f"  X-axis: {result['x']}")
        print(f"  Y-axis: {result['d']}")

        # Verification
        expected_x = np.array([280.0, 280.5, 281.0, 281.5])
        expected_y = np.array([100, 150, 120, 80])
        
        assert result['t'] == '1d'
        assert np.allclose(result['x'], expected_x)
        assert np.allclose(result['d'], expected_y)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
