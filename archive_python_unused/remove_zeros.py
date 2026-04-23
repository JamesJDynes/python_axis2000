import numpy as np

def remove_zeros(array_in):
    """
    Removes any zero values from a 1-D NumPy array.

    This is a Python conversion of the IDL function REMOVE_ZEROS.

    Args:
        array_in (np.ndarray): A 1-D NumPy array.

    Returns:
        np.ndarray: A new array with the zero values removed.
    """
    if not isinstance(array_in, np.ndarray):
        print("Error: Input must be a NumPy array.")
        return None

    # Use boolean indexing to select elements that are not equal to 0
    return array_in[array_in != 0]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing remove_zeros ---")

    # --- Test 1: Mixed zeros and non-zeros ---
    print("\n1. Testing with mixed values...")
    test_array1 = np.array([1, 0, 2.5, 0, -3, 0.0])
    result1 = remove_zeros(test_array1)
    print(f"  Input:  {test_array1}")
    print(f"  Result: {result1}")
    expected1 = np.array([1, 2.5, -3])
    assert np.array_equal(result1, expected1)
    print("  Test 1 passed.")

    # --- Test 2: All zeros ---
    print("\n2. Testing with an all-zero array...")
    test_array2 = np.array([0, 0, 0, 0])
    result2 = remove_zeros(test_array2)
    print(f"  Input:  {test_array2}")
    print(f"  Result: {result2}")
    expected2 = np.array([])
    assert np.array_equal(result2, expected2)
    print("  Test 2 passed.")

    # --- Test 3: No zeros ---
    print("\n3. Testing with an array containing no zeros...")
    test_array3 = np.array([10, 20, 30, 40])
    result3 = remove_zeros(test_array3)
    print(f"  Input:  {test_array3}")
    print(f"  Result: {result3}")
    expected3 = np.array([10, 20, 30, 40])
    assert np.array_equal(result3, expected3)
    print("  Test 3 passed.")
    
    # --- Test 4: Empty array ---
    print("\n4. Testing with an empty array...")
    test_array4 = np.array([])
    result4 = remove_zeros(test_array4)
    print(f"  Input:  {test_array4}")
    print(f"  Result: {result4}")
    expected4 = np.array([])
    assert np.array_equal(result4, expected4)
    print("  Test 4 passed.")

    print("\nTest complete.")
