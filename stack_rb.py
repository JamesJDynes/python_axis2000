import numpy as np
import os
from tkinter import filedialog, simpledialog, messagebox, Tk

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

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def stack_rb(file=None, nof=False, silent=False, **kwargs):
    """
    Reads a whole stack (3d (E,x,y) array) from a binary file (*.ncb)
    and its associated metadata file (*.dat).
    """
    if not file:
        fltr = "*.ncb"
        if nof: fltr = "*.*"
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.askopenfilename(
            title="Select Binary Stack file",
            initialdir=defpath,
            filetypes=[("NCB files", fltr), ("All files", "*.*")]
        )
    
    if not file:
        return

    # --- Establish image stack parameters ---
    t = ax_name(file)
    fileshort = t[1]
    e_file = os.path.join(t[0], t[1] + '.dat')

    # --- Read parameters from E_file ---
    try:
        if not silent:
            axis_log(f"Reading stack: {fileshort}")
        
        with open(e_file, 'r') as f:
            # Read dimensions and scale
            line1 = f.readline().split()
            n_cols = int(line1[0])
            n_rows = int(line1[1])
            scale = float(line1[2])
            
            # Read X range
            line2 = f.readline().split()
            x_start = float(line2[0])
            x_stop = float(line2[1])
            
            # Read Y range
            line3 = f.readline().split()
            y_start = float(line3[0])
            y_stop = float(line3[1])
            
            # Read number of energies
            n_energies = int(f.readline().strip())
            
            # Read energies
            ev = []
            # Energies might be on multiple lines or one line
            # The IDL readf reads into an array, handling whitespace
            # We'll read the rest of the file and parse tokens
            remaining_content = f.read().split()
            
            # The first n_energies tokens are the energy values
            ev = [float(x) for x in remaining_content[:n_energies]]
            
            # The rest are the filename strings (filename_ev_msec_list)
            # This part is tricky because filenames can contain spaces.
            # However, the IDL code reads into a string array.
            # Let's assume the rest of the file lines correspond to the list.
            # We need to re-read the file to get lines properly for the strings.
            
        # Re-open to read lines for the string list
        with open(e_file, 'r') as f:
            # Skip the first 4 lines + lines for energy values
            # This is getting complicated because we don't know how many lines energies take.
            # Let's try a different approach: read all lines and process.
            lines = [line.strip() for line in f.readlines() if line.strip()]
            
            # Re-parse from lines
            # Line 0: n_cols, n_rows, scale
            # Line 1: x_start, x_stop
            # Line 2: y_start, y_stop
            # Line 3: n_energies
            # Subsequent lines: energies (could be multiple per line)
            # Then: filename strings (one per line usually)
            
            # Let's assume energies are on one or more lines, followed by strings
            # We already parsed n_energies and ev.
            # We need to find where the strings start.
            
            # Count how many tokens we've consumed for headers + energies
            tokens_needed = 3 + 2 + 2 + 1 + n_energies
            
            # Flatten the file content into tokens to find the split point?
            # No, strings are line-based.
            
            # Heuristic: Skip lines until we have read all energy values.
            current_line_idx = 4
            energies_read = 0
            while energies_read < n_energies:
                vals = lines[current_line_idx].split()
                energies_read += len(vals)
                current_line_idx += 1
            
            # The remaining lines are the filename list
            filename_ev_msec_list = lines[current_line_idx:]
            
            # Truncate if we have more lines than energies (should match)
            if len(filename_ev_msec_list) > n_energies:
                filename_ev_msec_list = filename_ev_msec_list[:n_energies]
            
            # Generate filename_list
            filename_list = []
            for item in filename_ev_msec_list:
                parts = item.split(' ')
                filename_list.append(parts[0])

        # --- Document details ---
        if not silent:
            if scale < 0:
                axis_log('Stack data is stored as REALS')
            axis_log(f"size: {n_cols} x {n_rows} pixels")
            axis_log(f"X (um): {x_start:.3f} to {x_stop:.3f}")
            axis_log(f"Y (um): {y_start:.3f} to {y_stop:.3f}")
            axis_log(f" # images = {n_energies}")
            if ev:
                axis_log(f"E (eV): {min(ev):.2f} to {max(ev):.2f}")

    except Exception as e:
        axis_log(f"Error reading parameter file {e_file}: {e}")
        # Fallback: ask user for dimensions if file read failed
        # (Simplified from IDL logic)
        return

    # --- Read Binary Data ---
    try:
        # Determine data type and size
        if scale < 0:
            dtype = np.float32
        else:
            dtype = np.int16 # Assuming intarr is 16-bit integer in IDL
            
        count = n_cols * n_rows * n_energies
        
        # Read data
        with open(file, 'rb') as f:
            data_flat = np.fromfile(f, dtype=dtype, count=count)
        
        # Reshape (IDL is column-major)
        image_stack = data_flat.reshape((n_cols, n_rows, n_energies), order='F')
        
        # Rescale if needed
        if scale > 0 and scale != 1:
            image_stack = image_stack.astype(np.float32) / scale
            if not silent:
                print(f"data rescaled by {1./scale:13.6g}")
        elif scale < 0:
             image_stack = image_stack.astype(np.float32)
        else:
             image_stack = image_stack.astype(np.float32) # Ensure float for consistency

        # --- Update Global State ---
        AXIS_STATE['image_stack'] = image_stack
        AXIS_STATE['ev'] = np.array(ev)
        AXIS_STATE['n_cols'] = n_cols
        AXIS_STATE['n_rows'] = n_rows
        AXIS_STATE['x_start'] = x_start
        AXIS_STATE['x_stop'] = x_stop
        AXIS_STATE['y_start'] = y_start
        AXIS_STATE['y_stop'] = y_stop
        AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
        AXIS_STATE['filename_list'] = filename_list
        
        # Update STACK_PROCESS_STATE if needed
        STACK_PROCESS_STATE['filename_list'] = filename_list
        STACK_PROCESS_STATE['ev'] = np.array(ev)
        STACK_PROCESS_STATE['filename_ev_msec_list'] = filename_ev_msec_list

    except Exception as e:
        axis_log(f"Error reading binary data file {file}: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_rb ---")

    # Create dummy files
    base_name = "test_stack"
    ncb_file = base_name + ".ncb"
    dat_file = base_name + ".dat"
    
    nx, ny, nz = 10, 10, 5
    scale = 100.0
    
    # Create .dat file
    with open(dat_file, "w") as f:
        f.write(f"{nx} {ny} {scale}\n")
        f.write("0.0 10.0\n") # X range
        f.write("0.0 10.0\n") # Y range
        f.write(f"{nz}\n")
        # Energies
        f.write("280.0 281.0 282.0 283.0 284.0\n")
        # Filenames
        for i in range(nz):
            f.write(f"image_{i:03d}.tif 28{i}.0 100ms\n")

    # Create .ncb file (scaled integers)
    data = np.random.rand(nx, ny, nz)
    data_scaled = (data * scale).astype(np.int16)
    with open(ncb_file, "wb") as f:
        data_scaled.flatten(order='F').tofile(f)

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: ncb_file

    # Run the function
    stack_rb()

    # Verification
    print("\nVerifying loaded state...")
    stack = AXIS_STATE.get('image_stack')
    
    if stack is not None:
        print(f"  Stack shape: {stack.shape}")
        print(f"  Energy range: {min(AXIS_STATE['ev'])} - {max(AXIS_STATE['ev'])}")
        
        assert stack.shape == (nx, ny, nz)
        assert len(AXIS_STATE['ev']) == nz
        # Check data scaling (approximate due to integer conversion)
        # We check if it's in the range [0, 1] like the original random data
        assert np.max(stack) <= 1.01 
        
        print("Test passed.")
    else:
        print("Test failed: Stack not loaded.")

    # Cleanup
    if os.path.exists(ncb_file): os.remove(ncb_file)
    if os.path.exists(dat_file): os.remove(dat_file)

    print("\nTest complete.")
