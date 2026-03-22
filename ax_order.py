import numpy as np

def ax_order(tmp):
    """
    Sorts a 1D or 2D data structure based on its X-axis values.
    
    This is a Python conversion of the IDL function AX_ORDER.
    
    Args:
        tmp (dict): An aXis data structure (1D or 2D).
        
    Returns:
        dict: The sorted data structure.
    """
    
    if not isinstance(tmp, dict) or 'x' not in tmp:
        print("ax_order: Input must be a structure with an 'x' field.")
        return tmp
        
    x = tmp['x']
    
    # Check if the x-axis is already sorted
    if np.all(np.diff(x) >= 0):
        return tmp # Already sorted, no action needed
        
    print("Sorting data structure by x-axis...")
    
    # Get the indices that would sort the x-axis
    sort_indices = np.argsort(x)
    
    # Create a new sorted structure
    sorted_tmp = tmp.copy()
    
    # Sort all relevant arrays based on the indices
    sorted_tmp['x'] = tmp['x'][sort_indices]
    
    if tmp.get('t') == '1d':
        if 'd' in tmp:
            sorted_tmp['d'] = tmp['d'][sort_indices]
        if 'dn' in tmp:
            sorted_tmp['dn'] = tmp['dn'][sort_indices]
            
    elif tmp.get('t') == '2d':
        # For 2D data, sort the columns (the x-dimension)
        if 'd' in tmp:
            # Assuming tmp['d'] is (rows, cols) in numpy
            # We need to sort along the columns axis (axis=1)
            sorted_tmp['d'] = tmp['d'][:, sort_indices]
            
    return sorted_tmp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_order ---")
    
    # Test 1: 1D Spectrum
    print("\n1. Testing 1D Spectrum...")
    x_1d = np.array([3.0, 1.0, 4.0, 2.0])
    d_1d = np.array([30, 10, 40, 20])
    spec1d = {'t': '1d', 'x': x_1d, 'd': d_1d}
    
    print(f"Original X: {spec1d['x']}")
    print(f"Original D: {spec1d['d']}")
    
    sorted_spec = ax_order(spec1d)
    
    print(f"Sorted X:   {sorted_spec['x']}")
    print(f"Sorted D:   {sorted_spec['d']}")
    
    assert np.array_equal(sorted_spec['x'], np.array([1.0, 2.0, 3.0, 4.0]))
    assert np.array_equal(sorted_spec['d'], np.array([10, 20, 30, 40]))
    print("1D Test PASSED.")
    
    # Test 2: 2D Image
    print("\n2. Testing 2D Image...")
    x_2d = np.array([30, 10, 40, 20])
    y_2d = np.arange(3)
    # Create data where column value matches x-axis value
    d_2d = np.array([
        [30, 10, 40, 20],
        [30, 10, 40, 20],
        [30, 10, 40, 20]
    ])
    
    img2d = {'t': '2d', 'x': x_2d, 'y': y_2d, 'd': d_2d}
    
    print(f"Original X: {img2d['x']}")
    print(f"Original D (first row): {img2d['d'][0, :]}")
    
    sorted_img = ax_order(img2d)
    
    print(f"Sorted X:   {sorted_img['x']}")
    print(f"Sorted D (first row):   {sorted_img['d'][0, :]}")
    
    assert np.array_equal(sorted_img['x'], np.array([10, 20, 30, 40]))
    assert np.array_equal(sorted_img['d'][0, :], np.array([10, 20, 30, 40]))
    print("2D Test PASSED.")
    
    # Test 3: Already sorted data
    print("\n3. Testing already sorted data...")
    x_sorted = np.array([1, 2, 3])
    d_sorted = np.array([1, 2, 3])
    spec_sorted = {'t': '1d', 'x': x_sorted, 'd': d_sorted}
    
    result = ax_order(spec_sorted)
    # The function should return the original object without modification
    assert np.array_equal(result['x'], x_sorted)
    print("Already sorted test PASSED.")
    
    print("\nAll tests passed.")
