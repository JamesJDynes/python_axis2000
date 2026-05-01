import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import glob

# Placeholder for common blocks or global state
try:
    from zstack_build_list_common import ZSTACK_BUILD_LIST_STATE
    from axis_com import AXIS_STATE
except ImportError:
    ZSTACK_BUILD_LIST_STATE = {}
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def img_load(file, **kwargs):
    """Placeholder for loading an image."""
    print(f"Loading image: {file}")
    # Simulate reading an image
    return {'d': np.random.rand(100, 100)}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_sort_names(file_list):
    """Placeholder for sorting filenames."""
    return sorted(file_list)

def zstack_buildlist():
    """
    GUI for building a Z-stack from a series of image files.
    """
    # --- GUI Setup ---
    root = tk.Tk()
    root.title("Z-Stack Builder")

    # --- State ---
    # Use a local dict to manage state for this GUI instance
    state = {
        'tif_path': '',
        'filename_list': [],
        'focus_start': 0.0,
        'focus_step': 1.0,
    }

    # --- GUI Functions ---
    def select_folder():
        path = filedialog.askdirectory(title="Select Folder with TIF files")
        if path:
            state['tif_path'] = path
            path_var.set(path)
            
            # Find and display files
            search_path = os.path.join(path, '*.tif')
            files = glob.glob(search_path)
            files = ax_sort_names([os.path.basename(f) for f in files])
            
            state['filename_list'] = files
            listbox.delete(0, tk.END)
            for f in files:
                listbox.insert(tk.END, f)
            
            # Update focus stop based on number of files
            n_files = len(files)
            if n_files > 0:
                stop_val = state['focus_start'] + (n_files - 1) * state['focus_step']
                focus_stop_var.set(f"{stop_val:.2f}")

    def make_stack():
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "No files selected.")
            return
            
        files_to_process = [state['filename_list'][i] for i in selected_indices]
        
        # Read first image to get dimensions
        first_img_data = img_load(os.path.join(state['tif_path'], files_to_process[0]))
        nx, ny = first_img_data['d'].shape
        nz = len(files_to_process)
        
        # Create stack array
        image_stack = np.zeros((nx, ny, nz), dtype=np.float32)
        image_stack[:, :, 0] = first_img_data['d']
        
        # Read remaining images
        for i in range(1, nz):
            img_data = img_load(os.path.join(state['tif_path'], files_to_process[i]))
            # Basic check for consistent dimensions
            if img_data['d'].shape == (nx, ny):
                image_stack[:, :, i] = img_data['d']
            else:
                print(f"Warning: Skipping {files_to_process[i]} due to mismatched dimensions.")

        # Get focus values
        try:
            start = float(focus_start_var.get())
            step = float(focus_step_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid focus values.")
            return
            
        # Create energy/focus axis
        ev = start + np.arange(nz) * step
        
        # Update global state for stack_wb
        AXIS_STATE['image_stack'] = image_stack
        AXIS_STATE['ev'] = ev
        AXIS_STATE['n_cols'] = nx
        AXIS_STATE['n_rows'] = ny
        AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, nx - 1
        AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, ny - 1
        AXIS_STATE['filename_ev_msec_list'] = [f"{os.path.basename(f)} {e:.2f}" for f, e in zip(files_to_process, ev)]

        # Get output filename
        outfile = filedialog.asksaveasfilename(
            title="Save Z-Stack as",
            defaultextension=".ncb",
            filetypes=[("NCB files", "*.ncb")]
        )
        if outfile:
            stack_wb(outfile)
            messagebox.showinfo("Success", f"Stack saved to {outfile}")

    # --- Widgets ---
    main_frame = tk.Frame(root, padx=10, pady=10)
    main_frame.pack(fill=tk.BOTH, expand=True)

    # Folder selection
    folder_frame = tk.Frame(main_frame)
    folder_frame.pack(fill=tk.X, pady=5)
    tk.Label(folder_frame, text="TIF Folder:").pack(side=tk.LEFT)
    path_var = tk.StringVar()
    tk.Entry(folder_frame, textvariable=path_var, width=50).pack(side=tk.LEFT, fill=tk.X, expand=True)
    tk.Button(folder_frame, text="Browse...", command=select_folder).pack(side=tk.LEFT)

    # File list
    list_frame = tk.Frame(main_frame)
    list_frame.pack(fill=tk.BOTH, expand=True, pady=5)
    listbox = tk.Listbox(list_frame, selectmode=tk.EXTENDED)
    listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
    scrollbar = tk.Scrollbar(list_frame, orient=tk.VERTICAL, command=listbox.yview)
    scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
    listbox.config(yscrollcommand=scrollbar.set)

    # Focus parameters
    focus_frame = tk.Frame(main_frame)
    focus_frame.pack(fill=tk.X, pady=5)
    
    tk.Label(focus_frame, text="Focus Start:").pack(side=tk.LEFT)
    focus_start_var = tk.StringVar(value=str(state['focus_start']))
    tk.Entry(focus_frame, textvariable=focus_start_var, width=10).pack(side=tk.LEFT)
    
    tk.Label(focus_frame, text="Focus Step:").pack(side=tk.LEFT, padx=(10, 0))
    focus_step_var = tk.StringVar(value=str(state['focus_step']))
    tk.Entry(focus_frame, textvariable=focus_step_var, width=10).pack(side=tk.LEFT)
    
    tk.Label(focus_frame, text="Focus Stop:").pack(side=tk.LEFT, padx=(10, 0))
    focus_stop_var = tk.StringVar(value="0.0")
    tk.Entry(focus_frame, textvariable=focus_stop_var, width=10, state='readonly').pack(side=tk.LEFT)

    # Action buttons
    action_frame = tk.Frame(main_frame)
    action_frame.pack(pady=10)
    tk.Button(action_frame, text="Make & Save Stack", command=make_stack).pack(side=tk.LEFT)
    tk.Button(action_frame, text="Exit", command=root.destroy).pack(side=tk.LEFT, padx=10)

    root.mainloop()

if __name__ == "__main__":
    print("--- Testing zstack_buildlist ---")
    print("Launching Z-Stack Builder GUI...")
    zstack_buildlist()
    print("\nTest complete.")
