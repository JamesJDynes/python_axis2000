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

class StackFitDialog(tk.Toplevel):
    def __init__(self, parent, stack_data, ref_spectra, callback_fit):
        super().__init__(parent)
        self.title("Stack Fit Parameters")
        self.stack_data = stack_data
        self.ref_spectra = ref_spectra
        self.callback_fit = callback_fit
        
        self.swap_var = tk.BooleanVar(value=False)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Stack Info
        nx, ny, nz = self.stack_data['d'].shape
        tk.Label(main_frame, text=f"Stack: {self.stack_data.get('dl', 'Unknown')}").pack(anchor='w')
        tk.Label(main_frame, text=f"Dimensions: {nx}x{ny}x{nz}").pack(anchor='w')
        
        # Reference Info
        tk.Label(main_frame, text="Reference Spectra:", font=("Arial", 10, "bold")).pack(anchor='w', pady=(10, 5))
        
        for i, spec in enumerate(self.ref_spectra):
            tk.Label(main_frame, text=f"{i+1}: {spec.get('dl', 'Unknown')}").pack(anchor='w', padx=10)
            
        # Parameters
        param_frame = tk.LabelFrame(main_frame, text="Options")
        param_frame.pack(fill=tk.X, pady=10)
        
        tk.Checkbutton(param_frame, text="Swap NX/NY (Fix Scrambled Image)", variable=self.swap_var).pack(anchor='w', padx=5, pady=5)
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.pack(fill=tk.X, pady=5)
        tk.Button(btn_frame, text="Fit Stack", command=self.on_fit, bg="#e6e6fa").pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=self.destroy).pack(side=tk.RIGHT)

    def on_fit(self):
        self.callback_fit(self.swap_var.get())
        self.destroy()
