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

def read_als(file=None, nof=False, **kwargs):
    """
    Reads an image file in ALS ASCII format (*.img).
    """
    if not file:
        fltr = "*.img"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select ALS image file",
            filetypes=[("ALS IMG files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'r') as f:
            lines = f.readlines()

        # --- Parse Header ---
        header = {}
        data_start_line = 0
        for i, line in enumerate(lines):
            line = line.strip()
            if line == "end":
                data_start_line = i + 1
                break
            if ':' in line:
                key, value = line.split(':', 1)
                header[key.strip()] = value.strip()

        if data_start_line == 0:
            raise ValueError("Header 'end' marker not found.")

        # --- Extract metadata from header ---
        nx = int(header.get('x-pixels', 0))
        ny = int(header.get('y-pixels', 0))
        x_start = float(header.get('x-start', 0.0))
        x_step = float(header.get('x-step', 1.0))
        y_start = float(header.get('y-start', 0.0))
        y_step = float(header.get('y-step', 1.0))
        energy = float(header.get('energy', 0.0))
        dwell = float(header.get('dwell', 0.0))
        dl = header.get('title', os.path.basename(file))
        xl = header.get('x-label', 'x-microns')
        yl = header.get('y-label', 'y-microns')

        # --- Read and Reshape Data ---
        data_str = "".join(lines[data_start_line:])
        pixel_values = np.fromstring(data_str, dtype=int, sep=' ')
        
        # The data is written column by column in IDL.
        # We need to reshape and transpose to get the correct orientation.
        if len(pixel_values) >= nx * ny:
            d = pixel_values[:nx*ny].reshape(ny, nx).T
        else:
            raise ValueError("File does not contain enough data for the specified dimensions.")

        # --- Create Axes ---
        x_axis = x_start + np.arange(nx) * x_step
        y_axis = y_start + np.arange(ny) * y_step

        # --- Create aXis Structure ---
        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d.astype(float),
            'e': energy,
            'xl': xl,
            'yl': yl,
            'dl': dl
        }
        
        return s

    except Exception as e:
        print(f"Error reading ALS file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_als ---")

    # Create a dummy .img file
    dummy_file = "test.img"
    with open(dummy_file, "w") as f:
        f.write("title: Test Image\n")
        f.write("x-pixels: 3\n")
        f.write("y-pixels: 2\n")
        f.write("x-start: 10.0\n")
        f.write("x-step: 1.0\n")
        f.write("y-start: 20.0\n")
        f.write("y-step: 2.0\n")
        f.write("energy: 500.0\n")
        f.write("dwell: 10.0\n")
        f.write("x-label: X (um)\n")
        f.write("y-label: Y (um)\n")
        f.write("end\n")
        # Data: 3x2 image, written column by column
        # 1 4
        # 2 5
        # 3 6
        f.write("1 2 3 4 5 6\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_als()

    if result:
        print("\nSuccessfully read ALS file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  X-axis: {result['x']}")
        print(f"  Data at (0,0): {result['d'][0,0]}")

        # Verification
        assert result['d'].shape == (3, 2)
        assert np.isclose(result['x'][1], 11.0)
        assert np.isclose(result['y'][1], 22.0)
        assert result['d'][0, 0] == 1
        assert result['d'][2, 1] == 6
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
