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

def read_axm(file=None, nof=False, **kwargs):
    """
    Reads an aXis2000 binary map file (*.axm).
    """
    if not file:
        fltr = "*.axm"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select aXis Map file",
            filetypes=[("AXM files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The IDL code reads a series of specific types. We'll replicate this
            # using Python's struct module. Assumes standard sizes and endianness.
            # '<' means little-endian.
            
            # nx, ny, type, nlab, nxl, nyl
            header_part1_fmt = '<6i'
            header_part1_size = struct.calcsize(header_part1_fmt)
            nx, ny, data_type, nlab, nxl, nyl = struct.unpack(header_part1_fmt, f.read(header_part1_size))

            # x_start, x_step, y_start, y_step
            header_part2_fmt = '<4f'
            header_part2_size = struct.calcsize(header_part2_fmt)
            x_start, x_step, y_start, y_step = struct.unpack(header_part2_fmt, f.read(header_part2_size))

            # Read string labels
            dl = f.read(nlab).decode('ascii').strip('\x00')
            xl = f.read(nxl).decode('ascii').strip('\x00')
            yl = f.read(nyl).decode('ascii').strip('\x00')

            # --- Read Data ---
            num_pixels = nx * ny
            
            # Determine data type format string for struct
            # IDL types: 1=byte, 2=int, 3=long, 4=float, 5=double
            if data_type == 1: # byte
                data_fmt = f'<{num_pixels}B'
            elif data_type == 2: # int (16-bit)
                data_fmt = f'<{num_pixels}h'
            elif data_type == 3: # long (32-bit)
                data_fmt = f'<{num_pixels}i'
            elif data_type == 4: # float (32-bit)
                data_fmt = f'<{num_pixels}f'
            elif data_type == 5: # double (64-bit)
                data_fmt = f'<{num_pixels}d'
            else:
                raise ValueError(f"Unsupported data type: {data_type}")

            data_size = struct.calcsize(data_fmt)
            pixel_values = struct.unpack(data_fmt, f.read(data_size))
            
            # Reshape and transpose
            # Data is written column-by-column in IDL.
            d = np.array(pixel_values).reshape(ny, nx).T

        # --- Create Axes and Structure ---
        x_axis = x_start + np.arange(nx) * x_step
        y_axis = y_start + np.arange(ny) * y_step

        s = {
            't': '2d',
            'x': x_axis,
            'y': y_axis,
            'd': d.astype(float),
            'xl': xl,
            'yl': yl,
            'dl': dl
        }
        
        return s

    except Exception as e:
        print(f"Error reading AXM file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_axm ---")

    # Create a dummy .axm file
    dummy_file = "test.axm"
    with open(dummy_file, "wb") as f:
        # Header Part 1: nx, ny, type, nlab, nxl, nyl
        nx, ny, dtype, nlab, nxl, nyl = 3, 2, 4, 10, 5, 5
        f.write(struct.pack('<6i', nx, ny, dtype, nlab, nxl, nyl))
        
        # Header Part 2: x_start, x_step, y_start, y_step
        x_start, x_step, y_start, y_step = 10.0, 1.0, 20.0, 2.0
        f.write(struct.pack('<4f', x_start, x_step, y_start, y_step))
        
        # Strings (padded with null bytes)
        f.write(b'Test'.ljust(nlab, b'\x00'))
        f.write(b'X'.ljust(nxl, b'\x00'))
        f.write(b'Y'.ljust(nyl, b'\x00'))
        
        # Data (3x2 image, float type)
        data = np.array([1.1, 2.2, 3.3, 4.4, 5.5, 6.6], dtype=np.float32)
        f.write(data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_axm()

    if result:
        print("\nSuccessfully read AXM file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  X-axis: {result['x']}")
        print(f"  Data at (0,1): {result['d'][0,1]}")

        # Verification
        assert result['d'].shape == (3, 2)
        assert result['dl'] == 'Test'
        assert np.isclose(result['x'][1], 11.0)
        # Data is read column-wise: 1.1, 2.2, 3.3 are first col. 4.4 is d[0,1]
        assert np.isclose(result['d'][0, 1], 4.4)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
