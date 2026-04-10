import numpy as np
import matplotlib.pyplot as plt

# --- Placeholder/Imported functions ---
# In a real application, splot would be a function that creates a new plot window.
def splot(s):
    """Placeholder for plotting a 1D aXis spectrum."""
    if not isinstance(s, dict) or s.get('t') != '1d':
        return
    
    fig, ax = plt.subplots()
    ax.plot(s.get('x'), s.get('d'))
    ax.set_title(s.get('dl', 'Spectrum'))
    ax.set_xlabel(s.get('xl', 'X-Axis'))
    ax.set_ylabel(s.get('yl', 'Y-Axis'))
    ax.grid(True)
    plt.show()

def splot3d(s):
    """
    Interactively plots spectra from a 3D aXis data structure.
    
    Displays an average image of the stack. Clicking on the image extracts
    and plots the spectrum at that point.

    This is a Python conversion of the IDL procedure SPLOT3D.

    Args:
        s (dict): An aXis 3D data structure.
    """
    if not isinstance(s, dict) or s.get('t') != '3d':
        print("Error: Input must be a 3D aXis data structure.")
        return

    # --- Prepare Data ---
    d_stack = s.get('d')
    x_axis = s.get('x')
    y_axis = s.get('y')
    z_axis = s.get('z')
    
    if d_stack is None or x_axis is None or y_axis is None or z_axis is None:
        print("Error: 3D data structure is missing 'd', 'x', 'y', or 'z' keys.")
        return

    # Create an average image for display by summing along the z-axis
    avg_image = np.sum(d_stack, axis=2)

    # --- Setup Interactive Plot ---
    fig, ax = plt.subplots()
    
    # Display the average image
    extent = [x_axis[0], x_axis[-1], y_axis[0], y_axis[-1]]
    ax.imshow(avg_image.T, origin='lower', extent=extent, aspect='equal', cmap='gray')
    ax.set_title(f"Click to extract spectrum from: {s.get('dl', '')}")
    ax.set_xlabel(s.get('xl', 'X-Axis'))
    ax.set_ylabel(s.get('yl', 'Y-Axis'))

    # --- Define the click event handler ---
    def onclick(event):
        # Ignore clicks outside the plot area
        if not event.inaxes:
            return

        # Get the click coordinates
        x_coord, y_coord = event.xdata, event.ydata
        
        # Find the nearest pixel indices
        ix = np.abs(x_axis - x_coord).argmin()
        iy = np.abs(y_axis - y_coord).argmin()
        
        print(f"Extracting spectrum at (ix={ix}, iy={iy})")
        
        # Extract the 1D spectrum from the stack
        spectrum_data = d_stack[ix, iy, :]
        
        # Create a new 1D aXis structure for the spectrum
        s1d = {
            't': '1d',
            'x': z_axis,
            'd': spectrum_data,
            'dn': spectrum_data.copy(),
            'xl': s.get('zl', 'Z-Axis'),
            'yl': 'Intensity',
            'dl': f"Spectrum at ({x_axis[ix]:.2f}, {y_axis[iy]:.2f})"
        }
        
        # Plot the extracted spectrum
        splot(s1d)

    # Connect the event handler to the plot
    fig.canvas.mpl_connect('button_press_event', onclick)

    # Show the interactive plot
    plt.show()


if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing splot3d ---")

    # Create a sample 3D aXis structure
    nx, ny, nz = 50, 50, 100
    x = np.linspace(0, 10, nx)
    y = np.linspace(0, 10, ny)
    z = np.linspace(280, 290, nz)
    
    # Create a base stack of random noise
    stack = np.random.rand(nx, ny, nz) * 0.1
    
    # Add a "hotspot" with a clear peak in the spectra
    peak_energy = 285.0
    peak_width = 1.0
    peak = np.exp(-((z - peak_energy)**2) / (2 * peak_width**2))
    stack[10:20, 10:20, :] += peak
    
    dummy_s = {
        't': '3d',
        'x': x, 'y': y, 'z': z,
        'd': stack,
        'dl': 'Test 3D Stack with Hotspot',
        'xl': 'X (um)', 'yl': 'Y (um)', 'zl': 'Energy (eV)'
    }

    print("\nDisplaying interactive plot.")
    print("Click inside the bright square to see a spectrum with a peak.")
    print("Click outside the square to see a noisy, flat spectrum.")
    
    # Run the function
    splot3d(dummy_s)

    print("\nTest complete.")
