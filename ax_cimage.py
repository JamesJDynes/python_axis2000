import numpy as np

def axis_log(message):
    """Placeholder for logging function."""
    print(f"LOG: {message}")

def ax_cimage(img_arr):
    """
    Cleans up images by removing very low and very high values.
    
    This procedure calculates a histogram and determines two levels (Top and Bottom)
    such that approximately 2 rows worth of pixels are above and two rows worth of
    pixels are below these levels. The image is then clipped between Top and Bottom.
    
    Args:
        img_arr (np.ndarray or dict): 2D array or an AXIS-style dictionary.
        
    Returns:
        np.ndarray or dict: The clipped image or structure.
    """
    
    structure_flag = False
    original_struct = None
    
    if isinstance(img_arr, dict):
        structure_flag = True
        original_struct = img_arr
        if 'd' in img_arr:
            img_data = img_arr['d']
            axis_log('AX_CIMAGE: structure being clipped')
        else:
            axis_log('AX_CIMAGE: Input dictionary has no "d" key.')
            return img_arr
    elif isinstance(img_arr, np.ndarray):
        img_data = img_arr
    else:
        axis_log('AX_CIMAGE: Input is not a numpy array or a dictionary.')
        return img_arr

    try:
        # Calculate min and max, ignoring NaNs
        arr_min = np.nanmin(img_data)
        arr_max = np.nanmax(img_data)
        
        if arr_min == arr_max:
            axis_log('AX_CIMAGE: Image is flat, no clipping performed.')
            return img_arr

        # Determine number of bins
        # IDL: nbins = UINT(arr_Maximum-arr_Minimum<1024)
        # This means nbins = 1024 if range is >= 1024, else nbins = range.
        nbins = int(min(arr_max - arr_min, 1024))
        if nbins < 1: nbins = 1

        # Get image dimensions
        if img_data.ndim != 2:
            axis_log('AX_CIMAGE: Input data is not a 2D array.')
            return img_arr
        arr_ny, arr_nx = img_data.shape # NumPy is (rows, cols)

        # Calculate histogram
        hist, bin_edges = np.histogram(img_data[~np.isnan(img_data)], bins=nbins, range=(arr_min, arr_max))
        
        # Limit is 2 rows worth of pixels
        lim = int(np.sqrt(float(arr_nx) * float(arr_ny))) * 2
        if lim == 0: lim = 1
        
        # Find bottom threshold
        s = 0
        ind = 0
        while s < lim and ind < len(hist):
            s += hist[ind]
            ind += 1
        
        # bin_edges[ind] is the upper edge of the bin we stopped at
        arr_bottom = bin_edges[ind] if ind < len(bin_edges) else arr_max

        # Find top threshold
        s = 0
        ind = len(hist) - 1
        while s < lim and ind >= 0:
            s += hist[ind]
            ind -= 1
            
        # bin_edges[ind+1] is the lower edge of the bin we stopped at
        arr_top = bin_edges[ind + 1] if ind < len(bin_edges) - 1 else arr_min
        
        if arr_bottom >= arr_top:
            # Ensure top is greater than bottom if they cross
            arr_top = arr_bottom + (bin_edges[1] - bin_edges[0]) # Add one bin width

        # Clip the image
        clipped_data = np.clip(img_data, arr_bottom, arr_top)
        
        if structure_flag:
            # Update the dictionary and return it
            original_struct['d'] = clipped_data
            return original_struct
        else:
            # Return just the clipped array
            return clipped_data

    except Exception as e:
        axis_log(f"Error in ax_cimage: {e}")
        return img_arr

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_cimage ---")
    
    # Create a dummy image with outliers
    nx, ny = 100, 100
    # Base image
    base_image = np.random.normal(loc=128, scale=20, size=(ny, nx))
    
    # Add outliers
    # Low values (2 rows worth of pixels)
    num_outliers = 2 * nx
    outlier_indices_low = (np.random.randint(0, ny, num_outliers), np.random.randint(0, nx, num_outliers))
    base_image[outlier_indices_low] = 0
    
    # High values
    outlier_indices_high = (np.random.randint(0, ny, num_outliers), np.random.randint(0, nx, num_outliers))
    base_image[outlier_indices_high] = 255
    
    print(f"Original Min: {np.min(base_image):.2f}, Max: {np.max(base_image):.2f}")
    
    # Run the function
    clipped_image = ax_cimage(base_image)
    
    print(f"Clipped Min: {np.min(clipped_image):.2f}, Max: {np.max(clipped_image):.2f}")
    
    # Test with a structure
    test_struct = {'t': '2d', 'd': base_image.copy()}
    clipped_struct = ax_cimage(test_struct)
    
    print("\n--- Testing with structure ---")
    print(f"Original Struct Min: {np.min(test_struct['d']):.2f}")
    print(f"Clipped Struct Min: {np.min(clipped_struct['d']):.2f}")
    
    # Optional: Display images with matplotlib
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        ax1.imshow(base_image, cmap='gray', vmin=0, vmax=255)
        ax1.set_title("Original")
        ax2.imshow(clipped_image, cmap='gray')
        ax2.set_title("Clipped")
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Cannot display images.")
