import numpy as np

def parse_string(s):
    """
    Parses a string into a list of numbers.
    Returns None if the string contains non-numeric data.
    """
    try:
        # Split by whitespace and try to convert each part to a float
        parts = s.split()
        if not parts:
            return None
        numbers = [float(x) for x in parts]
        return numbers
    except ValueError:
        return None

def chk_file_blocks(fname):
    """
    Looks in file (fname), counts the number of "blocks" of data, where
    a block is a (r x c) block of numbers.
    
    Args:
        fname (str): The path to the file to check.
        
    Returns:
        np.ndarray or int: If blocks are found, returns a (b, 3) array where:
                           - column 0 is the number of rows
                           - column 1 is the number of columns
                           - column 2 is the starting row index (0-based)
                           Returns 0 if no blocks are found.
    """
    
    try:
        with open(fname, 'r') as f:
            lines = f.readlines()
    except IOError:
        print(f"Error: Could not open file {fname}")
        return 0

    bcnt = -1
    col = -1
    row = 0
    barr = np.zeros((100, 3), dtype=int)
    
    for lcnt, line in enumerate(lines):
        line = line.strip()
        numbers = parse_string(line)
        
        if numbers is not None:
            # Line contains numbers
            num_cols = len(numbers)
            
            if num_cols != col:
                # New block size found
                # Setup next block
                row = 1
                col = num_cols
                bcnt += 1
                if bcnt >= len(barr):
                    # Resize array if needed (doubling size strategy)
                    new_barr = np.zeros((len(barr) * 2, 3), dtype=int)
                    new_barr[:len(barr)] = barr
                    barr = new_barr
                    
                barr[bcnt, 0] = row
                barr[bcnt, 1] = col
                barr[bcnt, 2] = lcnt
            else:
                # Continuation of previous block
                row += 1
                barr[bcnt, 0] = row
        else:
            # Non-numerical line found, indicates end of block and maybe new one
            if col > 0:
                # End of previous block
                barr[bcnt, 0] = row
                barr[bcnt, 1] = col
            
            col = -1
            row = 0
            
    if bcnt >= 0:
        return barr[:bcnt+1]
    else:
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing chk_file_blocks ---")
    
    # Create a dummy file with blocks
    dummy_file = "test_blocks.txt"
    with open(dummy_file, "w") as f:
        f.write("Header line\n")
        f.write("1.0 2.0 3.0\n") # Block 1: 2 rows, 3 cols, start line 1
        f.write("4.0 5.0 6.0\n")
        f.write("Text separator\n")
        f.write("10.0 20.0\n")   # Block 2: 3 rows, 2 cols, start line 4
        f.write("30.0 40.0\n")
        f.write("50.0 60.0\n")
        
    result = chk_file_blocks(dummy_file)
    
    print("Result:")
    print(result)
    
    # Verify
    if isinstance(result, np.ndarray):
        assert result.shape == (2, 3)
        # Block 1
        assert result[0, 0] == 2 # rows
        assert result[0, 1] == 3 # cols
        assert result[0, 2] == 1 # start line
        # Block 2
        assert result[1, 0] == 3 # rows
        assert result[1, 1] == 2 # cols
        assert result[1, 2] == 4 # start line
        print("Test passed.")
    else:
        print("Test failed: No blocks found.")
        
    # Cleanup
    import os
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
