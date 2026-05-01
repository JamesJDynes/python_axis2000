import numpy as np
from tkinter import filedialog
import os

def read_until_string(f, target_string):
    """Reads lines from a file until a line containing the target string is found."""
    for line in f:
        if target_string in line:
            return line.strip()
    return None

def read_until_nochar(f, char_to_avoid):
    """Reads lines until a line NOT starting with the specified character is found."""
    for line in f:
        line = line.strip()
        if line and not line.startswith(char_to_avoid):
            return line
    return 'EOF!'

def read_numbers(f, count):
    """Reads a line and parses it into a specified number of floats."""
    line = f.readline().strip()
    parts = line.split()
    return [float(p) for p in parts[:count]]

def gen_read(fname=None, path=None, plot=False, quiet=False, debug=False, noreform=False, **kwargs):
    """
    Reads general ALS BL7 XPS labview format files into a data structure.
    
    This is a Python conversion of the IDL function GEN_READ.
    Note: The original IDL code is complex and handles multiple data formats
    and versions. This conversion is a simplified interpretation and may need
    adjustments for specific file variations.
    """
    
    if not fname:
        fname = filedialog.askopenfilename(title="Select ALS SPEM file")
    elif path:
        fname = os.path.join(path, fname)
        
    if not fname: return 0
    
    try:
        with open(fname, 'r') as f:
            # --- Header ---
            version_line = f.readline()
            version = float(version_line.strip()[2:])
            
            # Skip lines 2-6
            for _ in range(5): f.readline()
            
            # Time string from line 7
            time_line = f.readline()
            spos = time_line.find(':')
            timestr = time_line[spos+2:].strip()
            if debug: print(f"Time: {timestr}")
            
            # --- Summary ---
            read_until_string(f, 'Summary')
            summ = [int(x) for x in read_numbers(f, 9)]
            if debug: print(f"++ Summary: {summ}")
            
            # --- PhiDescr ---
            phi_desc_line = read_until_nochar(f, ';')
            phi_desc = []
            if 'PhiDescr' in phi_desc_line:
                num = 9 if version >= 2.01 else 8
                phi_desc = read_numbers(f, num)
            if debug: print(f"++ PhiDescr: {phi_desc}")
            
            # --- Singleshot Data ---
            ncy, nc, ni, nd, nn = summ[1], summ[2], summ[3], summ[4], summ[5]
            
            ind_nam, indv = [], []
            sing_nam, sing_dat = [], []
            norm_nam, norm1d = [], []
            
            if nc > 0:
                # Read column names
                col_names_line = read_until_nochar(f, ';')
                names = col_names_line.split()
                
                if ni > 0: ind_nam = names[:ni]
                if nd > 0: sing_nam = names[ni:ni+nd]
                if nn > 0: norm_nam = names[ni+nd:ni+nd+nn]
                
                # Read data array
                # This is tricky. IDL's READF can read a whole array.
                # Python's loadtxt is a good equivalent.
                # We need to read 'ncy' lines of 'nc' columns.
                arr_data = np.loadtxt(f, max_rows=ncy).T # Transpose to match IDL (nc, ncy)
                
                if ni > 0: indv = arr_data[:ni, :]
                if nd > 0: sing_dat = arr_data[ni:ni+nd, :]
                if nn > 0: norm1d = arr_data[ni+nd:ni+nd+nn, :]
                
            # --- Spectra Regions ---
            nr = summ[6]
            rgn_info = []
            x_data_list, y_data_list, yn_data_list = [], [], []
            
            if nr > 0:
                for i in range(nr):
                    line = read_until_nochar(f, ';')
                    if 'EOF!' in line: break
                    
                    # RgnInfo
                    if 'RgnInfo' in line:
                        # This part is complex, parsing multiple lines for region info
                        # Simplified for this conversion
                        f.readline() # Skip a line
                        gg = read_numbers(f, 4) # Assuming nnn=4
                        rgn_info.append(gg)
                        numpnts = int(gg[0])
                        
                        # X-Data
                        read_until_nochar(f, ';') # Skip 'x ...' line
                        x_vals = np.loadtxt(f, max_rows=1)
                        x_data_list.append(x_vals)
                        
                        # Y-Data
                        read_until_nochar(f, ';') # Skip 'y ...' line
                        y_vals = np.loadtxt(f, max_rows=ncy).T # (numpnts, ncy)
                        y_data_list.append(y_vals)
                        
                        # YN-Data (optional)
                        # Simplified: Assume not present for now
            
            # --- Assemble Result ---
            # The IDL code does complex array resizing. We'll keep lists for now.
            # The final REFORM in IDL suggests a final restructuring.
            
            answer = {
                'fname': fname,
                'summary': summ,
                'phiDescr': phi_desc,
                'IndNames': ind_nam,
                'IndVars': indv,
                'SingleNames': sing_nam,
                'singleData': sing_dat,
                'NormNames': norm_nam,
                'norm1Dim': norm1d,
                'RgnInfo': rgn_info,
                'x': x_data_list,
                'y': y_data_list,
                'yn': yn_data_list
            }
            
            if not quiet:
                print(f"Finished reading {fname}")
                # A real 'info' would print more details
                
            return answer
            
    except Exception as e:
        print(f"Error reading file {fname}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing gen_read ---")
    
    # Create a dummy file that mimics the structure
    dummy_file = "test_als.dat"
    with open(dummy_file, "w") as f:
        f.write("v 2.01\n")
        f.write("line 2\n")
        f.write("line 3\n")
        f.write("line 4\n")
        f.write("line 5\n")
        f.write("line 6\n")
        f.write("Aq. End: 01-Jan-2023 12:00:00\n")
        f.write("; Summary\n")
        f.write("1 2 1 1 0 1 0 1\n") # ncy, nc, ni, nd, nn, nr, n16, nsp
        f.write("; PhiDescr\n")
        f.write("1 2 3 4 5 6 7 8 9\n")
        f.write("; Energy Counts\n")
        f.write("100 10\n")
        f.write("101 20\n")
        f.write("; RgnInfo 1\n")
        f.write("2\n") # numpnts
        f.write("2 3 4 5\n")
        f.write("; x data\n")
        f.write("280 281\n")
        f.write("; y data\n")
        f.write("100 110\n") # Cycle 1
        f.write("105 115\n") # Cycle 2
        
    # Mock file dialog
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    result = gen_read(debug=True)
    
    if result != 0:
        print("\n--- Parsed Data ---")
        print(f"Summary: {result['summary']}")
        print(f"Single Names: {result['SingleNames']}")
        print(f"Single Data Shape: {result['singleData'].shape}")
        print(f"Region X Data: {result['x']}")
        print(f"Region Y Data Shape: {result['y'][0].shape}")
        
        assert result['summary'][1] == 2 # ncy
        assert result['singleData'].shape == (1, 2)
        assert result['y'][0].shape == (2, 2)
        print("\nTest passed.")
    else:
        print("\nTest failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
