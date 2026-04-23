import numpy as np

def ax_dts(tmp):
    """
    Checks for doubles (float64) and converts to the equivalent singles (float32).
    Also handles 64-bit integers, converting them to 32-bit.
    
    This is a Python conversion of the IDL function AX_DTS.
    
    Args:
        tmp (any): The variable to convert. Can be a scalar or a numpy array.
        
    Returns:
        The same or a converted version of tmp.
    """
    
    # In Python, we can check the type directly, especially for NumPy arrays.
    # IDL Type 5: Double-precision floating-point
    # IDL Type 14: 64-bit long integer
    # IDL Type 15: 64-bit unsigned long integer
    
    # Python/NumPy equivalents:
    # float64 -> float32
    # int64 -> int32
    # uint64 -> uint32
    
    if isinstance(tmp, np.ndarray):
        dtype = tmp.dtype
        if dtype == np.float64:
            return tmp.astype(np.float32)
        elif dtype == np.int64:
            return tmp.astype(np.int32)
        elif dtype == np.uint64:
            return tmp.astype(np.uint32)
        else:
            return tmp
            
    elif isinstance(tmp, float):
        # Standard Python float is usually float64
        return np.float32(tmp)
        
    elif isinstance(tmp, int):
        # Standard Python int has arbitrary precision.
        # We can check if it fits within a 32-bit integer range.
        if -2147483648 <= tmp <= 2147483647:
            return np.int32(tmp)
        # If it's larger, converting might lose data, so we might not want to.
        # The original IDL code would likely wrap around or error on overflow
        # if converting a large 64-bit int to 32-bit.
        # For safety, we'll only convert if it fits.
        return tmp
        
    else:
        # For other types (strings, lists, etc.), return as is.
        return tmp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_dts ---")
    
    # Test 1: float64 scalar
    val1 = 3.1415926535
    print(f"Input: {val1} (type: {type(val1)})")
    res1 = ax_dts(val1)
    print(f"Output: {res1} (type: {type(res1)})")
    assert isinstance(res1, np.float32)
    
    # Test 2: float64 numpy array
    arr1 = np.array([1.0, 2.0, 3.0], dtype=np.float64)
    print(f"\nInput array dtype: {arr1.dtype}")
    res_arr1 = ax_dts(arr1)
    print(f"Output array dtype: {res_arr1.dtype}")
    assert res_arr1.dtype == np.float32
    
    # Test 3: int64 numpy array
    arr2 = np.array([10, 20, 30], dtype=np.int64)
    print(f"\nInput array dtype: {arr2.dtype}")
    res_arr2 = ax_dts(arr2)
    print(f"Output array dtype: {res_arr2.dtype}")
    assert res_arr2.dtype == np.int32
    
    # Test 4: uint64 numpy array
    arr3 = np.array([10, 20, 30], dtype=np.uint64)
    print(f"\nInput array dtype: {arr3.dtype}")
    res_arr3 = ax_dts(arr3)
    print(f"Output array dtype: {res_arr3.dtype}")
    assert res_arr3.dtype == np.uint32
    
    # Test 5: A type that should not be converted (float32)
    arr4 = np.array([1.0], dtype=np.float32)
    print(f"\nInput array dtype: {arr4.dtype}")
    res_arr4 = ax_dts(arr4)
    print(f"Output array dtype: {res_arr4.dtype}")
    assert res_arr4.dtype == np.float32
    
    print("\nAll tests passed.")
