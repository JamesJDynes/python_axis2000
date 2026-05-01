import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

class ZoomDialog(tk.Toplevel):
    def __init__(self, parent, current_data, callback):
        super().__init__(parent)
        self.title("Numerical Zoom")
        self.callback = callback
        
        # Get initial ranges from data
        if current_data:
            x_min, x_max = np.min(current_data.get('x', [0])), np.max(current_data.get('x', [0]))
            if current_data.get('t') == '2d':
                y_min, y_max = np.min(current_data.get('y', [0])), np.max(current_data.get('y', [0]))
            else:
                y_min, y_max = np.min(current_data.get('d', [0])), np.max(current_data.get('d', [0]))
        else:
            x_min, x_max, y_min, y_max = 0, 0, 0, 0
            
        self.xmin_var = tk.DoubleVar(value=x_min)
        self.xmax_var = tk.DoubleVar(value=x_max)
        self.ymin_var = tk.DoubleVar(value=y_min)
        self.ymax_var = tk.DoubleVar(value=y_max)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # X Range
        tk.Label(main_frame, text="X Min:").grid(row=0, column=0, sticky='w')
        tk.Entry(main_frame, textvariable=self.xmin_var).grid(row=0, column=1, padx=5)
        
        tk.Label(main_frame, text="X Max:").grid(row=0, column=2, sticky='w')
        tk.Entry(main_frame, textvariable=self.xmax_var).grid(row=0, column=3, padx=5)
        
        # Y Range
        tk.Label(main_frame, text="Y Min:").grid(row=1, column=0, sticky='w', pady=5)
        tk.Entry(main_frame, textvariable=self.ymin_var).grid(row=1, column=1, padx=5)
        
        tk.Label(main_frame, text="Y Max:").grid(row=1, column=2, sticky='w')
        tk.Entry(main_frame, textvariable=self.ymax_var).grid(row=1, column=3, padx=5)
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=2, column=0, columnspan=4, pady=15)
        tk.Button(btn_frame, text="Apply", command=self.on_apply).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT)

    def on_apply(self):
        try:
            xmin = self.xmin_var.get()
            xmax = self.xmax_var.get()
            ymin = self.ymin_var.get()
            ymax = self.ymax_var.get()
            
            if xmin >= xmax or ymin >= ymax:
                messagebox.showerror("Error", "Min must be less than Max.")
                return
                
            self.callback(xmin, xmax, ymin, ymax)
            self.destroy()
            
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input.")
