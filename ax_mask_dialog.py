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
from tkinter import ttk, messagebox, filedialog, simpledialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import os
import copy

class GenerateMaskDialog(tk.Toplevel):
    def __init__(self, parent, data_struct, filename, callback_save_roi, callback_save_mask, callback_send_buffer):
        super().__init__(parent)
        self.title("Generate Mask (Threshold)")
        self.data_struct = data_struct
        self.data = data_struct['d']
        self.filename = filename
        self.callback_save_roi = callback_save_roi
        self.callback_save_mask = callback_save_mask
        self.callback_send_buffer = callback_send_buffer
        
        # Calculate data range for sliders
        self.data_min = np.nanmin(self.data)
        self.data_max = np.nanmax(self.data)
        
        # Initial values (full range)
        self.min_val = self.data_min
        self.max_val = self.data_max
        self.mask = None
        
        self.create_widgets()
        self.plot_histogram()
        self.update_mask_preview()
        
    def create_widgets(self):
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Top: Histogram
        self.fig_hist = plt.Figure(figsize=(6, 3))
        self.ax_hist = self.fig_hist.add_subplot(111)
        self.canvas_hist = FigureCanvasTkAgg(self.fig_hist, master=main_frame)
        self.canvas_hist.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.canvas_hist.mpl_connect('button_press_event', self.on_hist_click)
        
        # Middle: Mask Preview
        self.fig_mask = plt.Figure(figsize=(6, 3))
        self.ax_mask = self.fig_mask.add_subplot(111)
        self.canvas_mask = FigureCanvasTkAgg(self.fig_mask, master=main_frame)
        self.canvas_mask.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        self.ax_mask.axis('off')
        
        # Sliders Frame
        slider_frame = tk.LabelFrame(main_frame, text="Thresholds", padx=5, pady=5)
        slider_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Min Slider
        tk.Label(slider_frame, text="Min:").grid(row=0, column=0, sticky='e')
        self.scale_min = tk.Scale(slider_frame, from_=self.data_min, to=self.data_max, 
                                  resolution=(self.data_max-self.data_min)/1000, 
                                  orient=tk.HORIZONTAL, command=self.on_min_slide,
                                  troughcolor='lightcoral', background='red')
        self.scale_min.set(self.min_val)
        self.scale_min.grid(row=0, column=1, sticky='ew')
        self.lbl_min = tk.Label(slider_frame, text=f"{self.min_val:.4e}")
        self.lbl_min.grid(row=0, column=2, sticky='w')
        
        # Max Slider
        tk.Label(slider_frame, text="Max:").grid(row=1, column=0, sticky='e')
        self.scale_max = tk.Scale(slider_frame, from_=self.data_min, to=self.data_max, 
                                  resolution=(self.data_max-self.data_min)/1000, 
                                  orient=tk.HORIZONTAL, command=self.on_max_slide,
                                  troughcolor='lightcoral', background='red')
        self.scale_max.set(self.max_val)
        self.scale_max.grid(row=1, column=1, sticky='ew')
        self.lbl_max = tk.Label(slider_frame, text=f"{self.max_val:.4e}")
        self.lbl_max.grid(row=1, column=2, sticky='w')
        
        slider_frame.columnconfigure(1, weight=1)

        # Bottom: Controls
        ctrl_frame = tk.Frame(main_frame, padx=5, pady=5)
        ctrl_frame.pack(fill=tk.X)
        
        self.lbl_status = tk.Label(ctrl_frame, text="Adjust sliders or click histogram.")
        self.lbl_status.pack(side=tk.LEFT)
        
        btn_frame = tk.Frame(ctrl_frame)
        btn_frame.pack(side=tk.RIGHT)
        
        tk.Button(btn_frame, text="Reset", command=self.reset).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Send to Buffer", command=self.send_to_buffer).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Save ROI", command=self.save_roi).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Save Mask", command=self.save_mask_img).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.LEFT, padx=2)

    def plot_histogram(self):
        flat_data = self.data.flatten()
        valid_data = flat_data[np.isfinite(flat_data)]
        
        self.ax_hist.clear()
        self.ax_hist.hist(valid_data, bins=100, color='red', alpha=0.7, log=True)
        self.ax_hist.set_title("Histogram (Log Scale)")
        self.canvas_hist.draw()
        self.update_lines()

    def on_hist_click(self, event):
        if event.inaxes != self.ax_hist: return
        
        val = event.xdata
        
        # Determine which slider to update based on proximity
        dist_min = abs(val - self.min_val)
        dist_max = abs(val - self.max_val)
        
        if dist_min < dist_max:
            self.min_val = val
            self.scale_min.set(val)
        else:
            self.max_val = val
            self.scale_max.set(val)
            
        self.update_lines()
        self.update_mask_preview()

    def on_min_slide(self, val):
        self.min_val = float(val)
        self.lbl_min.config(text=f"{self.min_val:.4e}")
        self.update_lines()
        self.update_mask_preview()

    def on_max_slide(self, val):
        self.max_val = float(val)
        self.lbl_max.config(text=f"{self.max_val:.4e}")
        self.update_lines()
        self.update_mask_preview()

    def update_lines(self):
        self.ax_hist.clear()
        flat_data = self.data.flatten()
        valid_data = flat_data[np.isfinite(flat_data)]
        self.ax_hist.hist(valid_data, bins=100, color='red', alpha=0.7, log=True)
        self.ax_hist.set_title("Histogram (Log Scale)")
        
        if self.min_val is not None:
            self.ax_hist.axvline(self.min_val, color='blue', linestyle='--')
        if self.max_val is not None:
            self.ax_hist.axvline(self.max_val, color='red', linestyle='--')
        self.canvas_hist.draw()

    def update_mask_preview(self):
        if self.min_val is None or self.max_val is None: return
        
        d = self.data
        self.mask = (d >= self.min_val) & (d <= self.max_val)
        
        self.ax_mask.clear()
        self.ax_mask.imshow(self.mask.T, origin='lower', cmap='gray')
        self.ax_mask.set_title(f"Mask Preview (White = Selected, {np.sum(self.mask)} pixels)")
        self.ax_mask.axis('off')
        self.canvas_mask.draw()

    def reset(self):
        self.min_val = self.data_min
        self.max_val = self.data_max
        self.scale_min.set(self.min_val)
        self.scale_max.set(self.max_val)
        self.update_lines()
        self.update_mask_preview()

    def save_roi(self):
        if self.min_val is None:
            messagebox.showwarning("Save ROI", "Please set at least a minimum value.")
            return
        
        default_name = os.path.splitext(self.filename)[0] + ".roi"
        filename = filedialog.asksaveasfilename(
            title="Save ROI",
            initialfile=os.path.basename(default_name),
            defaultextension=".roi",
            filetypes=[("ROI files", "*.roi"), ("All files", "*.*")]
        )
        
        if filename:
            self.callback_save_roi(filename, self.min_val, self.max_val)

    def save_mask_img(self):
        if self.mask is None:
            messagebox.showwarning("Save Mask", "No mask generated yet.")
            return
            
        print(f"DEBUG: Saving Mask. Min: {self.min_val}, Max: {self.max_val}, Pixels: {np.sum(self.mask)}")
            
        default_name = os.path.splitext(self.filename)[0] + "_mask.axb"
        filename = filedialog.asksaveasfilename(
            title="Save Mask Image",
            initialfile=os.path.basename(default_name),
            defaultextension=".axb",
            filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")]
        )
        
        if filename:
            # Create full structure with axes
            s = copy.deepcopy(self.data_struct)
            s['d'] = self.mask.astype(np.float32)
            s['dl'] = "Mask"
            # Remove source_buf if present to avoid confusion
            if 'source_buf' in s: del s['source_buf']
            
            self.callback_save_mask(filename, s) # Pass full structure

    def send_to_buffer(self):
        if self.mask is None:
            messagebox.showwarning("Send to Buffer", "No mask generated yet.")
            return
            
        buf_num = simpledialog.askinteger("Send to Buffer", "Enter buffer number (1-9):", minvalue=1, maxvalue=9)
        if buf_num:
            # Create full structure with axes
            s = copy.deepcopy(self.data_struct)
            s['d'] = self.mask.astype(np.float32)
            s['dl'] = "Mask"
            if 'source_buf' in s: del s['source_buf']
            
            self.callback_send_buffer(buf_num, s) # Pass full structure
