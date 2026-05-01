import numpy as np
from tkinter import filedialog
import os

def read_numbers(file=None, nof=False, **kwargs):
    """
    Reads a simple text file containing a list of numbers (one per line).

    This is a Python conversion of the IDL procedure read_numbers.

    Args:
        file (str, optional): The path to the text file. If not provided,
                              a dialog is opened.
        nof (bool): If True, the file dialog filter is set to '*.*'.

    Returns:
        np.ndarray: A 1D NumPy array of the numbers, or 0 on failure.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select file with numbers",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    try:
        # numpy.loadtxt is perfect for reading a simple column of numbers.
        numbers = np.loadtxt(file)
        return numbers

    except Exception as e:
        print(f"Error reading numbers file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_numbers ---")

    # Create a dummy numbers file
    dummy_file = "test_numbers.txt"
    with open(dummy_file, "w") as f:
        f.write("10.1\n")
        f.write("20.5\n")
        f.write("30.3\n")
        f.write("40.0\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_numbers()

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read numbers.")
        print(f"  Result: {result}")

        # Verification
        expected = np.array([10.1, 20.5, 30.3, 40.0])
        assert result.shape == (4,)
        assert np.allclose(result, expected)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
