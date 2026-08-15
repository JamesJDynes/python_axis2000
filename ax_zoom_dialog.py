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

try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

class ZoomDialog(tk.Toplevel):
    def __init__(self, parent, current_data, callback):
        super().__init__(parent)
        self.title("Numerical Zoom")
        self.callback = callback
        
        # Prefer current plot limits if active, fallback to data range
        ax = AXIS_STATE.get('ax_main')
        if ax:
            xlim = ax.get_xlim()
            ylim = ax.get_ylim()
            x_min, x_max = float(xlim[0]), float(xlim[1])
            y_min, y_max = float(ylim[0]), float(ylim[1])
        elif current_data:
            x_min, x_max = float(np.min(current_data.get('x', [0]))), float(np.max(current_data.get('x', [0])))
            if current_data.get('t') == '2d':
                y_min, y_max = float(np.min(current_data.get('y', [0]))), float(np.max(current_data.get('y', [0])))
            else:
                y_min, y_max = float(np.min(current_data.get('d', [0]))), float(np.max(current_data.get('d', [0])))
        else:
            x_min, x_max, y_min, y_max = 0.0, 0.0, 0.0, 0.0
            
        def _fmt_x(v):
            return f"{v:.2f}"

        def _fmt_y(v):
            abs_v = abs(v)
            if abs_v > 0 and (abs_v >= 1e6 or abs_v < 1e-4):
                return f"{v:.5e}"
            else:
                return f"{v:.5f}"

        self.xmin_var = tk.StringVar(value=_fmt_x(x_min))
        self.xmax_var = tk.StringVar(value=_fmt_x(x_max))
        self.ymin_var = tk.StringVar(value=_fmt_y(y_min))
        self.ymax_var = tk.StringVar(value=_fmt_y(y_max))
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # X Range
        tk.Label(main_frame, text="X Min:").grid(row=0, column=0, sticky='w')
        ent_xmin = tk.Entry(main_frame, textvariable=self.xmin_var, width=12)
        ent_xmin.grid(row=0, column=1, padx=5)
        ent_xmin.bind('<Return>', lambda e: self.on_apply())
        
        tk.Label(main_frame, text="X Max:").grid(row=0, column=2, sticky='w')
        ent_xmax = tk.Entry(main_frame, textvariable=self.xmax_var, width=12)
        ent_xmax.grid(row=0, column=3, padx=5)
        ent_xmax.bind('<Return>', lambda e: self.on_apply())
        
        # Y Range
        tk.Label(main_frame, text="Y Min:").grid(row=1, column=0, sticky='w', pady=5)
        ent_ymin = tk.Entry(main_frame, textvariable=self.ymin_var, width=12)
        ent_ymin.grid(row=1, column=1, padx=5)
        ent_ymin.bind('<Return>', lambda e: self.on_apply())
        
        tk.Label(main_frame, text="Y Max:").grid(row=1, column=2, sticky='w')
        ent_ymax = tk.Entry(main_frame, textvariable=self.ymax_var, width=12)
        ent_ymax.grid(row=1, column=3, padx=5)
        ent_ymax.bind('<Return>', lambda e: self.on_apply())
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=15)
        tk.Button(btn_frame, text="Apply", command=self.on_apply).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT)

    def on_apply(self):
        try:
            xmin = float(self.xmin_var.get().strip())
            xmax = float(self.xmax_var.get().strip())
            ymin = float(self.ymin_var.get().strip())
            ymax = float(self.ymax_var.get().strip())
            
            if xmin >= xmax:
                messagebox.showerror("Error", f"X Min ({xmin}) must be less than X Max ({xmax}).")
                return
            if ymin >= ymax:
                messagebox.showerror("Error", f"Y Min ({ymin}) must be less than Y Max ({ymax}).")
                return
                
            self.callback(xmin, xmax, ymin, ymax)
            self.destroy()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input. Please enter valid numbers.")
