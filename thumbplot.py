import numpy as np
import matplotlib.pyplot as plt
from scipy.ndimage import zoom

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def ax_imscl(data):
    """Placeholder for image scaling."""
    # Simple min-max scaling to 0-255
    dmin, dmax = np.min(data), np.max(data)
    if dmax > dmin:
        return ((data - dmin) / (dmax - dmin) * 255).astype(np.uint8)
    return np.zeros_like(data, dtype=np.uint8)

def make_square(s):
    """Placeholder for making image square."""
    # In a real implementation, this would pad/crop the image
    # For now, we just return the structure as is
    return s

def thumbplot(buf_num):
    """
    Plots a thumbnail of buffer data in BufNum.

    This is a Python conversion of the IDL procedure THUMBPLOT.

    Args:
        buf_num (int): The buffer number to update (1-9).
    """
    if buf_num < 1 or buf_num > 9:
        return

    # Get data from global state
    data_list = AXIS_STATE.get('Data', [])
    # Adjust for 0-based indexing if Data is a list, or use dict if it's a dict
    # Assuming Data is a list where index 0 is buffer 0 (unused here), index 1 is buffer 1...
    if buf_num >= len(data_list):
        print(f"Buffer {buf_num} is empty.")
        return
    
    tmp = data_list[buf_num]
    
    if not isinstance(tmp, dict) or 't' not in tmp:
        # Erase thumbnail if no data
        print(f"Erasing thumbnail {buf_num}")
        # In a GUI, we would clear the canvas.
        return

    # Simulate setting the drawing window
    print(f"Updating thumbnail for buffer {buf_num}...")
    
    # Create a small figure for the thumbnail
    fig = plt.figure(figsize=(1, 1), dpi=50) # 50x50 pixels approx
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis('off')

    data_type = tmp.get('t')
    
    if data_type == '3d':
        # Handle 3D data (e.g., RGB image)
        d = tmp.get('d')
        if d.ndim == 3 and d.shape[2] == 3:
            # RGB image
            # Resize to thumbnail size (51x51)
            # scipy.ndimage.zoom expects zoom factors
            zoom_factors = (51 / d.shape[0], 51 / d.shape[1], 1)
            thumb_img = zoom(d, zoom_factors, order=1)
            ax.imshow(thumb_img.astype(np.uint8))
        else:
            # Treat as 2D (e.g., first slice)
            d2d = d[:, :, 0] if d.ndim == 3 else d
            # Resize
            zoom_factors = (51 / d2d.shape[0], 51 / d2d.shape[1])
            thumb_img = zoom(d2d, zoom_factors, order=1)
            ax.imshow(thumb_img, cmap='gray')

    elif data_type == '2d':
        # Handle 2D image
        d = tmp.get('d')
        # Resize
        zoom_factors = (51 / d.shape[0], 51 / d.shape[1])
        thumb_img = zoom(d, zoom_factors, order=1)
        # Scale intensity
        thumb_img_scaled = ax_imscl(thumb_img)
        ax.imshow(thumb_img_scaled, cmap='gray')

    elif data_type == '1d':
        # Handle 1D spectrum
        x = tmp.get('x')
        y = tmp.get('d')
        
        # Check for non-monotonic x-axis (multiple scans)
        dx = np.diff(x)
        breaks = np.where(dx < 0)[0]
        
        if len(breaks) > 0:
            # Plot segments
            start = 0
            for b in breaks:
                end = b + 1
                ax.plot(x[start:end], y[start:end], color='blue')
                start = end
            ax.plot(x[start:], y[start:], color='blue')
        else:
            ax.plot(x, y, color='blue')
            
    else:
        print(f"Unknown data type: {data_type}")

    # In a real GUI application, we would draw this figure onto the specific
    # canvas associated with buf_num. Here we just show it or save it.
    # plt.show() 
    plt.close(fig) # Close to avoid memory leak in loop

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing thumbplot ---")

    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 10 # 0-9
    
    # Buffer 1: 2D Image
    AXIS_STATE['Data'][1] = {
        't': '2d',
        'd': np.random.rand(100, 100),
        'x': np.arange(100),
        'y': np.arange(100)
    }
    
    # Buffer 2: 1D Spectrum
    AXIS_STATE['Data'][2] = {
        't': '1d',
        'd': np.sin(np.linspace(0, 10, 100)),
        'x': np.linspace(0, 10, 100)
    }

    # Run tests
    thumbplot(1)
    thumbplot(2)
    thumbplot(3) # Empty

    print("\nTest complete.")
