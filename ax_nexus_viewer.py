import tkinter as tk
from tkinter import filedialog
import os
import shutil

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE
from ax_nexus_com import NEXUS_STATE

# --- Placeholder functions for missing modules ---
def read_nexus(file, header_only=False, silent=False, **kwargs):
    """Placeholder for reading Nexus file."""
    print(f"Reading Nexus file: {file}")
    if header_only:
        return {'Type': 'sample image'}
    else:
        # Return dummy data
        return {'t': '2d', 'd': [[1,2],[3,4]], 'x': [0,1], 'y': [0,1], 'e': 285.0}

def make_square(data):
    """Placeholder to make data square."""
    return data

def splot2d(data):
    """Placeholder for plotting 2D data."""
    print("Plotting 2D data...")

def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

class AxNexusViewer:
    def __init__(self, root):
        self.root = root
        self.top = tk.Toplevel(root)
        self.top.title("NEXUS file viewer")
        
        # --- Initialize State ---
        self.anv_folder = NEXUS_STATE.get('anv_folder', '')
        self.anv_filelist = []
        self.anv_current_file_idx = 0
        
        # --- File Selection ---
        if self.anv_folder:
            self.anv_filelist = filedialog.askopenfilenames(
                title='Nexus file viewer: select files to process',
                filetypes=[("HDF5 files", "*.hdf5"), ("All files", "*.*")],
                initialdir=self.anv_folder
            )
        else:
            self.anv_filelist = filedialog.askopenfilenames(
                title='Nexus file viewer: select files to process',
                filetypes=[("HDF5 files", "*.hdf5"), ("All files", "*.*")]
            )
            
        if self.anv_filelist:
            self.anv_folder = os.path.dirname(self.anv_filelist[0])
            NEXUS_STATE['anv_folder'] = self.anv_folder
            
        self.anv_n_files = len(self.anv_filelist)
        if self.anv_n_files == 0:
            self.top.destroy()
            return
            
        # --- UI Setup ---
        self.setup_ui()
        self.update_view()

    def setup_ui(self):
        main_frame = tk.Frame(self.top, padx=5, pady=5)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left: Draw Area
        self.draw_canvas = tk.Canvas(main_frame, width=360, height=340, bg='white', relief=tk.SUNKEN)
        self.draw_canvas.grid(row=0, column=0, padx=5, pady=5, sticky='nsew')
        
        # Right: Controls
        ctrl_frame = tk.Frame(main_frame)
        ctrl_frame.grid(row=0, column=1, padx=5, pady=5, sticky='n')
        
        # Info fields
        tk.Label(ctrl_frame, text="Folder").pack(anchor='w')
        self.folder_var = tk.StringVar(value=self.anv_folder)
        tk.Entry(ctrl_frame, textvariable=self.folder_var, width=50, state='readonly').pack(anchor='w', fill=tk.X)
        
        tk.Label(ctrl_frame, text="Filename").pack(anchor='w', pady=(5,0))
        self.filename_var = tk.StringVar()
        tk.Entry(ctrl_frame, textvariable=self.filename_var, width=50, state='readonly').pack(anchor='w', fill=tk.X)
        
        tk.Label(ctrl_frame, text="Type").pack(anchor='w', pady=(5,0))
        self.type_var = tk.StringVar()
        tk.Entry(ctrl_frame, textvariable=self.type_var, width=30, state='readonly').pack(anchor='w')
        
        # Slider
        self.slider = tk.Scale(ctrl_frame, from_=0, to=self.anv_n_files - 1, orient=tk.HORIZONTAL, command=self.on_slider_change)
        self.slider.pack(fill=tk.X, pady=10)
        
        # Buttons
        btn_frame = tk.Frame(ctrl_frame)
        btn_frame.pack(fill=tk.X)
        
        tk.Button(btn_frame, text="Keep", command=self.on_keep).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Discard", command=self.on_discard).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Dismiss", command=self.top.destroy).pack(side=tk.RIGHT, padx=5)

    def on_slider_change(self, value):
        idx = int(value)
        if idx != self.anv_current_file_idx:
            self.anv_current_file_idx = idx
            self.update_view()

    def update_view(self):
        if self.anv_current_file_idx >= len(self.anv_filelist):
            axis_log('No more NeXus_hdf5 files in current list')
            self.top.destroy()
            return
            
        current_file = self.anv_filelist[self.anv_current_file_idx]
        print(f"Reading file: {current_file}")
        
        # Update UI text fields
        self.filename_var.set(os.path.basename(current_file))
        self.slider.set(self.anv_current_file_idx)
        
        # Read and display data
        nexus_head = read_nexus(current_file, header_only=True, silent=True)
        tmp = read_nexus(current_file, silent=True)
        
        self.type_var.set(nexus_head.get('Type', ''))
        
        # Plot data (placeholder)
        self.draw_canvas.delete("all")
        if tmp:
            if tmp.get('t') == '2d':
                # splot2d(tmp) # This would draw to a new window
                # Simulate drawing on our canvas
                self.draw_canvas.create_text(180, 170, text="2D Image Data")
            elif tmp.get('t') == '1d':
                self.draw_canvas.create_text(180, 170, text="1D Spectrum Data")

    def on_keep(self):
        current_file = self.anv_filelist[self.anv_current_file_idx]
        axis_log(f"kept {os.path.basename(current_file)}")
        
        self.anv_current_file_idx += 1
        if self.anv_current_file_idx >= len(self.anv_filelist):
            self.anv_current_file_idx = 0 # Loop back
            
        self.update_view()

    def on_discard(self):
        current_file = self.anv_filelist[self.anv_current_file_idx]
        
        # Create discard folder if it doesn't exist
        discard_folder = os.path.join(self.anv_folder, 'discard')
        if not os.path.exists(discard_folder):
            os.makedirs(discard_folder)
            print(f"discard folder created: {discard_folder}")
            
        # Move the file
        try:
            print(f"Moving {os.path.basename(current_file)} to Discard folder")
            shutil.move(current_file, discard_folder)
        except Exception as e:
            print(f"Error moving file: {e}")
            # Continue anyway, just remove from list
            
        # Remove from list
        self.anv_filelist = list(self.anv_filelist) # Convert from tuple if needed
        self.anv_filelist.pop(self.anv_current_file_idx)
        self.anv_n_files = len(self.anv_filelist)
        
        # Update slider
        self.slider.config(to=self.anv_n_files - 1 if self.anv_n_files > 0 else 0)
        
        if self.anv_current_file_idx >= self.anv_n_files and self.anv_n_files > 0:
            self.anv_current_file_idx = self.anv_n_files - 1
            
        if self.anv_n_files == 0:
            axis_log('No more NeXus_hdf5 files in current list')
            self.top.destroy()
            return
            
        self.update_view()

def ax_nexus_viewer(group_leader=None):
    """
    Main function to launch the Nexus viewer widget.
    """
    if group_leader is None:
        root = tk.Tk()
        root.withdraw()
        app = AxNexusViewer(root)
        root.mainloop()
    else:
        app = AxNexusViewer(group_leader)

if __name__ == "__main__":
    ax_nexus_viewer()
