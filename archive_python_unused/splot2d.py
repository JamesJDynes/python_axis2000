import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm

def splot2d(s, contour=False, log=False):
    """
    Plots a 2D aXis data structure.

    This is a Python conversion of the IDL procedure SPLOT2D.

    Args:
        s (dict): An aXis 2D data structure.
        contour (bool): If True, overlays a contour plot.
        log (bool): If True, uses a logarithmic color scale.
    """
    if not isinstance(s, dict) or s.get('t') != '2d':
        print("Error: Input must be a 2D aXis data structure.")
        return

    # Extract data and metadata
    d = s.get('d')
    x = s.get('x')
    y = s.get('y')
    xl = s.get('xl', 'X-Axis')
    yl = s.get('yl', 'Y-Axis')
    dl = s.get('dl', '2D Data')

    if d is None or x is None or y is None:
        print("Error: Data structure is missing 'd', 'x', or 'y' keys.")
        return

    # --- Plotting ---
    fig, ax = plt.subplots()

    # Define the extent for the image axes
    extent = [x[0], x[-1], y[0], y[-1]]
    
    # Determine normalization for color scale
    norm = LogNorm() if log else None

    # Display the image. Data must be transposed for imshow.
    # origin='lower' places the (0,0) index at the bottom-left.
    im = ax.imshow(d.T, origin='lower', extent=extent, aspect='equal', norm=norm, cmap='inferno')
    
    # Overlay contour plot if requested
    if contour:
        ax.contour(x, y, d.T, colors='white', linewidths=0.5)

    # Add a colorbar
    fig.colorbar(im, ax=ax, label='Intensity')

    # Set titles and labels
    ax.set_xlabel(xl)
    ax.set_ylabel(yl)
    ax.set_title(dl)
    
    # The IDL xyouts command with /normal uses normalized coordinates (0-1).
    # ax.text with transform=ax.transAxes does the same.
    # ax.text(0.02, 0.95, dl, transform=ax.transAxes, color='white',
    #         verticalalignment='top', bbox=dict(facecolor='black', alpha=0.5))


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing splot2d ---")

    # Create a sample 2D aXis structure
    nx, ny = 50, 30
    x_axis = np.linspace(0, 10, nx)
    y_axis = np.linspace(-5, 5, ny)
    xx, yy = np.meshgrid(x_axis, y_axis)
    # Create some interesting data (a 2D Gaussian)
    data = np.exp(-((xx.T - 5)**2 / 4) - ((yy.T - 0)**2 / 2))

    dummy_s = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': data,
        'dl': 'Test 2D Gaussian',
        'xl': 'X Position (um)',
        'yl': 'Y Position (um)'
    }

    # --- Test 1: Standard Plot ---
    print("\n1. Displaying standard plot...")
    splot2d(dummy_s)
    plt.suptitle("Test 1: Standard Plot")
    plt.show()

    # --- Test 2: Log Scale and Contours ---
    print("\n2. Displaying plot with log scale and contours...")
    splot2d(dummy_s, contour=True, log=True)
    plt.suptitle("Test 2: Log Scale + Contours")
    plt.show()

    print("\nTest complete.")
