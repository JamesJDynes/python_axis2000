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

def read_p3b_spectrum(file=None, nof=False, **kwargs):
    """
    Reads a PolLux STXM binary spectrum file (*.p3b).
    """
    if not file:
        fltr = "*.p3b"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select PolLux Spectrum file",
            filetypes=[("P3B files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The IDL header is defined as:
            # {npts:0L, nlab:0L, nxl:0L, nyl:0L, x_start:0.0, x_step:0.0}
            # This translates to: 4 longs, 2 floats, followed by strings.
            
            header_fmt = '<4i2f' # 4 integers, 2 floats (little-endian)
            header_size = struct.calcsize(header_fmt)
            header_bytes = f.read(header_size)
            
            (npts, nlab, nxl, nyl) = struct.unpack('<4i', header_bytes[:16])
            (x_start, x_step) = struct.unpack('<2f', header_bytes[16:])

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
        print(f"Error reading P3B spectrum file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_p3b_spectrum ---")

    # Create a dummy .p3b file
    dummy_file = "test_spec.p3b"
    with open(dummy_file, "wb") as f:
        # Header: 4 ints, 2 floats
        npts, nlab, nxl, nyl = 10, 15, 8, 8
        x_start, x_step = 280.0, 0.1
        
        header_part1 = struct.pack('<4i', npts, nlab, nxl, nyl)
        header_part2 = struct.pack('<2f', x_start, x_step)
        f.write(header_part1)
        f.write(header_part2)
        
        # Strings (padded with null bytes)
        f.write(b'Test Spectrum'.ljust(nlab, b'\x00'))
        f.write(b'E (eV)'.ljust(nxl, b'\x00'))
        f.write(b'Intensity'.ljust(nyl, b'\x00'))
        
        # Data (10 points, float type)
        data = np.linspace(50, 150, 10, dtype=np.float32)
        f.write(data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_p3b_spectrum()

    if result:
        print("\nSuccessfully read P3B spectrum file.")
        print(f"  Data points: {len(result['d'])}")
        print(f"  Label: {result['dl']}")
        print(f"  X-axis start: {result['x'][0]}")

        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 10
        assert result['dl'] == 'Test Spectrum'
        assert np.isclose(result['x'][0], 280.0)
        assert np.isclose(result['d'][0], 50.0)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
