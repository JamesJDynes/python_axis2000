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

class CalibrationDialog(tk.Toplevel):
    def __init__(self, parent, callback_apply):
        super().__init__(parent)
        self.title("Spectrum Calibration")
        self.callback_apply = callback_apply
        self.active_entry = None
        
        self.create_widgets()
        
        # Keep on top
        self.attributes('-topmost', True)
        
    def create_widgets(self):
        tabs = ttk.Notebook(self)
        tabs.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # --- Energy Tab (X) ---
        self.frame_x = tk.Frame(tabs)
        tabs.add(self.frame_x, text="Energy (X-Axis)")
        self.create_x_tab(self.frame_x)
        
        # --- Intensity Tab (Y) ---
        self.frame_y = tk.Frame(tabs)
        tabs.add(self.frame_y, text="Intensity (Y-Axis)")
        self.create_y_tab(self.frame_y)
        
        btn_box = tk.Frame(self)
        btn_box.pack(pady=5)
        from ax_help import open_help
        tk.Button(btn_box, text="? Help / Guide", command=lambda: open_help("stack_processing.md", "spectrum-calibration"), bg="#e1f5fe", font=("Arial", 9, "bold")).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_box, text="Close", command=self.destroy).pack(side=tk.LEFT, padx=5)

    def create_x_tab(self, parent):
        self.x_mode = tk.StringVar(value="1point")
        
        tk.Label(parent, text="Click on the plot to fill 'Current' fields.", fg="blue").pack(pady=5)
        
        # Mode Selection
        tk.Frame(parent, height=2, bd=1, relief=tk.SUNKEN).pack(fill=tk.X, padx=5, pady=5)
        tk.Radiobutton(parent, text="1-Point (Shift)", variable=self.x_mode, value="1point", command=self.update_x_ui).pack(anchor='w')
        
        # 1-Point UI
        self.f_x1 = tk.Frame(parent)
        self.f_x1.pack(fill=tk.X, padx=10)
        
        tk.Label(self.f_x1, text="Current X:").grid(row=0, column=0)
        self.ent_x_old = tk.Entry(self.f_x1, width=10)
        self.ent_x_old.grid(row=0, column=1, padx=5)
        self.bind_focus(self.ent_x_old, 'x')
        
        tk.Label(self.f_x1, text="New X:").grid(row=0, column=2)
        self.ent_x_new = tk.Entry(self.f_x1, width=10)
        self.ent_x_new.grid(row=0, column=3, padx=5)
        
        # 2-Point UI
        tk.Radiobutton(parent, text="2-Point (Scale & Shift)", variable=self.x_mode, value="2point", command=self.update_x_ui).pack(anchor='w', pady=(10,0))
        
        self.f_x2 = tk.Frame(parent)
        self.f_x2.pack(fill=tk.X, padx=10)
        
        tk.Label(self.f_x2, text="Point 1 Current:").grid(row=0, column=0)
        self.ent_x1_old_2pt = tk.Entry(self.f_x2, width=10)
        self.ent_x1_old_2pt.grid(row=0, column=1, padx=5)
        self.bind_focus(self.ent_x1_old_2pt, 'x')
        
        tk.Label(self.f_x2, text="New:").grid(row=0, column=2)
        self.ent_x1_new_2pt = tk.Entry(self.f_x2, width=10)
        self.ent_x1_new_2pt.grid(row=0, column=3, padx=5)
        
        tk.Label(self.f_x2, text="Point 2 Current:").grid(row=1, column=0)
        self.ent_x2_old_2pt = tk.Entry(self.f_x2, width=10)
        self.ent_x2_old_2pt.grid(row=1, column=1, padx=5)
        self.bind_focus(self.ent_x2_old_2pt, 'x')
        
        tk.Label(self.f_x2, text="New:").grid(row=1, column=2)
        self.ent_x2_new_2pt = tk.Entry(self.f_x2, width=10)
        self.ent_x2_new_2pt.grid(row=1, column=3, padx=5)
        
        tk.Button(parent, text="Apply Energy Calibration", command=self.apply_x).pack(pady=15)
        
        self.update_x_ui()

    def create_y_tab(self, parent):
        tk.Label(parent, text="Click on the plot to fill 'Current' fields.", fg="blue").pack(pady=5)
        
        self.f_y = tk.Frame(parent)
        self.f_y.pack(fill=tk.X, padx=10, pady=10)
        
        tk.Label(self.f_y, text="Point 1 Current Y:").grid(row=0, column=0)
        self.ent_y1_old = tk.Entry(self.f_y, width=10)
        self.ent_y1_old.grid(row=0, column=1, padx=5)
        self.bind_focus(self.ent_y1_old, 'y')
        
        tk.Label(self.f_y, text="New Y:").grid(row=0, column=2)
        self.ent_y1_new = tk.Entry(self.f_y, width=10)
        self.ent_y1_new.grid(row=0, column=3, padx=5)
        
        tk.Label(self.f_y, text="Point 2 Current Y:").grid(row=1, column=0)
        self.ent_y2_old = tk.Entry(self.f_y, width=10)
        self.ent_y2_old.grid(row=1, column=1, padx=5)
        self.bind_focus(self.ent_y2_old, 'y')
        
        tk.Label(self.f_y, text="New Y:").grid(row=1, column=2)
        self.ent_y2_new = tk.Entry(self.f_y, width=10)
        self.ent_y2_new.grid(row=1, column=3, padx=5)
        
        tk.Button(parent, text="Apply Intensity Calibration", command=self.apply_y).pack(pady=15)

    def update_x_ui(self):
        mode = self.x_mode.get()
        if mode == "1point":
            self.enable_frame(self.f_x1)
            self.disable_frame(self.f_x2)
        else:
            self.disable_frame(self.f_x1)
            self.enable_frame(self.f_x2)

    def enable_frame(self, frame):
        for child in frame.winfo_children():
            child.configure(state='normal')

    def disable_frame(self, frame):
        for child in frame.winfo_children():
            child.configure(state='disabled')

    def bind_focus(self, entry, axis):
        entry.bind("<FocusIn>", lambda e: self.set_active(entry, axis))
        
    def set_active(self, entry, axis):
        self.active_entry = (entry, axis)
        entry.config(bg="#e0ffff") # Highlight
        # Reset others
        for e in [self.ent_x_old, self.ent_x1_old_2pt, self.ent_x2_old_2pt, self.ent_y1_old, self.ent_y2_old]:
            if e != entry: e.config(bg="white")

    def receive_click(self, x, y):
        if self.active_entry:
            entry, axis = self.active_entry
            val = x if axis == 'x' else y
            entry.delete(0, tk.END)
            entry.insert(0, f"{val:.4f}")

    def apply_x(self):
        mode = self.x_mode.get()
        try:
            if mode == "1point":
                old = float(self.ent_x_old.get())
                new = float(self.ent_x_new.get())
                offset = new - old
                scale = 1.0
            else:
                x1_old = float(self.ent_x1_old_2pt.get())
                x1_new = float(self.ent_x1_new_2pt.get())
                x2_old = float(self.ent_x2_old_2pt.get())
                x2_new = float(self.ent_x2_new_2pt.get())
                
                if x2_old == x1_old:
                    messagebox.showerror("Error", "Old X values must be different.")
                    return
                    
                scale = (x2_new - x1_new) / (x2_old - x1_old)
                offset = x1_new - scale * x1_old
            
            self.callback_apply('x', scale, offset)
            
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input.")

    def apply_y(self):
        try:
            y1_old = float(self.ent_y1_old.get())
            y1_new = float(self.ent_y1_new.get())
            y2_old = float(self.ent_y2_old.get())
            y2_new = float(self.ent_y2_new.get())
            
            if y2_old == y1_old:
                messagebox.showerror("Error", "Old Y values must be different.")
                return
                
            scale = (y2_new - y1_new) / (y2_old - y1_old)
            offset = y1_new - scale * y1_old
            
            self.callback_apply('y', scale, offset)
            
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input.")
