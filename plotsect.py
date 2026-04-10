import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import map_coordinates

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def plotsect(s):
    """
    Plots a cross-section (lineout) of a 2D image.

    The user selects two points on the image, and the function plots the
    intensity profile along the line connecting those two points.

    This is a Python conversion of the IDL procedure PLOTSECT.

    Args:
        s (dict): An aXis 2D data structure.

    Returns:
        dict: An aXis 1D data structure containing the lineout profile,
              or None if the process is cancelled.
    """
    if not isinstance(s, dict) or s.get('t') != '2d':
        print("Input must be a valid 2D aXis structure.")
        return None

    d = s['d']
    x_axis = s['x']
    y_axis = s['y']

    # --- Display the image and get user input ---
    fig, ax = plt.subplots()
    ax.imshow(d.T, origin='lower', extent=[x_axis[0], x_axis[-1], y_axis[0], y_axis[-1]], aspect='equal')
    ax.set_title("Select start and end points for the lineout")
    ax.set_xlabel(s.get('xl', ''))
    ax.set_ylabel(s.get('yl', ''))

    print("Please click two points on the image to define the line section.")
    points = plt.ginput(2, timeout=-1)
    plt.close(fig)

    if len(points) < 2:
        print("Lineout cancelled.")
        return None

    (x1, y1), (x2, y2) = points

    # --- Convert physical coordinates to pixel indices ---
    # We need to map the clicked coordinates (which are in the units of x_axis, y_axis)
    # to the array indices of the data 'd'.
    # Note: aXis 'd' is (nx, ny), so we need to map to (ix, iy).
    ix1 = np.argmin(np.abs(x_axis - x1))
    iy1 = np.argmin(np.abs(y_axis - y1))
    ix2 = np.argmin(np.abs(x_axis - x2))
    iy2 = np.argmin(np.abs(y_axis - y2))

    # --- Extract data along the line ---
    num_points = int(np.hypot(ix2 - ix1, iy2 - iy1))
    if num_points == 0:
        print("Start and end points are the same.")
        return None

    ix = np.linspace(ix1, ix2, num_points)
    iy = np.linspace(iy1, iy2, num_points)

    # map_coordinates expects coordinates in (row, col) order.
    # Our data 'd' is (nx, ny), which is (col, row). So we pass (ix, iy).
    lineout_data = map_coordinates(d, np.vstack((ix, iy)))

    # --- Create the distance axis for the lineout plot ---
    distance = np.hypot((x2 - x1), (y2 - y1))
    lineout_axis = np.linspace(0, distance, num_points)

    # --- Plot the lineout ---
    fig_lineout, ax_lineout = plt.subplots()
    ax_lineout.plot(lineout_axis, lineout_data)
    ax_lineout.set_title(f"Lineout from ({x1:.2f}, {y1:.2f}) to ({x2:.2f}, {y2:.2f})")
    ax_lineout.set_xlabel("Distance (um)")
    ax_lineout.set_ylabel("Intensity")
    ax_lineout.grid(True)
    plt.show()

    # --- Create and return the 1D aXis structure ---
    lineout_struct = {
        't': '1d',
        'x': lineout_axis,
        'd': lineout_data,
        'xl': 'Distance (um)',
        'yl': 'Intensity',
        'dl': f"Lineout of {s.get('dl', 'image')}"
    }

    return lineout_struct


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing plotsect ---")

    # Create a sample 2D data structure (a Gaussian blob)
    x = np.linspace(-10, 10, 100)
    y = np.linspace(-10, 10, 100)
    xx, yy = np.meshgrid(x, y, indexing='ij')
    data = np.exp(-(xx**2 + yy**2) / 8)

    sample_struct = {
        't': '2d',
        'x': x,
        'y': y,
        'd': data,
        'dl': 'Gaussian Blob'
    }

    print("An interactive plot will be shown.")
    print("Click two points to draw a line across the bright spot.")

    # Run the interactive function
    lineout = plotsect(sample_struct)

    if lineout:
        print("\nLineout successful. A second plot shows the profile.")
        print(f"Returned 1D structure with {len(lineout['d'])} points.")
        assert lineout['t'] == '1d'
    else:
        print("\nLineout was cancelled or failed.")

    print("\nTest complete.")
