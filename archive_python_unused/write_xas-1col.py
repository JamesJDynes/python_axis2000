import numpy as np
import os

def write_xas_1col(filename, y_data):
    """
    Writes a 1D spectrum (Y-values only) to a single-column ASCII file.

    This is a Python conversion of the IDL procedure WRITE_XAS-1COL.

    Args:
        filename (str): The path to the output file.
        y_data (list or np.ndarray): The Y-axis (intensity) data array.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    if y_data is None:
        print("Error: No data provided.")
        return

    try:
        # np.savetxt can write a 1D array to a single column by default.
        # We specify a newline delimiter to ensure one value per line.
        np.savetxt(filename, y_data, fmt='%.6g', newline='\n')
        
        print(f"Single-column spectrum successfully written to '{filename}'")

    except Exception as e:
        print(f"Error writing file '{filename}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_xas_1col ---")

    test_file = "test_spectrum_1col.txt"
    y_data = np.array([100.1, 200.2, 150.3, 250.4])

    # Run the function
    write_xas_1col(test_file, y_data)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(test_file):
        # Read back using np.loadtxt
        read_data = np.loadtxt(test_file)
        
        print(f"  Original: {y_data}")
        print(f"  Read back: {read_data}")
        
        assert np.allclose(read_data, y_data)
        print("Test passed: File content is correct.")
        
        # Cleanup
        os.remove(test_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
