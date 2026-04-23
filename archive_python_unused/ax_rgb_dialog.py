import tkinter as tk
from tkinter import ttk, messagebox
import numpy as np

# Placeholder for global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

class AxRGBDialog(tk.Toplevel):
    def __init__(self, parent):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.parent = parent
        self.result = None
        
        self.title("Create RGB Composite")
        
        # Get stack info
        self.stack = AXIS_STATE.get('Stack')
        if not self.stack:
            messagebox.showerror("Error", "No stack loaded.")
            self.destroy()
            return

        self.z_axis = self.stack.get('z', [])
        self.nz = len(self.z_axis)
        
        # Create list of "Index: Energy" strings for dropdowns
        self.options = [f"{i}: {z:.2f}" for i, z in enumerate(self.z_axis)]
        
        self.red_idx = tk.IntVar(value=0)
        self.green_idx = tk.IntVar(value=self.nz // 2)
        self.blue_idx = tk.IntVar(value=self.nz - 1)
        
        self.create_widgets()
        
        # Center the window
        self.geometry("+%d+%d" % (parent.winfo_rootx() + 50, parent.winfo_rooty() + 50))
        
        self.wait_window(self)

    def create_widgets(self):
        frame = tk.Frame(self, padx=10, pady=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(frame, text="Select Energy/Index for each channel:").grid(row=0, column=0, columnspan=2, pady=(0, 10))
        
        # Red Channel
        tk.Label(frame, text="Red:", fg="red", font=('bold')).grid(row=1, column=0, sticky='e', padx=5)
        self.cb_red = ttk.Combobox(frame, textvariable=self.red_idx, values=self.options, width=20)
        self.cb_red.grid(row=1, column=1, pady=5)
        self.cb_red.current(0)
        
        # Green Channel
        tk.Label(frame, text="Green:", fg="green", font=('bold')).grid(row=2, column=0, sticky='e', padx=5)
        self.cb_green = ttk.Combobox(frame, textvariable=self.green_idx, values=self.options, width=20)
        self.cb_green.grid(row=2, column=1, pady=5)
        self.cb_green.current(self.nz // 2)
        
        # Blue Channel
        tk.Label(frame, text="Blue:", fg="blue", font=('bold')).grid(row=3, column=0, sticky='e', padx=5)
        self.cb_blue = ttk.Combobox(frame, textvariable=self.blue_idx, values=self.options, width=20)
        self.cb_blue.grid(row=3, column=1, pady=5)
        self.cb_blue.current(self.nz - 1)
        
        # Buttons
        btn_frame = tk.Frame(frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        
        tk.Button(btn_frame, text="Create", command=self.on_ok, width=10).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Cancel", command=self.on_cancel, width=10).pack(side=tk.LEFT, padx=5)

    def on_ok(self):
        try:
            # Parse selection to get index. Selection format is "Index: Energy"
            r_str = self.cb_red.get()
            g_str = self.cb_green.get()
            b_str = self.cb_blue.get()
            
            r = int(r_str.split(':')[0])
            g = int(g_str.split(':')[0])
            b = int(b_str.split(':')[0])
            
            self.result = (r, g, b)
            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Invalid selection: {e}")

    def on_cancel(self):
        self.result = None
        self.destroy()

def ax_rgb_dialog(parent):
    dialog = AxRGBDialog(parent)
    return dialog.result
