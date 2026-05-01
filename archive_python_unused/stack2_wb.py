import numpy as np
import os
import struct
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# Import the reader for testing
try:
    from stack2_rb import stack2_rb
except ImportError:
    print("Warning: 'stack2_rb.py' not found. Cannot run verification test.")
    stack2_rb = None

def write_string_big(file_obj, text, slen):
    """
    Writes a string to a binary file, padded to a fixed length.
    """
    encoded_text = text.encode('ascii', errors='ignore')
    padded_text = encoded_text.ljust(slen, b'\x00')
    file_obj.write(padded_text)

def stack2_wb(file=None):
    """
    Writes a stack of images from AXIS_STATE to a binary file (*.ncb)
    in a format readable by stack2_rb.
    """
    # --- Get data from global state ---
    image_stack = AXIS_STATE.get('image_stack')
    if image_stack is None:
        print("Error: 'image_stack' not found in AXIS_STATE.")
        return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save Binary Stack file",
            initialdir=defpath,
            defaultextension=".ncb",
            filetypes=[("NCB files", "*.ncb")]
        )
    if not file:
        print("Save cancelled.")
        return

    try:
        with open(file, 'wb') as f:
            # --- Write Header ---
            if image_stack.ndim != 3:
                raise ValueError("image_stack must be a 3D array.")
            nx, ny, nz = image_stack.shape

            # Write dimensions
            f.write(struct.pack('<3i', nx, ny, nz))

            # --- Prepare and write labels ---
            defpath = AXIS_STATE.get('DefPath', '')
            dl = f'stack from {os.path.join(defpath, os.path.basename(file))}'
            xl, yl, zl = 'x', 'y', 'energy'
            
            # Use fixed padded lengths for robustness
            nlab, nxl, nyl, nzl = 256, 32, 32, 32
            f.write(struct.pack('<4i', nlab, nxl, nyl, nzl))

            # --- Write old axis params ---
            x_start = AXIS_STATE.get('x_start', 0.0)
            x_stop = AXIS_STATE.get('x_stop', nx - 1.0)
            y_start = AXIS_STATE.get('y_start', 0.0)
            y_stop = AXIS_STATE.get('y_stop', ny - 1.0)
            ev = AXIS_STATE.get('ev', np.arange(nz))
            
            f.write(struct.pack('<6f', x_start, x_stop, y_start, y_stop, ev[0], ev[-1]))

            # --- Write padded strings ---
            write_string_big(f, dl, nlab)
            write_string_big(f, xl, nxl)
            write_string_big(f, yl, nyl)
            write_string_big(f, zl, nzl)

            # --- Write Data (Column-major order) ---
            # Ensure data is float32 before writing
            f.write(image_stack.astype(np.float32).tobytes(order='F'))

            # --- Generate and write axes ---
            x_axis = np.linspace(x_start, x_stop, nx, dtype=np.float32)
            y_axis = np.linspace(y_start, y_stop, ny, dtype=np.float32)
            z_axis = np.array(ev, dtype=np.float32)
            
            f.write(x_axis.tobytes())
            f.write(y_axis.tobytes())
            f.write(z_axis.tobytes())

        print(f"Binary stack successfully saved to '{file}'")

    except Exception as e:
        print(f"Error writing binary stack file {file}: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack2_wb ---")

    # --- Setup a dummy state to save ---
    nx, ny, nz = 3, 4, 5
    AXIS_STATE['image_stack'] = np.arange(nx * ny * nz, dtype=np.float32).reshape((nx, ny, nz), order='F')
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 10.0, 20.0
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 30.0, 40.0
    AXIS_STATE['ev'] = np.linspace(50, 60, nz, dtype=np.float32)
    
    dummy_file = "test_write_stack.ncb"

    # Mock file dialog
    original_asksaveasfilename = filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the writer function
    stack2_wb()

    # Restore mock
    filedialog.asksaveasfilename = original_asksaveasfilename

    # --- Verification: Read the file back and check contents ---
    print("\nVerifying output file by reading it back...")
    if stack2_rb:
        read_result = stack2_rb(file=dummy_file)
        if read_result:
            assert read_result['t'] == '3d'
            assert read_result['d'].shape == (nx, ny, nz)
            assert np.allclose(read_result['d'], AXIS_STATE['image_stack'])
            assert np.allclose(read_result['z'], AXIS_STATE['ev'])
            assert 'stack from' in read_result['dl']
            print("Test passed: Read-back data matches original data.")
        else:
            print("Test failed: Could not read back the saved file.")
    else:
        print("Skipping verification: stack2_rb not available.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
