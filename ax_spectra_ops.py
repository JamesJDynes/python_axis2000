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

class SpectraOpsDialog(tk.Toplevel):
    def __init__(self, parent, current_buf, all_data, all_labels, callback):
        super().__init__(parent)
        self.title("Spectra Math")
        self.current_buf = current_buf
        self.all_data = all_data
        self.all_labels = all_labels
        self.callback = callback
        
        self.op_var = tk.StringVar(value="Add")
        self.target_buf_var = tk.IntVar()
        self.constant_var = tk.DoubleVar(value=1.0) # Default to 1.0 for mult/div
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Operation Selection
        tk.Label(main_frame, text=f"Primary: Buffer {self.current_buf}").grid(row=0, column=0, columnspan=2, sticky='w', pady=5)
        
        tk.Label(main_frame, text="Operation:").grid(row=1, column=0, sticky='w')
        
        ops = [
            "Add", "Subtract", "Multiply", "Divide",
            "Add Constant", "Subtract Constant", "Multiply Constant", "Divide Constant"
        ]
        
        op_menu = ttk.OptionMenu(main_frame, self.op_var, "Add", *ops, command=self.on_op_change)
        op_menu.grid(row=1, column=1, sticky='ew', padx=5)
        
        # Target Buffer Selection
        self.lbl_target = tk.Label(main_frame, text="Target Buffer:")
        self.lbl_target.grid(row=2, column=0, sticky='w', pady=5)
        
        # Filter buffers to show only 1D spectra
        self.valid_buffers = []
        buf_options = []
        for i in range(1, 10):
            if i == self.current_buf: continue
            data = self.all_data[i]
            if data and isinstance(data, dict) and data.get('t') == '1d':
                self.valid_buffers.append(i)
                buf_options.append(f"{i}: {self.all_labels[i]}")
        
        if not self.valid_buffers:
            buf_options = ["No other spectra"]
            
        self.target_menu = ttk.OptionMenu(main_frame, self.target_buf_var, self.valid_buffers[0] if self.valid_buffers else None, *self.valid_buffers)
        self.target_menu.grid(row=2, column=1, sticky='ew', padx=5)
        
        # Constant Entry
        self.lbl_const = tk.Label(main_frame, text="Constant Value:")
        self.lbl_const.grid(row=3, column=0, sticky='w', pady=5)
        self.ent_const = tk.Entry(main_frame, textvariable=self.constant_var)
        self.ent_const.grid(row=3, column=1, sticky='ew', padx=5)
        
        # Initial state
        self.on_op_change("Add")
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        tk.Button(btn_frame, text="Calculate", command=self.on_calculate).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT)

    def on_op_change(self, value):
        if "Constant" in value:
            self.lbl_target.config(state='disabled')
            self.target_menu.config(state='disabled')
            self.lbl_const.config(state='normal')
            self.ent_const.config(state='normal')
            
            # Set default constant based on op
            if "Add" in value or "Subtract" in value:
                if self.constant_var.get() == 1.0: self.constant_var.set(0.0)
            else:
                if self.constant_var.get() == 0.0: self.constant_var.set(1.0)
                
        else:
            self.lbl_target.config(state='normal')
            self.target_menu.config(state='normal')
            self.lbl_const.config(state='disabled')
            self.ent_const.config(state='disabled')

    def on_calculate(self):
        op = self.op_var.get()
        target_buf = self.target_buf_var.get()
        const_val = self.constant_var.get()
        
        if "Constant" not in op and (not target_buf or target_buf not in self.valid_buffers):
            messagebox.showerror("Error", "Please select a valid target buffer.")
            return
            
        self.callback(op, target_buf, const_val)
        self.destroy()
