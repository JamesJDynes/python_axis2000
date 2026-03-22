import numpy as np
from scipy.ndimage import median_filter

def leefilt(image, window_size=3):
    """
    A simplified Python implementation of the Lee filter.
    The original IDL LEEFILT is more complex. This version uses a local
    mean and variance, which is the core of the Lee filter concept.
    
    Args:
        image (np.ndarray): The input 2D image.
        window_size (int): The size of the filter window.
        
    Returns:
        np.ndarray: The filtered image.
    """
    from scipy.ndimage import uniform_filter
    
    img_sq = image**2
    
    # Local mean
    mean = uniform_filter(image, size=window_size)
    # Local variance
    var = uniform_filter(img_sq, size=window_size) - mean**2
    
    # Overall variance
    overall_var = np.var(image)
    
    # Filter weight
    # Avoid division by zero
    weight = var / (var + overall_var + 1e-9)
    
    # Filtered image
    filtered = mean + weight * (image - mean)
    
    return filtered

def despike(image, median_percent=None, leefilt_percent=None, help=False):
    """
    Finds and replaces spike pixels with the average of their neighbors.
    
    Args:
        image (np.ndarray): The 2D input image array.
        median_percent (float, optional): Threshold percentage above the max of a median filtered image.
        leefilt_percent (float, optional): Threshold percentage above the max of a Lee filtered image.
        help (bool): If True, prints a help message.
        
    Returns:
        np.ndarray: The despiked image.
    """
    
    if help:
        print('despiked_image = despike(image, median_percent=, leefilt_percent=)')
        print('  Finds a threshold value by one of two methods:')
        print('    1. Lee filter method (default)')
        print('    2. Median filter method')
        print('  Then replaces pixels above the threshold with the average of their neighbors.')
        return 0.0
        
    if image.ndim != 2:
        print('despike(image) wants a 2D array')
        return 0.0
        
    ny, nx = image.shape # Numpy shape is (rows, cols) -> (y, x)
    
    # --- Determine Threshold ---
    if median_percent is not None:
        # Median filter method
        filtered_image = median_filter(image, size=3)
        threshold = (1.0 + 0.01 * median_percent) * np.max(filtered_image)
    else:
        # Lee filter method (default)
        if leefilt_percent is None:
            leefilt_percent = 50.0
            
        filtered_image = leefilt(image)
        threshold = (1.0 + 0.01 * leefilt_percent) * np.max(filtered_image)
        
    # --- Find and Replace Spikes ---
    spikes_y, spikes_x = np.where(image > threshold)
    n_spikes = len(spikes_x)
    
    resulting_image = np.copy(image)
    
    if n_spikes > 0:
        print(f"Found {n_spikes} spikes to remove.")
        for iy, ix in zip(spikes_y, spikes_x):
            # Get neighbor coordinates, handling edges
            # Note: IDL logic for edge cases seems a bit unusual.
            # ix1 = ix-1, ix2 = ix+1
            # iy1 = iy+1, iy2 = iy-1
            # This seems to be a standard 4-neighbor cross.
            
            # We'll use a simpler, more robust edge handling: just use valid neighbors.
            # Or, for closer match, let's replicate the IDL logic.
            
            # X neighbors
            if ix == 0:
                ix1, ix2 = 1, 2
            elif ix == nx - 1:
                ix1, ix2 = nx - 2, nx - 3
            else:
                ix1, ix2 = ix - 1, ix + 1
                
            # Y neighbors
            if iy == 0:
                iy1, iy2 = 1, 2
            elif iy == ny - 1:
                iy1, iy2 = ny - 2, ny - 3
            else:
                iy1, iy2 = iy + 1, iy - 1
                
            # Calculate average of neighbors
            # Note: The IDL code uses the original image for the average.
            avg = 0.25 * (image[iy, ix1] + image[iy, ix2] + 
                          image[iy1, ix] + image[iy2, ix])
            
            resulting_image[iy, ix] = avg
            
    return resulting_image

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing despike ---")
    
    # Create a synthetic image with a spike
    img = np.ones((100, 100)) * 50.0
    # Add a spike
    img[50, 50] = 200.0
    
    # --- Test with Lee Filter ---
    print("\n1. Testing with Lee filter (default)...")
    # The threshold should be slightly above 50. The spike at 200 will be caught.
    cleaned_lee = despike(img.copy())
    
    print(f"Value at spike location before: {img[50, 50]}")
    print(f"Value at spike location after: {cleaned_lee[50, 50]}")
    # Expected value is the average of its neighbors, which are all 50.
    assert np.isclose(cleaned_lee[50, 50], 50.0)
    print("Lee filter test passed.")
    
    # --- Test with Median Filter ---
    print("\n2. Testing with Median filter...")
    # The median filter will effectively remove the spike, so the max of the
    # median filtered image will be 50. The threshold will be slightly above 50.
    cleaned_median = despike(img.copy(), median_percent=10)
    
    print(f"Value at spike location before: {img[50, 50]}")
    print(f"Value at spike location after: {cleaned_median[50, 50]}")
    assert np.isclose(cleaned_median[50, 50], 50.0)
    print("Median filter test passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2)
        ax1.imshow(img, cmap='gray', vmin=40, vmax=210)
        ax1.set_title("Original with Spike")
        ax2.imshow(cleaned_lee, cmap='gray', vmin=40, vmax=210)
        ax2.set_title("Despiked")
        plt.show()
    except ImportError:
        pass
