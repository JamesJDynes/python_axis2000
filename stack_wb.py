import numpy as np
import os
from tkinter import filedialog, messagebox, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from stack_process_com import STACK_PROCESS_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    AXIS_STATE = {}
    STACK_PROCESS_STATE = {}
    BSIF_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def file_overwrite(val=1, group=None):
    """
    Placeholder for file overwrite dialog.
    Returns: 0 to cancel/rename, 1 to overwrite, 2 to overwrite all.
    """
    root = Tk()
    root.withdraw()
    result = messagebox.askyesno("Overwrite?", "File exists. Overwrite?")
    return 1 if result else 0

def stack_wb(file=None, real=False, silent=False, overwrite=False, **kwargs):
    """
    Writes a whole stack (3d (E,x,y) array) to a binary file (*.ncb)
    with associated *.dat file to track parameters.
    """
    # Get data from global state
    image_stack = AXIS_STATE.get('image_stack')
    ev = AXIS_STATE.get('ev')
    n_cols = AXIS_STATE.get('n_cols')
    n_rows = AXIS_STATE.get('n_rows')
    x_start = AXIS_STATE.get('x_start', 0.0)
    x_stop = AXIS_STATE.get('x_stop', 0.0)
    y_start = AXIS_STATE.get('y_start', 0.0)
    y_stop = AXIS_STATE.get('y_stop', 0.0)
    filename_ev_msec_list = AXIS_STATE.get('filename_ev_msec_list', [])

    if image_stack is None:
        print("Error: No stack data to write.")
        return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save Binary Stack file",
            initialdir=defpath,
            defaultextension=".ncb",
            filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
        )
    
    if not file:
        return

    # --- Check for overwrite ---
    if not overwrite:
        t = ax_name(file)
        file_dat = os.path.join(t[0], t[1] + '.dat')
        if os.path.exists(file) or os.path.exists(file_dat):
            # In a real GUI, we'd ask. Here we assume overwrite for simplicity or use placeholder
            # res = file_overwrite()
            # if res == 0: return # Or ask for new name
            pass # Proceed to overwrite

    t = ax_name(file)
    fileshort = t[1]
    file = os.path.join(t[0], t[1] + '.ncb') # Force extension

    # --- Write Binary Data ---
    try:
        if not real:
            # Integer format
            tmax = np.max(image_stack)
            tmin = np.min(image_stack)
            test_val = max(abs(tmin), abs(tmax))
            
            scale = 1.0
            if test_val > 3e4 or test_val < 1e3:
                if test_val != 0:
                    scale = 10.0**(3 - int(np.log10(test_val)))
            
            if scale != 1.0 and not silent:
                if scale > 1:
                    print(f"Stack write: data rescaled by {int(scale)}")
                else:
                    print(f"Stack write: data rescaled by 1 / {int(round(1./scale))}")
            
            # Convert to integer (IDL fix() truncates towards zero)
            # Use Little-Endian (<i2) for IDL on Windows
            data_to_write = (image_stack * scale).astype('<i2') 
            
            with open(file, 'wb') as f:
                # IDL writes column-major
                data_to_write.flatten(order='F').tofile(f)
        else:
            # Real format
            if not silent:
                print("Stack saved without conversion to integer or scaling")
            scale = -1.0
            
            with open(file, 'wb') as f:
                # Use Little-Endian (<f4) for IDL on Windows
                image_stack.astype('<f4').flatten(order='F').tofile(f)

    except Exception as e:
        axis_log(f"Error writing binary file {file}: {e}")
        return

    # --- Write Parameter File (*.dat) ---
    e_file = os.path.join(t[0], t[1] + '.dat')
    
    try:
        with open(e_file, 'w') as f:
            # Dimensions and scale
            # image_stack shape is (nx, ny, nz)
            nx, ny, nz = image_stack.shape
            f.write(f"{nx} {ny} {scale}\n")
            
            # Reset scales if start is not 0 (as per IDL logic)
            if x_start != 0:
                x_stop = x_stop - x_start
                x_start = 0.0
                y_stop = y_stop - y_start
                y_start = 0.0
                if not silent:
                    print("reset (x,y) scales")
                    print(f"X: {x_start} to {x_stop}")
                    print(f"Y: {y_start} to {y_stop}")
            
            f.write(f"{x_start} {x_stop}\n")
            f.write(f"{y_start} {y_stop}\n")
            
            # Number of images
            f.write(f"{nz}\n")
            
            # Number of images
            f.write(f"{nz}\n")
            
            # Energies (One per line to match IDL printf in stack_wb.pro)
            for val in ev:
                f.write(f"{val:.6g}\n")
            
            # Filenames (One per line)
            for name in filename_ev_msec_list:
                f.write(f"{name}\n")

        if not silent:
            axis_log(f"Binary STACK file wrote to {file}")

    except Exception as e:
        axis_log(f"Error writing parameter file {e_file}: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_wb ---")

    # Setup dummy state
    nx, ny, nz = 10, 10, 5
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(280, 290, nz)
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 10.0, 20.0
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 30.0, 40.0
    AXIS_STATE['filename_ev_msec_list'] = [f"image_{i}.tif 28{i}.0 100ms" for i in range(nz)]
    
    dummy_file = "test_stack.ncb"
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    stack_wb()

    # Verification
    print("\nVerifying output files...")
    if os.path.exists(dummy_file):
        print(f"  {dummy_file} created.")
        # Check size: nx*ny*nz * 2 bytes (int16)
        expected_size = nx * ny * nz * 2
        actual_size = os.path.getsize(dummy_file)
        print(f"  Size: {actual_size} bytes (Expected: {expected_size})")
        assert actual_size == expected_size
    else:
        print(f"  {dummy_file} NOT created.")

    dat_file = "test_stack.dat"
    if os.path.exists(dat_file):
        print(f"  {dat_file} created.")
        with open(dat_file, 'r') as f:
            lines = f.readlines()
            print(f"  Header line: {lines[0].strip()}")
            # Check dimensions
            dims = lines[0].split()
            assert int(dims[0]) == nx
            assert int(dims[1]) == ny
            # Check reset axes
            assert float(lines[1].split()[0]) == 0.0 # x_start reset
            assert float(lines[2].split()[0]) == 0.0 # y_start reset
            
        print("Test passed.")
    else:
        print(f"  {dat_file} NOT created.")

    # Cleanup
    if os.path.exists(dummy_file): os.remove(dummy_file)
    if os.path.exists(dat_file): os.remove(dat_file)

    print("\nTest complete.")
