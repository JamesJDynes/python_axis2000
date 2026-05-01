import tkinter as tk
from tkinter import simpledialog, filedialog, messagebox
import numpy as np
from PIL import Image, ImageTk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def Buffer(group=None, title="Select Buffer"):
    """Mock buffer selection dialog."""
    return simpledialog.askinteger(title, "Enter buffer number:", initialvalue=1, minvalue=0, maxvalue=9)

def splot2d(data):
    """Placeholder for plotting 2D data."""
    print("Plotting 2D data...")
    try:
        import matplotlib.pyplot as plt
        # For RGB, Pillow expects (H, W, 3)
        img_to_show = data['d']
        if img_to_show.shape[2] == 3:
            plt.imshow(img_to_show)
            plt.title(data.get('dl', ''))
            plt.show()
    except ImportError:
        print("Matplotlib not found, cannot display plot.")
    except Exception as e:
        print(f"Plotting error: {e}")

class AxRGB:
    def __init__(self, root):
        self.top = tk.Toplevel(root)
        self.top.title("RGB Composite")
        
        # --- State ---
        self.red_ch = -1
        self.green_ch = -1
        self.blue_ch = -1
        self.rgb_image = None
        
        # --- UI Setup ---
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Channel selection
        sel_frame = tk.Frame(main_frame)
        sel_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(sel_frame, text="Set Red Channel", command=self.set_red).pack(pady=2)
        tk.Button(sel_frame, text="Set Green Channel", command=self.set_green).pack(pady=2)
        tk.Button(sel_frame, text="Set Blue Channel", command=self.set_blue).pack(pady=2)
        
        # Status labels
        status_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=1)
        status_frame.pack(fill=tk.X, pady=10, padx=5)
        self.red_var = tk.StringVar(value="Red: Not Set")
        tk.Label(status_frame, textvariable=self.red_var, fg='red').pack(anchor='w')
        self.green_var = tk.StringVar(value="Green: Not Set")
        tk.Label(status_frame, textvariable=self.green_var, fg='green').pack(anchor='w')
        self.blue_var = tk.StringVar(value="Blue: Not Set")
        tk.Label(status_frame, textvariable=self.blue_var, fg='blue').pack(anchor='w')
        
        # Preview canvas
        self.preview_canvas = tk.Canvas(main_frame, width=256, height=256, bg='black')
        self.preview_canvas.pack(pady=5)
        
        # Action buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Generate", command=self.generate_rgb).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Save TIFF", command=self.save_rgb_tiff, bg="#c8e6c9").pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Dismiss", command=self.top.destroy).pack(side=tk.LEFT, padx=10)

    def set_channel(self, channel_name):
        buf_num = Buffer(group=AXIS_STATE.get('Axis_ID'), title=f"Select buffer for {channel_name} channel")
        if buf_num is None: return
        
        data = AXIS_STATE.get('Data', {}).get(buf_num)
        if not isinstance(data, dict) or data.get('t') != '2d':
            print(f"Buffer {buf_num} does not contain a valid 2D image.")
            return
            
        if channel_name == 'Red':
            self.red_ch = buf_num
            self.red_var.set(f"Red: Buffer {buf_num}")
        elif channel_name == 'Green':
            self.green_ch = buf_num
            self.green_var.set(f"Green: Buffer {buf_num}")
        elif channel_name == 'Blue':
            self.blue_ch = buf_num
            self.blue_var.set(f"Blue: Buffer {buf_num}")
            
        self.generate_rgb(preview=True)

    def set_red(self): self.set_channel('Red')
    def set_green(self): self.set_channel('Green')
    def set_blue(self): self.set_channel('Blue')

    def _scale_to_byte(self, data):
        """Scales a float array to a uint8 array [0, 255]."""
        d_min, d_max = np.min(data), np.max(data)
        if d_max == d_min:
            return np.zeros_like(data, dtype=np.uint8)
        return (255 * (data - d_min) / (d_max - d_min)).astype(np.uint8)

    def generate_rgb(self, preview=False):
        channels = [self.red_ch, self.green_ch, self.blue_ch]
        if any(ch == -1 for ch in channels):
            if not preview:
                print("Please set all three (R, G, B) channels.")
            return
            
        # Get data and find common shape
        data_arrays = [AXIS_STATE['Data'][ch]['d'] for ch in channels]
        shapes = [d.shape for d in data_arrays]
        
        # For simplicity, we'll assume they are the same shape.
        # A more robust version would use ax_mesh.
        if len(set(shapes)) > 1:
            print("Error: Images must have the same dimensions.")
            return
            
        # Scale each channel to 0-255 byte range
        r_byte = self._scale_to_byte(data_arrays[0])
        g_byte = self._scale_to_byte(data_arrays[1])
        b_byte = self._scale_to_byte(data_arrays[2])
        
        # Stack into an RGB image
        # Pillow/numpy expect shape (height, width, 3)
        # Our data is likely (rows, cols), which is correct.
        self.rgb_image = np.stack([r_byte, g_byte, b_byte], axis=-1)
        
        if preview:
            # Create a small version for the canvas
            pil_img = Image.fromarray(self.rgb_image)
            pil_img.thumbnail((256, 256))
            self.photo_preview = ImageTk.PhotoImage(pil_img)
            self.preview_canvas.create_image(128, 128, image=self.photo_preview)
        else:
            # Create final aXis structure and plot
            rgb_struct = {
                't': 'rgb', # Custom type for RGB
                'd': self.rgb_image,
                'dl': f"RGB({self.red_ch},{self.green_ch},{self.blue_ch})"
            }
            splot2d(rgb_struct)

    def save_rgb_tiff(self):
        """Save the current RGB composite image as a TIFF (or PNG)."""
        if self.rgb_image is None:
            messagebox.showwarning("No Image", "Generate an RGB image first.")
            return

        filename = filedialog.asksaveasfilename(
            title="Save RGB Image",
            defaultextension=".tif",
            filetypes=[
                ("TIFF image", "*.tif *.tiff"),
                ("PNG image", "*.png"),
                ("All files", "*.*")
            ]
        )
        if not filename:
            return

        try:
            # self.rgb_image is (nx, ny, 3) — x is first index.
            # PIL expects (height, width, 3) = (ny, nx, 3).
            # Transpose axes 0 and 1, then flipud so the image
            # matches what the user sees on screen (origin='lower').
            img_array = np.flipud(self.rgb_image.transpose(1, 0, 2))
            pil_img = Image.fromarray(img_array, mode='RGB')
            pil_img.save(filename)
            print(f"RGB image saved to: {filename}")
            messagebox.showinfo("Saved", f"RGB image saved to:\n{filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save image: {e}")


def ax_rgb(group_leader=None):
    """Main function to launch the RGB composite widget."""
    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
        app = AxRGB(root)
        root.mainloop()
    else:
        app = AxRGB(group_leader)

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_rgb ---")
    
    # Setup dummy state with 3 images
    AXIS_STATE['Data'] = [None] * 10
    
    # Red channel: gradient from left to right
    r_data = np.zeros((100, 100))
    r_data[:, :] = np.linspace(0, 255, 100)
    AXIS_STATE['Data'][1] = {'t': '2d', 'd': r_data}
    
    # Green channel: gradient from top to bottom
    g_data = np.zeros((100, 100))
    g_data[:, :] = np.linspace(0, 255, 100).reshape(-1, 1)
    AXIS_STATE['Data'][2] = {'t': '2d', 'd': g_data}
    
    # Blue channel: a circle
    b_data = np.zeros((100, 100))
    y, x = np.ogrid[-50:50, -50:50]
    mask = x*x + y*y <= 40*40
    b_data[mask] = 255
    AXIS_STATE['Data'][3] = {'t': '2d', 'd': b_data}
    
    # This will launch the GUI. The user needs to manually
    # select buffers 1, 2, and 3 for R, G, B.
    ax_rgb()
    
    print("\nTest complete.")
