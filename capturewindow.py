import tkinter as tk
from tkinter import filedialog
from PIL import ImageGrab
import os

def capture_window(widget=None, default_filename='capture.jpg'):
    """
    Captures the window containing the specified widget (or the root window)
    and saves it as an image file.
    
    This is a Python conversion of the IDL procedure CaptureWindow.
    Instead of spawning an external 'printscreen.exe', it uses Python's
    Pillow (PIL) library to grab the window content directly.
    
    Args:
        widget (tk.Widget, optional): The widget whose parent window should be captured.
                                      If None, captures the default root window.
        default_filename (str): The default filename to suggest in the save dialog.
    """
    
    # Determine the target window
    if widget:
        window = widget.winfo_toplevel()
    else:
        try:
            window = tk._default_root
        except AttributeError:
            print("No active window found to capture.")
            return

    if not window:
        print("No active window found to capture.")
        return

    # Ask for confirmation of the name of the output file.
    filename = filedialog.asksaveasfilename(
        title='Save Application Window As...',
        initialfile=default_filename,
        defaultextension=".jpg",
        filetypes=[("JPEG files", "*.jpg"), ("PNG files", "*.png"), ("All files", "*.*")]
    )
    
    if not filename:
        return

    # Bring window to front to ensure it's visible for capture
    window.lift()
    window.update_idletasks()
    
    # Get window coordinates
    # Note: ImageGrab.grab() captures the screen. We need absolute screen coordinates.
    x = window.winfo_rootx()
    y = window.winfo_rooty()
    width = window.winfo_width()
    height = window.winfo_height()
    
    # Capture the screen region
    # bbox is (left, top, right, bottom)
    bbox = (x, y, x + width, y + height)
    
    try:
        img = ImageGrab.grab(bbox=bbox)
        img.save(filename)
        print(f"Window captured to {filename}")
    except Exception as e:
        print(f"Error capturing window: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing capture_window ---")
    
    root = tk.Tk()
    root.title("Capture Test Window")
    root.geometry("300x200")
    
    lbl = tk.Label(root, text="This window will be captured.", font=("Arial", 12))
    lbl.pack(pady=20)
    
    # Button to trigger capture
    btn = tk.Button(root, text="Capture Me", command=lambda: capture_window(btn))
    btn.pack(pady=20)
    
    print("Click the 'Capture Me' button to test.")
    root.mainloop()
