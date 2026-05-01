import numpy as np
from tkinter import filedialog

def read_csv(file=None, xcol=1, ycol=2, skip=0, **kwargs):
    """
    Reads a 2-column spectrum from a comma-separated value (*.csv) file.

    This is a Python conversion of the IDL procedure read_csv.

    Args:
        file (str, optional): The path to the CSV file. If not provided, a
                              dialog is opened.
        xcol (int): The column number (1-based) for the X-axis data.
        ycol (int): The column number (1-based) for the Y-axis data.
        skip (int): The number of header lines to skip at the beginning of the file.

    Returns:
        np.ndarray: A 2xN NumPy array where the first row is the X-axis
                    and the second row is the Y-axis, or 0 on failure.
    """
    if not file:
        file = filedialog.askopenfilename(
            title="Select CSV file",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        # Use numpy.loadtxt for efficient CSV parsing.
        # It can handle skipping headers, specifying columns, and delimiters.
        # We use transpose=True to get data in column-major order.
        data = np.loadtxt(
            file,
            delimiter=',',
            skiprows=skip,
            usecols=(xcol - 1, ycol - 1), # Convert 1-based to 0-based index
            transpose=True
        )
        
        # Ensure the output is always 2xN, even if only one row is read
        if data.ndim == 1:
            # This can happen if the CSV has only one row of data
            data = data.reshape(2, -1)
            
        return data

    except Exception as e:
        print(f"Error reading CSV file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_csv ---")

    # Create a dummy CSV file
    dummy_file = "test.csv"
    with open(dummy_file, "w") as f:
        f.write("Header Line 1\n")
        f.write("Index,Energy,Signal,Other\n")
        f.write("0,280.1,100,99\n")
        f.write("1,281.2,110,98\n")
        f.write("2,282.3,120,97\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function, reading columns 2 (Energy) and 3 (Signal)
    # and skipping 2 header lines.
    result = read_csv(skip=2, xcol=2, ycol=3)

    if isinstance(result, np.ndarray):
        print("\nSuccessfully read CSV file.")
        print(f"  Result shape: {result.shape}")
        print(f"  X-axis data: {result[0]}")
        print(f"  Y-axis data: {result[1]}")

        # Verification
        expected_x = np.array([280.1, 281.2, 282.3])
        expected_y = np.array([100, 110, 120])
        
        assert result.shape == (2, 3)
        assert np.allclose(result[0], expected_x)
        assert np.allclose(result[1], expected_y)
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    import os
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
