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

def read_bessy_txm(file=None, nof=False, **kwargs):
    """
    Reads an image file in BESSY TXM binary format.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select BESSY TXM file",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The IDL header is defined as:
            # {nx:0L, ny:0L, type:0L, nlab:0L, nxl:0L, nyl:0L, $
            #  x_start:0.0, x_step:0.0, y_start:0.0, y_step:0.0, $
            #  energy:0.0, dwell:0.0}
            # This translates to: 6 longs, 6 floats, followed by strings.
            
            header_fmt = '<6i6f' # 6 integers, 6 floats (little-endian)
            header_size = struct.calcsize(header_fmt)
            header_bytes = f.read(header_size)
            
            (nx, ny, data_type, nlab, nxl, nyl,
             x_start, x_step, y_start, y_step,
             energy, dwell) = struct.unpack(header_fmt, header_bytes)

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
            'e': energy,
            'xl': xl,
            'yl': yl,
            'dl': dl
        }
        
        return s

    except Exception as e:
        print(f"Error reading BESSY TXM file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_bessy_txm ---")

    # Create a dummy binary file
    dummy_file = "test_txm.bin"
    with open(dummy_file, "wb") as f:
        # Header: 6 ints, 6 floats
        nx, ny, dtype, nlab, nxl, nyl = 3, 2, 4, 10, 5, 5
        x_start, x_step, y_start, y_step = 10.0, 1.0, 20.0, 2.0
        energy, dwell = 500.0, 10.0
        f.write(struct.pack('<6i6f', nx, ny, dtype, nlab, nxl, nyl,
                                   x_start, x_step, y_start, y_step,
                                   energy, dwell))
        
        # Strings (padded with null bytes)
        f.write(b'Test TXM'.ljust(nlab, b'\x00'))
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
    result = read_bessy_txm()

    if result:
        print("\nSuccessfully read BESSY TXM file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Energy: {result['e']}")
        print(f"  Data at (0,1): {result['d'][0,1]}")

        # Verification
        assert result['d'].shape == (3, 2)
        assert result['dl'] == 'Test TXM'
        assert np.isclose(result['e'], 500.0)
        # Data is read column-wise: 1.1, 2.2, 3.3 are first col. 4.4 is d[0,1]
        assert np.isclose(result['d'][0, 1], 4.4)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
