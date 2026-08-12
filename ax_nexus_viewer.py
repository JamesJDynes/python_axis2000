# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import h5py
import os

class NexusViewer:
    def __init__(self, master):
        self.window = tk.Toplevel(master)
        self.window.title("Nexus File Viewer")
        self.window.geometry("800x600")
        
        self.file = None
        
        self.create_widgets()
        self.window.protocol("WM_DELETE_WINDOW", self.on_close)
    
    def create_widgets(self):
        # Toolbar
        toolbar = tk.Frame(self.window)
        toolbar.pack(side=tk.TOP, fill=tk.X, padx=5, pady=5)
        
        tk.Button(toolbar, text="Open File", command=self.open_file).pack(side=tk.LEFT)
        self.lbl_file = tk.Label(toolbar, text="No file selected")
        self.lbl_file.pack(side=tk.LEFT, padx=10)
        
        # Main area with Tree and Details
        self.paned = tk.PanedWindow(self.window, orient=tk.HORIZONTAL)
        self.paned.pack(fill=tk.BOTH, expand=True)
        
        # Treeview Scrollbar
        tree_frame = tk.Frame(self.paned)
        self.tree = ttk.Treeview(tree_frame)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrl = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        scrl.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrl.set)
        
        self.paned.add(tree_frame, width=300)
        
        # Details Panel
        self.details = tk.Text(self.paned, width=40, wrap=tk.NONE)
        self.paned.add(self.details)
        
        self.tree.bind('<<TreeviewSelect>>', self.on_select)
        
    def open_file(self):
        filename = filedialog.askopenfilename(
            title="Select HDF5/Nexus File",
            filetypes=[("HDF5 files", "*.hdf5 *.h5 *.nexus"), ("All files", "*.*")]
        )
        if not filename: return
        
        # Close existing if open
        if self.file: self.file.close()
        self.tree.delete(*self.tree.get_children())
        
        try:
            self.file = h5py.File(filename, 'r')
            self.lbl_file.config(text=os.path.basename(filename))
            self.populate_tree("", self.file)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open file:\n{e}")
            
    def populate_tree(self, parent, h5_obj):
        try:
            # Sort names for consistent order
            for name in sorted(h5_obj.keys()):
                item = h5_obj[name]
                node_id = self.tree.insert(parent, 'end', text=name, open=False)
                
                if isinstance(item, h5py.Group):
                    # Recursive population
                    self.populate_tree(node_id, item)
                else:
                    self.tree.item(node_id, tags=('dataset',))
        except Exception as e:
            print(f"Error populating tree at {parent}: {e}")

    def on_select(self, event):
        selected = self.tree.selection()
        if not selected: return
        
        # Reconstruct path from tree
        path_parts = []
        node = selected[0]
        while node:
            path_parts.insert(0, self.tree.item(node, 'text'))
            node = self.tree.parent(node)
        
        path = "/" + "/".join(path_parts)
        
        self.details.delete('1.0', tk.END)
        self.details.insert(tk.END, f"Path: {path}\n\n")
        
        try:
            item = self.file[path]
            if isinstance(item, h5py.Dataset):
                self.details.insert(tk.END, "TYPE: Dataset\n")
                self.details.insert(tk.END, f"SHAPE: {item.shape}\n")
                self.details.insert(tk.END, f"DTYPE: {item.dtype}\n\n")
                
                # Show attributes
                self.details.insert(tk.END, "ATTRIBUTES:\n")
                for k, v in item.attrs.items():
                    self.details.insert(tk.END, f"  {k}: {v}\n")
                
                # Scalar data preview
                if item.ndim == 0:
                    self.details.insert(tk.END, f"\nVALUE: {item[()]}\n")
                elif item.size < 100: # Small array preview
                    self.details.insert(tk.END, f"\nDATA:\n{item[()]}\n")
            else:
                self.details.insert(tk.END, "TYPE: Group\n\n")
                self.details.insert(tk.END, "ATTRIBUTES:\n")
                for k, v in item.attrs.items():
                    self.details.insert(tk.END, f"  {k}: {v}\n")
                
        except Exception as e:
            self.details.insert(tk.END, f"ERROR: {e}")

    def on_close(self):
        if self.file: self.file.close()
        self.window.destroy()

def launch_nexus_viewer(master):
    return NexusViewer(master)
