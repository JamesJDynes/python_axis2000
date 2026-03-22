import numpy as np
import os
import struct
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_string_big(file_obj, slen):
    """
    Reads a fixed-length, null-padded string from a binary file object.
    """
    if slen == 0:
        return ""
    byte_data = file_obj.read(slen)
    return byte_data.decode('ascii', errors='ignore').strip('\x00')

def stack2_rb(file=None, **kwargs):
    """
    Reads a binary stack file written by STACK_WB (*.ncb) and returns
    an AXIS 3D data structure.
    """
    if not file:
        fltr = "*.NCB"
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.askopenfilename(
            title="Select Binary Stack file",
            initialdir=defpath,
            filetypes=[("NCB files", fltr), ("All files", "*.*")]
        )
    if not file:
        return ''

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # Read dimensions: nx, ny, nz
            nx, ny, nz = struct.unpack('<3i', f.read(12))
            
            # Read label lengths: nlab, nxl, nyl, nzl
            nlab, nxl, nyl, nzl = struct.unpack('<4i', f.read(16))
            
            # Read and discard old axis params (6 floats)
            f.read(24)

            # --- Read Labels ---
            dl = read_string_big(f, nlab)
            xl = read_string_big(f, nxl)
            yl = read_string_big(f, nyl)
            zl = read_string_big(f, nzl)

            # --- Read Data ---
            # Use numpy.fromfile for efficient binary data reading
            count_d = nx * ny * nz
            d_flat = np.fromfile(f, dtype=np.float32, count=count_d)
            # IDL is column-major, so we reshape with order='F'
            d = d_flat.reshape((nx, ny, nz), order='F')

            # --- Read Axes ---
            x = np.fromfile(f, dtype=np.float32, count=nx)
            y = np.fromfile(f, dtype=np.float32, count=ny)
            z = np.fromfile(f, dtype=np.float32, count=nz)

        # --- Assemble Structure ---
        s = {
            't': '3d', 'x': x, 'y': y, 'z': z, 'd': d,
            'xl': xl, 'yl': yl, 'zl': zl, 'dl': dl
        }
        return s

    except Exception as e:
        print(f"Error reading binary stack file {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack2_rb ---")

    # --- Create a dummy .ncb file ---
    dummy_file = "test_stack.ncb"
    nx, ny, nz = 3, 4, 5
    dl, xl, yl, zl = "Test Stack", "X-Axis", "Y-Axis", "Z-Axis"
    nlab, nxl, nyl, nzl = 16, 16, 16, 16 # Padded lengths

    with open(dummy_file, "wb") as f:
        # Write header
        f.write(struct.pack('<3i', nx, ny, nz))
        f.write(struct.pack('<4i', nlab, nxl, nyl, nzl))
        f.write(struct.pack('<6f', 0, 0, 0, 0, 0, 0)) # Dummy axis params
        
        # Write labels (padded)
        f.write(dl.encode('ascii').ljust(nlab, b'\x00'))
        f.write(xl.encode('ascii').ljust(nxl, b'\x00'))
        f.write(yl.encode('ascii').ljust(nyl, b'\x00'))
        f.write(zl.encode('ascii').ljust(nzl, b'\x00'))
        
        # Write data and axes
        d_test = np.arange(nx * ny * nz, dtype=np.float32).reshape((nx, ny, nz), order='F')
        x_test = np.linspace(10, 20, nx, dtype=np.float32)
        y_test = np.linspace(30, 40, ny, dtype=np.float32)
        z_test = np.linspace(50, 60, nz, dtype=np.float32)
        
        d_test.tofile(f)
        x_test.tofile(f)
        y_test.tofile(f)
        z_test.tofile(f)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = stack2_rb()

    if result:
        print("\nSuccessfully read binary stack file.")
        # Verification
        assert result['t'] == '3d'
        assert result['dl'] == "Test Stack"
        assert result['zl'] == "Z-Axis"
        assert result['d'].shape == (nx, ny, nz)
        assert np.allclose(result['d'], d_test)
        assert np.allclose(result['z'], z_test)
        print("Test passed: Data and metadata match.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
