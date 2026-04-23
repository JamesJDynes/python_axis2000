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
        
        if not os.path.exists(e_file):
            raise FileNotFoundError(f"Metadata file {e_file} not found.")

        with open(e_file, 'r') as f:
            # Read dimensions and scale
            line1 = f.readline().split()
            if not line1: raise ValueError("Empty .dat file")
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
            line4 = f.readline().strip()
            if not line4: raise ValueError("Missing nz in .dat")
            n_energies = int(line4)
            
            # Read energies
            # Energies might be on multiple lines or one line
            remaining_content = f.read().split()
            
            # The first n_energies tokens are the energy values
            ev = [float(x) for x in remaining_content[:n_energies]]
            
            # --- Re-parse for filename list (line based) ---
            # Re-open to read lines for the string list
            f.seek(0)
            lines = [line.strip() for line in f.readlines() if line.strip()]
            
            # Skip header lines (4 lines) + energy lines
            # Count energy tokens consumed
            current_line_idx = 4
            tokens_read = 0
            while tokens_read < n_energies and current_line_idx < len(lines):
                tokens_read += len(lines[current_line_idx].split())
                current_line_idx += 1
            
            # The remaining lines are the filename list
            filename_ev_msec_list = lines[current_line_idx:]
            if len(filename_ev_msec_list) > n_energies:
                filename_ev_msec_list = filename_ev_msec_list[:n_energies]
            
            # Generate filename_list
            filename_list = []
            for item in filename_ev_msec_list:
                parts = item.split()
                if parts: filename_list.append(parts[0])
                else: filename_list.append("unknown.tif")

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
        return

    # --- Read Binary Data ---
    try:
        # ROBUST DType Detection (based on file size consistency)
        file_size = os.path.getsize(file)
        count = n_cols * n_rows * n_energies
        
        # 16-bit int: count * 2, 32-bit float: count * 4
        if file_size == count * 4:
            dtype = np.float32
            if not silent: print(f"DEBUG: Setting dtype to float32 (size match: {file_size})")
        elif file_size == count * 2:
            dtype = np.int16
            if not silent: print(f"DEBUG: Setting dtype to int16 (size match: {file_size})")
        else:
            if not silent: print(f"DEBUG: File size {file_size} mismatch {count}. Fallback to scale logic.")
            dtype = np.float32 if scale < 0 else np.int16
            
        # Read data
        with open(file, 'rb') as f:
            data_flat = np.fromfile(f, dtype=dtype, count=count)
        
        image_stack = data_flat.reshape((n_cols, n_rows, n_energies), order='F')
        
        # Generate coordinate arrays for physical distance mapping
        x_axis = np.linspace(x_start, x_stop, n_cols)
        y_axis = np.linspace(y_start, y_stop, n_rows)

        if image_stack.dtype != np.float32:
            image_stack = image_stack.astype(np.float32)

        # Apply Legacy IDL Scale Factor
        if scale > 0 and scale != 1.0:
            image_stack = image_stack / scale
            if not silent: print(f"data rescaled by factor: {1.0/scale}")

        # --- Update Global State ---
        AXIS_STATE['image_stack'] = image_stack
        AXIS_STATE['ev'] = np.array(ev)
        AXIS_STATE['n_cols'] = n_cols
        AXIS_STATE['n_rows'] = n_rows
        AXIS_STATE['x_start'] = x_start
        AXIS_STATE['x_stop'] = x_stop
        AXIS_STATE['y_start'] = y_start
        AXIS_STATE['y_stop'] = y_stop
        AXIS_STATE['x'] = x_axis
        AXIS_STATE['y'] = y_axis
        AXIS_STATE['filename_list'] = filename_list
        
        # Update STACK_PROCESS_STATE
        STACK_PROCESS_STATE['filename_list'] = filename_list
        STACK_PROCESS_STATE['ev'] = np.array(ev)
        STACK_PROCESS_STATE['x'] = x_axis
        STACK_PROCESS_STATE['y'] = y_axis

    except Exception as e:
        axis_log(f"Error reading binary data file {file}: {e}")

if __name__ == "__main__":
    print("--- Testing stack_rb logic ---")
