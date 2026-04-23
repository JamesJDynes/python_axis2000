import numpy as np
import os

# Import helper functions
try:
    from parsestring import parsestring
except ImportError:
    print("Warning: 'parsestring.py' not found. Using a placeholder.")
    def parsestring(s):
        # Placeholder: splits string into floats
        try:
            return np.array([float(x) for x in s.split()])
        except ValueError:
            return None

def text_read1(fname, print_header=False):
    """
    Reads simple text files consisting of 1 block plus a header.

    This is a Python conversion of the IDL function TEXT_READ1.

    Args:
        fname (str): The path to the text file.
        print_header (bool): If True, print header information.

    Returns:
        np.ndarray: The data read from the file, or None on failure.
                    Shape is (n_columns, n_rows) to match IDL.
    """
    if not os.path.exists(fname):
        print(f"Error: File '{fname}' not found.")
        return None

    data_rows = []
    header_lines = []
    
    try:
        with open(fname, 'r') as f:
            # Read line by line
            for line in f:
                s = line.strip()
                if not s: continue

                # Parse the line
                fa = parsestring(s)
                
                # Check if it's data (array of numbers) or header
                if fa is not None and len(fa) > 0:
                    # It's data
                    data_rows.append(fa)
                    if print_header:
                        print(f"           {len(data_rows)-1}    {fa}")
                else:
                    # It's header
                    header_lines.append(s)
                    if print_header:
                        print(s)
        
        if not data_rows:
            print("No numeric data found in file.")
            return None

        # Convert to numpy array
        # data_rows is a list of arrays (rows).
        # np.array(data_rows) gives shape (n_rows, n_cols).
        # IDL returns (n_cols, n_rows).
        ans = np.array(data_rows).T
        
        return ans

    except Exception as e:
        print(f"Error reading file: {e}")
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing text_read1 ---")

    # Create a dummy file
    dummy_file = "test_read1.txt"
    with open(dummy_file, "w") as f:
        f.write("Header line 1\n")
        f.write("Header line 2\n")
        f.write("1.0 2.0 3.0\n")
        f.write("4.0 5.0 6.0\n")
        f.write("7.0 8.0 9.0\n")
        f.write("Bad line\n") # Should be ignored or handled by parsestring

    # Run the function
    print("\nReading file...")
    result = text_read1(dummy_file, print_header=True)

    if result is not None:
        print("\nSuccessfully read data.")
        print(f"  Shape: {result.shape}")
        print(f"  Data:\n{result}")
        
        # Verification
        # Expected shape: (3, 3) -> 3 cols, 3 rows
        assert result.shape == (3, 3)
        assert result[0, 0] == 1.0
        assert result[2, 2] == 9.0
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
