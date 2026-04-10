import numpy as np
from scipy.ndimage import zoom
import tkinter as tk
from tkinter import simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axis_log(message):
    print(f"LOG: {message}")

def ax_interp(image, bin_factor=None, mesh=None):
    """
    Resamples a 2D image to new dimensions.
    
    This is a Python conversion of the IDL function AX_INTERP.
    
    Args:
        image (dict): An aXis2000 2D image structure.
        bin_factor (int, optional): The factor by which to bin the image.
        mesh (list or tuple, optional): The new [x_pixels, y_pixels] dimensions.
        
    Returns:
        dict: The resampled image structure, or the original on failure.
    """
    
    if not isinstance(image, dict) or image.get('t') != '2d':
        axis_log('ax_interp: Input must be a 2D image structure.')
        return image
        
    original_data = image['d']
    ny, nx = original_data.shape # NumPy shape is (rows, cols)
    
    new_nx = 0
    new_ny = 0
    
    if bin_factor is not None:
        new_nx = int(nx / bin_factor)
        new_ny = int(ny / bin_factor)
    elif mesh is not None:
        new_nx = int(mesh[0])
        new_ny = int(mesh[1])
    else:
        # If no parameters, prompt user
        axis_on = AXIS_STATE.get('Axis_ID') is not None
        parent = AXIS_STATE.get('Axis_ID') if axis_on else None
        
        new_nx = int(get_num(prompt='New # X pixels', val=nx, group=parent))
        new_ny = int(get_num(prompt='New # Y pixels', val=ny, group=parent))

    if new_nx <= 0 or new_ny <= 0:
        axis_log('ax_interp: Invalid new dimensions.')
        return image

    # Calculate zoom factors
    # zoom function takes (zoom_y, zoom_x)
    zoom_y = new_ny / ny
    zoom_x = new_nx / nx
    
    # Perform interpolation using scipy.ndimage.zoom
    # order=1 corresponds to bilinear interpolation, similar to IDL's default CONGRID
    # The IDL code uses cubic=-0.5 which is a specific high-quality interpolation.
    # order=3 (cubic) in scipy is a good equivalent.
    try:
        resampled_data = zoom(original_data, (zoom_y, zoom_x), order=3)
    except Exception as e:
        axis_log(f"Error during interpolation: {e}")
        return image
        
    # Create new axes
    # The new axes should span the same range as the old ones.
    x_start, x_stop = image['x'][0], image['x'][-1]
    y_start, y_stop = image['y'][0], image['y'][-1]
    
    new_x = np.linspace(x_start, x_stop, new_nx)
    new_y = np.linspace(y_start, y_stop, new_ny)
    
    # Create new structure
    resampled_image = image.copy()
    resampled_image['d'] = resampled_data
    resampled_image['x'] = new_x
    resampled_image['y'] = new_y
    resampled_image['dl'] += ' interp'
    
    return resampled_image

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_interp ---")
    
    # Create a dummy image
    nx, ny = 100, 50
    x = np.linspace(0, 10, nx)
    y = np.linspace(0, 5, ny)
    xx, yy = np.meshgrid(x, y)
    data = np.sin(xx) + np.cos(yy)
    
    image_struct = {'t': '2d', 'x': x, 'y': y, 'd': data.T, 'dl': 'Test Image'} # Note transpose to match (cols, rows)
    
    # Test 1: Binning
    print("\nTest 1: Binning by factor 2")
    binned_img = ax_interp(image_struct, bin_factor=2)
    if binned_img:
        print(f"Original shape: {image_struct['d'].shape}")
        print(f"New shape: {binned_img['d'].shape}")
        assert binned_img['d'].shape == (25, 50) # (ny/2, nx/2)
        
    # Test 2: Resampling to a specific mesh
    print("\nTest 2: Resampling to mesh [80, 40]")
    meshed_img = ax_interp(image_struct, mesh=[80, 40])
    if meshed_img:
        print(f"Original shape: {image_struct['d'].shape}")
        print(f"New shape: {meshed_img['d'].shape}")
        assert meshed_img['d'].shape == (40, 80) # (ny, nx)
        
    # Test 3: Interactive (will open dialogs)
    # print("\nTest 3: Interactive mode")
    # interactive_img = ax_interp(image_struct)
    # if interactive_img:
    #     print(f"Interactive new shape: {interactive_img['d'].shape}")
        
    print("\nTests complete.")
    
    # Optional: Display results
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(15, 4))
        ax1.imshow(image_struct['d'].T, aspect='equal')
        ax1.set_title("Original")
        ax2.imshow(binned_img['d'].T, aspect='equal')
        ax2.set_title("Binned x2")
        ax3.imshow(meshed_img['d'].T, aspect='equal')
        ax3.set_title("Meshed to 80x40")
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Cannot display images.")
