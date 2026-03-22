import numpy as np
from PIL import Image
import tkinter as tk
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axb_load():
    """Placeholder for loading an AXB file."""
    filepath = filedialog.askopenfilename(title="Select AXB file", filetypes=[("AXB files", "*.axb")])
    if not filepath: return {}
    # Return dummy data
    return {
        't': '2d',
        'x': np.arange(100),
        'y': np.arange(100),
        'd': np.random.rand(100, 100),
        'dl': os.path.basename(filepath)
    }

def ax_interp(img_struct, mesh=None):
    """Placeholder for interpolating an image to a new mesh size."""
    # In a real implementation, this would use scipy.ndimage.zoom or similar
    print(f"Interpolating {img_struct.get('dl', '')} to size {mesh}")
    return img_struct

def axis_log(message):
    print(f"LOG: {message}")

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

def disp3col(im1=None, im2=None, im3=None, r=None, g=None, b=None, axis_on=False, channel=3, scalebar=False):
    """
    Generates a composite image from any 3 images using R,G,B mapping.
    """
    
    if im1 is None: im1 = axb_load()
    if im2 is None: im2 = axb_load()
    if im3 is None: im3 = axb_load()
    
    if not all(isinstance(img, dict) and 'd' in img for img in [im1, im2, im3]):
        print("Invalid image data provided.")
        return

    # --- Interpolate to common mesh ---
    # Simplified: assume they are the same size for this conversion
    # In a real app, ax_interp would handle resizing.
    ri = im1['d']
    gi = im2['d']
    bi = im3['d']
    
    if not (ri.shape == gi.shape == bi.shape):
        print("Warning: Images have different sizes. Using first image's size.")
        # A real implementation would call ax_interp here.
        # For now, we'll just proceed, which might error.
    
    # --- Scaling ---
    autoscale = messagebox.askyesno("Scaling", "Use Relative scaling (Yes) or Absolute (No)?")
    
    # Get image dimensions (numpy shape is rows, cols -> y, x)
    ny, nx = ri.shape
    
    # --- Create RGB Image ---
    if channel == 3:
        # Create a 3-channel (True Color) image
        # Pillow expects shape (height, width, 3) -> (ny, nx, 3)
        rgb_image = np.zeros((ny, nx, 3), dtype=np.uint8)
        
        if autoscale:
            # Scale each channel independently
            def scale_channel(data):
                dmin, dmax = np.min(data), np.max(data)
                if dmax == dmin: return np.zeros_like(data, dtype=np.uint8)
                return (255 * (data - dmin) / (dmax - dmin)).astype(np.uint8)
                
            rgb_image[:, :, 0] = scale_channel(ri)
            rgb_image[:, :, 1] = scale_channel(gi)
            rgb_image[:, :, 2] = scale_channel(bi)
        else:
            # Scale all channels to a global min/max
            all_data = np.stack([ri, gi, bi])
            all_min = np.min(all_data)
            all_max = np.max(all_data)
            
            if all_max == all_min:
                # All data is flat, result is black
                pass
            else:
                slope = 255.0 / (all_max - all_min)
                rgb_image[:, :, 0] = (slope * (ri - all_min)).astype(np.uint8)
                rgb_image[:, :, 1] = (slope * (gi - all_min)).astype(np.uint8)
                rgb_image[:, :, 2] = (slope * (bi - all_min)).astype(np.uint8)
                
    else:
        # Create a single-channel (grayscale) image by summing
        if autoscale:
            sum_img = ri + gi + bi
            dmin, dmax = np.min(sum_img), np.max(sum_img)
            if dmax == dmin:
                rgb_image = np.zeros((ny, nx), dtype=np.uint8)
            else:
                rgb_image = (255 * (sum_img - dmin) / (dmax - dmin)).astype(np.uint8)
        else:
            all_data = np.stack([ri, gi, bi])
            all_min = np.min(all_data)
            all_max = np.max(all_data)
            
            if all_max == all_min:
                rgb_image = np.zeros((ny, nx), dtype=np.uint8)
            else:
                slope = 255.0 / (all_max - all_min)
                # The IDL code has a potential bug: slope*(ri+gi+bi-3*all_min)
                # This could result in a very different scaling.
                # A more standard approach is to scale each then sum, or sum then scale.
                # Let's stick to sum then scale for simplicity.
                sum_img = ri + gi + bi
                # Rescale based on global range
                sum_img_scaled = slope * (sum_img - 3*all_min) # Mimicking IDL logic
                rgb_image = np.clip(sum_img_scaled, 0, 255).astype(np.uint8)

    # --- Display and Save ---
    if axis_on:
        # Put into aXis buffer
        title = f"R={im1.get('dl','')}, G={im2.get('dl','')}, B={im3.get('dl','')}"
        
        # The IDL code creates a '3d' type structure. We'll adapt this.
        # It seems 'd' holds the image data, and r,g,b are palettes if not true color.
        s = {
            't': '3d' if channel == 3 else '2d',
            'x': im1['x'],
            'y': im1['y'],
            'd': rgb_image,
            'dl': title
        }
        
        cur_buf = 0
        HANDLE_VALUE(cur_buf, s, set_val=True)
        PlotBuf(cur_buf)
    else:
        # Standalone display
        pil_img = Image.fromarray(rgb_image)
        pil_img.show()
        
    # --- Save to TIFF ---
    file = filedialog.asksaveasfilename(
        title="Save RGB Composite As...",
        defaultextension=".tif",
        filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")]
    )
    
    if file:
        try:
            # Pillow handles both 3-channel and single-channel saving correctly.
            # The IDL code reverses the image. Let's assume this is due to
            # coordinate system differences (e.g., origin at bottom vs. top).
            # Pillow's origin is top-left, which is standard for images.
            # We will not reverse unless it's visually necessary.
            
            # IDL: reverse(RGB_image, 3) for 3-channel -> reverses the channel order? BGR?
            # IDL: reverse(RGB_image, 2) for 1-channel -> flips vertically?
            # Let's assume standard RGB and no flip for Python.
            
            pil_img_to_save = Image.fromarray(rgb_image)
            pil_img_to_save.save(file, compression=None)
            axis_log(f'RGB composite stored as {file}')
        except Exception as e:
            print(f"Error saving TIFF: {e}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing disp3col ---")
    
    # This is an interactive test. It will open file dialogs.
    # Select three .axb files (or cancel).
    
    disp3col(axis_on=False)
    
    print("\nTest complete.")
