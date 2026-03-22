import numpy as np
from scipy.ndimage import rotate, shift

def ax_shift_image(image, angle, xshift, yshift):
    """
    Rotates and shifts a single image by the specified values.
    
    This is a Python conversion of the IDL function AX_SHIFT_IMAGE.
    The original used ROT and POLY_2D. This version uses scipy.ndimage.
    
    Args:
        image (np.ndarray): The 2D input image array.
        angle (float): The rotation angle in degrees (clockwise).
        xshift (float): The shift in the x-direction (columns) in pixels.
        yshift (float): The shift in the y-direction (rows) in pixels.
        
    Returns:
        np.ndarray: The transformed image.
    """
    
    # Determine the value to use for pixels shifted in from outside the frame.
    # The original used the median, which is a good choice.
    missing_value = np.median(image)
    
    # --- 1. Rotation ---
    # Scipy's rotate is counter-clockwise, so we use a negative angle.
    # The `reshape=False` argument ensures the output has the same dimensions
    # as the input, which matches the behavior of IDL's ROT with /PIVOT.
    if angle != 0:
        rotated_image = rotate(
            image, 
            angle=-angle,          # Negative for clockwise
            reshape=False,         # Keep original dimensions
            order=3,               # Cubic interpolation
            mode='constant',       # Fill outside pixels with a constant value
            cval=missing_value     # The constant value to use
        )
    else:
        rotated_image = image

    # --- 2. Shifting ---
    # The IDL POLY_2D call with the given parameters is equivalent to a sub-pixel shift.
    # Scipy's shift is the direct equivalent.
    # The shift vector is (yshift, xshift) for (rows, cols).
    shift_vector = [yshift, xshift]
    
    shifted_image = shift(
        rotated_image,
        shift=shift_vector,
        order=3,               # Cubic interpolation
        mode='constant',
        cval=missing_value
    )
    
    return shifted_image

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_shift_image ---")
    
    # 1. Create a synthetic image (a small square in a larger frame)
    image = np.zeros((100, 100))
    image[40:60, 40:60] = 1.0
    
    # Define transformation parameters
    angle_to_rotate = 30.0
    x_shift_pixels = 5.5
    y_shift_pixels = -10.2
    
    print(f"Applying rotation: {angle_to_rotate} deg, shift: ({x_shift_pixels}, {y_shift_pixels}) px")
    
    # 2. Run the function
    transformed_image = ax_shift_image(image, angle_to_rotate, x_shift_pixels, y_shift_pixels)
    
    # 3. Display the results for visual verification
    try:
        import matplotlib.pyplot as plt
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10, 5))
        
        ax1.imshow(image, cmap='gray', vmin=0, vmax=1)
        ax1.set_title("Original Image")
        
        ax2.imshow(transformed_image, cmap='gray', vmin=0, vmax=1)
        ax2.set_title("Transformed Image")
        
        plt.show()
        
        print("\nTest complete. Visually inspect the plot to verify transformation.")
        
    except ImportError:
        print("\nMatplotlib not found. Cannot display plots for verification.")
        # Simple assertion for non-visual test
        assert transformed_image.shape == image.shape
        assert np.any(transformed_image > 0)
        print("Test passed (basic checks).")
