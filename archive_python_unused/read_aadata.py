import os
import numpy as np
from tkinter import filedialog

# Placeholder for common blocks or global state
XSPECSIM_STATE = {}

def pickfile2(**kwargs):
    """Placeholder for file dialog."""
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def ParseComposition(strdat):
    """
    Placeholder for ParseComposition.
    Parses a composition string (e.g., "C:2 H:5") into a structure or dict.
    """
    # Simple mock implementation
    comp = {}
    parts = strdat.split()
    for part in parts:
        if ':' in part:
            el, num = part.split(':')
            try:
                comp[el] = float(num)
            except ValueError:
                pass
    return comp

def parsestring(text):
    """
    Parses a string of numbers into a numpy array.
    Equivalent to reading numbers from a line.
    """
    try:
        return np.fromstring(text, sep=' ')
    except ValueError:
        return np.array([])

def read_aadata(file=None, filter_ext=None):
    """
    Reads amino acid data from a file.
    
    Returns a tuple: (data_array, letter, composition)
    """
    
    if not file:
        if not filter_ext: filter_ext = "*.txt"
        file = pickfile2(title='Select AA File', filetypes=[("Text files", filter_ext), ("All files", "*.*")])
        
    if not file or not os.path.exists(file):
        return None, None, None

    letter = ''
    comp = {}
    data_list = []
    
    try:
        with open(file, 'r') as f:
            # Read header lines until '#' is found
            # The original code logic:
            # while pos NE -1: readf... pos = strpos(test, '#')
            # This implies it reads until a line containing '#' is found.
            # Inside the loop, it checks for 'LETTER:' and 'Composition:'.
            
            line = ''
            while True:
                line = f.readline()
                if not line: break # EOF
                
                line = line.strip()
                
                if 'LETTER:' in line:
                    # Extract letter
                    # strmid(test, posb+8, 3) -> skip "LETTER: " (8 chars)
                    parts = line.split('LETTER:')
                    if len(parts) > 1:
                        letter = parts[1].strip()[:3].strip() # Take up to 3 chars
                        
                if 'Composition:' in line:
                    # Extract composition
                    parts = line.split('Composition:')
                    if len(parts) > 1:
                        comp_str = parts[1].strip()
                        comp = ParseComposition(comp_str)
                
                if '#' in line:
                    # Found the delimiter, stop header reading
                    # The line with '#' might contain data? 
                    # Original: "test = strtrim(test,2); t=parsestring(test); ans(*,0)=t"
                    # This suggests the line with '#' IS the first data line.
                    break
            
            # Process the line that stopped the loop (contains '#')
            # It seems the '#' is a marker, but the line itself is parsed as numbers?
            # If '#' is a comment char, parsestring might fail or return partial.
            # Let's assume the '#' is part of a header line that *precedes* data, 
            # OR the line with '#' *is* data but has a comment.
            # Re-reading the IDL:
            # "pos = strpos(test,'#')" -> loop condition "while pos NE -1"
            # Wait, the loop runs WHILE pos IS NOT -1. 
            # So it runs as long as '#' IS found?
            # "while pos NE -1 do begin ... readf ... pos = strpos(test,'#') ... endwhile"
            # This means it reads lines *containing* '#' as header lines.
            # The loop terminates when a line *without* '#' is found.
            # That line (in `test`) is then the first data line.
            
            # Let's correct the logic:
            # Read lines. If line has '#', parse metadata. If not, it's data.
            
            # Reset file pointer to start to implement this logic cleanly? 
            # Or just continue.
            # Let's restart reading to be safe and implement the "while '#' in line" logic.
            pass
        
        # Re-open to implement the logic correctly
        with open(file, 'r') as f:
            first_data_line = ''
            while True:
                line = f.readline()
                if not line: break
                
                if '#' in line:
                    # Header line
                    if 'LETTER:' in line:
                        parts = line.split('LETTER:')
                        if len(parts) > 1:
                            letter = parts[1].strip()[:3].strip()
                    if 'Composition:' in line:
                        parts = line.split('Composition:')
                        if len(parts) > 1:
                            comp = ParseComposition(parts[1].strip())
                else:
                    # First data line found
                    first_data_line = line.strip()
                    break
            
            # Parse data
            if first_data_line:
                t = parsestring(first_data_line)
                if t.size > 0:
                    data_list.append(t)
                
                # Read rest of file
                for line in f:
                    line = line.strip()
                    if line:
                        t = parsestring(line)
                        if t.size > 0:
                            data_list.append(t)
                            
        if data_list:
            # Convert to numpy array
            # IDL: ans=fltarr(2, 10000) -> 2 columns?
            # The parsestring returns a row.
            # If the file has 2 columns, data_list will be list of arrays of size 2.
            # We stack them.
            ans = np.vstack(data_list).T # Transpose to match IDL (2, N)
            return ans, letter, comp
        else:
            return None, letter, comp

    except Exception as e:
        print(f"Error reading file: {e}")
        return None, None, None

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    dummy_file = "test_aa.txt"
    with open(dummy_file, "w") as f:
        f.write("# Header info\n")
        f.write("# LETTER: Ala\n")
        f.write("# Composition: C:3 H:7 N:1 O:2\n")
        f.write("280.0 0.1\n")
        f.write("281.0 0.5\n")
        f.write("282.0 0.2\n")
        
    print(f"--- Testing read_aadata with {dummy_file} ---")
    data, let, composition = read_aadata(file=dummy_file)
    
    if data is not None:
        print(f"Letter: {let}")
        print(f"Composition: {composition}")
        print(f"Data shape: {data.shape}")
        print(f"Data:\n{data}")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
