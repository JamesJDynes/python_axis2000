import numpy as np
import os
from tkinter import filedialog

def str_columns(file=None, nof=False, **kwargs):
    """
    Reads a text file with columns of numbers and returns a 2D array.
    
    The returned array has shape (n_columns, n_rows), matching the IDL behavior.
    Comments starting with ';' or '#' are skipped.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select data file",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    try:
        # numpy.loadtxt is efficient for this. 
        # We specify comments to handle both ; and # if possible, 
        # but loadtxt only takes one char or a list of chars.
        # Let's read lines and filter manually to be safe and match IDL's flexibility,
        # or just use loadtxt with a common comment char if the file is standard.
        # The IDL code implies it skips lines starting with ;.
        
        # Let's try a robust approach: read lines, filter comments, then parse.
        valid_lines = []
        with open(file, 'r') as f:
            for line in f:
                sline = line.strip()
                if not sline: continue
                if sline.startswith(';') or sline.startswith('#'): continue
                valid_lines.append(sline)
        
        if not valid_lines:
            print("No data found in file.")
            return 0

        # Create a temporary string buffer to feed to loadtxt
        from io import StringIO
        data_str = "\n".join(valid_lines)
        data = np.loadtxt(StringIO(data_str))
        
        # Transpose to match IDL (cols, rows)
        # If 1D (single column or single row), ensure it's 2D
        if data.ndim == 1:
            # If it was a single column file, loadtxt returns 1D array of shape (rows,)
            # We want (1, rows)
            data = data.reshape(1, -1)
        else:
            data = data.T
            
        return data

    except Exception as e:
        print(f"Error reading file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing str_columns ---")

    # Create a dummy file
    dummy_file = "test_cols.txt"
    with open(dummy_file, "w") as f:
        f.write("; This is a comment\n")
        f.write("# Another comment\n")
        f.write("1.0 10.0 100.0\n")
        f.write("2.0 20.0 200.0\n")
        f.write("3.0 30.0 300.0\n")
        f.write("4.0 40.0 400.0\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = str_columns()

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read columns.")
        print(f"  Shape: {result.shape}")
        
        # Verification
        # Expected shape: (3, 4) -> 3 columns, 4 rows
        assert result.shape == (3, 4)
        
        # Check values
        # Column 0: 1, 2, 3, 4
        assert np.allclose(result[0], [1.0, 2.0, 3.0, 4.0])
        # Column 2: 100, 200, 300, 400
        assert np.allclose(result[2], [100.0, 200.0, 300.0, 400.0])
        
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
