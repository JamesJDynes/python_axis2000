import numpy as np
from tkinter import filedialog
import os

def read_energies(file=None, nof=False):
    """
    Reads a simple text file containing a list of energy values (one per line).

    This is a Python conversion of the IDL procedure read_energies.

    Args:
        file (str, optional): The path to the text file. If not provided,
                              a dialog is opened.
        nof (bool): If True, the file dialog filter is set to '*.*'.

    Returns:
        np.ndarray: A 1D NumPy array of the energy values, or 0 on failure.
    """
    if not file:
        fltr = "*.txt"
        if nof:
            fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select Energy file",
            filetypes=[("Text files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        # numpy.loadtxt is perfect for reading a simple column of numbers.
        energies = np.loadtxt(file)
        return energies

    except Exception as e:
        print(f"Error reading energy file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_energies ---")

    # Create a dummy energy file
    dummy_file = "test_energies.txt"
    with open(dummy_file, "w") as f:
        f.write("280.1\n")
        f.write("285.5\n")
        f.write("290.3\n")
        f.write("300.0\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = read_energies()

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read energies.")
        print(f"  Result: {result}")

        # Verification
        expected = np.array([280.1, 285.5, 290.3, 300.0])
        assert result.shape == (4,)
        assert np.allclose(result, expected)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
