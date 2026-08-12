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
from tkinter import ttk
from axis_com import AXIS_STATE

class OverplotDialog(tk.Toplevel):
    def __init__(self, parent, current_buf, all_data, all_labels, callback):
        super().__init__(parent)
        self.title("Overplot Spectra")
        self.current_buf = current_buf
        self.all_data = all_data
        self.all_labels = all_labels
        self.callback = callback
        
        # Load currently overplotted list to pre-populate selection order
        current_overplots = AXIS_STATE.get('overplot_list', [])
        self.selected_buffers = [
            b for b in current_overplots
            if b != self.current_buf and b in self.all_data and self.all_data[b] and isinstance(self.all_data[b], dict) and self.all_data[b].get('t') == '1d'
        ]
        
        self.mode_var = tk.StringVar(value="standard")
        self.rescale_var = tk.BooleanVar(value=False)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text=f"Primary: Buffer {self.current_buf}").pack(anchor='w', pady=5)
        tk.Label(main_frame, text="Select spectra to overplot (selection order determines plot order):").pack(anchor='w')
        
        # List of checkbuttons
        self.check_frame = tk.Frame(main_frame)
        self.check_frame.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.vars = {}
        
        for i in range(1, 10):
            if i == self.current_buf: continue
            
            data = self.all_data[i]
            if data and isinstance(data, dict) and data.get('t') == '1d':
                is_pre_checked = i in self.selected_buffers
                var = tk.BooleanVar(value=is_pre_checked)
                self.vars[i] = var
                label = self.all_labels[i]
                cb = tk.Checkbutton(
                    self.check_frame, 
                    text=label, 
                    variable=var,
                    command=lambda idx=i, v=var: self.on_check_changed(idx, v)
                )
                cb.pack(anchor='w')
        
        if not self.vars:
            tk.Label(self.check_frame, text="(No other 1D spectra found)").pack()
            
        # Options Group
        opt_frame = tk.LabelFrame(main_frame, text="Plotting Mode")
        opt_frame.pack(fill=tk.X, pady=10)
        
        tk.Radiobutton(opt_frame, text="Standard Overplot", variable=self.mode_var, value="standard").pack(anchor='w')
        tk.Checkbutton(opt_frame, text="  Auto-Rescale to Primary", variable=self.rescale_var).pack(anchor='w', padx=20)
        
        tk.Radiobutton(opt_frame, text="Shift (Click to place Min)", variable=self.mode_var, value="shift").pack(anchor='w')
        tk.Radiobutton(opt_frame, text="Scale & Shift (Click Min, then Max)", variable=self.mode_var, value="scale_shift").pack(anchor='w')
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="Plot / Start", command=self.on_plot).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT)
        
    def on_check_changed(self, idx, var):
        if var.get():
            if idx not in self.selected_buffers:
                self.selected_buffers.append(idx)
        else:
            if idx in self.selected_buffers:
                self.selected_buffers.remove(idx)

    def on_plot(self):
        selected = [b for b in self.selected_buffers if b in self.vars and self.vars[b].get()]
        mode = self.mode_var.get()
        rescale = self.rescale_var.get()
        self.callback(selected, mode, rescale)
        self.destroy()

