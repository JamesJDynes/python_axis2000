import numpy as np
import tkinter as tk
from tkinter import filedialog
import os
import re

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def litho_read(file=None, group=None, verbose=False, nof=False):
    """
    Reads a template (*.xyt) image file, which is a set of (x,y,t) triplets,
    and reconstructs the 2D image.
    """
    
    if not file:
        fltr = "*.xyt"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select XYT file",
            filetypes=[("XYT files", fltr), ("All files", "*.*")]
        )
    if not file: return ''
    
    fileshort = os.path.basename(file)
    
    # --- Read Header ---
    xrange, yrange, step = 0.0, 0.0, 0.0
    header_end_line = -1
    
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
            
        for i, line in enumerate(lines):
            if 'X-range' in line:
                # Use regex to find numbers within quotes
                matches = re.findall(r'"([^"]*)"', line)
                if len(matches) >= 3:
                    xrange = float(matches[0])
                    yrange = float(matches[1])
                    step = float(matches[2])
            if '/xyt-header' in line:
                header_end_line = i
                break
                
    except Exception as e:
        print(f"Error reading header from {file}: {e}")
        return ''
        
    if verbose:
        print(f'X-range, Y-range, step: {xrange}, {yrange}, {step}')
        
    if header_end_line == -1:
        print("Error: Could not find end of header '/xyt-header'.")
        return ''
        
    # --- Read Data Points ---
    data_lines = lines[header_end_line + 1:]
    
    try:
        # Use numpy.loadtxt for efficient parsing
        # reads, text, xt, yt, tt, iyt, ixt
        # This means columns are: x, y, t, iy, ix
        data = np.loadtxt(data_lines)
        if data.ndim == 1: # Handle single line case
            data = data.reshape(1, -1)
            
        x, y, t, iy, ix = data[:,0], data[:,1], data[:,2], data[:,3], data[:,4]
        
        # Convert indices to integers
        ix = ix.astype(int)
        iy = iy.astype(int)
        
    except Exception as e:
        print(f"Error parsing data points: {e}")
        return ''
        
    npts = len(x)
    
    # --- Reconstruct Image ---
    # Determine image dimensions
    # The IDL code has a kluge: nx = fix(xrange/step)+3
    # A better way is to use the max indices found in the file.
    nx = np.max(ix) + 1
    ny = np.max(iy) + 1
    
    # Create axes
    tx = np.arange(nx) * step
    ty = np.arange(ny) * step
    
    # Create data array and fill it
    d = np.zeros((ny, nx)) # Numpy shape is (rows, cols) -> (y, x)
    
    # Use advanced indexing for efficiency
    d[iy, ix] = t
    
    # Transpose to match aXis convention (x, y)
    d_transposed = d.T
    
    # --- Create aXis structure ---
    tmp = {
        't': '2d',
        'x': tx,
        'y': ty,
        'e': 0.0,
        'd': d_transposed,
        'xl': '',
        'yl': '',
        'dl': fileshort
    }
    
    axis_log(f'Read {npts} points from litho file: {fileshort}')
    axis_log(f'Full size of image is {tmp["x"][-1]:.2f} by {tmp["y"][-1]:.2f}')
    
    return tmp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing litho_read ---")
    
    # Create a dummy .xyt file
    dummy_file = "test.xyt"
    with open(dummy_file, "w") as f:
        f.write('Header line 1\n')
        f.write('X-range="10.0" Y-range="10.0" step="1.0"\n')
        f.write('/xyt-header\n')
        # x, y, t, iy, ix
        f.write("0.0 0.0 100.0 0 0\n")
        f.write("1.0 0.0 110.0 0 1\n")
        f.write("0.0 1.0 120.0 1 0\n")
        f.write("1.0 1.0 130.0 1 1\n")
        
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Run the function
    result = litho_read(verbose=True)
    
    if result:
        print("\nSuccessfully read and reconstructed image.")
        print(f"Image shape: {result['d'].shape}")
        print(f"Data:\n{result['d']}")
        
        # Verification
        assert result['d'].shape == (2, 2)
        assert result['d'][0, 0] == 100.0
        assert result['d'][1, 1] == 130.0
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
        
    print("\nTest complete.")
