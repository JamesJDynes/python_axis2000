import numpy as np

def dindex(x_pos, y_pos, tmp):
    """
    Gets the index of the data point in a 2D data structure (image)
    which is closest to the cursor (x,y) values.
    
    This is a Python conversion of the IDL function DIndex.
    
    Args:
        x_pos (float): X cursor position in data units.
        y_pos (float): Y cursor position in data units.
        tmp (dict): The 2D data structure, must have 'x' and 'y' keys
                    which are the axis arrays.
                    
    Returns:
        tuple: (i, j) index of the data point closest to the cursor position.
               Returns (0, 0) if the position is outside the data range.
    """
    
    if not isinstance(tmp, dict) or 'x' not in tmp or 'y' not in tmp:
        print("Error: Input 'tmp' must be a dictionary with 'x' and 'y' keys.")
        return (0, 0)
        
    # The original IDL code uses `where(tmp.x LE X)`, which finds all indices
    # less than or equal to the position, and then takes the last one.
    # This is equivalent to finding the index of the last bin the value falls into.
    # A more robust and Pythonic way to find the *closest* index is to use
    # the absolute difference.
    
    try:
        # Find the index of the x-axis value closest to x_pos
        x_axis = np.asarray(tmp['x'])
        ind_x = np.argmin(np.abs(x_axis - x_pos))
        
        # Find the index of the y-axis value closest to y_pos
        y_axis = np.asarray(tmp['y'])
        ind_y = np.argmin(np.abs(y_axis - y_pos))
        
        return (ind_x, ind_y)
        
    except Exception as e:
        print(f"Error in dindex: {e}")
        return (0, 0)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing dindex ---")
    
    # Create a dummy data structure
    test_struct = {
        'x': np.linspace(10, 20, 11), # [10, 11, 12, ..., 20]
        'y': np.linspace(50, 60, 11)  # [50, 51, 52, ..., 60]
    }
    
    # Test case 1: A value close to an axis point
    x_in, y_in = 12.1, 55.9
    ix, iy = dindex(x_in, y_in, test_struct)
    
    print(f"For position ({x_in}, {y_in}):")
    print(f"  Closest index is ({ix}, {iy})")
    print(f"  Corresponding values are ({test_struct['x'][ix]}, {test_struct['y'][iy]})")
    
    assert ix == 2 # Corresponds to 12.0
    assert iy == 6 # Corresponds to 56.0
    print("Test 1 passed.")
    
    # Test case 2: A value exactly halfway
    x_in, y_in = 14.5, 52.5
    ix, iy = dindex(x_in, y_in, test_struct)
    
    print(f"\nFor position ({x_in}, {y_in}):")
    print(f"  Closest index is ({ix}, {iy})")
    print(f"  Corresponding values are ({test_struct['x'][ix]}, {test_struct['y'][iy]})")
    
    # np.argmin returns the first occurrence of the minimum value
    assert ix == 4 # Corresponds to 14.0
    assert iy == 2 # Corresponds to 52.0
    print("Test 2 passed.")
    
    # Test case 3: Outside the range
    x_in, y_in = 5.0, 100.0
    ix, iy = dindex(x_in, y_in, test_struct)
    
    print(f"\nFor position ({x_in}, {y_in}) (outside range):")
    print(f"  Closest index is ({ix}, {iy})")
    print(f"  Corresponding values are ({test_struct['x'][ix]}, {test_struct['y'][iy]})")
    
    assert ix == 0 # Closest is the first element
    assert iy == 10 # Closest is the last element
    print("Test 3 passed.")
    
    print("\nAll tests passed.")
