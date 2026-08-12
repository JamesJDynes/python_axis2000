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
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class ClipNumericalDialog(tk.Toplevel):
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.title("Numerical Clip")
        self.callback = callback
        
        self.min_var = tk.DoubleVar(value=0.0)
        self.max_var = tk.DoubleVar(value=5000000.0) # Updated default
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="Clip values outside range:").grid(row=0, column=0, columnspan=2, pady=5)
        
        tk.Label(main_frame, text="Min:").grid(row=1, column=0, sticky='e')
        tk.Entry(main_frame, textvariable=self.min_var).grid(row=1, column=1, padx=5)
        
        tk.Label(main_frame, text="Max:").grid(row=2, column=0, sticky='e')
        tk.Entry(main_frame, textvariable=self.max_var).grid(row=2, column=1, padx=5)
        
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=15)
        tk.Button(btn_frame, text="Apply", command=self.on_apply).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)

    def on_apply(self):
        try:
            min_val = self.min_var.get()
            max_val = self.max_var.get()
            if min_val >= max_val:
                messagebox.showerror("Error", "Min must be less than Max.")
                return
            self.callback(min_val, max_val)
            self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid input.")

class ClipHistogramDialog(tk.Toplevel):
    def __init__(self, parent, data, callback):
        super().__init__(parent)
        self.title("Histogram Clip")
        self.data = data
        self.callback = callback
        
        self.min_val = None
        self.max_val = None
        
        self.create_widgets()
        self.plot_histogram()
        
    def create_widgets(self):
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        self.fig = plt.Figure(figsize=(6, 4))
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=main_frame)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        self.canvas.mpl_connect('button_press_event', self.on_click)
        
        ctrl_frame = tk.Frame(main_frame, padx=5, pady=5)
        ctrl_frame.pack(fill=tk.X)
        
        self.lbl_status = tk.Label(ctrl_frame, text="Click 1: Set Lower Limit. Click 2: Set Upper Limit.")
        self.lbl_status.pack(side=tk.LEFT)
        
        tk.Button(ctrl_frame, text="Apply", command=self.on_apply).pack(side=tk.RIGHT, padx=5)
        tk.Button(ctrl_frame, text="Reset", command=self.reset).pack(side=tk.RIGHT)

    def plot_histogram(self):
        flat_data = self.data.flatten()
        # Remove NaNs/Infs for histogram
        valid_data = flat_data[np.isfinite(flat_data)]
        
        self.ax.clear()
        self.ax.hist(valid_data, bins=100, color='gray', alpha=0.7)
        self.ax.set_title("Image Histogram")
        self.ax.set_xlabel("Value")
        self.ax.set_ylabel("Count")
        self.canvas.draw()

    def on_click(self, event):
        if event.inaxes != self.ax: return
        
        if self.min_val is None:
            self.min_val = event.xdata
            self.ax.axvline(self.min_val, color='blue', linestyle='--')
            self.lbl_status.config(text=f"Min: {self.min_val:.4f}. Click to set Max.")
        elif self.max_val is None:
            self.max_val = event.xdata
            self.ax.axvline(self.max_val, color='red', linestyle='--')
            self.lbl_status.config(text=f"Min: {self.min_val:.4f}, Max: {self.max_val:.4f}. Click Apply.")
        
        self.canvas.draw()

    def reset(self):
        self.min_val = None
        self.max_val = None
        self.plot_histogram()
        self.lbl_status.config(text="Click 1: Set Lower Limit. Click 2: Set Upper Limit.")

    def on_apply(self):
        if self.min_val is None or self.max_val is None:
            messagebox.showwarning("Clip", "Please select both Min and Max limits.")
            return
            
        # Ensure min < max
        mn, mx = sorted([self.min_val, self.max_val])
        self.callback(mn, mx)
        self.destroy()
