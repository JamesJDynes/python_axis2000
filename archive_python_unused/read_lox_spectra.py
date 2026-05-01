import os
import numpy as np
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def axis_log(message):
    print(f"LOG: {message}")

def parsestring(text):
    """
    Parses a string of numbers into a numpy array.
    Equivalent to reading numbers from a line.
    """
    try:
        return np.fromstring(text, sep=' ')
    except ValueError:
        return np.array([])

def ax_sort_mono(d, axis=False):
    """
    Sorts data to be monotonic in x.
    """
    x = d['x']
    y = d['d']
    
    # Sort by x
    sort_idx = np.argsort(x)
    x_sorted = x[sort_idx]
    y_sorted = y[sort_idx]
    
    # Handle duplicates (non-monotonic strictly) if needed, 
    # but basic sorting handles reverse scanning.
    # The original IDL code might do more complex cleanup.
    
    return {'x': x_sorted, 'd': y_sorted}

def read_lox_spectra(file=None, filter_ext=None, nof=False, multi=False, 
                     channel=None, region=None, verbose=False, silent=False):
    """
    Reads a Lox spectral file into an aXis 1-d structure or a multi-column array.
    """
    
    if not file:
        fltr = "*.lox"
        if nof: fltr = "*.*"
        if filter_ext: fltr = filter_ext
        
        file = pickfile2(title='Select Lox energy file', filetypes=[("Lox files", fltr), ("All files", "*.*")])
        
    if not file or not os.path.exists(file):
        return 0 # Return 0/None on failure

    try:
        # Try reading as standard Lox spectral file
        with open(file, 'r') as f:
            lines = f.readlines()
            
        start_idx = -1
        for i, line in enumerate(lines):
            line = line.strip()
            if verbose: print(line)
            if line == '<spectra>':
                start_idx = i + 1
                break
                
        if start_idx != -1:
            # Found <spectra>, read data
            data_lines = []
            for i in range(start_idx, len(lines)):
                line = lines[i].strip()
                if verbose: print(line)
                if line == '</spectra>':
                    break
                if line: # Skip empty lines
                    t = parsestring(line)
                    if t.size > 0:
                        data_lines.append(t)
            
            if not data_lines:
                return 0
                
            # Convert to numpy array
            # IDL: ans=fltarr(n_entries, nlines) -> (cols, rows)
            # Python list of rows -> (rows, cols)
            ans = np.vstack(data_lines).T # Transpose to match IDL (cols, rows)
            
            if multi:
                return ans
                
            n_channels = ans.shape[0] - 1
            n_points = ans.shape[1]
            
            t = ax_name(file)
            fileshort = t[1]
            
            x = ans[0, :]
            
            if channel is None:
                y = ans[1, :]
                channel = 1
            else:
                if channel <= n_channels:
                    y = ans[channel, :]
                else:
                    y = ans[1, :]
                    axis_log(f'selected channel {channel} exceeds # of channels {n_channels}')
                    channel = 1 # Fallback
            
            # Sort data
            d = {'x': x, 'd': y}
            d = ax_sort_mono(d, axis=True)
            x = d['x']
            y = d['d']
            
            s = {
                't': '1d',
                'd': y,
                'x': x,
                'xl': 'Energy (eV)',
                'dn': y,
                'dl': fileshort
            }
            
            if not silent:
                axis_log(f'{n_points} point Lox spectrum read from channel {channel} of {fileshort}')
                
            return s

        else:
            # Not standard, try reading as stack
            axis_log('Not a standard Lox spectral file; try to read as a stack')
            
            # Re-read or process lines for <stack>
            stack_start_idx = -1
            for i, line in enumerate(lines):
                line = line.strip()
                if verbose: print(line)
                if line == '<stack>':
                    stack_start_idx = i + 1
                    break
            
            if stack_start_idx != -1:
                x_vals = []
                for i in range(stack_start_idx, len(lines)):
                    line = lines[i].strip()
                    if verbose: print(line)
                    if line == '</stack>':
                        break
                    
                    # Parse energy="value"
                    if 'energy="' in line:
                        try:
                            start = line.find('energy="') + 8
                            end = line.find('"', start)
                            val = float(line[start:end])
                            x_vals.append(val)
                            if verbose: print(f"Found energy: {val}")
                        except ValueError:
                            pass
                
                if not x_vals:
                    return 0
                    
                x = np.array(x_vals)
                y = x.copy() # Dummy y values
                np_points = len(x)
                
                t = ax_name(file)
                fileshort = t[1]
                
                s = {
                    't': '1d',
                    'd': y,
                    'x': x,
                    'xl': 'Energy (eV)',
                    'dn': y,
                    'dl': fileshort
                }
                
                if not silent:
                    axis_log(f'{np_points} point Lox spectrum read from {file}')
                    
                return s
            else:
                axis_log('Not a Lox spectral file')
                return 0

    except Exception as e:
        print(f"Error reading file: {e}")
        return 0

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy Lox file
    dummy_file = "test.lox"
    with open(dummy_file, "w") as f:
        f.write("<header>\nstuff\n</header>\n")
        f.write("<spectra>\n")
        f.write("100.0 1.0 0.5\n")
        f.write("101.0 2.0 0.6\n")
        f.write("102.0 1.5 0.4\n")
        f.write("</spectra>\n")
        
    print(f"--- Testing read_lox_spectra with {dummy_file} ---")
    res = read_lox_spectra(file=dummy_file)
    
    if res:
        print("Read successful")
        print(f"X: {res['x']}")
        print(f"Y: {res['d']}")
    else:
        print("Read failed")
        
    # Test stack format
    dummy_stack = "test_stack.lox"
    with open(dummy_stack, "w") as f:
        f.write("<stack>\n")
        f.write('image file="img1.tif" energy="280.0"\n')
        f.write('image file="img2.tif" energy="285.0"\n')
        f.write("</stack>\n")
        
    print(f"\n--- Testing read_lox_spectra (stack) with {dummy_stack} ---")
    res_stack = read_lox_spectra(file=dummy_stack)
    
    if res_stack:
        print("Stack read successful")
        print(f"Energies: {res_stack['x']}")
    else:
        print("Stack read failed")

    # Cleanup
    if os.path.exists(dummy_file): os.remove(dummy_file)
    if os.path.exists(dummy_stack): os.remove(dummy_stack)
