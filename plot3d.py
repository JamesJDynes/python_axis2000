import numpy as np
import matplotlib.pyplot as plt
from tkinter import simpledialog, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_color():
    """Placeholder for setting a standard color scheme."""
    plt.style.use('default')

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    # Ensure a root window exists for the dialog, but keep it hidden.
    root = Tk()
    root.withdraw()
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        AXIS_STATE['Data'][handle] = value
        print(f"Data updated in buffer {handle}.")

def plot3d(s, log=False, norm=False, **kwargs):
    """
    Plots a slice from a 3D data set (stack) from an aXis structure.

    Args:
        s (dict): An aXis 3d data structure.
        log (bool): If True, plot the natural logarithm of the data.
        norm (bool): If True, plot the data normalized to s['dn'].
        **kwargs: Extra keyword arguments passed to matplotlib's imshow.
    """
    if not isinstance(s, dict) or s.get('t') != '3d':
        print("Input must be a valid 3D aXis structure.")
        return

    ax_color()  # Set standard color scheme

    # Get the number of images in the stack
    # IDL shape is (nx, ny, nz). Numpy shape is often (nz, ny, nx).
    # Assuming aXis structure 'd' is (nx, ny, nz) to match IDL.
    try:
        nx, ny, nz = s['d'].shape
    except ValueError:
        print("Data 'd' is not a 3D array.")
        return

    # Ask user which image to display
    prompt = f'Select image # (0 to {nz-1})'
    nc = get_num(prompt=prompt, val=0)

    if nc is None or not (0 <= nc < nz):
        print("Invalid image number selected.")
        return

    # Extract the selected slice
    d_slice = s['d'][:, :, nc].copy().astype(float)

    # Apply log or norm if requested
    if log:
        with np.errstate(divide='ignore'):
            d_slice = np.log(d_slice)
        d_slice[np.isneginf(d_slice)] = 0
        d_slice = np.nan_to_num(d_slice)

    if norm and 'dn' in s:
        # Check if dn is 2D or 3D
        if s['dn'].ndim == 3:
            norm_slice = s['dn'][:, :, nc]
        else: # Assume 2D normalization plane
            norm_slice = s['dn']
        d_slice = np.divide(d_slice, norm_slice, out=np.zeros_like(d_slice), where=norm_slice!=0)
        d_slice = np.nan_to_num(d_slice)

    # --- Plotting ---
    fig, ax = plt.subplots()
    extent = [s['x'][0], s['x'][-1], s['y'][0], s['y'][-1]]

    im = ax.imshow(
        d_slice.T,
        origin='lower',
        extent=extent,
        aspect='equal',
        **kwargs
    )

    fig.colorbar(im, ax=ax)
    ax.set_xlabel(s.get('xl', ''))
    ax.set_ylabel(s.get('yl', ''))
    
    # Update title with slice number
    title = s.get('dl', '') + f' [Slice {nc}]'
    ax.set_title(title)

    # --- Update State ---
    # Save current ranges
    AXIS_STATE['Xrng'] = (s['x'][0], s['x'][-1])
    AXIS_STATE['Yrng'] = (s['y'][0], s['y'][-1])
    AXIS_STATE['Zrng'] = (np.min(d_slice), np.max(d_slice))
    
    # Put the selected 2D slice into buffer 0 as a 2D structure
    s_2d = {
        't': '2d',
        'x': s['x'],
        'y': s['y'],
        'd': d_slice,
        'xl': s.get('xl', ''),
        'yl': s.get('yl', ''),
        'dl': title
    }
    HANDLE_VALUE(0, s_2d, set_val=True)

    plt.show()


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing plot3d ---")

    # Create a sample 3D data structure
    x_axis = np.linspace(-5, 5, 50)
    y_axis = np.linspace(-10, 10, 100)
    z_axis = np.arange(10) # 10 slices
    
    # Create a 3D stack where a Gaussian peak moves with each slice
    data_stack = np.zeros((50, 100, 10))
    for i in range(10):
        center_x = i - 5 
        xx, yy = np.meshgrid(x_axis, y_axis, indexing='ij')
        data_stack[:, :, i] = 100 * np.exp(-(((xx - center_x)**2)/4 + (yy**2)/16))

    sample_struct = {
        't': '3d',
        'x': x_axis,
        'y': y_axis,
        'z': z_axis,
        'd': data_stack,
        'dl': 'Moving Gaussian Stack'
    }

    # Mock the user input dialog
    simpledialog.askinteger = lambda *args, **kwargs: 3 # Always select slice 3

    print("\nPlotting slice 3 from the stack...")
    plot3d(sample_struct)

    # Verify that buffer 0 was updated
    print("\nVerifying buffer 0 content...")
    buffer_0_data = AXIS_STATE.get('Data', {}).get(0)
    if buffer_0_data:
        assert buffer_0_data['t'] == '2d'
        assert buffer_0_data['d'].shape == (50, 100)
        print("Buffer 0 updated correctly.")
    else:
        print("Buffer 0 was not updated.")

    print("\nTest complete. Check the plot.")
