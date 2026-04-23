import numpy as np
import copy

def srotate(s, direction):
    """
    Rotates or flips a 2D aXis data structure.

    This is a Python conversion of the IDL function SROTATE, with corrections
    for axis handling to ensure physically accurate transformations.

    Args:
        s (dict): An aXis 2D data structure.
        direction (int): The direction of rotation/flip:
                         1: +90 degrees (counter-clockwise)
                         2: +180 degrees
                         3: +270 degrees (counter-clockwise)
                         4: Flip horizontal
                         5: Flip vertical

    Returns:
        dict: The transformed aXis 2D data structure, or the original
              structure if the direction is invalid.
    """
    if not isinstance(s, dict) or s.get('t') != '2d':
        print("Error: Input must be a 2D aXis data structure.")
        return s

    # Create a deep copy to avoid modifying the original structure
    s_out = copy.deepcopy(s)
    d = s['d']

    if direction == 1:  # +90 deg CCW
        s_out['d'] = np.rot90(d, k=1)
        s_out['x'], s_out['y'] = s['y'], s['x'][::-1]
        s_out['xl'], s_out['yl'] = s['yl'], s['xl']
    elif direction == 2:  # +180 deg
        s_out['d'] = np.rot90(d, k=2)
        s_out['x'], s_out['y'] = s['x'][::-1], s['y'][::-1]
    elif direction == 3:  # +270 deg CCW
        s_out['d'] = np.rot90(d, k=3)
        s_out['x'], s_out['y'] = s['y'][::-1], s['x']
        s_out['xl'], s_out['yl'] = s['yl'], s['xl']
    elif direction == 4:  # Flip Horizontal (flips along the x-axis)
        s_out['d'] = np.fliplr(d)
        s_out['x'] = s['x'][::-1]
    elif direction == 5:  # Flip Vertical (flips along the y-axis)
        # For an array with shape (nx, ny), a vertical flip is along axis 1.
        s_out['d'] = d[:, ::-1]
        s_out['y'] = s['y'][::-1]
    else:
        print(f"Warning: Invalid direction '{direction}'. Returning original structure.")
        return s
        
    return s_out

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing srotate ---")

    # Create a non-square, asymmetric 2D aXis structure
    # d shape is (nx, ny) = (3, 2)
    # d = [[0, 3],
    #      [1, 4],
    #      [2, 5]]
    dummy_s = {
        't': '2d',
        'x': np.array([10, 20, 30]),
        'y': np.array([100, 200]),
        'd': np.array([[0, 3], [1, 4], [2, 5]]),
        'xl': 'X-Label',
        'yl': 'Y-Label'
    }

    # --- Test 1: +90 deg rotation ---
    print("\n1. Testing +90 deg rotation...")
    result1 = srotate(dummy_s, 1)
    expected_d1 = np.array([[3, 4, 5], [0, 1, 2]])
    assert result1['d'].shape == (2, 3)
    assert np.array_equal(result1['d'], expected_d1)
    assert np.array_equal(result1['x'], dummy_s['y'])
    assert np.array_equal(result1['y'], np.array([30, 20, 10]))
    assert result1['xl'] == 'Y-Label'
    print("  Test 1 passed.")

    # --- Test 2: +180 deg rotation ---
    print("\n2. Testing +180 deg rotation...")
    result2 = srotate(dummy_s, 2)
    expected_d2 = np.array([[5, 2], [4, 1], [3, 0]])
    assert result2['d'].shape == (3, 2)
    assert np.array_equal(result2['d'], expected_d2)
    assert np.array_equal(result2['x'], np.array([30, 20, 10]))
    assert np.array_equal(result2['y'], np.array([200, 100]))
    print("  Test 2 passed.")

    # --- Test 3: +270 deg rotation ---
    print("\n3. Testing +270 deg rotation...")
    result3 = srotate(dummy_s, 3)
    expected_d3 = np.array([[2, 1, 0], [5, 4, 3]])
    assert result3['d'].shape == (2, 3)
    assert np.array_equal(result3['d'], expected_d3)
    assert np.array_equal(result3['x'], np.array([200, 100]))
    assert np.array_equal(result3['y'], dummy_s['x'])
    print("  Test 3 passed.")

    # --- Test 4: Horizontal Flip ---
    print("\n4. Testing horizontal flip...")
    result4 = srotate(dummy_s, 4)
    expected_d4 = np.array([[2, 5], [1, 4], [0, 3]])
    assert result4['d'].shape == (3, 2)
    assert np.array_equal(result4['d'], expected_d4)
    assert np.array_equal(result4['x'], np.array([30, 20, 10]))
    assert np.array_equal(result4['y'], dummy_s['y'])
    print("  Test 4 passed.")
    
    # --- Test 5: Vertical Flip ---
    print("\n5. Testing vertical flip...")
    result5 = srotate(dummy_s, 5)
    expected_d5 = np.array([[3, 0], [4, 1], [5, 2]])
    assert result5['d'].shape == (3, 2)
    assert np.array_equal(result5['d'], expected_d5)
    assert np.array_equal(result5['x'], dummy_s['x'])
    assert np.array_equal(result5['y'], np.array([200, 100]))
    print("  Test 5 passed.")

    print("\nTest complete.")
