import numpy as np
import matplotlib.pyplot as plt

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_color():
    """Placeholder for setting a standard color scheme."""
    plt.style.use('default')

def ax_imscl(data):
    """
    Placeholder for ax_imscl. In IDL, this likely performs some scaling.
    In matplotlib, imshow handles scaling automatically, so we just pass the data through.
    """
    return data

def plot2d(s, log=False, norm=False, **kwargs):
    """
    Plots a 2D data set (image) from an aXis structure.

    Args:
        s (dict): An aXis 2D data structure.
        log (bool): If True, plot the natural logarithm of the data.
        norm (bool): If True, plot the data normalized to s['dn'].
        **kwargs: Extra keyword arguments passed to matplotlib's imshow.
    """
    if not isinstance(s, dict) or s.get('t') != '2d':
        print("Input must be a valid 2D aXis structure.")
        return

    ax_color()  # Set standard color scheme

    d = s['d'].copy().astype(float)

    if log:
        # Use np.log, handle zeros by setting resulting -inf to 0
        with np.errstate(divide='ignore'):
            d = np.log(d)
        d[np.isneginf(d)] = 0  # Set -inf to 0
        d = np.nan_to_num(d)   # Handle any other NaNs

    if norm and 'dn' in s:
        # Use np.divide to handle potential division by zero
        d = np.divide(d, s['dn'], out=np.zeros_like(d), where=s['dn']!=0)
        d = np.nan_to_num(d)

    # --- Plotting ---
    # IDL's PLOT + TVSCL is equivalent to matplotlib's imshow with extent
    fig, ax = plt.subplots()

    # Data in aXis is often (nx, ny). Matplotlib imshow expects (ny, nx).
    # So we transpose the data.
    # The extent defines the coordinates of the image corners: [left, right, bottom, top]
    extent = [s['x'][0], s['x'][-1], s['y'][0], s['y'][-1]]

    im = ax.imshow(
        d.T,
        origin='lower',
        extent=extent,
        aspect='equal',
        **kwargs
    )

    fig.colorbar(im, ax=ax)
    ax.set_xlabel(s.get('xl', ''))
    ax.set_ylabel(s.get('yl', ''))
    ax.set_title(s.get('dl', ''))

    # Save current ranges for lineout use
    AXIS_STATE['Xrng'] = (s['x'][0], s['x'][-1])
    AXIS_STATE['Yrng'] = (s['y'][0], s['y'][-1])
    AXIS_STATE['Zrng'] = (np.min(d), np.max(d))

    plt.show()


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing plot2d ---")

    # Create a sample 2D data structure
    x_axis = np.linspace(-5, 5, 100)
    y_axis = np.linspace(-10, 10, 200)
    xx, yy = np.meshgrid(x_axis, y_axis, indexing='ij')
    
    # A 2D Gaussian peak
    data = 100 * np.exp(-((xx**2)/4 + (yy**2)/16)) + 10
    
    # A normalization array
    norm_data = np.ones_like(data) * 50

    sample_struct = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': data,
        'dn': norm_data,
        'xl': 'X Position (um)',
        'yl': 'Y Position (um)',
        'dl': 'Sample 2D Gaussian'
    }

    print("\n1. Plotting standard image...")
    plot2d(sample_struct)

    print("\n2. Plotting log-scaled image...")
    plot2d(sample_struct, log=True)
    
    print("\n3. Plotting normalized image...")
    plot2d(sample_struct, norm=True)

    print("\nTests complete. Check the plots.")
    print(f"Final Z-range stored in state: {AXIS_STATE.get('Zrng')}")
