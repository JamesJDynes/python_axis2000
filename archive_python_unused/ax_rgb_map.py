import tkinter as tk
from tkinter import filedialog
import numpy as np
from PIL import Image, ImageTk

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axb_load(file=None, silent=False):
    """Placeholder for loading an AXB file."""
    if file:
        print(f"Loading AXB file: {file}")
        # Return dummy data
        return {'t': '2d', 'd': np.random.rand(100, 100), 'dl': os.path.basename(file)}
    return None

def splot2d(data):
    """Placeholder for plotting 2D data."""
    print("Plotting 2D data...")
    try:
        import matplotlib.pyplot as plt
        if data.get('t') == 'rgb':
            plt.imshow(data['d'])
            plt.title(data.get('dl', ''))
            plt.show()
    except ImportError:
        print("Matplotlib not found, cannot display plot.")

class AxRgbMap:
    def __init__(self, root):
        self.top = tk.Toplevel(root)
        self.top.title("RGB Map from Components")
        
        # --- State ---
        self.red_data = None
        self.green_data = None
        self.blue_data = None
        self.rgb_image = None
        
        # --- UI Setup ---
        main_frame = tk.Frame(self.top, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Channel selection
        sel_frame = tk.Frame(main_frame)
        sel_frame.pack(fill=tk.X, pady=5)
        
        tk.Button(sel_frame, text="Load Red Component", command=self.load_red).pack(pady=2, fill=tk.X)
        tk.Button(sel_frame, text="Load Green Component", command=self.load_green).pack(pady=2, fill=tk.X)
        tk.Button(sel_frame, text="Load Blue Component", command=self.load_blue).pack(pady=2, fill=tk.X)
        
        # Status labels
        status_frame = tk.Frame(main_frame, relief=tk.GROOVE, borderwidth=1)
        status_frame.pack(fill=tk.X, pady=10, padx=5)
        self.red_var = tk.StringVar(value="Red: Not Loaded")
        tk.Label(status_frame, textvariable=self.red_var, fg='red').pack(anchor='w')
        self.green_var = tk.StringVar(value="Green: Not Loaded")
        tk.Label(status_frame, textvariable=self.green_var, fg='green').pack(anchor='w')
        self.blue_var = tk.StringVar(value="Blue: Not Loaded")
        tk.Label(status_frame, textvariable=self.blue_var, fg='blue').pack(anchor='w')
        
        # Preview canvas
        self.preview_canvas = tk.Canvas(main_frame, width=256, height=256, bg='black')
        self.preview_canvas.pack(pady=5)
        
        # Action buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="Generate", command=self.generate_rgb).pack(side=tk.LEFT, padx=10)
        tk.Button(btn_frame, text="Dismiss", command=self.top.destroy).pack(side=tk.LEFT, padx=10)

    def load_channel(self, channel_name):
        filename = filedialog.askopenfilename(
            title=f"Select file for {channel_name} channel",
            filetypes=[("AXB files", "*.axb"), ("All files", "*.*")]
        )
        if not filename: return
        
        data_struct = axb_load(file=filename, silent=True)
        if not data_struct or data_struct.get('t') != '2d':
            print(f"File {filename} is not a valid 2D AXB file.")
            return
            
        if channel_name == 'Red':
            self.red_data = data_struct
            self.red_var.set(f"Red: {os.path.basename(filename)}")
        elif channel_name == 'Green':
            self.green_data = data_struct
            self.green_var.set(f"Green: {os.path.basename(filename)}")
        elif channel_name == 'Blue':
            self.blue_data = data_struct
            self.blue_var.set(f"Blue: {os.path.basename(filename)}")
            
        self.generate_rgb(preview=True)

    def load_red(self): self.load_channel('Red')
    def load_green(self): self.load_channel('Green')
    def load_blue(self): self.load_channel('Blue')

    def _scale_to_byte(self, data):
        """Scales a float array to a uint8 array [0, 255]."""
        d_min, d_max = np.min(data), np.max(data)
        if d_max == d_min:
            return np.zeros_like(data, dtype=np.uint8)
        return (255 * (data - d_min) / (d_max - d_min)).astype(np.uint8)

    def generate_rgb(self, preview=False):
        if self.red_data is None or self.green_data is None or self.blue_data is None:
            if not preview:
                print("Please load all three (R, G, B) component maps.")
            return
            
        # Get data and check shapes
        r_d = self.red_data['d']
        g_d = self.green_data['d']
        b_d = self.blue_data['d']
        
        if not (r_d.shape == g_d.shape == b_d.shape):
            print("Error: All component maps must have the same dimensions.")
            return
            
        # Scale each channel to 0-255 byte range
        r_byte = self._scale_to_byte(r_d)
        g_byte = self._scale_to_byte(g_d)
        b_byte = self._scale_to_byte(b_d)
        
        # Stack into an RGB image
        self.rgb_image = np.stack([r_byte, g_byte, b_byte], axis=-1)
        
        if preview:
            pil_img = Image.fromarray(self.rgb_image)
            pil_img.thumbnail((256, 256))
            self.photo_preview = ImageTk.PhotoImage(pil_img)
            self.preview_canvas.create_image(128, 128, image=self.photo_preview)
        else:
            # Create final aXis structure and plot
            rgb_struct = {
                't': 'rgb',
                'd': self.rgb_image,
                'dl': f"RGB Map"
            }
            splot2d(rgb_struct)

def ax_rgb_map(group_leader=None):
    """Main function to launch the RGB map widget."""
    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
        app = AxRgbMap(root)
        root.mainloop()
    else:
        app = AxRgbMap(group_leader)

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_rgb_map ---")
    
    # This will launch the GUI. The user needs to manually
    # select three image files (.axb) for the R, G, B channels.
    # Since we don't have real files, the mocked axb_load will be used.
    
    ax_rgb_map()
    
    print("\nTest complete.")
