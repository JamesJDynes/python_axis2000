import numpy as np

def length(vec):
    """
    Returns the length of the largest dimension of a vector or array.
    
    This is a Python conversion of the IDL function LENGTH.
    
    Args:
        vec (np.ndarray or list): The input vector or array.
        
    Returns:
        int: The size of the largest dimension of the input array.
    """
    
    # Ensure the input is a numpy array to get its shape
    arr = np.asarray(vec)
    
    # arr.shape is a tuple of the dimensions
    if not arr.shape:
        # This is a scalar
        return 1
    else:
        # Return the maximum value in the shape tuple
        return max(arr.shape)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing length ---")
    
    # Test 1: 1D array
    vec1 = [1, 2, 3, 4, 5]
    len1 = length(vec1)
    print(f"Input: {vec1} -> Length: {len1} (Expected: 5)")
    assert len1 == 5
    
    # Test 2: 2D array (numpy)
    vec2 = np.zeros((10, 3))
    len2 = length(vec2)
    print(f"Input: 10x3 array -> Length: {len2} (Expected: 10)")
    assert len2 == 10
    
    # Test 3: 3D array
    vec3 = np.zeros((4, 8, 2))
    len3 = length(vec3)
    print(f"Input: 4x8x2 array -> Length: {len3} (Expected: 8)")
    assert len3 == 8
    
    # Test 4: Scalar
    vec4 = 100
    len4 = length(vec4)
    print(f"Input: {vec4} (scalar) -> Length: {len4} (Expected: 1)")
    assert len4 == 1
    
    print("\nAll tests passed.")
