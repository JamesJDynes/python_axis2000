import numpy as np
import os
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import glob

# Placeholder for common blocks or global state
try:
    from nsrrc_spem_com import NSRRC_SPEM_STATE
    from axis_com import AXIS_STATE
except ImportError:
    NSRRC_SPEM_STATE = {}
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def read_nsrrc_spem(file, **kwargs):
    """Placeholder for reading an NSRRC SPEM file."""
    print(f"Reading NSRRC SPEM file: {file}")
    # Simulate reading a 2D image
    return {'d': np.random.rand(100, 100)}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_sort_names(file_list):
    """Placeholder for sorting filenames."""
    return sorted(file_list)

def read_nsrrc_spem_gui():
    """
    GUI for converting NSRRC SPEM data to aXis2000 format.
    """
    # --- GUI Setup ---
    root = tk.Tk()
    root.title("NSRRC SPEM to aXis2000 Conversion")

    # --- State ---
    state = {
        'data_path': '',
        'filename_list': []
    }

    # --- GUI Functions ---
    def select_folder():
        path = filedialog.askdirectory(title="Select Folder with SPEM data files")
        if path:
            state['data_path'] = path
            path_var.set(path)
            
            # Find and display files
            search_path = os.path.join(path, '*.dat')
            files = glob.glob(search_path)
            files = ax_sort_names([os.path.basename(f) for f in files])
            
            state['filename_list'] = files
            listbox.delete(0, tk.END)
            for f in files:
                listbox.insert(tk.END, f)

    def convert_files():
        selected_indices = listbox.curselection()
        if not selected_indices:
            messagebox.showerror("Error", "No files selected.")
            return
            
        files_to_process = [state['filename_list'][i] for i in selected_indices]
        
        # Get energy range
        try:
            e_start = float(estart_var.get())
            e_step = float(estep_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid energy values.")
            return

        # Read first image to get dimensions
        first_img_data = read_nsrrc_spem(os.path.join(state['data_path'], files_to_process[0]))
        nx, ny = first_img_data['d'].shape
        nz = len(files_to_process)
        
        # Create stack array
        image_stack = np.zeros((nx, ny, nz), dtype=np.float32)
        image_stack[:, :, 0] = first_img_data['d']
        
        # Read remaining images
        for i in range(1, nz):
            img_data = read_nsrrc_spem(os.path.join(state['data_path'], files_to_process[i]))
            if img_data['d'].shape == (nx, ny):
                image_stack[:, :, i] = img_data['d']
            else:
                print(f"Warning: Skipping {files_to_process[i]} due to mismatched dimensions.")

        # Create energy axis
        ev = e_start + np.arange(nz) * e_step
        
        # Update global state for stack_wb
        AXIS_STATE['image_stack'] = image_stack
        AXIS_STATE['ev'] = ev
        # ... and other necessary params like n_cols, x_start etc.
        AXIS_STATE['n_cols'], AXIS_STATE['n_rows'] = nx, ny
        AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, nx - 1
        AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, ny - 1
        AXIS_STATE['filename_ev_msec_list'] = [f"{os.path.basename(f)} {e:.2f}" for f, e in zip(files_to_process, ev)]

        # Get output filename
        outfile = filedialog.asksaveasfilename(
            title="Save Stack as",
            initialdir=state['data_path'],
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
    tk.Label(folder_frame, text="Data Folder:").pack(side=tk.LEFT)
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

    # Energy parameters
    energy_frame = tk.Frame(main_frame)
    energy_frame.pack(fill=tk.X, pady=5)
    tk.Label(energy_frame, text="E Start:").pack(side=tk.LEFT)
    estart_var = tk.StringVar(value="700.0")
    tk.Entry(energy_frame, textvariable=estart_var, width=10).pack(side=tk.LEFT)
    tk.Label(energy_frame, text="E Step:").pack(side=tk.LEFT, padx=(10,0))
    estep_var = tk.StringVar(value="0.1")
    tk.Entry(energy_frame, textvariable=estep_var, width=10).pack(side=tk.LEFT)

    # Action buttons
    action_frame = tk.Frame(main_frame)
    action_frame.pack(pady=10)
    tk.Button(action_frame, text="Convert Selected Files", command=convert_files).pack(side=tk.LEFT)
    tk.Button(action_frame, text="Exit", command=root.destroy).pack(side=tk.LEFT, padx=10)

    root.mainloop()

if __name__ == "__main__":
    print("--- Testing read_nsrrc_spem_gui ---")
    print("Launching NSRRC SPEM Conversion GUI...")
    read_nsrrc_spem_gui()
    print("\nTest complete.")
