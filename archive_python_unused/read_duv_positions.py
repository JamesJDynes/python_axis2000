import numpy as np
from tkinter import filedialog
import os

def read_duv_positions(file=None, nof=False):
    """
    Reads a DUV microscope log file and extracts X, Y stage positions.

    This function searches for lines containing "Stage position" and parses
    the 4th and 5th space-separated values on that line as X and Y coordinates.

    Args:
        file (str, optional): The path to the log file. If not provided,
                              a dialog is opened.
        nof (bool): If True, the file dialog filter is set to '*.*'.

    Returns:
        np.ndarray: A 2xN NumPy array where the first row is X-positions and
                    the second row is Y-positions, or 0 on failure.
    """
    if not file:
        fltr = "*.log"
        if nof:
            fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select DUV Log file",
            filetypes=[("Log files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    x_coords = []
    y_coords = []

    try:
        with open(file, 'r') as f:
            for line in f:
                if "Stage position" in line:
                    parts = line.split()
                    # The IDL code uses parts(3) and parts(4), which are the
                    # 4th and 5th elements (0-indexed in Python).
                    if len(parts) > 4:
                        try:
                            x = float(parts[3])
                            y = float(parts[4])
                            x_coords.append(x)
                            y_coords.append(y)
                        except (ValueError, IndexError):
                            # Ignore lines where conversion fails or parts don't exist
                            continue
        
        if not x_coords:
            print("No 'Stage position' lines with valid coordinates found.")
            return 0
            
        # Return as a 2xN numpy array
        return np.array([x_coords, y_coords])

    except Exception as e:
        print(f"Error reading DUV log file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_duv_positions ---")

    # Create a dummy log file that matches the expected parsing logic
    dummy_file = "test_duv.log"
    with open(dummy_file, "w") as f:
        f.write("Log entry 1\n")
        f.write("CMD Stage position X Y 10.5 20.5\n")
        f.write("Log entry 2\n")
        f.write("CMD Stage position X Y 11.6 21.6\n")
        f.write("Log entry 3\n")
        f.write("CMD Stage position X Y 12.7 22.7\n")
        f.write("This line also has Stage position but not the numbers\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_duv_positions()

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read DUV positions.")
        print(f"  Result shape: {result.shape}")
        print(f"  Result data:\n{result}")

        # Verification
        expected = np.array([[10.5, 11.6, 12.7], [20.5, 21.6, 22.7]])
        assert result.shape == (2, 3)
        assert np.allclose(result, expected)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
