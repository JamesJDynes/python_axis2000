import tkinter as tk
from tkinter import ttk, messagebox

class RGBCompositeDialog(tk.Toplevel):
    def __init__(self, parent, all_data, all_labels, callback):
        super().__init__(parent)
        self.title("RGB Composite")
        self.all_data = all_data
        self.all_labels = all_labels
        self.callback = callback
        
        self.red_var = tk.IntVar()
        self.green_var = tk.IntVar()
        self.blue_var = tk.IntVar()
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        tk.Label(main_frame, text="Select buffers for RGB channels:").grid(row=0, column=0, columnspan=2, pady=5)
        
        # Filter for 2D images
        self.valid_buffers = []
        buf_options = []
        for i in range(1, 10):
            data = self.all_data[i]
            if data and isinstance(data, dict) and data.get('t') == '2d':
                self.valid_buffers.append(i)
                buf_options.append(f"{i}: {self.all_labels[i]}")
        
        if not self.valid_buffers:
            tk.Label(main_frame, text="No 2D images found in buffers.").grid(row=1, column=0)
            return

        # Red
        tk.Label(main_frame, text="Red:", fg="red", font=("Arial", 10, "bold")).grid(row=1, column=0, sticky='w')
        self.red_menu = ttk.OptionMenu(main_frame, self.red_var, self.valid_buffers[0], *self.valid_buffers)
        self.red_menu.grid(row=1, column=1, sticky='ew', padx=5, pady=2)
        
        # Green
        tk.Label(main_frame, text="Green:", fg="green", font=("Arial", 10, "bold")).grid(row=2, column=0, sticky='w')
        self.green_menu = ttk.OptionMenu(main_frame, self.green_var, self.valid_buffers[0], *self.valid_buffers)
        self.green_menu.grid(row=2, column=1, sticky='ew', padx=5, pady=2)
        
        # Blue
        tk.Label(main_frame, text="Blue:", fg="blue", font=("Arial", 10, "bold")).grid(row=3, column=0, sticky='w')
        self.blue_menu = ttk.OptionMenu(main_frame, self.blue_var, self.valid_buffers[0], *self.valid_buffers)
        self.blue_menu.grid(row=3, column=1, sticky='ew', padx=5, pady=2)
        
        # Buttons
        btn_frame = tk.Frame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        tk.Button(btn_frame, text="Create Composite", command=self.on_create).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack(side=tk.RIGHT)

    def on_create(self):
        r = self.red_var.get()
        g = self.green_var.get()
        b = self.blue_var.get()
        
        if not (r and g and b):
            messagebox.showerror("Error", "Please select all three channels.")
            return
            
        self.callback(r, g, b)
