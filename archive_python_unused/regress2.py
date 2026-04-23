import numpy as np

def regress2(x, y):
    """
    Performs a simple linear regression on X and Y data.

    This is a Python conversion of the IDL function REGRESS2. It uses
    numpy.polyfit for a robust and standard implementation.

    Args:
        x (np.ndarray): The independent variable data points.
        y (np.ndarray): The dependent variable data points.

    Returns:
        dict: An aXis '1d' data structure where the data array 'd' contains
              the slope and intercept of the best-fit line, i.e., [slope, intercept].
              Returns 0 on failure.
    """
    if not isinstance(x, np.ndarray) or not isinstance(y, np.ndarray):
        print("Error: Input must be NumPy arrays.")
        return 0
    if len(x) != len(y) or len(x) < 2:
        print("Error: Input arrays must have the same length and at least 2 points.")
        return 0

    try:
        # np.polyfit with degree 1 performs a linear regression.
        # It returns the coefficients [slope, intercept].
        coeffs = np.polyfit(x, y, 1)
        
        slope = coeffs[0]
        intercept = coeffs[1]
        
        # Create the aXis structure
        s = {
            't': '1d',
            'x': np.array([0., 1.]),  # Dummy x-axis
            'd': np.array([slope, intercept]),
            'xl': 'coefficient',
            'yl': 'value',
            'dl': 'linear regression'
        }
        
        return s

    except Exception as e:
        print(f"Error during regression: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing regress2 ---")

    # Create some sample data that lies on a line: y = 2x + 5
    x_data = np.array([0, 1, 2, 3, 4, 5])
    y_data = 2 * x_data + 5
    
    print(f"Input X: {x_data}")
    print(f"Input Y: {y_data}")

    # Run the function
    result = regress2(x_data, y_data)

    if result:
        slope = result['d'][0]
        intercept = result['d'][1]
        
        print(f"\nCalculated Slope: {slope:.4f}")
        print(f"Calculated Intercept: {intercept:.4f}")

        # Verification
        assert np.isclose(slope, 2.0)
        assert np.isclose(intercept, 5.0)
        print("\nTest passed.")
    else:
        print("\nTest failed.")

    print("\nTest complete.")
