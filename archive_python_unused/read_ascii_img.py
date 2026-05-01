import numpy as np
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def read_ascii_img(file=None, nof=False, xcol=None, ycol=None, zcol=None, skip=None, **kwargs):
    """
    Reads a generic ASCII file containing X, Y, Z columns and reconstructs a 2D image.
    """
    if not file:
        fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select ASCII Image File",
            filetypes=[("All files", fltr)]
        )
    if not file:
        return 0

    # --- Get Parameters from User if not provided ---
    if skip is None:
        skip = get_num(prompt='Number of header lines to skip', val=0)
    if xcol is None:
        xcol = get_num(prompt='Column # for X-axis (1-based)', val=1)
    if ycol is None:
        ycol = get_num(prompt='Column # for Y-axis (1-based)', val=2)
    if zcol is None:
        zcol = get_num(prompt='Column # for Z-axis (Intensity, 1-based)', val=3)

    if any(p is None for p in [skip, xcol, ycol, zcol]):
        print("Cancelled.")
        return 0

    # Convert to 0-based indices
    xcol, ycol, zcol = xcol - 1, ycol - 1, zcol - 1

    # --- Read Data ---
    try:
        data = np.loadtxt(file, skiprows=skip)
        x_data = data[:, xcol]
        y_data = data[:, ycol]
        z_data = data[:, zcol]
    except Exception as e:
        print(f"Error reading data from {file}: {e}")
        return 0

    # --- Reconstruct Image ---
    # Find the unique x and y coordinates to define the grid
    x_axis = np.unique(x_data)
    y_axis = np.unique(y_data)
    nx, ny = len(x_axis), len(y_axis)

    if nx * ny != len(z_data):
        print("Warning: Number of data points does not match grid size (nx * ny).")
        # Attempt to proceed, but the image may be distorted.

    # Create an empty image array (canvas)
    # The shape should be (nx, ny) for aXis convention
    d = np.zeros((nx, ny))

    # Create a mapping from coordinate value to index
    x_map = {val: i for i, val in enumerate(x_axis)}
    y_map = {val: i for i, val in enumerate(y_axis)}

    # Fill the image array
    for i in range(len(z_data)):
        ix = x_map.get(x_data[i])
        iy = y_map.get(y_data[i])
        if ix is not None and iy is not None:
            d[ix, iy] = z_data[i]

    # --- Create aXis Structure ---
    s = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': d,
        'dl': f"ASCII Image: {os.path.basename(file)}"
    }

    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_ascii_img ---")

    # Create a dummy ASCII file (3x2 image)
    dummy_file = "test_ascii.txt"
    with open(dummy_file, "w") as f:
        f.write("Header Line 1\n")
        f.write("X_pos Y_pos Intensity\n")
        f.write("10 100 1\n")
        f.write("20 100 2\n")
        f.write("30 100 3\n")
        f.write("10 200 4\n")
        f.write("20 200 5\n")
        f.write("30 200 6\n")

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Simulate user entering parameters
    user_inputs = iter([2, 1, 2, 3]) # skip, xcol, ycol, zcol
    simpledialog.askinteger = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    result = read_ascii_img()

    if result:
        print("\nSuccessfully read and reconstructed ASCII image.")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Reconstructed data:\n{result['d']}")

        # Verification
        assert result['d'].shape == (3, 2)
        assert np.allclose(result['x'], [10, 20, 30])
        assert np.allclose(result['y'], [100, 200])
        # Check a value: at x=30 (ix=2), y=200 (iy=1), z should be 6
        assert result['d'][2, 1] == 6
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
