import numpy as np
from tkinter import filedialog
import tkinter as tk
from PIL import Image, ImageTk

# Note: The original IDL code uses a Java bridge to read TXRM files.
# In Python, we can't directly use the Java classes in the same way without a bridge like JPype.
# However, TXRM files are often TIFF-based. We will attempt to use Pillow (PIL) to read them,
# similar to how ax_read_txrm.py was implemented.

def ax_txm_read_demo():
    """
    Demonstrates reading a TXRM file (Zeiss Xradia format).
    
    This Python version uses Pillow to read the multi-page TIFF structure of the TXRM file,
    simulating the behavior of the original IDL code which used a Java library.
    """
    
    # --- Select File ---
    filename = filedialog.askopenfilename(
        title="Select TXRM file",
        filetypes=[("TXRM files", "*.txrm"), ("All files", "*.*")]
    )
    
    if not filename:
        print("No file selected.")
        return

    print(f"Reading {filename}...")

    try:
        with Image.open(filename) as img:
            no_of_images = img.n_frames
            print(f"Number of images: {no_of_images}")
            
            # Create a simple viewer window
            root = tk.Tk()
            root.title(f"TXRM Viewer - {filename}")
            
            # Scrollable canvas for multiple images
            canvas = tk.Canvas(root)
            scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
            scrollable_frame = tk.Frame(canvas)
            
            scrollable_frame.bind(
                "<Configure>",
                lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
            )
            
            canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
            canvas.configure(yscrollcommand=scrollbar.set)
            
            canvas.pack(side="left", fill="both", expand=True)
            scrollbar.pack(side="right", fill="y")
            
            # Keep references to images to prevent garbage collection
            photo_images = []
            
            for ii in range(no_of_images):
                print(f"{ii} --------")
                img.seek(ii)
                
                # --- Extract Metadata (Simulated) ---
                # In a real TXRM, metadata is in TIFF tags.
                # We'll print what we can easily access.
                width, height = img.size
                print(f"Image Size: {width} x {height}")
                
                # Accessing specific Zeiss tags would require parsing img.tag
                # For this demo, we just show the image.
                
                # --- Read Image Data ---
                img_data = np.array(img)
                
                # --- Display Image ---
                # Normalize to 0-255 for display
                img_min, img_max = np.min(img_data), np.max(img_data)
                if img_max > img_min:
                    img_byte = (255 * (img_data - img_min) / (img_max - img_min)).astype(np.uint8)
                else:
                    img_byte = np.zeros_like(img_data, dtype=np.uint8)
                
                pil_img = Image.fromarray(img_byte)
                
                # Resize for display if too large
                display_size = (256, 256)
                pil_img.thumbnail(display_size)
                
                photo = ImageTk.PhotoImage(pil_img)
                photo_images.append(photo)
                
                # Add to UI
                frame = tk.Frame(scrollable_frame, borderwidth=1, relief="solid")
                frame.pack(pady=5, padx=5)
                
                lbl_info = tk.Label(frame, text=f"Image {ii}: {width}x{height}")
                lbl_info.pack()
                
                lbl_img = tk.Label(frame, image=photo)
                lbl_img.pack()
            
            root.mainloop()
            
    except Exception as e:
        print(f"Error reading TXRM file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_txm_read_demo ---")
    
    # To test this, we need a dummy TXRM file.
    # We'll create a multi-page TIFF which is structurally similar.
    dummy_file = "demo_test.txrm"
    
    try:
        # Create 3 dummy images
        images = []
        for i in range(3):
            data = np.random.randint(0, 255, (100, 100), dtype=np.uint8)
            # Add a distinct feature
            data[i*20:(i+1)*20, :] = 0
            images.append(Image.fromarray(data))
            
        images[0].save(dummy_file, save_all=True, append_images=images[1:])
        print(f"Created dummy file '{dummy_file}'")
        
        # Mock the file dialog
        filedialog.askopenfilename = lambda **kwargs: dummy_file
        
        # Run the demo
        # Note: This will open a window. Close it to finish the test.
        ax_txm_read_demo()
        
    finally:
        import os
        if os.path.exists(dummy_file):
            os.remove(dummy_file)
            
    print("\nTest complete.")
