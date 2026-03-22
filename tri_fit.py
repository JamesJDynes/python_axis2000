import numpy as np

def tri_fit(x, y):
    """
    Fits 3 data pairs to y = a + bx + cx^2, returning the coefficients
    and the x-position of the peak (inflection point).

    This is a Python conversion of the IDL procedure TRI_FIT.
    It uses numpy.polyfit for a more robust and general solution.

    Args:
        x (list or np.ndarray): A list/array of 3 x-values.
        y (list or np.ndarray): A list/array of 3 y-values.

    Returns:
        tuple: A tuple containing (fit, xpeak), where:
               fit (np.ndarray): The coefficients [a, b, c].
               xpeak (float): The x-position of the peak.
               Returns (None, None) on failure.
    """
    if len(x) != 3 or len(y) != 3:
        print("tri_fit: need X, Y triplets")
        return None, None

    try:
        # Use numpy.polyfit to fit a 2nd degree polynomial (y = c*x^2 + b*x + a)
        # Note: polyfit returns coefficients from highest power to lowest.
        coeffs = np.polyfit(x, y, 2)
        
        c, b, a = coeffs
        
        # The coefficients are returned in the order [c, b, a]
        # We want to return them as [a, b, c] to match the IDL output.
        fit = np.array([a, b, c])
        
        # The peak of a parabola y = cx^2 + bx + a is at x = -b / (2c)
        if c == 0:
            print("Cannot find xpeak (c=0, not a parabola).")
            xpeak = 0.0
        else:
            xpeak = -b / (2.0 * c)
            
        return fit, xpeak

    except Exception as e:
        print(f"Error during fitting: {e}")
        return None, None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing tri_fit ---")

    # Create sample data for a parabola: y = 2x^2 - 8x + 5
    # Peak should be at x = -(-8) / (2*2) = 8 / 4 = 2
    # Coefficients (a,b,c) should be (5, -8, 2)
    x_data = np.array([1, 2, 3])
    y_data = 2 * x_data**2 - 8 * x_data + 5
    # y_data = [2-8+5, 8-16+5, 18-24+5] = [-1, -3, -1]
    
    print(f"Input X: {x_data}")
    print(f"Input Y: {y_data}")

    # Run the function
    fit_coeffs, peak_x = tri_fit(x_data, y_data)

    if fit_coeffs is not None:
        print(f"\nFit coefficients [a, b, c]: {fit_coeffs}")
        print(f"Calculated peak position (xpeak): {peak_x}")

        # Verification
        expected_coeffs = np.array([5.0, -8.0, 2.0])
        assert np.allclose(fit_coeffs, expected_coeffs)
        assert np.isclose(peak_x, 2.0)
        
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
