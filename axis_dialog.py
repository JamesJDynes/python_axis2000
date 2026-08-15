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
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class AxisDialog(tk.Frame):
    """
    This class creates the main widget for the aXis2000 application.
    """
    def __init__(self, master, app_callbacks, option_vars, **kwargs):
        super().__init__(master, **kwargs)
        
        self.master = master
        self.callbacks = app_callbacks
        self.option_vars = option_vars
        axis_ver = '1 May 2026 Python'
        self.master.title(f'aXis2000 Version: {axis_ver}')

        self.create_top_buttons()
        self.create_main_layout()

    def create_top_buttons(self):
        """Creates a single compact button bar at the top."""
        bar = tk.Frame(self)
        bar.pack(fill=tk.X, padx=5, pady=1)

        tk.Button(bar, text="Exit", command=self.callbacks.get('exit')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Quit", command=self.callbacks.get('quit')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Nexus", command=self.callbacks.get('nexus_viewer')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Help", command=self.callbacks.get('help')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="?", width=3, font=("Arial", 9, "bold"), command=self.callbacks.get('show_license')).pack(side=tk.LEFT, padx=1)
        
        ttk.Separator(bar, orient=tk.VERTICAL).pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        tk.Button(bar, text="Reset Colors", command=self.callbacks.get('reset_colors')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Copy Buffer", command=self.callbacks.get('copy_buffer_start')).pack(side=tk.LEFT, padx=1)
        tk.Button(bar, text="Clear Buffer", command=self.callbacks.get('clear_buffer')).pack(side=tk.LEFT, padx=1)

    def create_main_layout(self):
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        # --- Column 1: YZ Profile and Info ---
        col1 = tk.Frame(main_frame)
        col1.pack(side=tk.LEFT, fill=tk.Y, padx=2)
        
        self.fig_yz = plt.Figure(figsize=(1.2, 2.8))
        self.fig_yz.subplots_adjust(left=0.15, right=0.98, top=0.98, bottom=0.08)
        self.ax_yz = self.fig_yz.add_subplot(111)
        self.canvas_yz = FigureCanvasTkAgg(self.fig_yz, master=col1)
        self.canvas_yz.get_tk_widget().pack(fill=tk.Y, expand=True)
        
        info_frame = tk.Frame(col1, pady=2)
        info_frame.pack(fill=tk.X, pady=(5, 0))
        
        # Cursor Info
        cursor_info_frame = tk.LabelFrame(info_frame, text="Cursor")
        cursor_info_frame.grid(row=0, column=0, padx=5)
        
        tk.Label(cursor_info_frame, text="X:").grid(row=0, column=0, sticky='w')
        self.cursor_x = tk.Label(cursor_info_frame, text=" ", width=10)
        self.cursor_x.grid(row=0, column=1, sticky='w')
        
        tk.Label(cursor_info_frame, text="Y:").grid(row=1, column=0, sticky='w')
        self.cursor_y = tk.Label(cursor_info_frame, text=" ", width=10)
        self.cursor_y.grid(row=1, column=1, sticky='w')

        tk.Label(cursor_info_frame, text="Z:").grid(row=2, column=0, sticky='w')
        self.cursor_z = tk.Label(cursor_info_frame, text=" ", width=10)
        self.cursor_z.grid(row=2, column=1, sticky='w')
        
        # Difference Info
        diff_info_frame = tk.LabelFrame(info_frame, text="Difference")
        diff_info_frame.grid(row=1, column=0, padx=5, pady=5)
        
        tk.Label(diff_info_frame, text="dX:").grid(row=0, column=0, sticky='w')
        self.diff_x = tk.Label(diff_info_frame, text=" ", width=10)
        self.diff_x.grid(row=0, column=1, sticky='w')
        
        tk.Label(diff_info_frame, text="dY:").grid(row=1, column=0, sticky='w')
        self.diff_y = tk.Label(diff_info_frame, text=" ", width=10)
        self.diff_y.grid(row=1, column=1, sticky='w')
        
        tk.Label(diff_info_frame, text="dZ:").grid(row=2, column=0, sticky='w')
        self.diff_z = tk.Label(diff_info_frame, text=" ", width=10)
        self.diff_z.grid(row=2, column=1, sticky='w')

        # --- Column 2: Main Image and Colorbar ---
        col2 = tk.Frame(main_frame)
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Plot Frame (Top container for Image + Colorbar)
        plot_frame = tk.Frame(col2)
        plot_frame.pack(fill=tk.BOTH, expand=True)
        
        # Image Area Frame (Holds main canvas + X-profile directly underneath, excluding Colorbar)
        image_area_frame = tk.Frame(plot_frame)
        image_area_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        self.fig_main = plt.Figure(figsize=(3.6, 2.8))
        self.fig_main.subplots_adjust(left=0.08, right=0.98, top=0.98, bottom=0.08)
        self.ax_main = self.fig_main.add_subplot(111)
        self.canvas_main = FigureCanvasTkAgg(self.fig_main, master=image_area_frame)
        self.canvas_main.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)

        # X-Profile Plot (Directly under main plot x-axis, inside image_area_frame)
        self.fig_xz = plt.Figure(figsize=(3.6, 1.2))
        self.fig_xz.subplots_adjust(left=0.08, right=0.98, top=0.95, bottom=0.05)
        self.ax_xz = self.fig_xz.add_subplot(111)
        self.canvas_xz = FigureCanvasTkAgg(self.fig_xz, master=image_area_frame)
        self.canvas_xz.get_tk_widget().pack(side=tk.BOTTOM, fill=tk.X, pady=(0, 2))

        # Colorbar Frame (Right of Image Area)
        cbar_frame = tk.Frame(plot_frame, width=70)
        cbar_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=3)
        
        # 1. Fixed TOP items (Max Label & Entry Box)
        tk.Label(cbar_frame, text="Max", font=("Arial", 8, "bold")).pack(side=tk.TOP, anchor='c')
        self.ent_cmax_v = tk.Entry(cbar_frame, width=10, font=("Arial", 9), justify='center')
        self.ent_cmax_v.pack(side=tk.TOP, pady=(0, 2))
        self.ent_cmax_v.bind('<Return>', lambda e: self.callbacks.get('apply_color_scale')())

        # 2. Fixed BOTTOM items (Reset Button, Min Label & Min Entry Box)
        self.btn_reset_scale = tk.Button(cbar_frame, text="Reset", font=("Arial", 8, "bold"), command=lambda: self.callbacks.get('reset_color_scale')())
        self.btn_reset_scale.pack(side=tk.BOTTOM, pady=(2, 2))

        tk.Label(cbar_frame, text="Min", font=("Arial", 8, "bold")).pack(side=tk.BOTTOM, anchor='c')

        self.ent_cmin_v = tk.Entry(cbar_frame, width=10, font=("Arial", 9), justify='center')
        self.ent_cmin_v.pack(side=tk.BOTTOM, pady=(2, 0))
        self.ent_cmin_v.bind('<Return>', lambda e: self.callbacks.get('apply_color_scale')())

        # 3. Middle expanding item (Gradient Bar Canvas) PACKED LAST
        self.canvas_cbar = tk.Canvas(cbar_frame, width=18, bg='white', bd=1, relief=tk.SUNKEN)
        self.canvas_cbar.pack(side=tk.TOP, fill=tk.BOTH, expand=True, pady=4)
        self.canvas_cbar.bind('<Configure>', self._redraw_gradient)

        # --- Stack Controls ---
        self.stack_frame = tk.Frame(col2)
        self.stack_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(self.stack_frame, text="Stack Index:").pack(side=tk.LEFT)
        self.stack_slider = tk.Scale(self.stack_frame, from_=0, to=100, orient=tk.HORIZONTAL, showvalue=0)
        self.stack_slider.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        self.stack_label = tk.Label(self.stack_frame, text=" ", width=15)
        self.stack_label.pack(side=tk.LEFT)
        
        self.stack_slider.config(state='disabled')
        
        # --- Zoom Controls ---
        zoom_frame = tk.Frame(col2)
        zoom_frame.pack(fill=tk.X, pady=2)
        
        tk.Label(zoom_frame, text="X:").pack(side=tk.LEFT)
        self.ent_xmin = tk.Entry(zoom_frame, width=11)
        self.ent_xmin.pack(side=tk.LEFT, padx=2)
        self.ent_xmin.bind('<Return>', lambda e: self.callbacks.get('apply_gui_zoom')())
        
        tk.Label(zoom_frame, text="-").pack(side=tk.LEFT)
        self.ent_xmax = tk.Entry(zoom_frame, width=11)
        self.ent_xmax.pack(side=tk.LEFT, padx=2)
        self.ent_xmax.bind('<Return>', lambda e: self.callbacks.get('apply_gui_zoom')())
        
        tk.Label(zoom_frame, text="Y:").pack(side=tk.LEFT, padx=(10, 0))
        self.ent_ymin = tk.Entry(zoom_frame, width=11)
        self.ent_ymin.pack(side=tk.LEFT, padx=2)
        self.ent_ymin.bind('<Return>', lambda e: self.callbacks.get('apply_gui_zoom')())
        
        tk.Label(zoom_frame, text="-").pack(side=tk.LEFT)
        self.ent_ymax = tk.Entry(zoom_frame, width=11)
        self.ent_ymax.pack(side=tk.LEFT, padx=2)
        self.ent_ymax.bind('<Return>', lambda e: self.callbacks.get('apply_gui_zoom')())
        
        self.btn_zoom_apply = tk.Button(zoom_frame, text="Apply", command=self.callbacks.get('apply_gui_zoom'))
        self.btn_zoom_apply.pack(side=tk.LEFT, padx=5)

        options_frame = tk.Frame(col2)
        options_frame.pack(fill=tk.X, pady=5)
        
        self.axes_check = tk.Checkbutton(
            options_frame, 
            text="Axes", 
            variable=self.option_vars['Axes'],
            command=self.callbacks.get('on_option_change')
        )
        self.axes_check.pack(side=tk.LEFT, padx=5)
        
        self.symbols_check = tk.Checkbutton(
            options_frame, 
            text="Symbols", 
            variable=self.option_vars['Symbols'],
            command=self.callbacks.get('on_option_change')
        )
        self.symbols_check.pack(side=tk.LEFT, padx=5)

        self.scalebar_check = tk.Checkbutton(
            options_frame, 
            text="Scale Bar", 
            variable=self.option_vars['ScaleBar'],
            command=self.callbacks.get('on_option_change')
        )
        self.scalebar_check.pack(side=tk.LEFT, padx=5)
        
        self.equal_check = tk.Checkbutton(
            options_frame, 
            text="Equal", 
            variable=self.option_vars['Equal'],
            command=self.callbacks.get('on_option_change')
        )
        self.equal_check.pack(side=tk.LEFT, padx=5)

        # --- Column 4: Thumbnails and Log ---
        col4 = tk.Frame(main_frame)
        col4.pack(side=tk.LEFT, fill=tk.Y, padx=5)
        
        thumb_frame = tk.Frame(col4)
        thumb_frame.pack()
        
        self.thumb_figs = []
        self.thumb_axes = []
        self.thumb_canvases = []
        
        for i in range(9):
            fig = plt.Figure(figsize=(1.1, 1.1), dpi=100) # Increased size further from 0.8 to 1.1
            ax = fig.add_subplot(111)
            ax.axis('off')
            
            canvas = FigureCanvasTkAgg(fig, master=thumb_frame)
            canvas.get_tk_widget().grid(row=i//3, column=i%3, padx=1, pady=1)
            
            canvas.mpl_connect('button_press_event', lambda event, idx=i+1: self.callbacks['on_thumb_click'](idx))
            
            self.thumb_figs.append(fig)
            self.thumb_axes.append(ax)
            self.thumb_canvases.append(canvas)
            
        self.uprompt = tk.Text(col4, height=5, wrap=tk.WORD) # Adjusted from 8 to 5 to make room for full buffer list
        self.uprompt.pack(pady=2, fill=tk.X)
        
        buffer_frame = tk.Frame(col4)
        buffer_frame.pack(fill=tk.BOTH, expand=True)
        tk.Label(buffer_frame, text="Buffers").pack()
        
        self.buffer_list = tk.Listbox(buffer_frame, height=10) # Set back to 10 to see all labels (0-9) without slider
        self.buffer_list.pack(fill=tk.BOTH, expand=True)
        self.buffer_list.bind('<<ListboxSelect>>', self.callbacks.get('on_buffer_select'))

    def _redraw_gradient(self, event):
        """Redraws the gradient to fill the canvas."""
        canvas = event.widget
        width = event.width
        height = event.height
        canvas.delete("all")
        
        # Draw gradient lines
        for i in range(height):
            val = int(255 * (height - i) / height)
            color = f'#{val:02x}{val:02x}{val:02x}'
            canvas.create_line(0, i, width, i, fill=color)

if __name__ == "__main__":
    # Dummy callbacks and variables for testing
    callbacks = { 
        'on_option_change': lambda: print("Option changed"),
        'on_buffer_select': lambda e: print("Buffer selected"),
        'on_thumb_click': lambda idx: print(f"Thumbnail {idx} clicked"),
        'exit': lambda: print("Exit"),
        'quit': lambda: print("Quit"),
        'help': lambda: print("Help"),
        'show_license': lambda: print("Show License"),
        'reset_colors': lambda: print("Reset Colors"),
        'copy_buffer_start': lambda: print("Copy Buffer"),
        'clear_buffer': lambda: print("Clear Buffer"),
        'apply_gui_zoom': lambda: print("Apply Zoom"),
        'apply_color_scale': lambda: print("Apply Color Scale")
    }
    option_vars = {
        'Axes': tk.BooleanVar(value=True),
        'Symbols': tk.BooleanVar(value=False),
        'ScaleBar': tk.BooleanVar(value=True),
        'ColorBar': tk.BooleanVar(value=False)
    }
    root = tk.Tk()
    dialog = AxisDialog(root, app_callbacks=callbacks, option_vars=option_vars)
    dialog.pack(fill="both", expand=True)
    root.mainloop()
