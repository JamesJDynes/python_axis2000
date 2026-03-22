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

def read_uview(file=None, nof=False, **kwargs):
    """
    Reads a Universal Viewer binary stack file (*.uview).
    """
    if not file:
        fltr = "*.uview"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Universal Viewer Stack file",
            filetypes=[("UVIEW files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The IDL header is defined as:
            # {nx:0L, ny:0L, n_images:0L, nlab:0L, nxl:0L, nyl:0L, nzl:0L, $
            #  x_start:0.0, x_step:0.0, y_start:0.0, y_step:0.0, $
            #  z_start:0.0, z_step:0.0}
            # This translates to: 7 longs, 6 floats, followed by strings.
            
            header_fmt = '<7i6f' # 7 integers, 6 floats (little-endian)
            header_size = struct.calcsize(header_fmt)
            header_bytes = f.read(header_size)
            
            (nx, ny, n_images, nlab, nxl, nyl, nzl,
             x_start, x_step, y_start, y_step,
             z_start, z_step) = struct.unpack(header_fmt, header_bytes)

            # Read string labels
            dl = f.read(nlab).decode('ascii').strip('\x00')
            xl = f.read(nxl).decode('ascii').strip('\x00')
            yl = f.read(nyl).decode('ascii').strip('\x00')
            zl = f.read(nzl).decode('ascii').strip('\x00')

            # --- Read Data ---
            num_pixels = nx * ny * n_images
            
            # Data is stored as floats
            data_fmt = f'<{num_pixels}f'
            data_size = struct.calcsize(data_fmt)
            pixel_values = struct.unpack(data_fmt, f.read(data_size))
            
            # Reshape and transpose
            # IDL reshapes to (nx, ny, n_images) from a 1D array.
            # The file is likely written z,y,x.
            # So we reshape to (n_images, ny, nx) then transpose.
            d = np.array(pixel_values).reshape(n_images, ny, nx)
            d_transposed = d.transpose(2, 1, 0) # -> (nx, ny, n_images)

        # --- Create Axes and Structure ---
        x_axis = x_start + np.arange(nx) * x_step
        y_axis = y_start + np.arange(ny) * y_step
        z_axis = z_start + np.arange(n_images) * z_step

        s = {
            't': '3d',
            'x': x_axis,
            'y': y_axis,
            'z': z_axis,
            'd': d_transposed,
            'xl': xl,
            'yl': yl,
            'zl': zl,
            'dl': dl
        }
        
        return s

    except Exception as e:
        print(f"Error reading UVIEW file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_uview ---")

    # Create a dummy .uview file
    dummy_file = "test.uview"
    with open(dummy_file, "wb") as f:
        # Header: 7 ints, 6 floats
        nx, ny, n_images = 3, 2, 4
        nlab, nxl, nyl, nzl = 12, 5, 5, 5
        x_start, x_step = 10.0, 1.0
        y_start, y_step = 20.0, 2.0
        z_start, z_step = 280.0, 0.5
        
        f.write(struct.pack('<7i6f', nx, ny, n_images, nlab, nxl, nyl, nzl,
                                   x_start, x_step, y_start, y_step,
                                   z_start, z_step))
        
        # Strings (padded with null bytes)
        f.write(b'Test UView'.ljust(nlab, b'\x00'))
        f.write(b'X'.ljust(nxl, b'\x00'))
        f.write(b'Y'.ljust(nyl, b'\x00'))
        f.write(b'E'.ljust(nzl, b'\x00'))
        
        # Data (3x2x4 stack, float type)
        data = np.arange(nx * ny * n_images, dtype=np.float32)
        f.write(data.tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_uview()

    if result:
        print("\nSuccessfully read UVIEW file.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Z-axis start: {result['z'][0]}")

        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (3, 2, 4)
        assert result['dl'] == 'Test UView'
        assert np.isclose(result['z'][0], 280.0)
        # Check if data was reshaped and transposed correctly
        # Original data is a flat arange. Reshaped to (4,2,3). Transposed to (3,2,4).
        # The last value (23) should be at d[2,1,3]
        assert result['d'][2, 1, 3] == 23
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
