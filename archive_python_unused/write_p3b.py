import numpy as np
import struct
import os

# Import the reader for testing
try:
    from read_p3b import read_p3b
except ImportError:
    print("Warning: 'read_p3b.py' not found. Cannot run verification test.")
    read_p3b = None

def write_p3b(filename, s):
    """
    Writes a 3D data stack to a PolLux STXM binary file (*.p3b).

    This is a Python conversion of the IDL procedure WRITE_P3B.

    Args:
        filename (str): The path to the output .p3b file.
        s (dict): An aXis 3D data structure.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    if not isinstance(s, dict) or s.get('t') != '3d':
        print("Error: Input must be a 3D aXis data structure.")
        return

    try:
        with open(filename, 'wb') as f:
            # --- Prepare Header Data ---
            data = s.get('d')
            if data.ndim != 3:
                raise ValueError("Data must be 3-dimensional.")
            
            nx, ny, nz = data.shape
            
            dl = s.get('dl', '')
            xl = s.get('xl', 'X')
            yl = s.get('yl', 'Y')
            zl = s.get('zl', 'Z')
            
            nlab = len(dl)
            nxl = len(xl)
            nyl = len(yl)
            nzl = len(zl)
            
            x_axis = s.get('x', np.arange(nx))
            y_axis = s.get('y', np.arange(ny))
            z_axis = s.get('z', np.arange(nz))
            
            x_start = x_axis[0] if len(x_axis) > 0 else 0.0
            x_step = x_axis[1] - x_axis[0] if len(x_axis) > 1 else 1.0
            y_start = y_axis[0] if len(y_axis) > 0 else 0.0
            y_step = y_axis[1] - y_axis[0] if len(y_axis) > 1 else 1.0
            z_start = z_axis[0] if len(z_axis) > 0 else 0.0
            z_step = z_axis[1] - z_axis[0] if len(z_axis) > 1 else 1.0

            # --- Write Header ---
            # Format: 7 integers, 6 floats
            header_fmt = '<7i6f'
            f.write(struct.pack(header_fmt, nx, ny, nz, nlab, nxl, nyl, nzl,
                                x_start, x_step, y_start, y_step,
                                z_start, z_step))
            
            # --- Write Labels ---
            f.write(dl.encode('ascii'))
            f.write(xl.encode('ascii'))
            f.write(yl.encode('ascii'))
            f.write(zl.encode('ascii'))
            
            # --- Write Data ---
            # IDL writes in column-major order.
            # Ensure data is float32 and write in Fortran ('F') order.
            f.write(data.astype(np.float32).tobytes(order='F'))

        print(f"Successfully wrote P3B file: {filename}")

    except Exception as e:
        print(f"Error writing P3B file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_p3b ---")

    # Create a dummy 3D aXis structure
    nx, ny, nz = 3, 4, 5
    dummy_s = {
        't': '3d',
        'x': np.arange(nx, dtype=np.float32),
        'y': np.arange(ny, dtype=np.float32),
        'z': np.arange(nz, dtype=np.float32),
        'd': np.arange(nx * ny * nz, dtype=np.float32).reshape((nx, ny, nz), order='F'),
        'dl': 'TestStack',
        'xl': 'X-Axis',
        'yl': 'Y-Axis',
        'zl': 'Z-Axis'
    }
    
    dummy_file = "test_output.p3b"

    # Run the writer
    write_p3b(dummy_file, dummy_s)

    # --- Verification ---
    if read_p3b:
        print("\nVerifying by reading the file back...")
        read_s = read_p3b(file=dummy_file)
        
        if read_s:
            assert read_s['t'] == '3d'
            assert read_s['dl'] == 'TestStack'
            assert read_s['d'].shape == (nx, ny, nz)
            assert np.allclose(read_s['d'], dummy_s['d'])
            print("Test passed: Read-back data matches original data.")
        else:
            print("Test failed: Could not read back the saved file.")
    else:
        print("Skipping verification: read_p3b not available.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
