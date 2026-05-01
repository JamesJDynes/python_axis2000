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
    dmin, dmax = np.min(data), np.max(data)
    if dmax > dmin:
        return ((data - dmin) / (dmax - dmin) * 255).astype(np.uint8)
    return np.zeros_like(data, dtype=np.uint8)

def make_square(s):
    """Placeholder for making image square."""
    return s

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 11 # 0-10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value

def thumbzoom(num=9, buf_choice=None, color=False, all_scale=False):
    """
    Plots 4 or 9 buffers in the main image of AXIS.

    This is a Python conversion of the IDL procedure THUMBZOOM.

    Args:
        num (int): Number of buffers to display (4 or 9).
        buf_choice (list): Indices of the selected buffers.
        color (bool): Display images with current color table.
        all_scale (bool): Scale images by min/max of all displayed images.
    """
    # Determine grid size
    if num == 16:
        rc = 4
    elif num == 9:
        rc = 3
    elif num == 4:
        rc = 2
    else:
        print(f"THUMBZOOM: unknown rc for num={num}. Defaulting to 3x3.")
        num = 9
        rc = 3

    # Determine which buffers to plot
    if buf_choice:
        buf = buf_choice
    else:
        buf = list(range(1, num + 1))
        if num == 4:
            buf = [1, 2, 4, 5] # Default for 4 is 1,2,4,5 in IDL code

    # --- Generate Composite Image ---
    msiz = 360 # Main image size
    siz = int(msiz / rc)
    
    img_min = 1e20
    img_max = -1e20
    
    # Initialize composite image array
    d_all = np.zeros((rc * siz, rc * siz))
    
    # First pass: find global min/max and populate d_all
    for i in range(num):
        if i >= len(buf): break
        buf_idx = buf[i]
        
        # Get data from state
        data_list = AXIS_STATE.get('Data', [])
        if buf_idx < len(data_list):
            tmp = data_list[buf_idx]
        else:
            tmp = None

        if tmp and isinstance(tmp, dict) and tmp.get('t') == '2d':
            d = tmp.get('d')
            
            # Update global min/max
            img_min = min(img_min, np.min(d))
            img_max = max(img_max, np.max(d))
            
            # Calculate position in grid
            # IDL: k = 1 + i MOD rc (row), j = 1 + i/rc (col)
            # Python (0-based): row = i // rc, col = i % rc
            # Note: IDL code fills d_all((k-1)*siz:k*siz-1, (j-1)*siz:j*siz-1)
            # where k is row index (1-based) and j is col index (1-based).
            # Wait, IDL code: k = 1 + i MOD rc (cols?), j = 1 + i/rc (rows?)
            # Let's stick to standard grid layout: row-major or col-major.
            # IDL `tv` plots from bottom-left.
            # Let's use matplotlib subplots for display, but we still need d_all for buffer 10.
            
            # Resize to tile size
            zoom_factors = (siz / d.shape[0], siz / d.shape[1])
            b = zoom(d, zoom_factors, order=1)
            
            # Place in composite array
            # We'll fill row by row from top to bottom for d_all to match visual expectation
            row = i // rc
            col = i % rc
            # In array coordinates (y, x):
            y_start = row * siz
            y_end = (row + 1) * siz
            x_start = col * siz
            x_end = (col + 1) * siz
            
            # Ensure dimensions match exactly (zoom might be off by 1 pixel due to rounding)
            b_resized = b[:siz, :siz] # Crop if larger
            # Pad if smaller? zoom usually handles it.
            
            if b_resized.shape == (siz, siz):
                 d_all[y_start:y_end, x_start:x_end] = b_resized

    # Store composite image in buffer 10
    t_xy = np.arange(rc * siz)
    comp_img = {
        't': '2d', 'x': t_xy, 'y': t_xy,
        'xl': 'X (pixels)', 'yl': 'Y (pixels)',
        'd': d_all, 'dl': 'composite image'
    }
    HANDLE_VALUE(10, comp_img, set_val=True)

    # --- Display ---
    # Create a figure with subplots
    fig, axes = plt.subplots(rc, rc, figsize=(6, 6))
    # axes is 2D array if rc > 1
    if rc == 1: axes = np.array([[axes]])
    
    for i in range(num):
        if i >= len(buf): break
        buf_idx = buf[i]
        
        # Grid position
        row = i // rc
        col = i % rc
        ax = axes[row, col]
        
        # Get data
        data_list = AXIS_STATE.get('Data', [])
        tmp = data_list[buf_idx] if buf_idx < len(data_list) else None
        
        if tmp and isinstance(tmp, dict):
            if tmp.get('t') == '2d':
                d = tmp.get('d')
                if all_scale:
                    # Scale using global min/max
                    # Map [img_min, img_max] to [0, 255]
                    if img_max > img_min:
                        d_scaled = ((d - img_min) / (img_max - img_min) * 255).astype(np.uint8)
                    else:
                        d_scaled = np.zeros_like(d, dtype=np.uint8)
                    ax.imshow(d_scaled.T, origin='lower', cmap='gray')
                else:
                    # Individual scaling
                    ax.imshow(d.T, origin='lower', cmap='gray')
                ax.set_title(f"Buf {buf_idx}")
                
            elif tmp.get('t') == '1d':
                x = tmp.get('x')
                y = tmp.get('d')
                ax.plot(x, y)
                ax.set_title(f"Buf {buf_idx}")
            
            elif tmp.get('t') == '3d':
                 # Handle 3D/RGB
                 d = tmp.get('d')
                 if d.ndim == 3 and d.shape[2] == 3:
                     ax.imshow(d.astype(np.uint8))
                 else:
                     ax.imshow(d[:,:,0].T, origin='lower', cmap='gray')
                 ax.set_title(f"Buf {buf_idx}")
        else:
            ax.axis('off') # Empty buffer

        ax.axis('off') # Hide axes ticks for thumbnails

    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing thumbzoom ---")

    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 11
    
    # Fill some buffers
    for i in range(1, 10):
        if i % 2 == 0:
            # 2D Image
            AXIS_STATE['Data'][i] = {
                't': '2d',
                'd': np.random.rand(50, 50) * (i * 10),
                'x': np.arange(50), 'y': np.arange(50)
            }
        else:
            # 1D Spectrum
            AXIS_STATE['Data'][i] = {
                't': '1d',
                'd': np.sin(np.linspace(0, 10, 50)) * i,
                'x': np.linspace(0, 10, 50)
            }

    # Run test
    print("Displaying 3x3 grid...")
    thumbzoom(num=9)
    
    # Verify composite image creation
    comp = AXIS_STATE['Data'][10]
    if comp:
        print("Composite image created in buffer 10.")
        print(f"Shape: {comp['d'].shape}")
        assert comp['d'].shape == (360, 360) # 3 * 120
    else:
        print("Failed to create composite image.")

    print("\nTest complete.")
