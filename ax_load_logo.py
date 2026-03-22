import os
import tkinter as tk
from PIL import Image, ImageTk
import time

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

def ax_load_logo(axis=False, step=1):
    """
    Loads the image files used to display the rotating globe aXis2000 logo.
    
    :param axis: If True, indicates this was called from the main AXIS application.
    :param step: Loop step variable. If step=2, every second logo file is used.
    """
    
    if axis:
        uprompt = AXIS_STATE.get('Uprompt')
        if uprompt:
            uprompt.insert(tk.END, "\nPatience! Loading logo...\n")
            uprompt.update_idletasks() # Force UI update
        # In a real app, you'd show a busy cursor here.

    n_img = 37
    logo_images = [None] * n_img
    
    code_path = AXIS_STATE.get('codepath', '.')
    logo_dir = os.path.join(code_path, 'logo')
    
    start_time = time.time()
    
    print("Reading AXIS logo files...")
    
    for i in range(0, n_img, step):
        # Format filename like 'logoxxx.png' -> 'logo000.png', 'logo001.png', etc.
        filename = f"logo{i:03d}.png"
        filepath = os.path.join(logo_dir, filename)
        
        if os.path.exists(filepath):
            try:
                # Open image and convert to a format Tkinter can use
                img = Image.open(filepath)
                # The original IDL code does a rotate/reverse. This is often needed
                # to correct for how different image formats store data (e.g., top-down vs. bottom-up).
                # PIL's default orientation is usually correct for PNGs.
                # If rotation is needed, you can use: img = img.rotate(angle) or img.transpose(...)
                logo_images[i] = img
            except Exception as e:
                print(f"Error loading logo {filepath}: {e}")
        else:
            print(f"Warning: Logo file not found: {filepath}")

    stop_time = time.time()
    print(f"Logo load time = {stop_time - start_time:.2f} s")

    if axis:
        # If called from the main app, store the loaded images and start the animation
        AXIS_STATE['ax_logo'] = logo_images
        AXIS_STATE['logo_num'] = n_img
        AXIS_STATE['logo_now'] = 0
        AXIS_STATE['logo_step'] = step
        AXIS_STATE['logo_more'] = 1 # Flag to start animation
        
        # The animation itself would be handled by the main event loop,
        # using root.after() to schedule the next frame.
        # A simplified version of that logic is in the test harness below.
        
    else:
        # Standalone test mode: display the animation in a new window
        show_logo_animation(logo_images, step)

def show_logo_animation(images, step):
    """
    Displays the logo animation in a standalone window for testing.
    """
    win = tk.Toplevel()
    win.title("Logo Animation Test")
    
    canvas = tk.Canvas(win, width=360, height=360)
    canvas.pack()
    
    # Convert PIL images to PhotoImage objects
    photo_images = [ImageTk.PhotoImage(img) if img else None for img in images]
    
    current_frame = 0
    
    def update_frame():
        nonlocal current_frame
        
        img_to_show = photo_images[current_frame]
        if img_to_show:
            canvas.create_image(0, 0, anchor=tk.NW, image=img_to_show)
            canvas.image = img_to_show # Keep a reference
            
        current_frame = (current_frame + step) % len(images)
        
        # Schedule the next frame update (e.g., 50ms delay for 20fps)
        win.after(50, update_frame)
        
    update_frame()

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.title("ax_load_logo Test")
    
    # Set a dummy codepath if needed
    if not AXIS_STATE.get('codepath'):
        # Assuming the script is run from the project root and logos are in 'aXis2000/logo'
        AXIS_STATE['codepath'] = os.path.dirname(os.path.abspath(__file__))

    tk.Button(root, text="Run Standalone Test", command=lambda: ax_load_logo(axis=False, step=1)).pack(pady=20)
    
    root.mainloop()
