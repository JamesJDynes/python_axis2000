import numpy as np
import os

def write_stxm(filename, data):
    """
    Writes a 2D image to a simple ASCII file.

    This is a Python conversion of the IDL procedure WRITE_STXM.

    Format:
    Line 1: n_cols n_rows
    Subsequent lines: Image data, one row per line.

    Args:
        filename (str): The path to the output file.
        data (np.ndarray): The 2D image data to write.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    if not isinstance(data, np.ndarray) or data.ndim != 2:
        print("Error: Input data must be a 2D NumPy array.")
        return

    try:
        with open(filename, 'w') as f:
            # Get dimensions
            # In IDL, a 2D array is often (cols, rows).
            # In NumPy, it's (rows, cols).
            # Let's assume the input 'data' is (rows, cols).
            n_rows, n_cols = data.shape
            
            # Line 1: Header with dimensions
            f.write(f"{n_cols} {n_rows}\n")
            
            # Subsequent lines: Image data
            # np.savetxt is perfect for this.
            np.savetxt(f, data, fmt='%.6g')
            
        print(f"STXM ASCII file successfully written to '{filename}'")

    except Exception as e:
        print(f"Error writing file '{filename}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_stxm ---")

    test_file = "test_stxm.txt"
    # Create a 3x4 image (3 rows, 4 cols)
    test_data = np.arange(12).reshape(3, 4)

    # Run the function
    write_stxm(test_file, test_data)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(test_file):
        with open(test_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        # Check header
        header = lines[0].split()
        assert int(header[0]) == 4 # n_cols
        assert int(header[1]) == 3 # n_rows
        
        # Check data
        # The second data line should be the second row of the array
        data_line_2 = lines[2].split()
        expected_row_2 = ["4.000000", "5.000000", "6.000000", "7.000000"]
        # Note: np.savetxt might format differently, so we check values
        assert np.allclose([float(x) for x in data_line_2], [4, 5, 6, 7])
        
        print("Test passed: File content is correct.")
        
        # Cleanup
        os.remove(test_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
