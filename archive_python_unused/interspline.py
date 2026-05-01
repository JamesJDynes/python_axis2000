import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import CubicSpline

def interspline(yin, fixedy=False):
    """
    Allows a user to interactively define a spline fit to a curve.
    
    This is a Python conversion of the IDL function INTERSPLINE.
    It plots the input data and allows the user to click to define
    knot points for a cubic spline.
    
    Args:
        yin (np.ndarray): The input 1D data array.
        fixedy (bool): If True, the y-values of the spline knots are
                       constrained to lie on the input data.
                       
    Returns:
        np.ndarray: A spline-fitted array of the same length as yin.
    """
    
    fig, ax = plt.subplots(figsize=(8, 8))
    ax.plot(yin, label='Original Data')
    ax.set_title("Click to add spline points. Press 'Enter' to finish.")
    ax.set_xlabel("Index")
    ax.set_ylabel("Value")
    
    print("Click to add points. Press 'Enter' when done.")
    print("Left-click: Add point. Middle-click: Remove last point.")
    
    # Use ginput to get points from the user
    # We'll collect points until the user presses Enter
    pts = plt.ginput(n=-1, timeout=-1, show_clicks=True)
    
    if not pts:
        plt.close(fig)
        print("No points selected. Returning original data.")
        return yin
        
    # Separate x and y coordinates
    p = np.array([pt[0] for pt in pts])
    yp = np.array([pt[1] for pt in pts])
    
    # Sort points by x-coordinate
    sort_indices = np.argsort(p)
    p = p[sort_indices]
    yp = yp[sort_indices]
    
    # If fixedy, snap y-values to the original data
    if fixedy:
        # Round x-coordinates to the nearest integer index
        p_indices = np.round(p).astype(int)
        # Ensure indices are within bounds
        p_indices = np.clip(p_indices, 0, len(yin) - 1)
        # Get the y-values from the original data at these indices
        yp = yin[p_indices]
        # Use the integer indices as the knot x-coordinates
        p = p_indices
        
    # Ensure knot points are unique for spline fitting
    unique_p, unique_indices = np.unique(p, return_index=True)
    unique_yp = yp[unique_indices]
    
    if len(unique_p) < 2:
        plt.close(fig)
        print("Not enough unique points to create a spline. Returning original data.")
        return yin
        
    # Perform cubic spline interpolation
    # 'natural' boundary condition is common and similar to what nr_spline might do
    cs = CubicSpline(unique_p, unique_yp, bc_type='natural')
    
    # Generate the new full x-axis
    x_full = np.arange(len(yin))
    
    # Evaluate the spline over the full range
    y_splined = cs(x_full)
    
    # Plot the result for verification
    ax.plot(unique_p, unique_yp, 'ro', label='Knot Points')
    ax.plot(x_full, y_splined, 'r--', label='Spline Fit')
    ax.legend()
    plt.show(block=True) # Show final plot and wait for close
    
    return y_splined

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing interspline ---")
    
    # Create some synthetic data
    x = np.linspace(0, 100, 101)
    y_data = 50 + 20 * np.sin(x / 10) + np.random.randn(101) * 2
    
    print("An interactive plot will be shown.")
    print("Click a few points along the curve to define the spline.")
    print("Press Enter when you are finished selecting points.")
    
    # Run the interactive function
    result = interspline(y_data)
    
    print("\nInterspline finished.")
    
    # A full verification would require mocking ginput, but a visual check is effective.
    # We can check if the output has the correct shape.
    assert result.shape == y_data.shape
    
    print("Test complete.")
    
    # Another visual test with the result
    plt.figure()
    plt.plot(y_data, label='Original')
    plt.plot(result, label='Spline Result', linestyle='--')
    plt.legend()
    plt.title("Final Comparison")
    plt.show()
