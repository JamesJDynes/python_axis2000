import numpy as np

def fix_rollover_test(tmp, threshold, offset):
    """
    Fixes rollovers (e.g., 2-pi phase jumps) in a 2D data array.
    
    This is a Python conversion of the IDL function fix_rollover_test.
    It scans the image horizontally and vertically to find large jumps
    and applies an offset to correct them.
    
    Args:
        tmp (dict): An aXis 2D data structure with 'x', 'y', and 'd' keys.
        threshold (float): The jump size that indicates a rollover.
        offset (float): The value to add or subtract to correct the rollover
                        (e.g., 2 * pi).
                        
    Returns:
        dict: The modified data structure with rollovers corrected.
    """
    
    if not isinstance(tmp, dict) or 'd' not in tmp:
        print("Error: Input must be a valid data structure.")
        return tmp
        
    # Work on a copy of the data
    data = np.copy(tmp['d'])
    ny, nx = data.shape # Numpy shape is (rows, cols) -> (y, x)
    
    # --- First Pass: Scan each column (vertically) ---
    for i in range(nx): # Iterate through columns
        change = 0.0
        for j in range(1, ny): # Iterate through rows
            # Apply previous change first
            data[j, i] += change
            
            # Check for a new jump
            diff = data[j, i] - data[j - 1, i]
            if abs(diff) > threshold:
                if diff >= 0:
                    change -= offset # Jumped up, so subtract offset from now on
                else:
                    change += offset # Jumped down, so add offset from now on

    # --- Second Pass: Scan each row (horizontally) ---
    for j in range(ny): # Iterate through rows
        change = 0.0
        for i in range(1, nx): # Iterate through columns
            data[j, i] += change
            
            diff = data[j, i] - data[j, i - 1]
            if abs(diff) > threshold:
                if diff >= 0:
                    change -= offset
                else:
                    change += offset

    # --- Third Pass: Scan each column again (vertically) ---
    # This helps propagate corrections from the horizontal pass
    for i in range(nx):
        change = 0.0
        for j in range(1, ny):
            data[j, i] += change
            
            diff = data[j, i] - data[j - 1, i]
            if abs(diff) > threshold:
                if diff >= 0:
                    change -= offset
                else:
                    change += offset
                    
    # Create a new structure for the result
    result_tmp = tmp.copy()
    result_tmp['d'] = data
    result_tmp['dl'] = tmp.get('dl', '') + ' FixR'
    
    return result_tmp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing fix_rollover_test ---")
    
    # Create a synthetic phase image with rollovers
    nx, ny = 100, 100
    x = np.linspace(0, 4 * np.pi, nx)
    y = np.linspace(0, 4 * np.pi, ny)
    xx, yy = np.meshgrid(x, y)
    
    # True phase ramp
    true_phase = xx + yy
    # Phase wrapped to [-pi, pi]
    wrapped_phase = (true_phase + np.pi) % (2 * np.pi) - np.pi
    
    tmp_struct = {
        'x': np.arange(nx),
        'y': np.arange(ny),
        'd': wrapped_phase,
        'dl': 'Wrapped Phase Image'
    }
    
    # Define parameters for unwrapping
    threshold = np.pi # Jumps will be close to 2*pi
    offset = 2 * np.pi
    
    # Run the correction
    unwrapped_struct = fix_rollover_test(tmp_struct, threshold, offset)
    
    # --- Verification ---
    # The unwrapped result should be a smooth ramp, but it will have an
    # arbitrary global offset compared to the true phase. We can check if
    # the difference between the result and the true phase is mostly constant.
    
    diff_image = unwrapped_struct['d'] - true_phase
    std_dev_of_diff = np.std(diff_image)
    
    print(f"Standard deviation of (Result - True Phase): {std_dev_of_diff:.4f}")
    # A small standard deviation indicates the unwrapping was successful.
    assert std_dev_of_diff < 0.1
    print("Test passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 5))
        
        im1 = ax1.imshow(wrapped_phase, cmap='gray')
        ax1.set_title("Original Wrapped Phase")
        fig.colorbar(im1, ax=ax1, orientation='horizontal')
        
        im2 = ax2.imshow(unwrapped_struct['d'], cmap='gray')
        ax2.set_title("Unwrapped Result")
        fig.colorbar(im2, ax=ax2, orientation='horizontal')
        
        im3 = ax3.imshow(diff_image, cmap='gray')
        ax3.set_title("Difference (Result - True)")
        fig.colorbar(im3, ax=ax3, orientation='horizontal')
        
        plt.show()
    except ImportError:
        pass
