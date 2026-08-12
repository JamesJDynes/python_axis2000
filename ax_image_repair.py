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
from tkinter import messagebox, ttk
import numpy as np
import scipy.ndimage
from axis_com import AXIS_STATE

class ImageRepairDialog(tk.Toplevel):
    def __init__(self, parent, apply_callback, stop_callback):
        super().__init__(parent)
        self.title("Advanced Image Repair")
        self.geometry("400x500")
        self.apply_callback = apply_callback # (active, mode, params)
        self.stop_callback = stop_callback
        
        self.mode = tk.StringVar(value="Line")
        self.line_orientation = tk.StringVar(value="H")
        self.line_method = tk.StringVar(value="Average")
        
        self.point_method = tk.StringVar(value="Median")
        self.region_method = tk.StringVar(value="Inpaint")
        
        self.auto_sigma = tk.DoubleVar(value=5.0)
        
        self.create_widgets()
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.pick_active = False
        self.current_pick_mode = None

    def create_widgets(self):
        nb = ttk.Notebook(self)
        nb.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # --- TAB 1: Line Repair ---
        tab_line = ttk.Frame(nb)
        nb.add(tab_line, text="Line")
        
        f_ori = tk.LabelFrame(tab_line, text="Orientation", padx=10, pady=5)
        f_ori.pack(fill=tk.X, padx=5, pady=5)
        tk.Radiobutton(f_ori, text="Horizontal (Row)", variable=self.line_orientation, value="H").pack(side=tk.LEFT)
        tk.Radiobutton(f_ori, text="Vertical (Column)", variable=self.line_orientation, value="V").pack(side=tk.LEFT)
        
        f_meth = tk.LabelFrame(tab_line, text="Method", padx=10, pady=5)
        f_meth.pack(fill=tk.X, padx=5, pady=5)
        tk.Radiobutton(f_meth, text="Prev", variable=self.line_method, value="Prev").pack(anchor='w')
        tk.Radiobutton(f_meth, text="Next", variable=self.line_method, value="Next").pack(anchor='w')
        tk.Radiobutton(f_meth, text="Average Neighbors", variable=self.line_method, value="Average").pack(anchor='w')
        
        tk.Button(tab_line, text="Pick Line on Image", command=lambda: self.toggle_pick("line"), bg="#e1f5fe").pack(pady=10)

        # --- TAB 2: Point Repair (Despiking) ---
        tab_point = ttk.Frame(nb)
        nb.add(tab_point, text="Point")
        
        f_p_meth = tk.LabelFrame(tab_point, text="Method", padx=10, pady=5)
        f_p_meth.pack(fill=tk.X, padx=5, pady=5)
        tk.Radiobutton(f_p_meth, text="Local Median (3x3)", variable=self.point_method, value="Median").pack(anchor='w')
        tk.Radiobutton(f_p_meth, text="Local Average (3x3)", variable=self.point_method, value="Average").pack(anchor='w')
        
        tk.Button(tab_point, text="Pick Point on Image", command=lambda: self.toggle_pick("point"), bg="#e1f5fe").pack(pady=10)
        tk.Label(tab_point, text="Click individual pixels to heal them.", fg="gray").pack()

        # --- TAB 3: Region Repair ---
        tab_region = ttk.Frame(nb)
        nb.add(tab_region, text="Region")
        
        tk.Label(tab_region, text="Method: Boundary Inpaint").pack(pady=5)
        tk.Button(tab_region, text="Select Region (Box)", command=lambda: self.toggle_pick("region"), bg="#e1f5fe").pack(pady=10)
        tk.Label(tab_region, text="Drag a box to heal an area.", fg="gray").pack()

        # --- TAB 4: Automated ---
        tab_auto = ttk.Frame(nb)
        nb.add(tab_auto, text="Auto")
        
        tk.Label(tab_auto, text="Automated Despiking").pack(pady=5)
        f_sig = tk.Frame(tab_auto)
        f_sig.pack(pady=5)
        tk.Label(f_sig, text="Z-Threshold (Sigma):").pack(side=tk.LEFT)
        tk.Entry(f_sig, textvariable=self.auto_sigma, width=5).pack(side=tk.LEFT)
        
        tk.Button(tab_auto, text="Run Auto Despike", command=self.run_auto_despike, bg="#c8e6c9").pack(pady=20)
        tk.Label(tab_auto, text="Fixes all pixels > Threshold relative to neighbors.", wrap=True, fg="gray").pack(padx=10)

        # Bottom Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=10)
        self.btn_status = tk.Label(btn_frame, text="Idle", fg="blue")
        self.btn_status.pack()
        tk.Button(btn_frame, text="Close Tool", command=self.on_close).pack(pady=5)

    def toggle_pick(self, mode):
        if self.current_pick_mode == mode and self.pick_active:
            self.stop_pick()
        else:
            self.pick_active = True
            self.current_pick_mode = mode
            m_str = mode.upper()
            self.btn_status.config(text=f"PICKING {m_str}...", fg="red")
            
            params = {}
            if mode == 'line':
                params['orientation'] = self.line_orientation.get()
                params['method'] = self.line_method.get()
            elif mode == 'point':
                params['method'] = self.point_method.get()
            
            self.apply_callback(True, mode, params)

    def stop_pick(self):
        self.pick_active = False
        self.current_pick_mode = None
        self.btn_status.config(text="Idle", fg="blue")
        self.apply_callback(False, None, None)

    def run_auto_despike(self):
        self.apply_callback(True, 'auto', {'sigma': self.auto_sigma.get()})

    def on_close(self):
        self.stop_callback()
        self.destroy()

# --- Logic Functions ---

def repair_line(data_struct, idx, orientation, method):
    d = data_struct['d']
    nx, ny = d.shape
    new_d = d.copy()
    
    if orientation == 'H': # Constant Y
        limit = ny
        if method == 'Prev':
            src = idx - 1
            if src < 0: return None, "No previous line."
            new_d[:, idx] = new_d[:, src]
        elif method == 'Next':
            src = idx + 1
            if src >= limit: return None, "No next line."
            new_d[:, idx] = new_d[:, src]
        elif method == 'Average':
            p, n = idx - 1, idx + 1
            if p < 0 or n >= limit: return None, "Edge error."
            new_d[:, idx] = (new_d[:, p] + new_d[:, n]) / 2.0
    else: # Vertical (Constant X)
        limit = nx
        if method == 'Prev':
            src = idx - 1
            if src < 0: return None, "No previous line."
            new_d[idx, :] = new_d[src, :]
        elif method == 'Next':
            src = idx + 1
            if src >= limit: return None, "No next line."
            new_d[idx, :] = new_d[src, :]
        elif method == 'Average':
            p, n = idx - 1, idx + 1
            if p < 0 or n >= limit: return None, "Edge error."
            new_d[idx, :] = (new_d[p, :] + new_d[n, :]) / 2.0
            
    return new_d, None

def repair_point(data_struct, ix, iy, method):
    d = data_struct['d']
    nx, ny = d.shape
    new_d = d.copy()
    
    # Define neighborhood
    x0, x1 = max(0, ix-1), min(nx, ix+2)
    y0, y1 = max(0, iy-1), min(ny, iy+2)
    
    neighborhood = d[x0:x1, y0:y1].flatten()
    
    if method == 'Median':
        val = np.median(neighborhood)
    else:
        val = np.mean(neighborhood)
        
    new_d[ix, iy] = val
    return new_d, None

def repair_region(data_struct, rect, method):
    # rect = (x_min, x_max, y_min, y_max)
    d = data_struct['d']
    nx, ny = d.shape
    new_d = d.copy()
    
    x_min, x_max, y_min, y_max = rect
    x_min, x_max = int(max(0, x_min)), int(min(nx, x_max))
    y_min, y_max = int(max(0, y_min)), int(min(ny, y_max))
    
    if x_max <= x_min or y_max <= y_min:
        return None, "Invalid region."
        
    # Simple inpaint: use boundary median
    boundary = []
    # top/bottom rows
    if x_min > 0: boundary.extend(d[x_min-1, y_min:y_max])
    if x_max < nx: boundary.extend(d[x_max, y_min:y_max])
    # left/right columns
    if y_min > 0: boundary.extend(d[x_min:x_max, y_min-1])
    if y_max < ny: boundary.extend(d[x_min:x_max, y_max])
    
    if len(boundary) == 0:
        val = np.median(d[x_min:x_max, y_min:y_max])
    else:
        val = np.median(boundary)
        
    new_d[x_min:x_max, y_min:y_max] = val
    return new_d, None

def auto_despike(data_struct, sigma_thresh):
    d = data_struct['d']
    new_d = d.copy()
    
    # Local median filter
    med = scipy.ndimage.median_filter(d, size=3)
    diff = d - med
    std = np.std(diff)
    
    mask = np.abs(diff) > (sigma_thresh * std)
    count = np.sum(mask)
    new_d[mask] = med[mask]
    
    return new_d, f"Auto-despiked {count} pixels."
