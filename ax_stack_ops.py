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
from tkinter import messagebox, simpledialog, filedialog, ttk
import numpy as np
import scipy.ndimage as ndimage
import os
import copy

try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

from axb_save import axb_save

class StackOpsDialog(tk.Toplevel):
    def __init__(self, master, stack, op_type):
        super().__init__(master)
        self.stack = stack
        self.op_type = op_type # 'mesh' or 'size'
        self.title(f"Stack {op_type.capitalize()}")
        self.result = None
        
        self._setup_ui()
        
    def _setup_ui(self):
        frame = tk.Frame(self)
        frame.pack(padx=10, pady=10)
        
        if self.op_type == 'mesh':
            nx, ny, nz = self.stack['d'].shape
            tk.Label(frame, text=f"Original Mesh: {nx} x {ny} pixels", font=("Arial", 10, "bold")).grid(row=0, columnspan=2, pady=(0, 10))
            
            tk.Label(frame, text="New X Pixels:").grid(row=1, column=0, sticky=tk.W)
            self.ent_nx = tk.Entry(frame)
            self.ent_nx.insert(0, str(nx))
            self.ent_nx.grid(row=1, column=1, pady=2)
            
            tk.Label(frame, text="New Y Pixels:").grid(row=2, column=0, sticky=tk.W)
            self.ent_ny = tk.Entry(frame)
            self.ent_ny.insert(0, str(ny))
            self.ent_ny.grid(row=2, column=1, pady=2)
            
        elif self.op_type == 'size':
            xmin, xmax = self.stack['x'][0], self.stack['x'][-1]
            ymin, ymax = self.stack['y'][0], self.stack['y'][-1]
            
            tk.Label(frame, text=f"Original Size: X[{xmin:.2f}, {xmax:.2f}], Y[{ymin:.2f}, {ymax:.2f}]", 
                     font=("Arial", 9, "bold")).grid(row=0, columnspan=2, pady=(0, 10))
            
            tk.Label(frame, text="New X Min:").grid(row=1, column=0, sticky=tk.W)
            self.ent_xmin = tk.Entry(frame)
            self.ent_xmin.insert(0, f"{xmin:.4f}")
            self.ent_xmin.grid(row=1, column=1, pady=2)
            
            tk.Label(frame, text="New X Max:").grid(row=2, column=0, sticky=tk.W)
            self.ent_xmax = tk.Entry(frame)
            self.ent_xmax.insert(0, f"{xmax:.4f}")
            self.ent_xmax.grid(row=2, column=1, pady=2)
            
            tk.Label(frame, text="New Y Min:").grid(row=3, column=0, sticky=tk.W)
            self.ent_ymin = tk.Entry(frame)
            self.ent_ymin.insert(0, f"{ymin:.4f}")
            self.ent_ymin.grid(row=3, column=1, pady=2)
            
            tk.Label(frame, text="New Y Max:").grid(row=4, column=0, sticky=tk.W)
            self.ent_ymax = tk.Entry(frame)
            self.ent_ymax.insert(0, f"{ymax:.4f}")
            self.ent_ymax.grid(row=4, column=1, pady=2)

        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Button(btn_frame, text="Apply & Save", command=self._apply).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)
        tk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=5)

    def _apply(self):
        try:
            if self.op_type == 'mesh':
                nx_new = int(self.ent_nx.get())
                ny_new = int(self.ent_ny.get())
                if nx_new <= 0 or ny_new <= 0: raise ValueError
                self.result = self._resample_stack(nx_new, ny_new)
            elif self.op_type == 'size':
                xmin_new = float(self.ent_xmin.get())
                xmax_new = float(self.ent_xmax.get())
                ymin_new = float(self.ent_ymin.get())
                ymax_new = float(self.ent_ymax.get())
                if xmin_new >= xmax_new or ymin_new >= ymax_new: raise ValueError
                self.result = self._crop_stack(xmin_new, xmax_new, ymin_new, ymax_new)
            
            if self.result:
                self._save_result()
                self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid input values.")

    def _resample_stack(self, nx_new, ny_new):
        s = self.stack
        nx_old, ny_old, nz = s['d'].shape
        
        # Zoom factor
        fx = nx_new / nx_old
        fy = ny_new / ny_old
        
        # Resample data
        # Order 1 = Bilinear (good balance for stacks)
        new_d = ndimage.zoom(s['d'], (fx, fy, 1), order=1)
        
        # Resample X and Y axes
        new_x = np.linspace(s['x'][0], s['x'][-1], nx_new)
        new_y = np.linspace(s['y'][0], s['y'][-1], ny_new)
        
        new_s = copy.deepcopy(s)
        new_s['d'] = new_d
        new_s['x'] = new_x
        new_s['y'] = new_y
        new_s['dl'] = f"{s.get('dl', 'Stack')} (Resampled {nx_new}x{ny_new})"
        return new_s

    def _crop_stack(self, xmin, xmax, ymin, ymax):
        s = self.stack
        x = s['x']; y = s['y']
        
        # Find indices
        ix = np.where((x >= xmin) & (x <= xmax))[0]
        iy = np.where((y >= ymin) & (y <= ymax))[0]
        
        if len(ix) < 2 or len(iy) < 2:
            messagebox.showerror("Error", "Cropping area is too small or outside data range.")
            return None
            
        new_d = s['d'][ix[0]:ix[-1]+1, iy[0]:iy[-1]+1, :]
        new_x = x[ix[0]:ix[-1]+1]
        new_y = y[iy[0]:iy[-1]+1]
        
        new_s = copy.deepcopy(s)
        new_s['d'] = new_d
        new_s['x'] = new_x
        new_s['y'] = new_y
        new_s['dl'] = f"{s.get('dl', 'Stack')} (Cropped)"
        return new_s

    def _save_result(self):
        filename = filedialog.asksaveasfilename(title="Save Modified Stack", defaultextension=".ncb",
                                              filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")])
        if filename:
            from ncb_save import ncb_save 
            
            success = ncb_save(self.result, filename)
            if success:
                messagebox.showinfo("Saved", f"Modified stack saved to {filename}")
                # Update the application's active stack
                AXIS_STATE['Stack'] = self.result
                log_msg = f"Stack updated and saved to {filename}"
                print(f"LOG: {log_msg}")

def launch_stack_ops(stack, master, op_type):
    return StackOpsDialog(master, stack, op_type)
