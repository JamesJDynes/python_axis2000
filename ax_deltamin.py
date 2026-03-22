import numpy as np

def ax_deltamin(x):
    """
    Returns the smallest non-zero spacing in a 1D array.
    
    This is a Python conversion of the IDL function AX_DELTAMIN.
    
    Args:
        x (list or np.ndarray): A 1D array of numbers.
        
    Returns:
        float: The minimum spacing, or the first element if the array has
               fewer than two elements.
    """
    
    # Ensure x is a numpy array for efficient operations
    x = np.asarray(x)
    
    if x.size < 2:
        return x[0] if x.size == 1 else 0.0

    # Calculate the absolute differences between consecutive elements
    diffs = np.abs(np.diff(x))
    
    # Find all non-zero differences
    non_zero_diffs = diffs[diffs > 0]
    
    # Return the minimum of the non-zero differences
    if non_zero_diffs.size > 0:
        return np.min(non_zero_diffs)
    else:
        # This case occurs if all elements are the same
        return 0.0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_deltamin ---")
    
    # Test 1: Simple case
    arr1 = [1, 2, 4, 7]
    print(f"Array: {arr1}")
    print(f"Min spacing: {ax_deltamin(arr1)}")
    assert ax_deltamin(arr1) == 1.0
    
    # Test 2: Unordered array
    arr2 = [10, 5, 8, 8.5]
    print(f"\nArray: {arr2}")
    print(f"Min spacing: {ax_deltamin(arr2)}")
    assert ax_deltamin(arr2) == 0.5
    
    # Test 3: Array with duplicate values
    arr3 = [1, 5, 5, 8]
    print(f"\nArray: {arr3}")
    print(f"Min spacing: {ax_deltamin(arr3)}")
    assert ax_deltamin(arr3) == 3.0
    
    # Test 4: Single element array
    arr4 = [100]
    print(f"\nArray: {arr4}")
    print(f"Min spacing: {ax_deltamin(arr4)}")
    assert ax_deltamin(arr4) == 100.0
    
    # Test 5: All elements are the same
    arr5 = [5, 5, 5, 5]
    print(f"\nArray: {arr5}")
    print(f"Min spacing: {ax_deltamin(arr5)}")
    assert ax_deltamin(arr5) == 0.0
    
    print("\nAll tests passed.")
