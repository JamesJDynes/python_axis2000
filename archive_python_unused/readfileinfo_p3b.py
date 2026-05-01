import numpy as np
import os
import struct
from tkinter import filedialog

def readfileinfo_p3b(file=None, nof=False, **kwargs):
    """
    Reads the header information from a PolLux STXM binary file (*.p3b)
    without reading the full data array.
    """
    if not file:
        fltr = "*.p3b"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select PolLux file to read header",
            filetypes=[("P3B files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        with open(file, 'rb') as f:
            # --- Read Header ---
            # The header structure is known from read_p3b.pro
            # {nx:0L, ny:0L, n_images:0L, nlab:0L, nxl:0L, nyl:0L, nzl:0L, $
            #  x_start:0.0, x_step:0.0, y_start:0.0, y_step:0.0, $
            #  z_start:0.0, z_step:0.0}
            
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

        # --- Assemble header info into a dictionary ---
        header_info = {
            'nx': nx, 'ny': ny, 'n_images': n_images,
            'nlab': nlab, 'nxl': nxl, 'nyl': nyl, 'nzl': nzl,
            'x_start': x_start, 'x_step': x_step,
            'y_start': y_start, 'y_step': y_step,
            'z_start': z_start, 'z_step': z_step,
            'dl': dl, 'xl': xl, 'yl': yl, 'zl': zl
        }
        
        return header_info

    except Exception as e:
        print(f"Error reading P3B file header {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing readfileinfo_p3b ---")

    # Create a dummy .p3b file
    dummy_file = "test_info.p3b"
    with open(dummy_file, "wb") as f:
        # Header: 7 ints, 6 floats
        nx, ny, n_images = 3, 2, 4
        nlab, nxl, nyl, nzl = 10, 5, 5, 5
        x_start, x_step = 10.0, 1.0
        y_start, y_step = 20.0, 2.0
        z_start, z_step = 280.0, 0.5
        
        f.write(struct.pack('<7i6f', nx, ny, n_images, nlab, nxl, nyl, nzl,
                                   x_start, x_step, y_start, y_step,
                                   z_start, z_step))
        
        # Strings (padded with null bytes)
        f.write(b'TestInfo'.ljust(nlab, b'\x00'))
        f.write(b'X'.ljust(nxl, b'\x00'))
        f.write(b'Y'.ljust(nyl, b'\x00'))
        f.write(b'E'.ljust(nzl, b'\x00'))
        
        # Write some dummy data just to make the file bigger
        f.write(np.zeros(100, dtype=np.float32).tobytes())

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = readfileinfo_p3b()

    if result:
        print("\nSuccessfully read P3B file header.")
        print(f"  Title: {result['dl']}")
        print(f"  Dimensions: {result['nx']}x{result['ny']}x{result['n_images']}")

        # Verification
        assert isinstance(result, dict)
        assert result['dl'] == 'TestInfo'
        assert result['nx'] == 3
        assert result['n_images'] == 4
        assert np.isclose(result['z_step'], 0.5)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
