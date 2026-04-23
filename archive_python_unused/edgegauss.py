import numpy as np

def edgegauss(image_array, sigma, dc_value_ref=None, zero_edge=False, help=False):
    """
    Applies a Gaussian rolloff to the edges of an image.
    
    This is a Python conversion of the IDL procedure EDGEGAUSS.
    
    Args:
        image_array (np.ndarray): The 2D image array. Modified in-place.
        sigma (float): Width of the Gaussian rolloff.
        dc_value_ref (list, optional): A list containing a single float, used to
                                       return the calculated DC value if zero_edge is set.
        zero_edge (bool): If True, calculates a DC offset from a border region,
                          subtracts it from the image, and applies the rolloff.
        help (bool): If True, prints a help message.
    """
    
    if help or image_array is None:
        print('edgegauss, image_array, sigma')
        return

    if image_array.ndim != 2:
        print('image_array must be 2D')
        return
        
    ny, nx = image_array.shape # Numpy shape is (rows, cols) -> (y, x)
    
    # --- Calculate Rolloff Profile ---
    # n_sigma determines how many sigmas out the rolloff extends
    n_sigma = -np.log(1e-6)
    n_roll = int(max(1 + sigma * n_sigma, 2))
    
    exparg = np.arange(n_roll) / float(sigma)
    rolloff = 1.0 - np.exp(-0.5 * exparg**2)
    
    # --- Zero Edge Logic ---
    if zero_edge:
        # Define the border region (1 to 2 sigmas from the edge)
        s_int = int(sigma)
        if s_int < 1: s_int = 1
        
        # Slices for the border region
        # Note: Slices must be within array bounds
        y1 = min(s_int, ny - 1)
        y2 = min(y1 + s_int, ny)
        y3 = max(ny - 2 * s_int, 0)
        y4 = min(y3 + s_int, ny)
        
        x1 = min(s_int, nx - 1)
        x2 = min(x1 + s_int, nx)
        x3 = max(nx - 2 * s_int, 0)
        x4 = min(x3 + s_int, nx)
        
        # Collect border pixels
        border_pixels = []
        if y1 < y2: border_pixels.append(image_array[y1:y2, :].flatten())
        if y3 < y4: border_pixels.append(image_array[y3:y4, :].flatten())
        if x1 < x2 and y2 < y3: border_pixels.append(image_array[y2:y3, x1:x2].flatten())
        if x3 < x4 and y2 < y3: border_pixels.append(image_array[y2:y3, x3:x4].flatten())
        
        if border_pixels:
            all_border_pixels = np.concatenate(border_pixels)
            dc_val = np.mean(all_border_pixels)
            
            # Subtract DC offset from the whole image
            image_array -= dc_val
            
            # Return the DC value if a reference is provided
            if dc_value_ref is not None and isinstance(dc_value_ref, list):
                dc_value_ref[0] = dc_val
        
    # --- Apply Rolloff to Edges ---
    # This part of the IDL code is complex and applies the rolloff
    # in a spiral-like fashion from the corners inwards.
    # A simpler, more Pythonic approach is to create a 2D rolloff mask.
    
    # Create 1D rolloff profiles for X and Y
    rolloff_x = np.ones(nx)
    rolloff_y = np.ones(ny)
    
    # Apply rolloff to the edges of the 1D profiles
    # The length of the rolloff is n_roll
    len_x = min(n_roll, nx // 2)
    len_y = min(n_roll, ny // 2)
    
    if len_x > 0:
        rolloff_x[:len_x] = rolloff[:len_x]
        rolloff_x[-len_x:] = rolloff[:len_x][::-1]
        
    if len_y > 0:
        rolloff_y[:len_y] = rolloff[:len_y]
        rolloff_y[-len_y:] = rolloff[:len_y][::-1]
        
    # Create 2D mask by taking the outer product of the 1D profiles
    # We want the minimum of the two at each point
    mask_2d = np.minimum.outer(rolloff_y, rolloff_x)
    
    # Apply the mask to the image
    image_array *= mask_2d
    
    # The original IDL code is modified in-place, so we don't return anything.

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing edgegauss ---")
    
    # Create a dummy image
    image = np.ones((100, 100)) * 10.0
    
    # --- Test 1: Standard rolloff ---
    print("\n1. Testing standard rolloff...")
    img_copy1 = np.copy(image)
    edgegauss(img_copy1, sigma=10.0)
    
    # Check if edges are now less than the center
    center_val = img_copy1[50, 50]
    edge_val = img_copy1[0, 50]
    
    print(f"Center value: {center_val:.2f}")
    print(f"Edge value: {edge_val:.2f}")
    assert edge_val < center_val
    assert np.isclose(center_val, 10.0) # Center should be unaffected
    print("Test 1 passed.")
    
    # --- Test 2: With zero_edge ---
    print("\n2. Testing with zero_edge...")
    img_copy2 = np.copy(image)
    dc_ref = [0.0]
    edgegauss(img_copy2, sigma=10.0, dc_value_ref=dc_ref, zero_edge=True)
    
    # The DC value should be 10.0, so the center should be near 0.0
    center_val_ze = img_copy2[50, 50]
    print(f"DC value calculated: {dc_ref[0]:.2f}")
    print(f"Center value after zero_edge: {center_val_ze:.2f}")
    assert np.isclose(dc_ref[0], 10.0)
    assert np.isclose(center_val_ze, 0.0)
    print("Test 2 passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        ax1.imshow(img_copy1, cmap='gray')
        ax1.set_title("Standard Rolloff")
        ax2.imshow(img_copy2, cmap='gray')
        ax2.set_title("With Zero Edge")
        plt.show()
    except ImportError:
        pass
