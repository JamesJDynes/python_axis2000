import tkinter as tk
from tkinter import messagebox
import numpy as np
import copy
from axis_com import AXIS_STATE

class ReplaceLineDialog(tk.Toplevel):
    def __init__(self, parent, apply_callback, stop_callback):
        super().__init__(parent)
        self.title("Replace Bad Line")
        self.geometry("320x240") # Increased height
        self.apply_callback = apply_callback
        self.stop_callback = stop_callback
        
        self.orientation = tk.StringVar(value="H") # H for Horizontal, V for Vertical
        self.method = tk.StringVar(value="Average") # Prev, Next, Average
        
        self.create_widgets()
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.pick_active = False

    def create_widgets(self):
        # Orientation Frame
        f_ori = tk.LabelFrame(self, text="Orientation", padx=10, pady=5)
        f_ori.pack(fill=tk.X, padx=10, pady=5)
        tk.Radiobutton(f_ori, text="Horizontal (Row)", variable=self.orientation, value="H").pack(side=tk.LEFT)
        tk.Radiobutton(f_ori, text="Vertical (Column)", variable=self.orientation, value="V").pack(side=tk.LEFT)
        
        # Method Frame
        f_method = tk.LabelFrame(self, text="Replacement Method", padx=10, pady=5)
        f_method.pack(fill=tk.X, padx=10, pady=5)
        tk.Radiobutton(f_method, text="Prev", variable=self.method, value="Prev").pack(anchor='w')
        tk.Radiobutton(f_method, text="Next", variable=self.method, value="Next").pack(anchor='w')
        tk.Radiobutton(f_method, text="Average Neighbors", variable=self.method, value="Average").pack(anchor='w')
        
        # Action Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=10)
        
        self.btn_pick = tk.Button(btn_frame, text="Pick Line on Image", command=self.toggle_pick, bg="#e1f5fe")
        self.btn_pick.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)
        
        tk.Button(btn_frame, text="Close", command=self.on_close).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=10)

    def toggle_pick(self):
        if not self.pick_active:
            self.pick_active = True
            self.btn_pick.config(text="CLICK IMAGE LINE", bg="red", fg="white")
            self.apply_callback(True, self.orientation.get(), self.method.get())
        else:
            self.stop_pick()

    def stop_pick(self):
        self.pick_active = False
        self.btn_pick.config(text="Pick Line on Image", bg="#e1f5fe", fg="black")
        self.apply_callback(False, None, None)

    def on_close(self):
        self.stop_callback()
        self.destroy()

def ax_replace_line_logic(data_struct, idx, orientation, method):
    """
    Performs the line replacement logic.
    :param data_struct: The dictionary containing 'd' (2D array)
    :param idx: The row or column index to replace
    :param orientation: 'H' or 'V'
    :param method: 'Prev', 'Next', or 'Average'
    :return: Modified data array
    """
    d = data_struct['d']
    nx, ny = d.shape # nx is rows (x axis mapping? usually d.T is shown, need to be careful)
    # AXIS typically shows d.T with origin='lower'. 
    # x_axis corresponds to d.shape[0], y_axis to d.shape[1].
    
    new_d = d.copy()
    
    if orientation == 'H': # Horizontal line = constant Y (across all X) -> This is a column in the array if we think [x,y]? 
        # Wait, PlotBuf uses ax.imshow(data['d'].T, origin='lower').
        # This means d.shape[0] is the Horizontal axis (X) and d.shape[1] is the Vertical axis (Y).
        # A "Horizontal Line" runs across X, meaning it has a constant Y value.
        # So it's an index in the second dimension: d[:, idx]
        
        limit = ny
        if method == 'Prev':
            src = idx - 1
            if src < 0: return None, "No previous line exists."
            new_d[:, idx] = new_d[:, src]
        elif method == 'Next':
            src = idx + 1
            if src >= limit: return None, "No next line exists."
            new_d[:, idx] = new_d[:, src]
        elif method == 'Average':
            p, n = idx - 1, idx + 1
            if p < 0 or n >= limit: return None, "Average requires both neighbors (not at edge)."
            new_d[:, idx] = (new_d[:, p] + new_d[:, n]) / 2.0
            
    else: # Vertical line = constant X (across all Y) -> d[idx, :]
        limit = nx
        if method == 'Prev':
            src = idx - 1
            if src < 0: return None, "No previous line exists."
            new_d[idx, :] = new_d[src, :]
        elif method == 'Next':
            src = idx + 1
            if src >= limit: return None, "No next line exists."
            new_d[idx, :] = new_d[src, :]
        elif method == 'Average':
            p, n = idx - 1, idx + 1
            if p < 0 or n >= limit: return None, "Average requires both neighbors (not at edge)."
            new_d[idx, :] = (new_d[p, :] + new_d[n, :]) / 2.0
            
    return new_d, None
