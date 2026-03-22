import numpy as np
import os
import struct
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

def read_bsp(file=None, nof=False, **kwargs):
    """
    Reads a BNL binary spectrum file (*.bsp).
    """
    if not file:
        fltr = "*.bsp"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select BNL Binary Spectrum file",
            filetypes=[("BSP files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The IDL header is defined as:
            # {npts:0L, nlab:0L, nxl:0L, nyl:0L, $
            #  x_start:0.0, x_step:0.0, y_start:0.0, y_step:0.0}
            # This translates to: 4 longs, 4 floats, followed by strings.
            
            header_fmt = '<4i4f' # 4 integers, 4 floats (little-endian)
            header_size = struct.calcsize(header_fmt)
            header_bytes = f.read(header_size)
            
            (npts, nlab, nxl, nyl,
             x_start, x_step, y_start, y_step) = struct.unpack(header_fmt, header_bytes)

            # Read string labels
            dl = f.read(nlab).decode('ascii').strip('\x00')
            xl = f.read(nxl).decode('ascii').strip('\x00')
            yl = f.read(nyl).decode('ascii').strip('\x00')

            # --- Read Data ---
            data_fmt = f'<{npts}f' # npts floats
            data_size = struct.calcsize(data_fmt)
            d = struct.unpack(data_fmt, f.read(data_size))
            d = np.array(d)

        # --- Create Axes and Structure ---
        x_axis = x_start + np.arange(npts) * x_step

        s = {
            't': '1d',
            'x': x_axis,
            'd': d,
            'dn': d.copy(),
            'xl': xl,
            'yl': yl,
            'dl': dl
        }
        
        return s

    except Exception as e:
        print(f"Error reading BSP file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_bsp ---")

    # Create a dummy .bsp file
    dummy_file = "test.bsp"
    with open(dummy_file, "wb") as f:
        # Header: 4 ints, 4 floats
        npts, nlab, nxl, nyl = 10, 12, 8, 8
        x_start, x_step, y_start, y_step = 280.0, 0.1, 0.0, 0.0
        f.write(struct.pack('<4i4f', npts, nlab, nxl, nyl,
                                   x_start, x_step, y_start, y_step))
        
        # Strings (padded with null bytes)
        f.write(b'Test Spec'.ljust(nlab, b'\x00'))
        f.write(b'E (eV)'.ljust(nxl, b'\x00'))
        f.write(b'Counts'.ljust(nyl, b'\x00'))
        
        # Data (10 points, float type)
        data = np.linspace(100, 200, 10, dtype=np.float32)
        f.write(data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_bsp()

    if result:
        print("\nSuccessfully read BSP file.")
        print(f"  Data points: {len(result['d'])}")
        print(f"  Label: {result['dl']}")
        print(f"  X-axis start: {result['x'][0]}")

        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 10
        assert result['dl'] == 'Test Spec'
        assert np.isclose(result['x'][0], 280.0)
        assert np.isclose(result['d'][0], 100.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
