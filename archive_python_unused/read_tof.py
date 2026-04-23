import numpy as np
import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def read_tof(file=None, nof=False, xcol=None, ycol=None, skip=None, **kwargs):
    """
    Reads a generic multi-column ASCII file and extracts X and Y data for
    a Time-of-Flight (TOF) mass spectrum.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select TOF data file",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    # --- Get Parameters from User if not provided ---
    if skip is None:
        skip = get_num(prompt='Number of header lines to skip', val=0)
    if xcol is None:
        xcol = get_num(prompt='Column # for X-axis (Mass, 1-based)', val=1)
    if ycol is None:
        ycol = get_num(prompt='Column # for Y-axis (Intensity, 1-based)', val=2)

    if any(p is None for p in [skip, xcol, ycol]):
        print("Cancelled.")
        return 0

    # --- Read Data using numpy.loadtxt ---
    try:
        # usecols takes 0-based indices
        data = np.loadtxt(
            file,
            skiprows=skip,
            usecols=(xcol - 1, ycol - 1),
            transpose=True
        )
        
        x_axis = data[0]
        y_axis = data[1]

    except Exception as e:
        print(f"Error reading ASCII file {file}: {e}")
        return 0

    # --- Create aXis Structure ---
    s = {
        't': '1d',
        'x': x_axis,
        'd': y_axis,
        'dn': y_axis.copy(),
        'xl': 'Mass (amu)',
        'yl': 'Intensity',
        'dl': f"TOF Spectrum: {os.path.basename(file)}"
    }

    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_tof ---")

    # Create a dummy text file
    dummy_file = "test_tof.txt"
    with open(dummy_file, "w") as f:
        f.write("# TOF Data File\n")
        f.write("# Mass, Intensity, Other\n")
        f.write("12.0, 1000, 0.1\n")
        f.write("13.0, 500, 0.2\n")
        f.write("14.0, 800, 0.3\n")

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Simulate user entering parameters: skip=2, xcol=1, ycol=2
    user_inputs = iter([2, 1, 2])
    simpledialog.askinteger = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    result = read_tof()

    if result:
        print("\nSuccessfully read TOF file.")
        print(f"  X-axis data: {result['x']}")
        print(f"  Y-axis data: {result['d']}")

        # Verification
        expected_x = np.array([12.0, 13.0, 14.0])
        expected_y = np.array([1000, 500, 800])
        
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
