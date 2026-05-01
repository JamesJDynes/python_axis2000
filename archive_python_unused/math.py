import numpy as np

def dimen(arr, n):
    """
    Returns the size of the nth (starting from 0) dimension of an array.
    
    Args:
        arr (np.ndarray or list): The input array.
        n (int): The dimension index to query.
        
    Returns:
        int: The size of the nth dimension, or 0 if the dimension doesn't exist.
    """
    arr = np.asarray(arr)
    shape = arr.shape
    if n < len(shape):
        return shape[n]
    else:
        return 0

def ncols(arr):
    """
    Returns the number of columns of an array.
    For a 2D array, this is the size of the second dimension.
    For a 1D array, it returns its length.
    
    Args:
        arr (np.ndarray or list): The input array.
        
    Returns:
        int: The number of columns.
    """
    arr = np.asarray(arr)
    if arr.ndim == 0:
        return 1
    elif arr.ndim == 1:
        return len(arr)
    else: # 2D or higher
        return arr.shape[1]

def nrows(arr):
    """
    Returns the number of rows of an array.
    For a 2D array, this is the size of the first dimension.
    For a 1D array, it is considered to have 1 row.
    
    Args:
        arr (np.ndarray or list): The input array.
        
    Returns:
        int: The number of rows.
    """
    arr = np.asarray(arr)
    if arr.ndim == 0:
        return 1
    elif arr.ndim == 1:
        return 1
    else: # 2D or higher
        return arr.shape[0]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing math functions ---")
    
    # Create test arrays
    vec_1d = np.arange(10)       # Shape: (10,)
    arr_2d = np.zeros((5, 8))   # Shape: (5, 8) -> 5 rows, 8 cols
    
    # --- Test dimen ---
    print("\nTesting dimen():")
    print(f"dimen(arr_2d, 0) -> {dimen(arr_2d, 0)} (Expected: 5)")
    print(f"dimen(arr_2d, 1) -> {dimen(arr_2d, 1)} (Expected: 8)")
    assert dimen(arr_2d, 0) == 5
    assert dimen(arr_2d, 1) == 8
    
    # --- Test ncols ---
    print("\nTesting ncols():")
    print(f"ncols(vec_1d) -> {ncols(vec_1d)} (Expected: 10)")
    print(f"ncols(arr_2d) -> {ncols(arr_2d)} (Expected: 8)")
    assert ncols(vec_1d) == 10
    assert ncols(arr_2d) == 8
    
    # --- Test nrows ---
    print("\nTesting nrows():")
    print(f"nrows(vec_1d) -> {nrows(vec_1d)} (Expected: 1)")
    print(f"nrows(arr_2d) -> {nrows(arr_2d)} (Expected: 5)")
    assert nrows(vec_1d) == 1
    assert nrows(arr_2d) == 5
    
    print("\nAll tests passed.")
