import numpy as np
import os

def write_cts(filename, x, y):
    """
    Writes a spectrum to a file in counts format.

    This is a Python conversion of the IDL procedure WRITE_CTS.

    Format:
    Line 1: Number of points
    Line 2: X-axis values (space-separated)
    Line 3: Y-axis values (space-separated)

    Args:
        filename (str): The path to the output file.
        x (list or np.ndarray): The X-axis data array.
        y (list or np.ndarray): The Y-axis data array.
    """
    if len(x) != len(y):
        print("Error: X and Y arrays must have the same length.")
        return

    if not filename:
        print("Error: No filename provided.")
        return

    try:
        with open(filename, 'w') as f:
            # Line 1: Number of points
            n_points = len(x)
            f.write(f"{n_points}\n")

            # Line 2: X-axis data
            x_str = ' '.join(map(str, x))
            f.write(f"{x_str}\n")

            # Line 3: Y-axis data
            y_str = ' '.join(map(str, y))
            f.write(f"{y_str}\n")
            
        print(f"Spectrum successfully written to '{filename}'")

    except Exception as e:
        print(f"Error writing file '{filename}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing write_cts ---")

    test_file = "test_spectrum.cts"
    x_data = np.array([1.1, 2.2, 3.3, 4.4])
    y_data = np.array([100, 200, 150, 250])

    # Run the function
    write_cts(test_file, x_data, y_data)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(test_file):
        with open(test_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        assert len(lines) == 3
        assert int(lines[0]) == 4
        assert lines[1] == "1.1 2.2 3.3 4.4"
        assert lines[2] == "100 200 150 250"
        
        print("Test passed: File content is correct.")
        
        # Cleanup
        os.remove(test_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
