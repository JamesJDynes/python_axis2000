import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os
import numpy as np

# Placeholder for spc_load
def spc_load(file=None, typ='mc', xcol=1, ycol=2, skip=0, **kwargs):
    print(f"spc_load called with: file={file}, xcol={xcol}, ycol={ycol}, skip={skip}")
    if file and os.path.exists(file):
        try:
            # Simple delimiter detection (skip comments during peek)
            delimiter = None
            with open(file, 'r') as f:
                # 1. Skip prescribed rows
                for _ in range(skip): next(f, None)
                
                # 2. Find first non-comment line to check for comma
                first_data_line = None
                for line in f:
                    stripped = line.strip()
                    if stripped and not stripped.startswith('#'):
                        first_data_line = line
                        break
                        
                if first_data_line and ',' in first_data_line:
                    delimiter = ','
            
            # Load the data
            data = np.loadtxt(file, skiprows=skip, delimiter=delimiter)
            if data.ndim == 1: data = data.reshape(-1, 1)
            
            # Extract requested columns
            return {
                't': '1d', 
                'x': data[:, xcol-1], 
                'd': data[:, ycol-1], 
                'dl': os.path.basename(file)
            }
        except Exception as e:
            print(f"Error in internal spc_load: {e}")
            raise e # Pass up to apply() for GUI error display
    return None

class FileLoadDialog(simpledialog.Dialog):
    def __init__(self, parent, title=None):
        self.mcf_lastrow = 0
        self.result = None
        super().__init__(parent, title)

    def body(self, master):
        # --- Path and File Selection ---
        path_frame = tk.Frame(master)
        path_frame.pack(fill=tk.X, pady=2)
        tk.Label(path_frame, text="Path:").pack(side=tk.LEFT)
        self.path_var = tk.StringVar()
        self.path_entry = tk.Entry(path_frame, textvariable=self.path_var, width=60)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)

        file_frame = tk.Frame(master)
        file_frame.pack(fill=tk.X, pady=2)
        tk.Label(file_frame, text="File:").pack(side=tk.LEFT)
        self.fname_var = tk.StringVar()
        # *** THIS IS THE FIX ***
        self.file_entry = tk.Entry(file_frame, textvariable=self.fname_var, width=30)
        self.file_entry.pack(side=tk.LEFT)
        tk.Label(file_frame, text="Ext:").pack(side=tk.LEFT, padx=(5,0))
        self.ext_var = tk.StringVar(value="*")
        tk.Entry(file_frame, textvariable=self.ext_var, width=5).pack(side=tk.LEFT)
        tk.Button(file_frame, text="Browse...", command=self.browse_file).pack(side=tk.LEFT, padx=5)
        
        # --- Header Display ---
        header_frame = tk.Frame(master)
        header_frame.pack(fill=tk.X, pady=5)
        self.header_display = tk.Text(header_frame, height=8, wrap=tk.WORD)
        self.header_display.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Button(header_frame, text="Display More", command=self.display_more).pack(side=tk.LEFT, padx=5)

        # --- Column and Row Selection ---
        param_frame = tk.Frame(master)
        param_frame.pack(pady=5)
        tk.Label(param_frame, text="X-col:").grid(row=0, column=0)
        self.xcol_var = tk.StringVar(value="1")
        tk.Entry(param_frame, textvariable=self.xcol_var, width=5).grid(row=0, column=1)
        tk.Label(param_frame, text="Y-col:").grid(row=0, column=2)
        self.ycol_var = tk.StringVar(value="2")
        tk.Entry(param_frame, textvariable=self.ycol_var, width=5).grid(row=0, column=3)
        tk.Label(param_frame, text="Skip rows:").grid(row=0, column=4)
        self.skip_var = tk.StringVar(value="0")
        tk.Entry(param_frame, textvariable=self.skip_var, width=5).grid(row=0, column=5)

        return self.file_entry

    def browse_file(self):
        path = filedialog.askopenfilename(title="Select multi-column file")
        if path:
            dir_path, file_name = os.path.split(path)
            base_name, ext = os.path.splitext(file_name)
            self.path_var.set(dir_path)
            self.fname_var.set(base_name)
            self.ext_var.set(ext.lstrip('.'))
            self.preview_header(reset=True)

    def preview_header(self, reset=False):
        full_path = self.get_full_path()
        if full_path and os.path.exists(full_path):
            try:
                with open(full_path, 'r') as f:
                    if reset:
                        self.mcf_lastrow = 0
                        self.header_display.delete('1.0', tk.END)
                    for _ in range(self.mcf_lastrow): next(f)
                    more_lines = [next(f) for _ in range(8)]
                    self.header_display.insert(tk.END, "".join(more_lines))
                    self.mcf_lastrow += len(more_lines)
            except StopIteration:
                self.header_display.insert(tk.END, "\n--- End of File ---")
            except Exception as e:
                self.header_display.insert(tk.END, f"\nError: {e}")

    def display_more(self):
        self.preview_header(reset=False)

    def get_full_path(self):
        try:
            return os.path.join(self.path_var.get(), f"{self.fname_var.get()}.{self.ext_var.get()}")
        except:
            return None

    def apply(self):
        full_path = self.get_full_path()
        if not full_path or not os.path.exists(full_path):
            messagebox.showerror("Error", "File not found.")
            self.result = None
            return
            
        try:
            # 1. Parse Input Fields
            try:
                xcol = int(self.xcol_var.get())
                ycol = int(self.ycol_var.get())
                skip = int(self.skip_var.get())
            except ValueError:
                messagebox.showerror("Error", "Invalid input: X-col, Y-col, and Skip rows must be integers.")
                self.result = None
                return

            # 2. Attempt Load
            self.result = spc_load(file=full_path, typ='mc', xcol=xcol, ycol=ycol, skip=skip)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {e}")
            self.result = None

def ax_file_load(group_leader=None):
    parent = group_leader if group_leader else tk.Tk()
    if not group_leader: parent.withdraw()
    dialog = FileLoadDialog(parent, title="Load Multi-Column File")
    if not group_leader: parent.destroy()
    return dialog.result

if __name__ == "__main__":
    ax_file_load()
