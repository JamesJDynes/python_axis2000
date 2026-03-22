import numpy as np
from tkinter import simpledialog, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    # Ensure a root window exists for the dialog, but keep it hidden.
    root = Tk()
    root.withdraw()
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def randomfile():
    """
    Generates a 2D array of random numbers and returns it as an aXis structure.

    This is a Python conversion of the IDL function RANDOMFILE.
    """
    # Get dimensions from user
    nx = get_num(prompt='nx', val=100)
    ny = get_num(prompt='ny', val=100)

    if nx is None or ny is None or nx <= 0 or ny <= 0:
        print("Invalid dimensions provided.")
        return 0

    # Generate random data
    # IDL's randomu(seed, nx, ny) creates uniform random numbers.
    # np.random.rand(ny, nx) is the equivalent. Note the shape order.
    d = np.random.rand(ny, nx)

    # Transpose to match aXis convention (nx, ny)
    d_transposed = d.T

    # Create axes
    x = np.arange(nx)
    y = np.arange(ny)

    # Create the aXis structure
    s = {
        't': '2d',
        'x': x,
        'y': y,
        'd': d_transposed,
        'xl': 'x-pixels',
        'yl': 'y-pixels',
        'dl': f'random file ({nx}x{ny})'
    }

    return s

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing randomfile ---")

    # Mock the user input dialog
    # Simulate user entering 50 for nx and 60 for ny
    user_inputs = iter([50, 60])
    simpledialog.askinteger = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    result = randomfile()

    if result != 0:
        print("\nSuccessfully generated random file structure.")
        print(f"  Label: {result['dl']}")
        print(f"  Data shape: {result['d'].shape}")

        # Verification
        assert result['t'] == '2d'
        assert result['d'].shape == (50, 60)
        assert len(result['x']) == 50
        assert len(result['y']) == 60
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
