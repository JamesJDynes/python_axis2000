import numpy as np

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def ax_imscl(g_data):
    """
    Maps the intensity values of an image to a reduced byte scale.
    Scales the data to the range [ax_low_color_index, ax_top_color_index].
    
    This is a Python conversion of the IDL function AX_IMSCL.
    
    Args:
        g_data (np.ndarray): 2D image array.
        
    Returns:
        np.ndarray: The rescaled byte array.
    """
    
    # Get color indices from global state, with defaults
    ax_low_color_index = AXIS_STATE.get('ax_low_color_index', 16)
    ax_top_color_index = AXIS_STATE.get('ax_top_color_index', 250)
    
    # Ensure input is a numpy array
    this_image = np.asarray(g_data, dtype=float)
    
    # Normalize data to the range [0, 1]
    min_image = np.nanmin(this_image)
    max_image = np.nanmax(this_image)
    
    if max_image == min_image:
        # Handle flat image
        norm_image = np.zeros_like(this_image)
    else:
        norm_image = (this_image - min_image) / (max_image - min_image)
        
    # The IDL code has a 'percent_image' step, but then uses disp_min=0, disp_max=100.
    # This is equivalent to just normalizing to [0, 1] and then scaling.
    # percent_image = 100 * (this_image - min_image) / (max_image - min_image)
    # disp_min = 0, disp_max = 100, disp_gamma = 1.0
    # scaled = (percent_image - disp_min) / (disp_max - disp_min) -> same as norm_image
    
    # Apply gamma (placeholder, as it's 1.0 in the original)
    disp_gamma = 1.0
    scaled_image = norm_image ** disp_gamma
    
    # Scale to the desired color index range
    color_range = float(ax_top_color_index - ax_low_color_index)
    
    # IDL: byte(0.5 + float(...) * scaled_image)
    # This is equivalent to rounding and converting to integer type.
    zdata = ax_low_color_index + np.round(color_range * scaled_image)
    
    # Clip to ensure it's within the byte range and the specified color range
    zdata = np.clip(zdata, ax_low_color_index, ax_top_color_index)
    
    # Convert to byte type
    return zdata.astype(np.uint8)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_imscl ---")
    
    # Set dummy state for color indices
    AXIS_STATE['ax_low_color_index'] = 20
    AXIS_STATE['ax_top_color_index'] = 220
    
    # Create a gradient image
    test_image = np.linspace(0, 1000, 256).reshape(16, 16)
    
    # Run the function
    scaled_data = ax_imscl(test_image)
    
    print(f"Original Min/Max: {np.min(test_image)} / {np.max(test_image)}")
    print(f"Scaled Min/Max: {np.min(scaled_data)} / {np.max(scaled_data)}")
    
    # Verify the output range
    assert np.min(scaled_data) == AXIS_STATE['ax_low_color_index']
    assert np.max(scaled_data) == AXIS_STATE['ax_top_color_index']
    
    print("\nTest passed. Output is scaled correctly to the range [20, 220].")
    
    # Optional: Display with matplotlib
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        ax1.imshow(test_image, cmap='gray')
        ax1.set_title("Original Data")
        ax2.imshow(scaled_data, cmap='gray', vmin=0, vmax=255)
        ax2.set_title("Scaled Data (ax_imscl)")
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Cannot display images.")
