import numpy as np
import os
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def pem_load(file=None, filter_str='*.*', nof=False, print_source=False, 
             ring_normalize=None, **kwargs):
    """
    Reads an ALS-PEEM 2 NEXAFS format file.
    It assumes col(1) = Energy (eV) and col(3) = signal.
    """
    
    if not file:
        if nof: filter_str = '*.*'
        file = filedialog.askopenfilename(
            title='Select PEEM energy file',
            filetypes=[("All files", filter_str)]
        )
    
    if not file:
        axis_log('File name of zero length. Read aborted')
        return 0
        
    # --- Ask about ring current normalization ---
    if ring_normalize is None:
        if messagebox.askyesno("Question", "Normalize to 400 mA ring current?"):
            ring_normalize = True
            
    # --- Read and parse the file ---
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
            
        x, y = [], []
        has_ring_current = True
        
        # Detect format by inspecting the first few lines
        if lines[0].strip().lower().startswith('energy'):
            # Pre-2001 format with header
            axis_log('Pre-2001 data: ascii header, 3 columns (no ring current)')
            has_ring_current = False
            data_lines = lines[1:]
            num_cols = 3
        elif not lines[0].strip():
            # 2002-03 format with blank line
            axis_log('2002-03 era data: 1 blank line, 4 columns')
            data_lines = lines[1:]
            num_cols = 4
        else:
            # Post-2003 format, no header
            axis_log('Post-2003 data: no header, 4 columns')
            data_lines = lines
            num_cols = 4
            
        # Parse the data lines
        for line in data_lines:
            if print_source: print(line.strip())
            
            parts = line.strip().split()
            if len(parts) < num_cols: continue
            
            try:
                energy = float(parts[0]) # Column 1
                signal = float(parts[2]) # Column 3
                
                if ring_normalize and has_ring_current:
                    ring = float(parts[3]) # Column 4
                    if ring != 0:
                        signal = signal / (ring / 400.0)
                        
                x.append(energy)
                y.append(signal)
            except (ValueError, IndexError):
                # Skip lines that can't be parsed
                continue

        if not x:
            raise ValueError("No valid data points found in file.")

    except Exception as e:
        print(f"Error reading file {file}: {e}")
        return 0
        
    # --- Create aXis structure ---
    x = np.array(x)
    y = np.array(y)
    
    name_bits = ax_name(file)
    fileshort = name_bits[1]
    
    s = {
        't': '1d',
        'd': y,
        'x': x,
        'xl': 'Energy (eV)',
        'dn': y.copy(),
        'dl': fileshort
    }
    
    log_msg = f"{len(x)} point ALS PEEM spectral file: {file}"
    axis_log(log_msg)
    if ring_normalize and has_ring_current:
        axis_log('Normalized to 400 mA ring current')
        
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    
    print("--- Testing pem_load ---")
    
    # Create dummy files for each format
    # Post-2003 format
    file1 = "test_post2003.txt"
    with open(file1, "w") as f:
        f.write("280.0 10 100 200\n")
        f.write("281.0 11 110 200\n")
        
    # 2002-03 format
    file2 = "test_2002.txt"
    with open(file2, "w") as f:
        f.write("\n")
        f.write("280.0 10 100 200\n")
        f.write("281.0 11 110 200\n")
        
    # Pre-2001 format
    file3 = "test_pre2001.txt"
    with open(file3, "w") as f:
        f.write("Energy\tOther\tSignal\n")
        f.write("280.0\t10\t100\n")
        f.write("281.0\t11\t110\n")
        
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    
    # --- Test Post-2003 with normalization ---
    print("\n1. Testing Post-2003 format with normalization...")
    filedialog.askopenfilename = lambda **kwargs: file1
    messagebox.askyesno = lambda *args, **kwargs: True # Yes to normalize
    result1 = pem_load()
    if result1:
        # Expected: 100 / (200/400) = 200
        print(f"  First data point: {result1['d'][0]} (Expected: 200.0)")
        assert np.isclose(result1['d'][0], 200.0)
        
    # --- Test Pre-2001 without normalization ---
    print("\n2. Testing Pre-2001 format without normalization...")
    filedialog.askopenfilename = lambda **kwargs: file3
    messagebox.askyesno = lambda *args, **kwargs: False # No to normalize
    result3 = pem_load()
    if result3:
        print(f"  First data point: {result3['d'][0]} (Expected: 100.0)")
        assert np.isclose(result3['d'][0], 100.0)
        
    # Cleanup
    for f in [file1, file2, file3]:
        if os.path.exists(f):
            os.remove(f)
            
    print("\nTest complete.")
