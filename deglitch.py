import numpy as np
import matplotlib.pyplot as plt

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def deglitch(a):
    """
    Replaces out-of-bound values with a local 3-point average.
    Bounds are user selected by cursor on a plot of the data.
    
    Args:
        a (np.ndarray): An array (treated as 1D vector).
        
    Returns:
        np.ndarray: The array with modified intensities.
    """
    
    if not isinstance(a, np.ndarray):
        print("Input must be a numpy array.")
        return a
        
    # Flatten the array to treat it as a 1D vector
    original_shape = a.shape
    a_flat = a.flatten()
    
    # --- Interactive Selection ---
    print("Deglitch: Click to set lower and upper bounds on the plot.")
    
    fig, ax = plt.subplots()
    ax.plot(a_flat)
    ax.set_title("Select Lower and Upper Bounds")
    ax.set_xlabel("Index")
    ax.set_ylabel("Value")
    
    # Use ginput to get 2 clicks for the y-bounds
    pts = plt.ginput(2, timeout=-1)
    plt.close(fig)
    
    if len(pts) < 2:
        print("Selection cancelled.")
        return a
        
    y_clicks = [p[1] for p in pts]
    y_lower = min(y_clicks)
    y_upper = max(y_clicks)
    
    print(f"Bounds set: Lower={y_lower:.2f}, Upper={y_upper:.2f}")
    
    # --- Find and Replace Glitches ---
    
    # Find indices of points outside the bounds
    zl = np.where(a_flat < y_lower)[0]
    zh = np.where(a_flat > y_upper)[0]
    
    # Combine and sort indices to process them in order
    glitch_indices = np.unique(np.concatenate((zl, zh)))
    
    count = 0
    
    for idx in glitch_indices:
        # Ensure we are not at the very edge of the array
        if 0 < idx < len(a_flat) - 1:
            # Replace with the average of the two neighbors
            a_flat[idx] = (a_flat[idx - 1] + a_flat[idx + 1]) / 2.0
            count += 1
            
    print(f"Deglitched {count} points")
    
    # Reshape the array back to its original shape
    return a_flat.reshape(original_shape)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing deglitch ---")
    
    # Create a synthetic array with glitches
    data = np.sin(np.linspace(0, 10, 100)) * 10 + 50
    # Add a low glitch
    data[20] = 10
    # Add a high glitch
    data[80] = 90
    
    print("Original data has glitches at index 20 (low) and 80 (high).")
    
    # Mock the interactive selection
    # We'll set bounds to be [30, 70]
    plt.ginput = lambda n, timeout: [(0, 30), (0, 70)]
    
    # Run the deglitch function
    cleaned_data = deglitch(data.copy())
    
    # Verify the results
    print(f"\nValue at index 20 before: {data[20]}")
    print(f"Value at index 20 after: {cleaned_data[20]:.2f}")
    expected_20 = (data[19] + data[21]) / 2.0
    print(f"Expected value: {expected_20:.2f}")
    assert np.isclose(cleaned_data[20], expected_20)
    
    print(f"\nValue at index 80 before: {data[80]}")
    print(f"Value at index 80 after: {cleaned_data[80]:.2f}")
    expected_80 = (data[79] + data[81]) / 2.0
    print(f"Expected value: {expected_80:.2f}")
    assert np.isclose(cleaned_data[80], expected_80)
    
    print("\nTest passed.")
    
    # Optional: Visual test
    try:
        # Restore ginput for interactive use
        from matplotlib.pyplot import ginput as real_ginput
        plt.ginput = real_ginput
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        ax1.plot(data)
        ax1.set_title("Original with Glitches")
        
        cleaned_interactive = deglitch(data.copy())
        
        ax2.plot(cleaned_interactive)
        ax2.set_title("Cleaned Interactively")
        plt.show()
        
    except ImportError:
        pass
