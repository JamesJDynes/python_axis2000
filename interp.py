import numpy as np

def interp(y, x, x_new):
    """
    Performs linear interpolation of a function.
    
    This function is a wrapper around numpy.interp to provide a similar
    calling signature to IDL's INTERPOL function: Y_new = INTERPOL(Y, X, X_new).
    
    It finds the value of a function Y'(X_new) at points X_new, given the
    original function Y(X) at points X.
    
    Args:
        y (np.ndarray): The y-coordinates of the original data points.
        x (np.ndarray): The x-coordinates of the original data points.
                        Must be monotonically increasing.
        x_new (np.ndarray): The x-coordinates at which to evaluate the
                            interpolated values.
                            
    Returns:
        np.ndarray: The interpolated y-values corresponding to x_new.
    """
    
    # numpy.interp expects the arguments in the order (x_new, x, y)
    return np.interp(x_new, x, y)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing interp (numpy.interp wrapper) ---")
    
    # 1. Define original data points
    original_x = np.array([0.0, 1.0, 2.0, 3.0, 4.0])
    original_y = np.array([0.0, 2.0, 1.0, 3.0, 0.0])
    
    # 2. Define new x-points for interpolation
    new_x = np.array([0.5, 1.5, 2.5, 3.5])
    
    # 3. Run the function
    new_y = interp(original_y, original_x, new_x)
    
    print(f"Original X: {original_x}")
    print(f"Original Y: {original_y}")
    print(f"New X:      {new_x}")
    print(f"New Y:      {new_y}")
    
    # 4. Verify results
    # At x=0.5, y should be halfway between 0 and 2 -> 1.0
    # At x=1.5, y should be halfway between 2 and 1 -> 1.5
    # At x=2.5, y should be halfway between 1 and 3 -> 2.0
    # At x=3.5, y should be halfway between 3 and 0 -> 1.5
    expected_y = np.array([1.0, 1.5, 2.0, 1.5])
    
    assert np.allclose(new_y, expected_y)
    print("\nTest passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot(original_x, original_y, 'o-', label='Original Data')
        plt.plot(new_x, new_y, 'x', label='Interpolated Points', markersize=10)
        plt.title("Interpolation Test")
        plt.xlabel("X")
        plt.ylabel("Y")
        plt.legend()
        plt.grid(True)
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Skipping visual test.")
