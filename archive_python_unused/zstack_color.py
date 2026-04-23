import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap

# Placeholder for common blocks or global state
try:
    from zstack_color_common import ZSTACK_COLOR_STATE
except ImportError:
    ZSTACK_COLOR_STATE = {}

def zstack_color():
    """
    Sets up a specific color map for the Z-stack analysis tool.

    This is a Python conversion of the IDL procedure zstack_color.
    """
    # Define the Z-stack color map
    # The IDL code loads specific RGB values into the color table.
    # We will create a custom colormap in Matplotlib.
    
    # RGB values from the IDL code
    colors_rgb = [
        [0, 0, 0], [255, 0, 0], [0, 255, 0], [0, 0, 255],
        [255, 255, 0], [0, 255, 255], [255, 0, 255], [255, 255, 255],
        [128, 0, 0], [0, 128, 0], [0, 0, 128], [128, 128, 0],
        [0, 128, 128], [128, 0, 128], [128, 128, 128], [192, 192, 192]
    ]

    # Normalize to the range [0, 1] for Matplotlib
    colors_normalized = np.array(colors_rgb) / 255.0
    
    # Create a ListedColormap
    zstack_cmap = ListedColormap(colors_normalized, name='zstack')
    
    # Register the colormap so it can be used by name
    plt.register_cmap(cmap=zstack_cmap)
    
    print("Registered 'zstack' colormap.")
    
    # Update the global state if needed (e.g., storing the colormap object)
    ZSTACK_COLOR_STATE['zstack_cmap'] = zstack_cmap
    
    return zstack_cmap

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing zstack_color ---")

    # Run the function to register the colormap
    my_cmap = zstack_color()

    # Verification
    assert 'zstack' in plt.colormaps()
    print("Colormap 'zstack' is now available in Matplotlib.")

    # Demonstrate using the colormap
    print("\nDemonstrating the 'zstack' colormap with a sample plot...")
    # Create data that will use all 16 colors
    data = np.arange(16).reshape(4, 4)
    
    fig, ax = plt.subplots()
    im = ax.imshow(data, cmap=my_cmap)
    fig.colorbar(im, ax=ax, ticks=np.arange(16))
    ax.set_title("Image with 'zstack' colormap")
    
    plt.show()

    print("\nTest complete.")
