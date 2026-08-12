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
from tkinter import ttk, messagebox
import numpy as np
from axis_com import AXIS_STATE
from plotbuf import PlotBuf
from axis_log import log

class NormalizationDialog(tk.Toplevel):
    """
    Dialog for performing XANES normalization.
    Subtracts pre-edge background and scales edge jump to 1.0.
    """
    def __init__(self, master, app):
        super().__init__(master)
        self.title("XANES Normalization")
        self.geometry("380x300")
        self.app = app
        
        self.pre_edge_x1 = None
        self.post_edge_x1 = None
        
        self.e0_var = tk.DoubleVar(value=0.0)
        
        self.create_widgets()
        self._init_from_current_buffer()
        
    def create_widgets(self):
        # Range Frame
        range_frame = tk.Frame(self)
        range_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Pre-edge
        tk.Label(range_frame, text="Pre-edge Range:").grid(row=0, column=0, sticky='w')
        self.ent_pre_start = tk.Entry(range_frame, width=10)
        self.ent_pre_start.grid(row=0, column=1, padx=2)
        tk.Label(range_frame, text="-").grid(row=0, column=2)
        self.ent_pre_end = tk.Entry(range_frame, width=10)
        self.ent_pre_end.grid(row=0, column=3, padx=2)
        tk.Button(range_frame, text="Pick", command=self.pick_pre).grid(row=0, column=4, padx=5)
        
        # Post-edge
        tk.Label(range_frame, text="Post-edge Range:").grid(row=1, column=0, sticky='w', pady=(10,0))
        self.ent_post_start = tk.Entry(range_frame, width=10)
        self.ent_post_start.grid(row=1, column=1, padx=2, pady=(10,0))
        tk.Label(range_frame, text="-").grid(row=1, column=2, pady=(10,0))
        self.ent_post_end = tk.Entry(range_frame, width=10)
        self.ent_post_end.grid(row=1, column=3, padx=2, pady=(10,0))
        tk.Button(range_frame, text="Pick", command=self.pick_post).grid(row=1, column=4, padx=5, pady=(10,0))
        
        # E0
        tk.Label(range_frame, text="Edge Energy (E0):").grid(row=2, column=0, sticky='w', pady=(15,0))
        tk.Entry(range_frame, textvariable=self.e0_var, width=10).grid(row=2, column=1, padx=2, pady=(15,0))
        tk.Button(range_frame, text="Auto E0", command=self.auto_e0).grid(row=2, column=3, columnspan=2, sticky='ew', pady=(15,0), padx=5)
        
        # Buttons
        tk.Button(self, text="Apply Normalization", command=self.apply_norm, bg="#e1f5fe").pack(fill=tk.X, padx=20, pady=20)

    def _init_from_current_buffer(self):
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE['Data'][cur_buf]
        if data and data.get('t') == '1d' and len(data['x']) > 0:
            x = data['x']
            xr = x[-1] - x[0]
            self.ent_pre_start.insert(0, f"{x[0]:.2f}")
            self.ent_pre_end.insert(0, f"{x[0] + xr*0.1:.2f}")
            self.ent_post_start.insert(0, f"{x[-1] - xr*0.2:.2f}")
            self.ent_post_end.insert(0, f"{x[-1]:.2f}")
            # Try to guess E0 as the middle point
            self.e0_var.set(round(x[len(x)//2], 2))

    def pick_pre(self):
        messagebox.showinfo("Pick Pre-edge", "Click two points on the plot to set the pre-edge range.")
        self.app._norm_pick_mode = 'pre'
        self.app._norm_pick_active = True
        self.app._norm_dialog_ref = self

    def pick_post(self):
        messagebox.showinfo("Pick Post-edge", "Click two points on the plot to set the post-edge range.")
        self.app._norm_pick_mode = 'post'
        self.app._norm_pick_active = True
        self.app._norm_dialog_ref = self

    def auto_e0(self):
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE['Data'][cur_buf]
        if data and data.get('t') == '1d':
            x, y = data['x'], data['d']
            dy = np.gradient(y, x)
            e0_idx = np.argmax(dy)
            self.e0_var.set(round(x[e0_idx], 3))
            log(f"Auto-detected E0 at {x[e0_idx]:.3f} (max derivative)")

    def apply_norm(self):
        try:
            pre_range = sorted([float(self.ent_pre_start.get()), float(self.ent_pre_end.get())])
            post_range = sorted([float(self.ent_post_start.get()), float(self.ent_post_end.get())])
            e0 = self.e0_var.get()
        except ValueError:
            messagebox.showerror("Error", "Invalid numeric input.")
            return

        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '1d': return
        
        x, y = np.array(data['x']), np.array(data['d'])
        
        # 1. Pre-edge Background Subtraction
        mask_pre = (x >= pre_range[0]) & (x <= pre_range[1])
        if not np.any(mask_pre):
            messagebox.showerror("Normalization", "No data points in pre-edge range.")
            return
        coeffs_pre = np.polyfit(x[mask_pre], y[mask_pre], 1)
        y_bg = np.polyval(coeffs_pre, x)
        y_sub = y - y_bg
        
        # 2. Post-edge Jump Normalization
        mask_post = (x >= post_range[0]) & (x <= post_range[1])
        if not np.any(mask_post):
            messagebox.showerror("Normalization", "No data points in post-edge range.")
            return
        coeffs_post = np.polyfit(x[mask_post], y_sub[mask_post], 1)
        # The jump height is defined as the post-edge fit value at E0
        jump_height = np.polyval(coeffs_post, e0)
        
        if abs(jump_height) < 1e-12:
            messagebox.showerror("Normalization", "Calculated edge jump is too small (near zero).")
            return
            
        y_norm = y_sub / jump_height
        
        # Update buffer
        data['d'] = y_norm
        log(f"Buffer {cur_buf} normalized. E0={e0:.3f}, Jump={jump_height:.2e}")
        PlotBuf(cur_buf)
        self.destroy()

def launch_normalization(master, app):
    return NormalizationDialog(master, app)
