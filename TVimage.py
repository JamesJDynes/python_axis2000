import numpy as np
import matplotlib.pyplot as plt

def tv_image(image_data, position=None, xsize=None, ysize=None, **kwargs):
    """
    Displays a 2D array as an image, similar to IDL's TVSCL.

    This is a Python conversion of the IDL procedure TVimage.

    Args:
        image_data (np.ndarray): The 2D array to display.
        position (tuple, optional): The position (x, y) to display the image.
                                    (Note: This is handled by subplot layout in Matplotlib).
        xsize, ysize: These are handled by figure size and DPI in Matplotlib.
        **kwargs: Additional keywords passed to imshow.
    """
    if not isinstance(image_data, np.ndarray) or image_data.ndim != 2:
        print("Error: Input must be a 2D NumPy array.")
        return

    # In Matplotlib, we create a figure and an axes to draw on.
    fig, ax = plt.subplots()

    # imshow displays the image.
    # cmap='gray' is a common default for grayscale images.
    # origin='lower' places the (0,0) index at the bottom-left, similar to IDL's default.
    ax.imshow(image_data, cmap='gray', origin='lower', **kwargs)
    
    # Hide the axes for a cleaner look, similar to a raw TV display
    ax.axis('off')
    
    # In a script, you need to call plt.show() to see the window.
    # In an interactive session (like Jupyter), this might not be necessary.
    # plt.show()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing tv_image ---")

    # Create a sample 2D array (a simple gradient)
    nx, ny = 100, 150
    test_image = np.fromfunction(lambda j, i: i + j, (ny, nx), dtype=int)

    print("Displaying a sample gradient image...")
    
    # Run the function
    tv_image(test_image)
    
    # Add a title to the plot window for context
    plt.suptitle("tv_image Test Output")
    plt.show()

    print("\nTest complete.")
