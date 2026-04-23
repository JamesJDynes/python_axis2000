import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_color():
    """Placeholder for the ax_color procedure."""
    print("Called ax_color() placeholder.")
    # In a real application, this would set up a default color map.

def zimba_color():
    """
    Sets up a specific color map suggested by CZ for the Zimba application.

    This is a Python conversion of the IDL procedure zimba_color.
    """
    # First, call the standard color setup
    ax_color()

    # Define the Zimba color map
    # The IDL code loads specific RGB values starting at index 240.
    # We will create a custom colormap in Matplotlib.
    
    # RGB values from the IDL code
    r = np.array([0, 255, 50, 255, 0, 0, 255, 255, 51, 255, 255, 112, 219, 255, 0, 255])
    g = np.array([0, 255, 125, 43, 220, 255, 0, 255, 255, 187, 127, 219, 112, 127, 200, 171])
    b = np.array([0, 255, 255, 0, 0, 255, 255, 0, 0, 0, 127, 147, 219, 0, 255, 127])

    # Normalize to the range [0, 1] for Matplotlib
    colors = np.vstack([r, g, b]).T / 255.0
    
    # Create a ListedColormap
    zimba_cmap = ListedColormap(colors, name='zimba')
    
    # Register the colormap so it can be used by name
    plt.register_cmap(cmap=zimba_cmap)
    
    print("Registered 'zimba' colormap.")
    
    # In a real application, you might set this as the default for subsequent plots:
    # plt.set_cmap(zimba_cmap)
    
    return zimba_cmap

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zimba_color ---")

    # Run the function to register the colormap
    my_cmap = zimba_color()

    # Verification
    # Check if the colormap is now available in matplotlib's registry
    assert 'zimba' in plt.colormaps()
    print("Colormap 'zimba' is now available in Matplotlib.")

    # Demonstrate using the colormap
    print("\nDemonstrating the 'zimba' colormap with a sample plot...")
    data = np.random.rand(10, 10) * 16 # Scale data to use the 16 colors
    
    fig, ax = plt.subplots()
    im = ax.imshow(data, cmap=my_cmap)
    fig.colorbar(im, ax=ax, ticks=np.arange(16))
    ax.set_title("Image with 'zimba' colormap")
    
    plt.show()

    print("\nTest complete.")
