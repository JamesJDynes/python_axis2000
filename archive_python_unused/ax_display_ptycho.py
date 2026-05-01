import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog
from PIL import Image, ImageTk
import os
import time

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE
from ax_select_com import AX_SELECT_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    print(f"LOG: {message}")

def get_num(prompt='', val=0, group=None, title=''):
    res = simpledialog.askfloat(title, prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axb_load(title=''):
    print(f"Loading AXB file: {title}")
    # Return dummy data
    nx, ny = 100, 100
    return {'t': '2d', 'd': np.random.rand(nx, ny), 'x': np.arange(nx), 'y': np.arange(ny)}

def AXB_SAVE(data, no_axis=False):
    print("Saving AXB file...")
    return "file.axb"

def ax_select(**kwargs):
    print("Running ax_select...")
    # Simulate setting mask in common block
    AX_SELECT_STATE['r_mask'] = np.ones((100, 100))

def ax_fix_rollover(one=None):
    return one

def read_tiff(file):
    try:
        img = Image.open(file)
        return np.array(img)
    except Exception as e:
        print(f"Error reading TIFF {file}: {e}")
        return np.zeros((100, 100))

# --- Helper Functions ---

def ax_convert_uint_real(image):
    """
    Converts unsigned integer (12-bit) arrays to real arrays,
    centers intensity on 0 by adding 2^15, and fixes rollover.
    """
    r_img = image.astype(float) + 2**15
    tmp = ax_fix_rollover(one=r_img)
    return tmp

def ax_ptycho_select(ptycho_names, long_short='long'):
    """
    Selects the long or short dwell time images for 11.0.2 ptycho measurements.
    Assumes filenames end in _###.tif.
    """
    if not ptycho_names: return []
    
    t = ax_name(ptycho_names[0])
    # root = t[0] + t[1][:t[1].rfind('_')] # Python rfind is like strpos(..., /reverse_search)
    # But ax_name returns [dir, name, ext].
    # Let's assume name is like 'image_001'.
    
    base_name = t[1]
    if '_' in base_name:
        root_part = base_name[:base_name.rfind('_')]
    else:
        root_part = base_name
        
    root = os.path.join(t[0], root_part)
    ext = t[2]
    
    selected_files = []
    
    for name in ptycho_names:
        t_curr = ax_name(name)
        curr_base = t_curr[1]
        if '_' in curr_base:
            num_str = curr_base[curr_base.rfind('_')+1:]
            if num_str.isdigit():
                num = int(num_str)
                
                if long_short == 'long':
                    # Odd numbers
                    if num % 2 != 0:
                        selected_files.append(name)
                else:
                    # Even numbers
                    if num % 2 == 0:
                        selected_files.append(name)
                        
    return selected_files

class AxDisplayPtycho:
    def __init__(self, root, axis_on=False):
        self.root = root
        self.top = tk.Toplevel(root)
        self.top.title("Display Ptychography Images")
        
        self.axis_on = axis_on
        
        # Initialize state
        self.ptycho_folder = ""
        self.ptycho_names = []
        self.ptycho_filename_list = []
        self.ptycho_mask = None
        self.ptycho_bgnd = None
        self.ptycho_bf = None
        self.bf_loaded = False
        
        self.x_pixels = 20
        self.y_pixels = 10
        self.pixel_size = 50.0
        self.ptycho_zoom = 20
        self.ptycho_rate = 2
        self.ptycho_log = True
        self.ptycho_sub = True
        self.ptycho_long = True
        self.ptycho_xy_num = [0, 0]
        self.ptycho_e = 0.0
        
        # Initial file selection
        ptycho_1 = pickfile2(title='Select any tif file in the folder with the ptycho images', 
                             filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")])
        
        if ptycho_1:
            self.ptycho_folder = os.path.dirname(ptycho_1)
            # Find all tifs in folder
            import glob
            self.ptycho_names = sorted(glob.glob(os.path.join(self.ptycho_folder, "*.tif")))
            print(f"Ptycho folder: {self.ptycho_folder}")
            
            # Get parameters
            self.get_params()
            
            self.setup_ui()
            
            # Display first image
            self.display_ptycho_image(ptycho_1)

    def get_params(self):
        # In a real app, these would be dialogs. Using defaults for now or simple dialogs.
        if self.axis_on:
            parent = AXIS_STATE.get('Axis_ID')
        else:
            parent = self.root
            
        self.x_pixels = int(get_num(title='Parameters', prompt='# of X-pixels', val=self.x_pixels, group=parent))
        self.y_pixels = int(get_num(title='Parameters', prompt='# of Y-pixels', val=self.y_pixels, group=parent))
        self.pixel_size = get_num(title='Parameters', prompt='pixel size (nm)', val=self.pixel_size, group=parent)
        self.ptycho_zoom = get_num(title='Parameters', prompt='Zoom factor', val=self.ptycho_zoom, group=parent)

    def setup_ui(self):
        main_frame = tk.Frame(self.top)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # Left: Ptycho Image
        self.ptycho_canvas = tk.Canvas(main_frame, width=250, height=250, bg='black')
        self.ptycho_canvas.grid(row=0, column=0, rowspan=2, padx=5, pady=5)
        
        # Center: Controls
        ctrl_frame = tk.Frame(main_frame)
        ctrl_frame.grid(row=0, column=1, padx=5, pady=5, sticky='n')
        
        tk.Button(ctrl_frame, text="Generate Bright Field", command=self.generate_bright_field).pack(fill=tk.X)
        tk.Button(ctrl_frame, text="Load Bright Field", command=self.load_bright_field).pack(fill=tk.X)
        
        tk.Button(ctrl_frame, text="Generate Bgnd", command=self.generate_background).pack(fill=tk.X)
        tk.Button(ctrl_frame, text="Load Bgnd", command=self.load_background).pack(fill=tk.X)
        tk.Button(ctrl_frame, text="Load Mask", command=self.load_mask).pack(fill=tk.X)
        
        # Toggles
        self.sub_bg_var = tk.BooleanVar(value=True)
        tk.Checkbutton(ctrl_frame, text="Subtract background", variable=self.sub_bg_var, command=self.toggle_sub_bg).pack(anchor='w')
        
        self.long_var = tk.BooleanVar(value=True)
        tk.Radiobutton(ctrl_frame, text="Long (150 ms)", variable=self.long_var, value=True, command=self.toggle_long_short).pack(anchor='w')
        tk.Radiobutton(ctrl_frame, text="Short (15 ms)", variable=self.long_var, value=False, command=self.toggle_long_short).pack(anchor='w')
        
        # Params
        param_frame = tk.Frame(ctrl_frame)
        param_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(param_frame, text="# X pixels").grid(row=0, column=0)
        self.x_pix_var = tk.StringVar(value=str(self.x_pixels))
        tk.Entry(param_frame, textvariable=self.x_pix_var, width=5).grid(row=0, column=1)
        
        tk.Label(param_frame, text="# Y pixels").grid(row=1, column=0)
        self.y_pix_var = tk.StringVar(value=str(self.y_pixels))
        tk.Entry(param_frame, textvariable=self.y_pix_var, width=5).grid(row=1, column=1)
        
        # Log/Linear
        self.log_var = tk.BooleanVar(value=True)
        tk.Radiobutton(ctrl_frame, text="Log", variable=self.log_var, value=True).pack(anchor='w')
        tk.Radiobutton(ctrl_frame, text="Linear", variable=self.log_var, value=False).pack(anchor='w')
        
        # Pixel selection
        sel_frame = tk.Frame(ctrl_frame)
        sel_frame.pack(fill=tk.X, pady=5)
        tk.Label(sel_frame, text="X pixel").grid(row=0, column=0)
        self.x_sel_var = tk.StringVar(value="0")
        tk.Entry(sel_frame, textvariable=self.x_sel_var, width=5).grid(row=0, column=1)
        
        tk.Label(sel_frame, text="Y pixel").grid(row=1, column=0)
        self.y_sel_var = tk.StringVar(value="0")
        tk.Entry(sel_frame, textvariable=self.y_sel_var, width=5).grid(row=1, column=1)
        
        tk.Button(sel_frame, text="Update", command=self.update_pixel_view).grid(row=2, column=0, columnspan=2)
        
        tk.Button(ctrl_frame, text="Play", command=self.play).pack(fill=tk.X, pady=5)
        tk.Button(ctrl_frame, text="Dismiss", command=self.top.destroy).pack(fill=tk.X)
        
        # Bottom: STXM Image
        self.stxm_canvas = tk.Canvas(main_frame, width=self.ptycho_zoom*self.x_pixels, height=self.ptycho_zoom*self.y_pixels, bg='gray')
        self.stxm_canvas.grid(row=2, column=0, columnspan=2, padx=5, pady=5)
        self.stxm_canvas.bind("<Button-1>", self.on_stxm_click)

    def display_ptycho_image(self, file_or_data):
        if isinstance(file_or_data, str):
            data = read_tiff(file_or_data)
        else:
            data = file_or_data
            
        if self.ptycho_sub and self.ptycho_bgnd is not None:
            data = data - self.ptycho_bgnd
            
        # Resize/Rebin (simplified)
        h, w = data.shape
        data_resized = data[::2, ::2] # Simple decimation for speed
        
        if self.ptycho_log:
            # Avoid log(<=0)
            data_resized[data_resized <= 0] = 1e-9
            data_resized = np.log10(data_resized)
            
        # Normalize for display
        d_min, d_max = np.min(data_resized), np.max(data_resized)
        if d_max > d_min:
            norm_img = (data_resized - d_min) / (d_max - d_min)
        else:
            norm_img = np.zeros_like(data_resized)
            
        img_byte = (norm_img * 255).astype(np.uint8)
        self.ptycho_photo = ImageTk.PhotoImage(image=Image.fromarray(img_byte))
        
        self.ptycho_canvas.delete("all")
        self.ptycho_canvas.create_image(0, 0, anchor=tk.NW, image=self.ptycho_photo)

    def generate_bright_field(self):
        if not self.ptycho_names: return
        
        # Generate mask if needed
        if self.ptycho_mask is None:
            first_img = read_tiff(self.ptycho_names[0])
            ax_select(tiff_image=first_img, no_axis=True)
            self.ptycho_mask = AX_SELECT_STATE.get('r_mask')
            
        # Select short dwell images
        file_list = ax_ptycho_select(self.ptycho_names, long_short='short')
        
        # Generate BF image
        bf_img = np.zeros((self.y_pixels, self.x_pixels))
        
        idx = 0
        for j in range(self.y_pixels):
            for k in range(self.x_pixels):
                if idx < len(file_list):
                    img = read_tiff(file_list[idx])
                    masked = img * self.ptycho_mask
                    # Mean of non-zero
                    nz = masked[masked != 0]
                    val = np.mean(nz) if nz.size > 0 else 0
                    bf_img[j, k] = val
                    idx += 1
                    
        self.ptycho_bf = {'d': bf_img}
        self.bf_loaded = True
        
        # Save
        AXB_SAVE(self.ptycho_bf, no_axis=True)
        
        # Display
        self.display_stxm_image()

    def display_stxm_image(self):
        if not self.ptycho_bf: return
        
        data = self.ptycho_bf['d']
        # Normalize
        d_min, d_max = np.min(data), np.max(data)
        if d_max > d_min:
            norm_img = (data - d_min) / (d_max - d_min)
        else:
            norm_img = np.zeros_like(data)
            
        img_byte = (norm_img * 255).astype(np.uint8)
        
        # Resize to zoom
        h, w = img_byte.shape
        pil_img = Image.fromarray(img_byte)
        pil_img = pil_img.resize((w * self.ptycho_zoom, h * self.ptycho_zoom), Image.Resampling.NEAREST)
        
        self.stxm_photo = ImageTk.PhotoImage(image=pil_img)
        self.stxm_canvas.delete("all")
        self.stxm_canvas.create_image(0, 0, anchor=tk.NW, image=self.stxm_photo)

    def load_bright_field(self):
        self.ptycho_bf = axb_load(title='Select Bright Field image')
        self.bf_loaded = True
        self.display_stxm_image()

    def generate_background(self):
        files = filedialog.askopenfilenames(title='Select background images', filetypes=[("TIFF", "*.tif")])
        if not files: return
        
        # Average
        avg_img = None
        for f in files:
            img = read_tiff(f).astype(float)
            if avg_img is None:
                avg_img = img
            else:
                avg_img += img
        
        self.ptycho_bgnd = avg_img / len(files)
        self.display_ptycho_image(self.ptycho_bgnd)
        AXB_SAVE({'d': self.ptycho_bgnd}, no_axis=True)

    def load_background(self):
        tmp = axb_load(title='Select background image')
        self.ptycho_bgnd = tmp['d']
        self.display_ptycho_image(self.ptycho_bgnd)

    def load_mask(self):
        tmp = axb_load(title='Select mask')
        self.ptycho_mask = tmp['d']
        self.display_ptycho_image(self.ptycho_mask)

    def toggle_sub_bg(self):
        self.ptycho_sub = self.sub_bg_var.get()
        print(f"Subtract background: {self.ptycho_sub}")

    def toggle_long_short(self):
        self.ptycho_long = self.long_var.get()
        print(f"Long exposure: {self.ptycho_long}")

    def update_pixel_view(self):
        try:
            x = int(self.x_sel_var.get())
            y = int(self.y_sel_var.get())
            self.ptycho_xy_num = [x, y]
            
            # Determine file index
            # idx = y * width + x
            idx = y * self.x_pixels + x
            
            file_list = ax_ptycho_select(self.ptycho_names, 'long' if self.ptycho_long else 'short')
            
            if idx < len(file_list):
                self.display_ptycho_image(file_list[idx])
                
        except ValueError:
            pass

    def on_stxm_click(self, event):
        # Convert canvas coords to pixel coords
        x = int(event.x / self.ptycho_zoom)
        y = int(event.y / self.ptycho_zoom)
        
        self.x_sel_var.set(str(x))
        self.y_sel_var.set(str(y))
        self.update_pixel_view()

    def play(self):
        if not self.bf_loaded:
            self.load_bright_field()
            
        file_list = ax_ptycho_select(self.ptycho_names, 'long' if self.ptycho_long else 'short')
        
        for i, f in enumerate(file_list):
            self.display_ptycho_image(f)
            
            # Update pixel numbers
            # Assuming row-major scan
            x = i % self.x_pixels
            y = i // self.x_pixels
            
            self.x_sel_var.set(str(x))
            self.y_sel_var.set(str(y))
            
            self.top.update()
            time.sleep(self.ptycho_rate * 0.05)

def ax_display_ptycho(axis_on=False):
    root = tk.Tk()
    root.withdraw()
    app = AxDisplayPtycho(root, axis_on)
    root.mainloop()

if __name__ == "__main__":
    print("--- Testing ax_display_ptycho ---")
    # ax_display_ptycho()
    print("Run ax_display_ptycho() to start.")
