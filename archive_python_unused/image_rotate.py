import numpy as np

def image_rotate(image, rot):
    """
    Rotates an image and its coordinate axes.
    
    This is a Python conversion of the IDL function axb_rotate.
    
    Args:
        image (dict): An aXis 2D data structure with 'x', 'y', 'd', 'dl' keys.
        rot (int): The rotation direction.
                   1: Clockwise 90 degrees.
                   3: Counter-clockwise 90 degrees.
                   
    Returns:
        dict: The rotated image structure.
    """
    
    if not isinstance(image, dict) or 'd' not in image:
        print("Error: Input must be a valid aXis image structure.")
        return image
        
    # --- Rotate the data array ---
    # IDL rotate(..., 1) is 90 deg clockwise.
    # IDL rotate(..., 3) is 90 deg counter-clockwise.
    #
    # Numpy rot90(..., k=1) is 90 deg counter-clockwise.
    # Numpy rot90(..., k=-1) is 90 deg clockwise.
    
    if rot == 1: # Clockwise
        dt = np.rot90(image['d'], k=-1)
        # Transform axes: x -> -y, y -> x
        x = -image['y']
        y = image['x']
        dl_suffix = ' R-CW'
        print('Image rotated clockwise')
        
    elif rot == 3: # Counter-clockwise
        dt = np.rot90(image['d'], k=1)
        # Transform axes: x -> y, y -> -x
        x = image['y']
        y = -image['x']
        dl_suffix = ' R-CCW'
        print('Image rotated counter-clockwise')
        
    else:
        print(f"Error: Invalid rotation value '{rot}'. Must be 1 or 3.")
        return image
        
    # --- Create the new structure ---
    image_r = {
        't': '2d',
        'x': x,
        'y': y,
        'xl': image.get('xl', ''),
        'yl': image.get('yl', ''),
        'd': dt,
        'dl': image.get('dl', '') + dl_suffix
    }
    
    return image_r

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing image_rotate ---")
    
    # Create a dummy image (non-square to check dimensions)
    # A 3x2 image
    # [[1, 2],
    #  [3, 4],
    #  [5, 6]]
    img_data = np.array([[1, 2], [3, 4], [5, 6]])
    
    test_image = {
        't': '2d',
        'x': np.array([10, 20]),
        'y': np.array([100, 200, 300]),
        'd': img_data,
        'dl': 'Test'
    }
    
    # --- Test 1: Clockwise rotation ---
    print("\n1. Testing Clockwise rotation (rot=1)...")
    rotated_cw = image_rotate(test_image.copy(), 1)
    
    # Expected data shape: 2x3
    # [[5, 3, 1],
    #  [6, 4, 2]]
    expected_cw_data = np.array([[5, 3, 1], [6, 4, 2]])
    
    print(f"Original shape: {test_image['d'].shape}")
    print(f"New shape: {rotated_cw['d'].shape}")
    print(f"New data:\n{rotated_cw['d']}")
    
    assert np.array_equal(rotated_cw['d'], expected_cw_data)
    # Check axes: x -> -y, y -> x
    assert np.array_equal(rotated_cw['x'], -test_image['y'])
    assert np.array_equal(rotated_cw['y'], test_image['x'])
    print("Clockwise test passed.")
    
    # --- Test 2: Counter-clockwise rotation ---
    print("\n2. Testing Counter-clockwise rotation (rot=3)...")
    rotated_ccw = image_rotate(test_image.copy(), 3)
    
    # Expected data shape: 2x3
    # [[2, 4, 6],
    #  [1, 3, 5]]
    expected_ccw_data = np.array([[2, 4, 6], [1, 3, 5]])
    
    print(f"Original shape: {test_image['d'].shape}")
    print(f"New shape: {rotated_ccw['d'].shape}")
    print(f"New data:\n{rotated_ccw['d']}")
    
    assert np.array_equal(rotated_ccw['d'], expected_ccw_data)
    # Check axes: x -> y, y -> -x
    assert np.array_equal(rotated_ccw['x'], test_image['y'])
    assert np.array_equal(rotated_ccw['y'], -test_image['x'])
    print("Counter-clockwise test passed.")
    
    print("\nAll tests passed.")
