import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.replace('.', '')]

def bnl_load(nof=False, defpath=None):
    """
    Loads spectral data from the NSLS X1A standard ASCII format file
    into an AXIS 1d data structure.
    
    Args:
        nof (bool): If True, no filter is applied in the file dialog.
        defpath (str): Default path for the file dialog.
        
    Returns:
        dict: An aXis 1d structure, or 0 on failure.
    """
    
    fltr = "*.asc"
    if nof: fltr = "*.*"
    file_types = [("NSLS ASCII files", "*.asc"), ("All files", "*.*")] if not nof else [("All files", "*.*")]
    
    initial_dir = defpath if defpath else os.getcwd()
    
    file = filedialog.askopenfilename(
        title="Select NSLS ASCII file",
        initialdir=initial_dir,
        filetypes=file_types
    )
    
    if not file:
        print(' file name of zero length. Read aborted')
        return 0
        
    try:
        with open(file, 'r') as f:
            # Skip header (first 11 lines)
            for _ in range(11):
                f.readline()
                
            # Read data
            # Format is expected to be comma-separated: wavelength, intensity
            x_list = []
            d_list = []
            
            for line in f:
                line = line.strip()
                if not line: continue
                
                parts = line.split(',')
                if len(parts) >= 2:
                    try:
                        x_val = float(parts[0])
                        d_val = float(parts[1])
                        x_list.append(x_val)
                        d_list.append(d_val)
                    except ValueError:
                        continue # Skip malformed lines
                        
            if not x_list:
                print("No valid data found in file.")
                return 0
                
            x = np.array(x_list)
            d = np.array(d_list)
            norm = np.ones_like(d)
            
            t = ax_name(file)
            filename_short = t[1].lower()
            
            s = {
                't': '1d',
                'x': x,
                'd': d,
                'dn': norm,
                'xl': 'Wavelength',
                'dl': f"{filename_short} NSLS ascii"
            }
            
            print(f"Spectrum read from NSLS ASCII file: {filename_short}")
            return s
            
    except Exception as e:
        print(f"Error reading file: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    
    print("--- Testing bnl_load ---")
    
    # Create a dummy NSLS ASCII file
    dummy_file = "test_nsls.asc"
    with open(dummy_file, "w") as f:
        # Write 11 header lines
        for i in range(11):
            f.write(f"Header line {i+1}\n")
        # Write data
        f.write("10.0, 100.0\n")
        f.write("11.0, 150.0\n")
        f.write("12.0, 200.0\n")
        
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    result = bnl_load()
    
    if result != 0:
        print("\nSuccessfully loaded data:")
        print(f"  Type: {result['t']}")
        print(f"  Label: {result['dl']}")
        print(f"  X-axis: {result['x']}")
        print(f"  Data: {result['d']}")
        
        assert len(result['x']) == 3
        assert result['d'][1] == 150.0
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
