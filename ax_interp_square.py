import numpy as np
from scipy.ndimage import zoom

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_interp_square(tmp, no_interpolate=False):
    """
    Takes 2D data recorded with non-square pixels and interpolates the
    sampling of the larger pixel axis so that the pixels are square.
    
    Args:
        tmp (dict): An aXis 2D data structure.
        no_interpolate (bool): If True, skips the interpolation.
        
    Returns:
        dict: The modified aXis 2D data structure with square pixels.
    """
    
    # Check if it's a 2D structure
    if not isinstance(tmp, dict) or tmp.get('t') != '2d':
        print('ax_interp_square: not a 2D data structure')
        return tmp

    if no_interpolate:
        return tmp

    # Load variables
    pix_diff = AXIS_STATE.get('pix_diff', 0.005)
    x = tmp['x']
    y = tmp['y']
    d = tmp['d']
    
    # Check for rectangular pixels
    if len(x) < 2 or len(y) < 2:
        return tmp # Not enough data to determine pixel size

    dx = abs(x[1] - x[0])
    dy = abs(y[1] - y[0])
    
    if abs(dx - dy) > pix_diff:
        # Pixels are rectangular, need to interpolate
        
        original_shape = d.shape # (rows, cols) in numpy
        
        if dx > dy:
            # X-pixels are larger, interpolate X-axis
            axis_log('Rectangular pixels: x interpolated')
            # New number of x-pixels
            nx = int(abs(np.floor((x[-1] - x[0]) / dy)) + 1)
            ny = len(y)
            
            # New x-axis
            x = np.linspace(x[0], x[-1], nx)
            tmp['xl'] = 'interp-square ' + tmp.get('xl', '')
            
        else: # dy > dx
            # Y-pixels are larger, interpolate Y-axis
            axis_log('Rectangular pixels: y interpolated')
            # New number of y-pixels
            ny = int(abs(np.floor((y[-1] - y[0]) / dx)) + 1)
            nx = len(x)
            
            # New y-axis
            y = np.linspace(y[0], y[-1], ny)
            tmp['yl'] = 'interp-square ' + tmp.get('yl', '')
            
        # Resample the data array
        # CONGRID in IDL resamples to new dimensions.
        # scipy.ndimage.zoom is a good equivalent.
        # Zoom factors are (new_shape / old_shape)
        
        # Note: IDL data is often (cols, rows), numpy is (rows, cols).
        # Let's assume tmp['d'] is (rows, cols)
        zoom_y = ny / original_shape[0]
        zoom_x = nx / original_shape[1]
        
        # order=3 for cubic interpolation, similar to cubic=-0.5 in IDL
        d = zoom(d, (zoom_y, zoom_x), order=3)
        
    # Rebuild the structure
    new_tmp = {
        't': '2d',
        'x': x,
        'y': y,
        'd': d,
        'e': tmp.get('e', 0.0),
        'xl': tmp.get('xl', ''),
        'yl': tmp.get('yl', ''),
        'dl': tmp.get('dl', '')
    }
    
    return new_tmp

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_interp_square ---")
    
    # Create a dummy image with rectangular pixels
    nx, ny = 50, 100 # X is sampled less frequently
    x_step = 0.2
    y_step = 0.1
    
    x = np.arange(nx) * x_step
    y = np.arange(ny) * y_step
    
    # Data shape should be (rows, cols) -> (ny, nx)
    data = np.random.rand(ny, nx)
    
    image_struct = {'t': '2d', 'x': x, 'y': y, 'd': data, 'dl': 'Rectangular Pixels'}
    
    print(f"Original X step: {x_step}, Y step: {y_step}")
    print(f"Original shape: {data.shape}")
    
    # Run the function
    squared_struct = ax_interp_square(image_struct)
    
    if squared_struct:
        new_dx = squared_struct['x'][1] - squared_struct['x'][0]
        new_dy = squared_struct['y'][1] - squared_struct['y'][0]
        
        print("\nAfter interpolation:")
        print(f"New X step: {new_dx:.3f}, New Y step: {new_dy:.3f}")
        print(f"New shape: {squared_struct['d'].shape}")
        
        # Verify that pixel sizes are now approximately equal
        assert np.isclose(new_dx, new_dy)
        
        print("\nTest passed.")
    else:
        print("\nTest failed.")
        
    # Optional: Display results
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        
        ax1.imshow(image_struct['d'], aspect='equal', 
                   extent=[x[0], x[-1], y[-1], y[0]])
        ax1.set_title("Original (Stretched Display)")
        
        ax2.imshow(squared_struct['d'], aspect='equal', 
                   extent=[squared_struct['x'][0], squared_struct['x'][-1], 
                           squared_struct['y'][-1], squared_struct['y'][0]])
        ax2.set_title("Interpolated to Square Pixels")
        
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Cannot display images.")
