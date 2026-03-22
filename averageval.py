import numpy as np

def average_val(arr, val):
    """
    Projects from existing spectral data the value at a requested X-point.
    Essentially performs linear interpolation.
    
    This is a Python conversion of the IDL function AverageVal.
    
    :param arr: 2D array of energy and spectral data. 
                arr[0, :] are x-values (energy), arr[1, :] are y-values (data).
    :param val: The x-value (energy) at which to interpolate.
    :return: The interpolated y-value. Returns None if val is out of range.
    """
    
    # Ensure arr is a numpy array for easier handling
    arr = np.asarray(arr)
    
    # Check dimensions
    if arr.ndim != 2 or arr.shape[0] < 2:
        print("Error: Input array must be 2D with at least 2 rows (x and y).")
        return None
        
    x = arr[0, :]
    y = arr[1, :]
    
    # The original IDL code iterates through the array to find the interval.
    # In Python/NumPy, we can use np.interp for efficiency and robustness.
    # However, to strictly mimic the original logic (which returns only if within range):
    
    if val < x[0] or val > x[-1]:
        # Original code doesn't explicitly handle out of bounds, 
        # but the loop condition `while i NE length(arr)-1` implies it stops.
        # If it falls through, it returns None (implicitly in IDL, or 0/undefined).
        # Let's return None to indicate out of range.
        return None

    # Use numpy's interpolation
    ans = np.interp(val, x, y)
    
    return ans

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing average_val ---")
    
    # Create dummy data: y = 2x
    x_data = np.array([1.0, 2.0, 3.0, 4.0, 5.0])
    y_data = x_data * 2.0
    data_arr = np.vstack((x_data, y_data))
    
    test_val = 2.5
    result = average_val(data_arr, test_val)
    
    print(f"Data X: {x_data}")
    print(f"Data Y: {y_data}")
    print(f"Interpolating at X={test_val}")
    print(f"Result: {result}")
    
    expected = 2.5 * 2.0
    if result == expected:
        print("Test PASSED.")
    else:
        print(f"Test FAILED. Expected {expected}, got {result}")
        
    # Test out of bounds
    print("\nTesting out of bounds (X=6.0)...")
    res_oob = average_val(data_arr, 6.0)
    print(f"Result: {res_oob}")
