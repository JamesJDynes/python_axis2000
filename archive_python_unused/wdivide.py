import matplotlib.pyplot as plt
import numpy as np

def wdivide(rows=1, cols=1):
    """
    Sets up a multi-plot layout on the current graphics device.

    This is a Python conversion of the IDL procedure WDIVIDE.
    It uses matplotlib.pyplot.subplots to create the grid.

    Args:
        rows (int): The number of rows in the plot grid.
        cols (int): The number of columns in the plot grid.

    Returns:
        tuple: A tuple containing (figure, axes) from the subplots call.
               figure: The top-level container for all the plot elements.
               axes: A 2D array of Axes objects.
    """
    # The IDL !p.multi is best replicated by subplots in matplotlib
    # It returns a figure and an array of axes objects
    fig, axes = plt.subplots(rows, cols, figsize=(cols * 4, rows * 4))
    
    # If rows=1 and cols=1, subplots returns a single Axes object, not an array.
    # We'll wrap it in an array for consistency.
    if rows == 1 and cols == 1:
        axes = np.array([[axes]])
    elif rows == 1:
        axes = np.array([axes])
    elif cols == 1:
        axes = axes.reshape(-1, 1)
        
    return fig, axes

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing wdivide ---")

    # Create a 2x2 plot grid
    rows, cols = 2, 2
    fig, axes = wdivide(rows, cols)
    
    print(f"Created a {rows}x{cols} plot grid.")
    
    # Demonstrate plotting on each subplot
    for r in range(rows):
        for c in range(cols):
            ax = axes[r, c]
            ax.plot([0, 1], [r, c])
            ax.set_title(f"Plot ({r}, {c})")
            
    # Adjust layout to prevent titles from overlapping
    plt.tight_layout()
    plt.show()

    print("\nTest complete.")
