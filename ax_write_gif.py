import numpy as np
from PIL import Image

# Placeholder for common blocks or global state
# In IDL, common blocks are used to maintain state between calls.
# We'll use a class or a global dictionary to mimic this for the 'multiple' functionality.
AX_WRITE_GIF_STATE = {
    'images': [],
    'filename': None,
    'palette': None
}

def ax_write_gif(file, img=None, r=None, g=None, b=None, multiple=False, close=False):
    """
    Writes an image and color table to a GIF file.
    
    This is a Python conversion of the IDL procedure AX_WRITE_GIF.
    It uses the Pillow (PIL) library to handle GIF creation.
    
    Args:
        file (str): The output filename.
        img (np.ndarray): The 2D image array (indices into the color table).
        r, g, b (list/array, optional): Red, Green, Blue color vectors.
        multiple (bool): If True, accumulates images to write a multi-frame GIF.
        close (bool): If True, finalizes and saves the multi-frame GIF.
    """
    
    global AX_WRITE_GIF_STATE
    
    # --- Handle Close ---
    if close:
        if AX_WRITE_GIF_STATE['images']:
            # Save all accumulated images as an animated GIF
            first_img = AX_WRITE_GIF_STATE['images'][0]
            other_imgs = AX_WRITE_GIF_STATE['images'][1:]
            
            filename = AX_WRITE_GIF_STATE['filename']
            if not filename:
                print("Error: No filename specified for multi-frame GIF.")
                return

            try:
                first_img.save(
                    filename,
                    save_all=True,
                    append_images=other_imgs,
                    loop=0, # Loop forever
                    duration=100 # Default duration per frame in ms
                )
                print(f"Saved multi-frame GIF to {filename}")
            except Exception as e:
                print(f"Error saving GIF: {e}")
            
            # Reset state
            AX_WRITE_GIF_STATE['images'] = []
            AX_WRITE_GIF_STATE['filename'] = None
            AX_WRITE_GIF_STATE['palette'] = None
        return

    # --- Validate Input ---
    if img is None:
        print("Error: Image data is required.")
        return

    # Ensure image is a numpy array
    img_arr = np.array(img, dtype=np.uint8)
    
    # --- Handle Color Palette ---
    palette = []
    if r is not None and g is not None and b is not None:
        # Pad or truncate to 256 entries
        length = min(len(r), 256)
        for i in range(length):
            palette.extend([int(r[i]), int(g[i]), int(b[i])])
        # Pad with zeros if less than 256
        if length < 256:
            palette.extend([0, 0, 0] * (256 - length))
    else:
        # Default to grayscale if no palette provided
        for i in range(256):
            palette.extend([i, i, i])

    # Create PIL Image
    pil_img = Image.fromarray(img_arr, mode='P')
    pil_img.putpalette(palette)

    # --- Handle Multiple Images ---
    if multiple:
        if AX_WRITE_GIF_STATE['filename'] is None:
            AX_WRITE_GIF_STATE['filename'] = file
            # Store the palette from the first image to use for all?
            # GIF89a allows local palettes, but IDL code implies global.
            # Pillow handles this reasonably well.
            
        AX_WRITE_GIF_STATE['images'].append(pil_img)
    else:
        # Single image mode: write immediately
        try:
            pil_img.save(file)
            print(f"Saved GIF to {file}")
        except Exception as e:
            print(f"Error saving GIF: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_write_gif ---")
    
    # 1. Single Image Test
    print("\n1. Testing single image write...")
    img1 = np.zeros((100, 100), dtype=np.uint8)
    # Create a pattern
    for i in range(100):
        img1[i, :] = i * 2
        
    # Create a simple red ramp palette
    r = np.arange(256)
    g = np.zeros(256)
    b = np.zeros(256)
    
    ax_write_gif("test_single.gif", img1, r, g, b)
    
    # 2. Multiple Image Test
    print("\n2. Testing multiple image write (animation)...")
    
    # Frame 1
    ax_write_gif("test_multi.gif", img1, r, g, b, multiple=True)
    
    # Frame 2 (inverted)
    img2 = 255 - img1
    ax_write_gif("test_multi.gif", img2, r, g, b, multiple=True)
    
    # Frame 3 (rotated)
    img3 = img1.T
    ax_write_gif("test_multi.gif", img3, r, g, b, multiple=True)
    
    # Close and save
    ax_write_gif("test_multi.gif", close=True)
    
    # Cleanup
    import os
    if os.path.exists("test_single.gif"):
        os.remove("test_single.gif")
    if os.path.exists("test_multi.gif"):
        os.remove("test_multi.gif")
        
    print("\nTest complete.")
