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
from tkinter import ttk, messagebox, filedialog, simpledialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.widgets import PolygonSelector, RectangleSelector
from matplotlib.path import Path
from mpl_toolkits.axes_grid1.anchored_artists import AnchoredSizeBar
from ncb_save import ncb_save
from spc_save import spc_save
from spc_load import spc_load
from axb_load import axb_load
from plotbuf import PlotBuf
from axb_save import axb_save
from axis_log import log
import os
import re
from scipy.ndimage import zoom
from pca_ca_gui import PCACADialog

# Placeholder for shared state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

class EnergyCalDialog(tk.Toplevel):
    """
    Dedicated modal dialog for 1-point peak shift energy calibration.
    Asks for both Initial (Measured) and True (Calibrated) energy values in a single window
    that stays guaranteed on top of StackProcessDialog.
    """
    def __init__(self, parent, default_init, z_min, z_max):
        super().__init__(parent)
        self.title("Energy Calibration (Peak Shift)")
        self.result = None
        
        self.transient(parent)
        self.grab_set()
        
        tk.Label(self, text=f"Current Stack Energy Range: {z_min:.2f} to {z_max:.2f} eV", font=("Arial", 9, "bold"), fg="#1565c0").pack(padx=15, pady=(12, 6))
        
        f = tk.Frame(self)
        f.pack(padx=15, pady=8)
        
        tk.Label(f, text="Initial / Measured Energy (eV):", anchor='e').grid(row=0, column=0, sticky='w', pady=4)
        self.ent_init = tk.Entry(f, width=14)
        self.ent_init.grid(row=0, column=1, padx=6, pady=4)
        self.ent_init.insert(0, f"{default_init:.2f}")
        
        tk.Label(f, text="True / Calibrated Energy (eV):", anchor='e').grid(row=1, column=0, sticky='w', pady=4)
        self.ent_true = tk.Entry(f, width=14)
        self.ent_true.grid(row=1, column=1, padx=6, pady=4)
        self.ent_true.insert(0, f"{default_init:.2f}")
        self.ent_true.focus_set()
        self.ent_true.select_range(0, tk.END)
        
        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=(8, 12))
        
        from ax_help import open_help
        tk.Button(btn_frame, text="Apply Calibration", command=self.on_ok, bg="#e1f5fe", font=("Arial", 9, "bold"), width=16).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="Cancel", command=self.destroy, width=8).pack(side=tk.LEFT, padx=3)
        tk.Button(btn_frame, text="? Help", command=lambda: open_help("stack_processing.md", "energy-calibration"), width=8).pack(side=tk.LEFT, padx=3)
        
        self.bind("<Return>", lambda e: self.on_ok())
        self.bind("<Escape>", lambda e: self.destroy())
        
        try:
            self.geometry("+%d+%d" % (parent.winfo_rootx() + 80, parent.winfo_rooty() + 80))
        except Exception:
            pass
            
        self.wait_window(self)

    def on_ok(self):
        try:
            init_val = float(self.ent_init.get())
            true_val = float(self.ent_true.get())
            self.result = (init_val, true_val)
            self.destroy()
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input for energy values.", parent=self)

class StackProcessDialog(tk.Toplevel):
    def __init__(self, parent, stack_data):
        super().__init__(parent)
        self.title("Stack Process")
        self.geometry("1100x850")
        self.minsize(950, 700)
        self.stack_data = stack_data
        self.current_idx = 0
        
        # Data storage
        self.spectrum_I = None
        self.spectrum_I0 = None
        self.current_result = None
        self.is_od_stack = False
        self.current_mask = None # Store loaded mask for overlay
        
        # Extract dimensions
        self.d = stack_data['d'] # (nx, ny, nz)
        self.nx, self.ny, self.nz = self.d.shape
        # Use a property or method to access z to ensure we get updates
        self._z_axis_local = stack_data.get('z', np.arange(self.nz))
        
        self.auto_contrast = tk.BooleanVar(value=True) # Robust percentile scaling
        
        self.roi_mode = False
        self.zoom_mode = False
        self.poly_selector = None
        self.rect_selector = None
        self.zoom_limits = None
        
        # Selection Mode: 'I' or 'I0'
        self.selection_target = tk.StringVar(value='I')
        self.is_playing = False
        self.play_ms = 150 # Default 150ms per frame
        
        self.create_widgets()
        self.reset_export_ranges() # Initialize entries with full stack range
        self.update_display()
        
        # Connect events
        self.canvas_img.mpl_connect('button_press_event', self.on_click)

    @property
    def z_axis(self):
        # Always fetch from stack_data if available, in case it was updated externally
        return self.stack_data.get('z', self._z_axis_local)

    @z_axis.setter
    def z_axis(self, value):
        self._z_axis_local = value
        self.stack_data['z'] = value


    def add_constant(self):
        val = simpledialog.askfloat("Add Constant", "Enter value to add to stack:", parent=self)
        if val is not None:
            self.d += val
            self.stack_data['d'] = self.d
            self.apply_math_to_spectra('add', val)
            self.update_display()
            log(f"Added {val} to stack.")

    def subtract_constant(self):
        val = simpledialog.askfloat("Subtract Constant", "Enter value to subtract from stack:", parent=self)
        if val is not None:
            self.d -= val
            self.stack_data['d'] = self.d
            self.apply_math_to_spectra('sub', val)
            self.update_display()
            log(f"Subtracted {val} from stack.")

    def multiply_constant(self):
        val = simpledialog.askfloat("Multiply by Constant", "Enter value to multiply stack by:", parent=self)
        if val is not None:
            self.d *= val
            self.stack_data['d'] = self.d
            self.apply_math_to_spectra('mul', val)
            self.update_display()
            log(f"Multiplied stack by {val}.")

    def divide_constant(self):
        val = simpledialog.askfloat("Divide by Constant", "Enter value to divide stack by:", parent=self)
        if val is not None:
            if val == 0:
                messagebox.showerror("Error", "Division by zero!", parent=self)
                return
            self.d /= val
            self.stack_data['d'] = self.d
            self.apply_math_to_spectra('div', val)
            self.update_display()
            log(f"Divided stack by {val}.")

    def apply_spectrum_op(self, op):
        """Load a spectrum from file, weight it, and apply it to the stack Z-axis."""
        filename = filedialog.askopenfilename(
            title=f"{op.capitalize()} Spectrum file",
            initialdir=os.path.dirname(self.stack_data.get('path', os.getcwd())),
            filetypes=[("AXIS Spectrum", "*.txt"), ("All files", "*.*")]
        )
        if not filename: return
        
        # Load spectrum
        spc = spc_load(filename=filename)
        if not spc or spc.get('t') != '1d':
            messagebox.showerror("Error", "Selected file is not a valid 1D spectrum.")
            return
            
        weight = simpledialog.askfloat("Weight", "Enter 'weight by' value:", initialvalue=1.0)
        if weight is None: return
        
        # Prepare weighted spectrum 
        x_spc = spc['x']
        y_spc = spc['d'] * weight
        
        # Interpolate onto stack's energy axis
        z_stack = self.z_axis
        y_interp = np.interp(z_stack, x_spc, y_spc)
        
        # Broadcast to stack (nx, ny, nz) -> (1, 1, nz)
        y_broadcast = y_interp.reshape((1, 1, -1))
        
        # Apply to data
        if op == 'add':
            self.d += y_broadcast
        elif op == 'sub':
            self.d -= y_broadcast
        elif op == 'mul':
            self.d *= y_broadcast
        elif op == 'div':
            if np.any(y_interp == 0):
                messagebox.showwarning("Warning", "Interpolated spectrum contains zeros. Division may cause NaNs.")
            with np.errstate(divide='ignore', invalid='ignore'):
                self.d /= y_broadcast
            self.d = np.nan_to_num(self.d) # Clean up potential NaNs/Infs
            
        self.stack_data['d'] = self.d
        
        # Update current spectra display objects
        if self.spectrum_I is not None:
            if op == 'add': self.spectrum_I['data'] += y_interp
            elif op == 'sub': self.spectrum_I['data'] -= y_interp
            elif op == 'mul': self.spectrum_I['data'] *= y_interp
            elif op == 'div': 
                with np.errstate(divide='ignore', invalid='ignore'):
                    self.spectrum_I['data'] /= y_interp
                self.spectrum_I['data'] = np.nan_to_num(self.spectrum_I['data'])
                
        # Sync I0 if it was extracted from the stack
        if self.spectrum_I0 is not None and self.spectrum_I0.get('source') == 'stack':
            # We apply the SAME operation to I0 as it resides in the same space
             if op == 'add': self.spectrum_I0['data'] += y_interp
             elif op == 'sub': self.spectrum_I0['data'] -= y_interp
             elif op == 'mul': self.spectrum_I0['data'] *= y_interp
             elif op == 'div':
                with np.errstate(divide='ignore', invalid='ignore'):
                    self.spectrum_I0['data'] /= y_interp
                self.spectrum_I0['data'] = np.nan_to_num(self.spectrum_I0['data'])

        self.update_display()
        log(f"Applied Spectrum {op} with weight {weight}")

    def apply_image_op(self, op):
        """Load an image from file, weight it, and apply it to every slice of the stack."""
        filename = filedialog.askopenfilename(
            title=f"{op.capitalize()} Image file",
            initialdir=os.path.dirname(self.stack_data.get('path', os.getcwd())),
            filetypes=[("AXIS Image", "*.axb"), ("All files", "*.*")]
        )
        if not filename: return
        
        # Load image
        from axb_load import axb_load
        img = axb_load(filename=filename)
        if not img or img.get('t') != '2d':
            messagebox.showerror("Error", "Selected file is not a valid 2D image.")
            return
            
        weight = simpledialog.askfloat("Weight", "Enter 'weight by' value:", initialvalue=1.0)
        if weight is None: return
        
        # Prepare weighted image
        y_img = img['d'] * weight
        
        if y_img.shape != (self.nx, self.ny):
            messagebox.showerror("Error", f"Image dimensions {y_img.shape} do not match stack {self.nx}x{self.ny}.")
            return
            
        # Determine the math value to apply to the extracted spectrum plot
        # We use the average of the selection in the processed image
        selection_val = 0.0
        if hasattr(self, 'current_selection') and self.current_selection:
            sel = self.current_selection
            try:
                if sel['type'] == 'pixel':
                    ix, iy = sel['coords']
                    selection_val = y_img[ix, iy]
                elif sel['type'] == 'roi':
                    x1, x2, y1, y2 = sel['coords']
                    selection_val = np.mean(y_img[x1:x2+1, y1:y2+1])
                elif sel['type'] == 'mask' and 'data' in sel:
                    selection_val = np.mean(y_img[sel['data']])
            except Exception as e:
                log(f"Warning: Could not calculate selection average for spectrum update: {e}")
        
        # Broadcast to stack (nx, ny, 1)
        y_broadcast = y_img.reshape((self.nx, self.ny, 1))
        
        # Apply to stack data
        if op == 'add':
            self.d += y_broadcast
        elif op == 'sub':
            self.d -= y_broadcast
        elif op == 'mul':
            self.d *= y_broadcast
        elif op == 'div':
            if np.any(y_img == 0):
                messagebox.showwarning("Warning", "Image contains zeros. Division may cause NaNs.")
            with np.errstate(divide='ignore', invalid='ignore'):
                self.d /= y_broadcast
            self.d = np.nan_to_num(self.d)
            
        self.stack_data['d'] = self.d
        
        self.re_extract_active_spectra()
        self.update_display()
        log(f"Applied Image {op} with weight {weight}")

    def apply_math_to_spectra(self, op, val):
        """Apply the same mathematical operation to currently displayed spectra."""
        if self.spectrum_I is not None:
            if op == 'add': self.spectrum_I['data'] += val
            elif op == 'sub': self.spectrum_I['data'] -= val
            elif op == 'mul': self.spectrum_I['data'] *= val
            elif op == 'div' and val != 0: self.spectrum_I['data'] /= val
            
        if self.spectrum_I0 is not None and self.spectrum_I0.get('source') == 'stack':
            if op == 'add': self.spectrum_I0['data'] += val
            elif op == 'sub': self.spectrum_I0['data'] -= val
            elif op == 'mul': self.spectrum_I0['data'] *= val
            elif op == 'div' and val != 0: self.spectrum_I0['data'] /= val

    def get_spectrum_from_info(self, info):
        """Re-extracts a spectrum from the stack based on stored selection info."""
        if not info: return None
        try:
            if info['type'] == 'pixel':
                x, y = info['coords']
                return self.d[x, y, :]
            elif info['type'] == 'roi':
                verts = info['coords']
                idx_verts = [self.get_indices(vx, vy) for vx, vy in verts]
                path = Path(idx_verts)
                gx, gy = np.meshgrid(np.arange(self.nx), np.arange(self.ny), indexing='ij')
                points = np.vstack((gx.flatten(), gy.flatten())).T
                mask = path.contains_points(points).reshape((self.nx, self.ny))
                if not np.any(mask): return None
                return np.mean(self.d[mask, :], axis=0)
            elif info['type'] == 'mask':
                mask = info['data']
                return np.mean(self.d[mask, :], axis=0)
        except:
            return None
        return None

    def re_extract_active_spectra(self):
        """Triggers a full re-extraction of currently plotted spectra to sync with modified stack data."""
        if self.spectrum_I and hasattr(self, 'selection_I_info'):
            new_data = self.get_spectrum_from_info(self.selection_I_info)
            if new_data is not None:
                self.spectrum_I['data'] = new_data.copy()
        
        if self.spectrum_I0 and self.spectrum_I0.get('source') == 'stack' and hasattr(self, 'selection_I0_info'):
            new_data = self.get_spectrum_from_info(self.selection_I0_info)
            if new_data is not None:
                self.spectrum_I0['data'] = new_data.copy()

    def create_widgets(self):
        # Main layout: Top (Image + Controls), Bottom (Spectrum)
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # --- Top Frame ---
        top_frame = tk.Frame(main_frame)
        top_frame.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # --- Top Left: Image Display ---
        img_frame = tk.Frame(top_frame)
        img_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Display File Name and Folder
        full_path = self.stack_data.get('path', '')
        if full_path:
            dir_name = os.path.dirname(full_path)
            base_name = os.path.basename(full_path)
            header_text = f"Folder: {dir_name}\nFile: {base_name}"
        else:
            header_text = self.stack_data.get('dl', 'Unknown data')
            
        self.lbl_file_img = tk.Label(img_frame, text=header_text, font=("Arial", 8), fg="#333333", justify=tk.CENTER)
        self.lbl_file_img.pack(side=tk.TOP, pady=0, anchor='center')
        
        # Reduced figure height for vertical compaction
        self.fig_img = plt.Figure(figsize=(5, 1.8))
        self.ax_img = self.fig_img.add_subplot(111)
        self.canvas_img = FigureCanvasTkAgg(self.fig_img, master=img_frame)
        self.canvas_img.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # --- Top Right: Controls ---
        ctrl_frame = tk.Frame(top_frame, width=200)
        ctrl_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=2)
        
        # Info
        self.lbl_info = tk.Label(ctrl_frame, text=f"Stack: {self.nx}x{self.ny}x{self.nz}", font=("Arial", 8))
        self.lbl_info.pack(pady=0)
        self.lbl_energy = tk.Label(ctrl_frame, text="Energy: ---", font=("Arial", 8))
        self.lbl_energy.pack(pady=0)
        
        # Slider + Play Button
        tk.Label(ctrl_frame, text="Image Index:", font=("Arial", 8)).pack(pady=0)
        
        play_frame = tk.Frame(ctrl_frame)
        play_frame.pack(fill=tk.X, pady=0)
        
        self.slider = tk.Scale(play_frame, from_=0, to=self.nz-1, orient=tk.HORIZONTAL, command=self.on_slider)
        self.slider.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        self.btn_play = tk.Button(play_frame, text="▶", command=self.toggle_playback, width=3, font=("Arial", 10))
        self.btn_play.pack(side=tk.RIGHT, padx=5)
        
        # Stack Editing (Combined)
        row1 = tk.Frame(ctrl_frame)
        row1.pack(fill=tk.X, pady=1)
        tk.Button(row1, text="Remove", command=self.remove_current_image, bg="#ffcccc", width=8, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, text="Reshape", command=self.reshape_stack, width=8, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        tk.Button(row1, text="Swap XY", command=self.swap_nx_ny, width=8, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        
        row1b = tk.Frame(ctrl_frame)
        row1b.pack(fill=tk.X, pady=1)
        tk.Button(row1b, text="Flip V", command=self.flip_v, width=8, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        tk.Button(row1b, text="Flip H", command=self.flip_h, width=8, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        tk.Button(row1b, text="Energy Cal", command=self.calibrate_energy, width=10, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        # Process section
        tk.Label(ctrl_frame, text="Process Data:", font=("Arial", 8, "bold")).pack(pady=(2, 0))
        process_btn = tk.Menubutton(ctrl_frame, text="Operations ▼", relief=tk.RAISED, bg="#e1f5fe", font=("Arial", 8, "bold"))
        process_btn.pack(fill=tk.X, pady=(1, 2))
        
        process_submenu = tk.Menu(process_btn, tearoff=0)
        process_btn["menu"] = process_submenu
        
        # Energy Axis Operations
        process_submenu.add_command(label="Peak Shift Energy Cal (1-Point)", command=self.calibrate_energy)
        process_submenu.add_command(label="Set Linear Energy Grid (Start/End)", command=self.set_energy_axis)
        process_submenu.add_command(label="Convert Energy <-> Wavelength (eV <-> nm)", command=self.convert_energy_wavelength)
        
        process_submenu.add_separator()
        
        # Constant Operations
        process_submenu.add_command(label="Add Constant", command=self.add_constant)
        process_submenu.add_command(label="Subtract Constant", command=self.subtract_constant)
        process_submenu.add_command(label="Multiply by Constant", command=self.multiply_constant)
        process_submenu.add_command(label="Divide by Constant", command=self.divide_constant)
        
        process_submenu.add_separator()
        
        # Spectrum Operations
        process_submenu.add_command(label="Add Spectrum (File)", command=lambda: self.apply_spectrum_op('add'))
        process_submenu.add_command(label="Subtract Spectrum (File)", command=lambda: self.apply_spectrum_op('sub'))
        process_submenu.add_command(label="Multiply by Spectrum (File)", command=lambda: self.apply_spectrum_op('mul'))
        process_submenu.add_command(label="Divide by Spectrum (File)", command=lambda: self.apply_spectrum_op('div'))
        
        process_submenu.add_separator()
        
        # Image Operations
        process_submenu.add_command(label="Add Image (File)", command=lambda: self.apply_image_op('add'))
        process_submenu.add_command(label="Subtract Image (File)", command=lambda: self.apply_image_op('sub'))
        process_submenu.add_command(label="Multiply by Image (File)", command=lambda: self.apply_image_op('mul'))
        process_submenu.add_command(label="Divide by Image (File)", command=lambda: self.apply_image_op('div'))
        
        # --- Analysis Tools ---
        tk.Label(ctrl_frame, text="Spectrum Extraction:", font=("Arial", 8, "bold")).pack(pady=(2, 1))
        
        # Selection Target (I vs I0)
        mode_frame = tk.Frame(ctrl_frame)
        mode_frame.pack(fill=tk.X, pady=1)
        tk.Radiobutton(mode_frame, text="I", variable=self.selection_target, value='I', command=self.on_target_change, font=("Arial", 8)).pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="I0", variable=self.selection_target, value='I0', command=self.on_target_change, font=("Arial", 8)).pack(side=tk.LEFT)
        tk.Button(mode_frame, text="Load I0", command=self.load_I0_spectrum, font=("Arial", 8)).pack(side=tk.RIGHT)
        
        # Convert to OD Button
        self.btn_convert_od = tk.Button(ctrl_frame, text="Convert Stack to OD", command=self.convert_stack_to_od, bg="#e6e6fa", font=("Arial", 8))
        self.btn_convert_od.pack(fill=tk.X, pady=2)
        
        # Selection Mode (Toggles)
        row3 = tk.Frame(ctrl_frame)
        row3.pack(fill=tk.X, pady=0)
        self.btn_roi = tk.Button(row3, text="ROI", command=self.toggle_roi, width=6, font=("Arial", 8))
        self.btn_roi.pack(side=tk.LEFT, padx=1)
        self.btn_zoom = tk.Button(row3, text="Zoom", command=self.toggle_zoom, width=6, font=("Arial", 8))
        self.btn_zoom.pack(side=tk.LEFT, padx=1)
        tk.Button(row3, text="Reset", command=self.reset_zoom, width=6, font=("Arial", 8)).pack(side=tk.LEFT, padx=1)
        tk.Button(row3, text="Load Mk", command=self.load_mask_and_extract, width=7, font=("Arial", 7)).pack(side=tk.LEFT, padx=1)
        tk.Button(row3, text="Clr Mk", command=self.clear_mask, width=6, font=("Arial", 7)).pack(side=tk.LEFT, padx=1)

        # PCA Analysis
        tk.Button(ctrl_frame, text="PCA / Cluster Analysis", command=self.open_pca_ca, bg="#ffe4b5", font=("Arial", 8, "bold")).pack(fill=tk.X, pady=0)
        
        self.lbl_roi_help = tk.Label(ctrl_frame, text="(Click image for single pixel)", font=("Arial", 7, "italic"))
        self.lbl_roi_help.pack(pady=0)
        
        # Status Indicators
        status_frame = tk.Frame(ctrl_frame)
        status_frame.pack(fill=tk.X, pady=2)
        
        # Auto-Contrast Checkbox
        tk.Checkbutton(ctrl_frame, text="Robust Auto-Contrast", variable=self.auto_contrast, command=self.update_display, font=("Arial", 8, "bold"), fg="#1b5e20").pack(fill=tk.X, pady=2)
        
        self.lbl_status_I = tk.Label(status_frame, text="I: None", fg="red", width=10, anchor='w')
        self.lbl_status_I.pack(side=tk.LEFT)
        self.lbl_status_I0 = tk.Label(status_frame, text="I0: None", fg="red", width=10, anchor='w')
        self.lbl_status_I0.pack(side=tk.LEFT)
        
        tk.Button(ctrl_frame, text="Clear Selections", command=self.clear_selections).pack(fill=tk.X, pady=2)
        
        range_lblf = tk.LabelFrame(ctrl_frame, text="Export Range", font=("Arial", 8, "bold"), fg="#1565c0")
        range_lblf.pack(fill=tk.X, pady=2)
        
        def add_range_ui(label, attr_min, attr_max):
            row = tk.Frame(range_lblf)
            row.pack(fill=tk.X, pady=0)
            tk.Label(row, text=f"{label}:", font=("Arial", 8), width=2).pack(side=tk.LEFT)
            ent_min = tk.Entry(row, width=8, font=("Arial", 8))
            ent_min.pack(side=tk.LEFT, padx=1)
            tk.Label(row, text=" - ", font=("Arial", 8)).pack(side=tk.LEFT)
            ent_max = tk.Entry(row, width=8, font=("Arial", 8))
            ent_max.pack(side=tk.LEFT, padx=1)
            setattr(self, attr_min, ent_min)
            setattr(self, attr_max, ent_max)

        add_range_ui("E", "ent_e_min", "ent_e_max")
        add_range_ui("X", "ent_x_min", "ent_x_max")
        add_range_ui("Y", "ent_y_min", "ent_y_max")
        
        # Bind Return to update_display for all range entries
        for ent in [self.ent_e_min, self.ent_e_max, self.ent_x_min, self.ent_x_max, self.ent_y_min, self.ent_y_max]:
            ent.bind("<Return>", lambda e: self.update_display())
        
        from ax_help import open_help
        tk.Button(range_lblf, text="Reset Ranges", command=self.reset_export_ranges, font=("Arial", 7)).pack(fill=tk.X, pady=0)
        tk.Button(ctrl_frame, text="Help / Guide (?)", command=lambda: open_help("stack_processing.md"), bg="#e1f5fe", font=("Arial", 8, "bold")).pack(fill=tk.X, pady=(4, 0))

        # Spectrum Actions
        row5 = tk.Frame(ctrl_frame)
        row5.pack(fill=tk.X, pady=1)
        self.btn_send = tk.Button(row5, text="To Buf", command=self.send_current_spectrum, state='disabled', width=7, font=("Arial", 7))
        self.btn_send.pack(side=tk.LEFT, padx=1)
        self.btn_save_txt = tk.Button(row5, text="Save Txt", command=self.save_current_spectrum, state='disabled', width=7, font=("Arial", 7))
        self.btn_save_txt.pack(side=tk.LEFT, padx=1)
        tk.Button(row5, text="Clear", command=self.clear_selections, width=7, font=("Arial", 7)).pack(side=tk.LEFT, padx=1)
        tk.Button(row5, text="NCB", command=self.save_stack, width=7, font=("Arial", 7, "bold"), bg="#AED6F1").pack(side=tk.LEFT, padx=1)
        
        # Files (Row 6)
        row6 = tk.Frame(ctrl_frame)
        row6.pack(fill=tk.X, pady=1)
        tk.Button(row6, text="GIF Movie", command=self.save_movie_gif, bg="#fff9c4", font=("Arial", 7, "bold"), width=15).pack(side=tk.LEFT, padx=1)
        tk.Button(row6, text="Close", command=self.destroy, width=15, font=("Arial", 7)).pack(side=tk.LEFT, padx=1)

        # AXB Export (Row 7)
        row7 = tk.Frame(ctrl_frame)
        row7.pack(fill=tk.X, pady=1)
        self.btn_save_crnt_axb = tk.Button(row7, text="Save Crnt AXB", command=self.save_current_image_axb, width=10, bg="#d1f2eb", font=("Arial", 7))
        self.btn_save_crnt_axb.pack(side=tk.LEFT, padx=1, expand=True, fill=tk.X)
        self.btn_save_avg_axb = tk.Button(row7, text="Save Avg AXB", command=self.save_range_average_image_axb, width=10, bg="#d1f2eb", font=("Arial", 7, "bold"))
        self.btn_save_avg_axb.pack(side=tk.LEFT, padx=1, expand=True, fill=tk.X)
        self.btn_save_all_axb = tk.Button(row7, text="Save All AXB", command=self.save_all_images_axb, width=10, bg="#d1f2eb", font=("Arial", 7))
        self.btn_save_all_axb.pack(side=tk.LEFT, padx=1, expand=True, fill=tk.X)

        spec_frame = tk.Frame(main_frame)
        spec_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True, pady=(2, 5))
        
        self.fig_spec = plt.Figure(figsize=(6, 2.4))
        self.fig_spec.subplots_adjust(bottom=0.25, left=0.10, right=0.96, top=0.80)
        self.ax_spec = self.fig_spec.add_subplot(111)
        self.canvas_spec = FigureCanvasTkAgg(self.fig_spec, master=spec_frame)
        self.canvas_spec.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        toolbar = NavigationToolbar2Tk(self.canvas_spec, spec_frame)
        toolbar.update()

    def on_slider(self, value):
        self.current_idx = int(value)
        self.update_display()

    def update_display(self):
        self.ax_img.clear()
        
        if self.nz == 0:
            self.ax_img.text(0.5, 0.5, "Stack Empty", ha='center', va='center')
            self.canvas_img.draw()
            return

        img = self.d[:, :, self.current_idx]
        
        extent = None
        if 'x' in self.stack_data and 'y' in self.stack_data:
            x = self.stack_data['x']
            y = self.stack_data['y']
            if len(x) > 1 and len(y) > 1:
                extent = [x[0], x[-1], y[0], y[-1]]
        
        if self.auto_contrast.get():
            # Robust scaling: ignore top/bottom 2% of pixels
            # Handles spikes and low-signal frames gracefully
            try:
                vmin, vmax = np.nanpercentile(img, [2, 98])
                if vmin == vmax: # Handle flat images
                    vmin, vmax = None, None
            except:
                vmin, vmax = None, None
        else:
            vmin, vmax = None, None

        vmin_disp = vmin if vmin is not None else np.nanmin(img)
        vmax_disp = vmax if vmax is not None else np.nanmax(img)

        self.ax_img.imshow(img.T, origin='lower', aspect='equal', cmap='gray', extent=extent, vmin=vmin, vmax=vmax)
        
        # Set Axis Labels
        if extent:
            xl = self.stack_data.get('xl', 'X')
            yl = self.stack_data.get('yl', 'Y')
            self.ax_img.set_xlabel(xl, fontsize=8)
            self.ax_img.set_ylabel(yl, fontsize=8)
            
            # Update Info Label with pixel size and intensity scale range
            dx = abs(extent[1] - extent[0]) / self.nx
            dy = abs(extent[3] - extent[2]) / self.ny
            self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz}\nPixel Size: {dx:.4g} x {dy:.4g}\nScale: {vmin_disp:.4g} to {vmax_disp:.4g}")
        else:
            self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz}\nScale: {vmin_disp:.4g} to {vmax_disp:.4g}")
        
        # Overlay Mask if present
        if self.current_mask is not None:
            # Create RGBA image for mask (White, solid)
            if self.current_mask.shape == (self.nx, self.ny):
                mask_overlay = np.zeros((self.nx, self.ny, 4))
                mask_overlay[self.current_mask, 0] = 1.0 # R
                mask_overlay[self.current_mask, 1] = 1.0 # G
                mask_overlay[self.current_mask, 2] = 1.0 # B
                mask_overlay[self.current_mask, 3] = 1.0 # Alpha (Solid)
                
                # Transpose mask to match image display
                self.ax_img.imshow(np.transpose(mask_overlay, (1, 0, 2)), origin='lower', aspect='equal', extent=extent, interpolation='nearest')
            else:
                print(f"Warning: Mask shape {self.current_mask.shape} does not match image {self.nx}x{self.ny}")
            
        self.ax_img.set_title(f"Image {self.current_idx + 1}/{self.nz}  (Scale: {vmin_disp:.4g} to {vmax_disp:.4g})", fontsize=9)
        
        # Apply View Limits (Export Ranges or Zoom)
        params = self.get_export_params()
        if params:
            # Sync image view with the Export Range entry boxes
            self.ax_img.set_xlim(params['x_min'], params['x_max'])
            self.ax_img.set_ylim(params['y_min'], params['y_max'])
        elif self.zoom_limits:
            # Fallback to mouse-based zoom if entries are cleared/invalid
            self.ax_img.set_xlim(self.zoom_limits[0], self.zoom_limits[1])
            self.ax_img.set_ylim(self.zoom_limits[2], self.zoom_limits[3])
        
        # --- Add Scale Bar ---
        if extent:
            x_range = abs(extent[1] - extent[0])
            xl_str = self.stack_data.get('xl', '')
            
            from axis_com import detect_axis_units
            units = detect_axis_units(xl_str, x_range)

            if x_range > 0:
                if self.zoom_limits:
                    view_range = abs(self.zoom_limits[1] - self.zoom_limits[0])
                else:
                    view_range = x_range
                    
                target_len = view_range * 0.2
                order = 10 ** np.floor(np.log10(target_len))
                norm_len = target_len / order
                if norm_len < 1.5: bar_len = 1 * order
                elif norm_len < 3.5: bar_len = 2 * order
                elif norm_len < 7.5: bar_len = 5 * order
                else: bar_len = 10 * order
                
                scalebar = AnchoredSizeBar(self.ax_img.transData,
                                           bar_len, 
                                           f"{bar_len:.4g} {units}", 
                                           loc='lower right', 
                                           pad=0.5,
                                           borderpad=0.5,
                                           color='black',
                                           frameon=True,
                                           size_vertical=view_range*0.015 if self.zoom_limits else abs(extent[3]-extent[2])*0.015,
                                           fontproperties={'weight': 'bold', 'size': 10})
                
                scalebar.patch.set_facecolor('white')
                scalebar.patch.set_alpha(0.7)
                self.ax_img.add_artist(scalebar)
        # ---------------------

        if self.roi_mode: self.init_poly_selector()
        if self.zoom_mode: self.init_rect_selector()
        
        self.canvas_img.draw()
        self.update_spectrum_plot()
        
        if self.current_idx < len(self.z_axis):
            e = self.z_axis[self.current_idx]
            self.lbl_energy.config(text=f"Energy: {e:.2f} eV")

    def remove_current_image(self):
        if self.nz <= 1:
            messagebox.showwarning("Warning", "Cannot remove the last image.")
            return
            
        idx = self.current_idx
        
        if not messagebox.askyesno("Confirm", f"Remove image {idx+1} (Energy: {self.z_axis[idx]:.2f} eV)?"):
            return
            
        self.d = np.delete(self.d, idx, axis=2)
        self.z_axis = np.delete(self.z_axis, idx)
        
        self.nz -= 1
        self.stack_data['d'] = self.d
        self.stack_data['z'] = self.z_axis
        
        self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz}")
        self.slider.config(to=self.nz-1)
        
        if self.current_idx >= self.nz:
            self.current_idx = self.nz - 1
            self.slider.set(self.current_idx)
        
        self.update_display()
        print(f"Removed image at index {idx}. New stack size: {self.nz}")

    def reshape_stack(self):
        """Allows manual reshaping of the stack data."""
        dim_str = simpledialog.askstring("Reshape", f"Current: {self.nx} {self.ny} {self.nz}\nEnter new dimensions (nx ny nz):")
        if not dim_str: return
        
        try:
            nx, ny, nz = map(int, dim_str.split())
            
            if nx * ny * nz != self.d.size:
                messagebox.showerror("Error", f"Total size mismatch.\nCurrent size: {self.d.size}\nNew size: {nx*ny*nz}")
                return
            
            new_d = self.d.flatten(order='F').reshape((nx, ny, nz), order='F')
            
            self.d = new_d
            self.nx, self.ny, self.nz = nx, ny, nz
            self.stack_data['d'] = self.d
            
            if len(self.z_axis) != nz:
                print("Warning: Z-axis length mismatch. Creating dummy Z-axis.")
                self.z_axis = np.arange(nz)
                self.stack_data['z'] = self.z_axis
            
            self.stack_data['x'] = np.arange(nx)
            self.stack_data['y'] = np.arange(ny)
            
            self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz}")
            self.slider.config(to=self.nz-1)
            self.current_idx = 0
            self.slider.set(0)
            self.update_display()
            print(f"Reshaped stack to {nx}x{ny}x{nz}")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid dimensions.")

    def swap_nx_ny(self):
        """Swaps NX and NY dimensions by re-interpreting the flattened data."""
        if not messagebox.askyesno("Confirm", f"Swap dimensions from {self.nx}x{self.ny} to {self.ny}x{self.nx}?\nThis re-reads the data stream."):
            return
            
        try:
            # Flatten current data
            flat = self.d.flatten(order='F')
            
            # Reshape with swapped dimensions
            new_nx, new_ny = self.ny, self.nx
            new_d = flat.reshape((new_nx, new_ny, self.nz), order='F')
            
            self.d = new_d
            self.nx, self.ny = new_nx, new_ny
            self.stack_data['d'] = self.d
            
            # Update axes
            self.stack_data['x'] = np.arange(self.nx)
            self.stack_data['y'] = np.arange(self.ny)
            
            self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz}")
            self.update_display()
            print(f"Swapped dimensions to {self.nx}x{self.ny}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Swap failed: {e}")

    def flip_v(self):
        """Flips the stack vertically (along Y)."""
        self.d = np.flip(self.d, axis=1) # Y is axis 1
        self.stack_data['d'] = self.d
        self.update_display()
        print("Flipped vertically.")

    def flip_h(self):
        """Flips the stack horizontally (along X)."""
        self.d = np.flip(self.d, axis=0) # X is axis 0
        self.stack_data['d'] = self.d
        self.update_display()
        print("Flipped horizontally.")

    def set_energy_axis(self):
        """Sets the energy axis (Z-axis) linearly."""
        start_str = simpledialog.askstring("Set Energy Axis", "Enter Start Energy (eV):", parent=self)
        if not start_str: return
        end_str = simpledialog.askstring("Set Energy Axis", "Enter End Energy (eV):", parent=self)
        if not end_str: return
        
        try:
            start = float(start_str)
            end = float(end_str)
            
            self.z_axis = np.linspace(start, end, self.nz)
            self.stack_data['z'] = self.z_axis
            self.stack_data['zl'] = "Energy (eV)"
            
            self.reset_export_ranges()
            
            messagebox.showinfo("Success", f"Energy axis set from {start} to {end} eV.", parent=self)
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number.", parent=self)

    def calibrate_energy(self):
        """
        Calibrates the energy axis (Z-axis) by specifying an initial reference energy point
        (e.g., measured peak position) and its true/calibrated energy value.
        Applies a rigid shift (dE = true_energy - initial_energy) to every point in the spectrum
        without stretching or compressing the energy scale.
        """
        if len(self.z_axis) == 0:
            return

        default_init = float(self.z_axis[self.current_idx]) if self.current_idx < len(self.z_axis) else float(self.z_axis[len(self.z_axis)//2])
        
        dlg = EnergyCalDialog(self, default_init, self.z_axis[0], self.z_axis[-1])
        if not dlg.result: return
        
        init_e, true_e = dlg.result
        dE = true_e - init_e
        
        # Apply rigid offset to all points in z_axis (no scaling / no stretching)
        self.z_axis = self.z_axis + dE
        self.stack_data['z'] = self.z_axis
        
        # Sync active extracted spectrum x-axis if present
        if self.current_result and isinstance(self.current_result, dict) and 'x' in self.current_result:
            self.current_result['x'] = self.z_axis
            
        self.reset_export_ranges()
        
        log(f"Energy Calibrated: Shifted stack Z-axis by {dE:+.4f} eV ({init_e:.4f} -> {true_e:.4f} eV). New range: [{self.z_axis[0]:.2f}, {self.z_axis[-1]:.2f}] eV")
        messagebox.showinfo("Energy Calibration", f"Energy axis shifted by {dE:+.4f} eV.\n\nPrevious Point: {init_e:.4f} eV\nNew Point: {true_e:.4f} eV\n\nNew Range: {self.z_axis[0]:.2f} to {self.z_axis[-1]:.2f} eV", parent=self)

    def load_I0_spectrum(self):
        """Loads an I0 spectrum from a text file."""
        filename = filedialog.askopenfilename(
            title="Load I0 Spectrum",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename: return
        
        data = spc_load(filename=filename)
        if not data or data.get('t') != '1d':
            messagebox.showerror("Error", "Could not load valid 1D spectrum.")
            return
            
        x_i0 = data['x']
        y_i0 = data['d']
        
        # Interpolate onto stack energy axis
        # Check if range covers stack range with tolerance
        z_min, z_max = min(self.z_axis), max(self.z_axis)
        x_min, x_max = min(x_i0), max(x_i0)
        tolerance = 0.1
        
        if x_min > z_min + tolerance or x_max < z_max - tolerance:
            if not messagebox.askyesno("Warning", f"I0 energy range ({x_min:.2f}-{x_max:.2f}) does not fully cover stack ({z_min:.2f}-{z_max:.2f}).\nInterpolation may be inaccurate. Continue?"):
                return
        
        y_i0_interp = np.interp(self.z_axis, x_i0, y_i0)
        
        self.spectrum_I0 = {'data': y_i0_interp, 'label': f"File: {os.path.basename(filename)}", 'source': 'file'}
        self.lbl_status_I0.config(text=f"I0: {os.path.basename(filename)}", fg="blue")
        self.update_spectrum_plot()

    def convert_stack_to_od(self):
        """Converts the entire stack to Optical Density using the current I0."""
        if not self.spectrum_I0:
            messagebox.showwarning("Convert to OD", "Please select or load an I0 spectrum first.")
            return
            
        if self.is_od_stack:
            if not messagebox.askyesno("Warning", "Stack appears to be already converted to OD.\nConvert again?"):
                return

        if not messagebox.askyesno("Confirm", "Convert entire stack to Optical Density?\nThis will modify the stack data in memory."):
            return
            
        try:
            I0 = self.spectrum_I0['data']
            
            # Reshape I0 for broadcasting: (1, 1, nz)
            I0_reshaped = I0.reshape(1, 1, self.nz)
            
            # Calculate OD = -ln(I / I0)
            with np.errstate(divide='ignore', invalid='ignore'):
                ratio = self.d / I0_reshaped
                od_stack = -np.log(ratio)
            
            # Handle NaNs and Infs
            od_stack = np.nan_to_num(od_stack, nan=0.0, posinf=0.0, neginf=0.0)
            
            # Update stack data
            self.d = od_stack
            self.stack_data['d'] = self.d
            self.is_od_stack = True
            
            self.lbl_info.config(text=f"Stack: {self.nx}x{self.ny}x{self.nz} (OD)")
            self.update_display()
            
            # Clear I0 selection as it's now applied
            self.spectrum_I0 = None
            self.lbl_status_I0.config(text="I0: Applied", fg="gray")
            self.update_spectrum_plot()
            
            messagebox.showinfo("Success", "Stack converted to Optical Density.")
            
        except Exception as e:
            messagebox.showerror("Error", f"Conversion failed: {e}")

    def on_target_change(self):
        """Called when radio button changes. Resets selector."""
        if self.roi_mode:
            self.init_poly_selector() # Re-init to clear previous polygon visual
            self.canvas_img.draw()

    def toggle_roi(self):
        if self.zoom_mode: self.toggle_zoom() # Disable zoom if enabling ROI
        
        self.roi_mode = not self.roi_mode
        if self.roi_mode:
            self.btn_roi.config(text="ROI Mode: ON", relief=tk.SUNKEN)
            self.lbl_roi_help.config(text="(Click points to define polygon.\nDouble-click to finish.)")
            self.init_poly_selector()
        else:
            self.btn_roi.config(text="ROI Mode: OFF", relief=tk.RAISED)
            self.lbl_roi_help.config(text="(Click image for single pixel)")
            if self.poly_selector:
                self.poly_selector.disconnect_events()
                self.poly_selector = None
        self.canvas_img.draw()

    def toggle_zoom(self):
        if self.roi_mode: self.toggle_roi() # Disable ROI if enabling Zoom
        
        self.zoom_mode = not self.zoom_mode
        if self.zoom_mode:
            self.btn_zoom.config(text="Zoom Mode: ON", relief=tk.SUNKEN)
            self.lbl_roi_help.config(text="(Drag rectangle to zoom)")
            self.init_rect_selector()
        else:
            self.btn_zoom.config(text="Zoom Mode: OFF", relief=tk.RAISED)
            self.lbl_roi_help.config(text="(Click image for single pixel)")
            if self.rect_selector:
                self.rect_selector.set_active(False)
                self.rect_selector = None
        self.canvas_img.draw()

    def reset_zoom(self):
        self.zoom_limits = None
        self.update_display()

    def init_poly_selector(self):
        if self.poly_selector:
            self.poly_selector.disconnect_events()
        
        self.poly_selector = PolygonSelector(self.ax_img, self.on_poly_select,
                                             useblit=True,
                                             props=dict(color='r', alpha=0.5))

    def init_rect_selector(self):
        if self.rect_selector:
            self.rect_selector.set_active(False)
        
        self.rect_selector = RectangleSelector(self.ax_img, self.on_zoom_select,
                                               useblit=True,
                                               button=[1],
                                               minspanx=5, minspany=5,
                                               spancoords='pixels',
                                               interactive=False)

    def on_click(self, event):
        if event.inaxes != self.ax_img: return
        if self.roi_mode or self.zoom_mode: return 
        
        if 0 <= x_idx < self.nx and 0 <= y_idx < self.ny:
            self.selection_I_info = {'type': 'pixel', 'coords': (x_idx, y_idx)}
            if self.selection_target.get() == 'I0':
                self.selection_I0_info = {'type': 'pixel', 'coords': (x_idx, y_idx)}
            
            spectrum = self.d[x_idx, y_idx, :]
            self.process_selection(spectrum, f"Pixel ({x_idx},{y_idx})")

    def on_zoom_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata; x2, y2 = erelease.xdata, erelease.ydata
        self.zoom_limits = [min(x1, x2), max(x1, x2), min(y1, y2), max(y1, y2)]
        self.toggle_zoom() # Turn off zoom mode after selection
        self.update_display()

    def on_poly_select(self, verts):
        if not verts or len(verts) < 3: return
        
        idx_verts = [self.get_indices(x, y) for x, y in verts]
        path = Path(idx_verts)
        x, y = np.meshgrid(np.arange(self.nx), np.arange(self.ny), indexing='ij')
        points = np.vstack((x.flatten(), y.flatten())).T
        mask_flat = path.contains_points(points)
        mask = mask_flat.reshape((self.nx, self.ny))
        
        if not np.any(mask):
            print("No pixels selected in ROI.")
            return
            
        selected_pixels = self.d[mask, :]
        avg_spectrum = np.mean(selected_pixels, axis=0)
        
        # Store for re-extraction
        info = {'type': 'roi', 'coords': verts}
        if self.selection_target.get() == 'I': self.selection_I_info = info
        else: self.selection_I0_info = info
        
        self.process_selection(avg_spectrum, "ROI (Polygon)")

    def get_indices(self, x_phys, y_phys):
        if 'x' in self.stack_data and 'y' in self.stack_data:
            x_axis = self.stack_data['x']
            y_axis = self.stack_data['y']
            x_idx = (np.abs(x_axis - x_phys)).argmin()
            y_idx = (np.abs(y_axis - y_phys)).argmin()
            return x_idx, y_idx
        else:
            return int(x_phys), int(y_phys)

    def process_selection(self, spectrum, label_suffix):
        target = self.selection_target.get()
        
        # Deepcopy the spectrum so ROI mask updates don't mutate previous selections linked by NumPy view references
        spec_copy = spectrum.copy()
        
        if target == 'I':
            self.spectrum_I = {'data': spec_copy, 'label': label_suffix}
            self.lbl_status_I.config(text=f"I: {label_suffix}", fg="green")
        elif target == 'I0':
            self.spectrum_I0 = {'data': spec_copy, 'label': label_suffix, 'source': 'stack'}
            self.lbl_status_I0.config(text=f"I0: {label_suffix}", fg="green")
            
        self.update_spectrum_plot()

    def clear_selections(self):
        self.spectrum_I = None
        self.spectrum_I0 = None
        self.lbl_status_I.config(text="I: None", fg="red")
        self.lbl_status_I0.config(text="I0: None", fg="red")
        self.ax_spec.clear()
        self.canvas_spec.draw()
        self.btn_send.config(state='disabled')
        self.btn_save_txt.config(state='disabled')
        
        # Clear selectors
        if self.roi_mode:
            self.toggle_roi() # Toggle off
            self.toggle_roi() # Toggle on (resets)
        elif self.zoom_mode:
            self.toggle_zoom()
            self.toggle_zoom()
        else:
            # Ensure everything is cleared
            if self.poly_selector: self.poly_selector.disconnect_events(); self.poly_selector = None
            if self.rect_selector: self.rect_selector.set_active(False); self.rect_selector = None
            self.canvas_img.draw()

    def update_spectrum_plot(self):
        self.ax_spec.clear()
        
        # Apply Energy Limits from entry boxes
        params = self.get_export_params()
        if params:
            self.ax_spec.set_xlim(params['e_min'], params['e_max'])
        
        if self.spectrum_I and self.spectrum_I0:
            I = self.spectrum_I['data']
            I0 = self.spectrum_I0['data']
            
            with np.errstate(divide='ignore', invalid='ignore'):
                ratio = I / I0
                od = -np.log(ratio)
            od = np.nan_to_num(od, nan=0.0, posinf=0.0, neginf=0.0)
            
            self.ax_spec.plot(self.z_axis, od, 'k-', label='OD = -ln(I/I0)')
            self.ax_spec.set_ylabel('Optical Density')
            self.ax_spec.set_title(f"OD: {self.spectrum_I['label']} / {self.spectrum_I0['label']}", fontsize=9.5, pad=6)
            
            self.current_result = {
                't': '1d',
                'x': self.z_axis,
                'd': od,
                'xl': self.stack_data.get('zl', 'Energy (eV)'),
                'yl': 'Optical Density',
                'dl': f"OD ({self.spectrum_I['label']} / {self.spectrum_I0['label']})"
            }
            
        elif self.spectrum_I:
            self.ax_spec.plot(self.z_axis, self.spectrum_I['data'], 'b-', label='I (Sample)')
            self.ax_spec.set_ylabel('Intensity')
            self.ax_spec.set_title(f"I: {self.spectrum_I['label']}", fontsize=9.5, pad=6)
            
            self.current_result = {
                't': '1d',
                'x': self.z_axis,
                'd': self.spectrum_I['data'],
                'xl': self.stack_data.get('zl', 'Energy (eV)'),
                'yl': 'Intensity',
                'dl': f"I {self.spectrum_I['label']}"
            }
            
        elif self.spectrum_I0:
            self.ax_spec.plot(self.z_axis, self.spectrum_I0['data'], 'r--', label='I0 (Ref)')
            self.ax_spec.set_ylabel('Intensity')
            self.ax_spec.set_title(f"I0: {self.spectrum_I0['label']}", fontsize=9.5, pad=6)
            
            self.current_result = {
                't': '1d',
                'x': self.z_axis,
                'd': self.spectrum_I0['data'],
                'xl': self.stack_data.get('zl', 'Energy (eV)'),
                'yl': 'Intensity',
                'dl': f"I0 {self.spectrum_I0['label']}"
            }
            
        self.ax_spec.set_xlabel(self.stack_data.get('zl', 'Energy (eV)'))
        self.ax_spec.grid(True)
        self.fig_spec.subplots_adjust(bottom=0.25, left=0.10, right=0.96, top=0.80)
        
        # Only show legend if we actually plotted something with a label
        handles, labels = self.ax_spec.get_legend_handles_labels()
        if labels:
            self.ax_spec.legend()
            
        self.canvas_spec.draw()
        
        if self.current_result:
            self.btn_send.config(state='normal')
            self.btn_save_txt.config(state='normal')

    def send_current_spectrum(self):
        if not self.current_result: return
        
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        next_buf = cur_buf + 1
        if next_buf > 9: next_buf = 1
        
        AXIS_STATE['Data'][next_buf] = self.current_result
        AXIS_STATE['Label'][next_buf] = f" {next_buf}  {self.current_result['dl']}"
        AXIS_STATE['CurBuf'] = next_buf
        
        listbox = AXIS_STATE.get('buffer_list_widget')
        if listbox:
            listbox.delete(0, tk.END)
            for label in AXIS_STATE['Label']:
                listbox.insert(tk.END, label)
        
        PlotBuf(next_buf)
        print(f"Sent spectrum to Buffer {next_buf}")

    def save_current_spectrum(self):
        if not self.current_result: return
        
        params = self.get_export_params()
        if not params: return
        
        e_min, e_max = sorted([params['e_min'], params['e_max']])
        
        # Filter 1D data based on E range
        spc = self.current_result
        mask = (spc['x'] >= e_min) & (spc['x'] <= e_max)
        
        if not np.any(mask):
            messagebox.showwarning("Save Spectrum", "No spectral points in selected Energy range.")
            return

        cropped_spc = {
            't': '1d',
            'x': spc['x'][mask],
            'd': spc['d'][mask],
            'xl': spc.get('xl'),
            'yl': spc.get('yl'),
            'dl': spc.get('dl')
        }
        
        saved_file = spc_save(cropped_spc)
        if saved_file:
            messagebox.showinfo("Saved", f"Cropped spectrum saved to:\n{saved_file}")

    def save_stack(self):
        # Save NCB
        cropped = self._get_cropped_data()
        if not cropped: return
        
        initial_dir = self.stack_data.get('image_dir') or AXIS_STATE.get('DefPath') or os.getcwd()
        
        # Extract scan number (last 3 digits) from data label
        full_name = self.stack_data.get('dl', 'stack')
        name_no_ext = os.path.splitext(full_name)[0]
        base_name = name_no_ext.replace(' ', '_')
        default_name = "stack.ncb"
        match = re.search(r'(\d+)(?=\D*$)', base_name)
        if match:
            digits = match.group(1)
            if len(digits) >= 3:
                scan_num = digits[-3:] # Keep as string to preserve leading zeros
                default_name = f"{scan_num}.ncb"
            else:
                default_name = f"{digits}.ncb"
        
        ncb_file = ncb_save(cropped, initialdir=initial_dir, initialfile=default_name)
        
        if ncb_file:
            # Also save HDR with new energy points AND X/Y axes
            hdr_file = os.path.splitext(ncb_file)[0] + '.hdr'
            try:
                with open(hdr_file, 'w') as f:
                    f.write(f"Type = 'NEXAFS Image Scan'\n")
                    x_str = " ".join([f"{x:.4f}" for x in self.stack_data.get('x', [])])
                    f.write(f"X = {{ Points = {{ {len(self.stack_data.get('x', []))} {x_str} }} }}\n")
                    y_str = " ".join([f"{y:.4f}" for y in self.stack_data.get('y', [])])
                    f.write(f"Y = {{ Points = {{ {len(self.stack_data.get('y', []))} {y_str} }} }}\n")
                    z_str = " ".join([f"{z:.4f}" for z in self.z_axis])
                    f.write(f"StackAxis = {{ Points = {{ {len(self.z_axis)} {z_str} }} }}\n")
                print(f"Saved companion header to {hdr_file}")
                messagebox.showinfo("Saved", f"Stack saved to:\n{ncb_file}\n\nHeader saved to:\n{hdr_file}")
            except Exception as e:
                print(f"Error saving HDR: {e}")

    def save_current_image_axb(self):
        """Saves currently displayed image as AXB (binary), respecting X/Y export ranges."""
        params = self.get_export_params()
        if not params: return
        
        x_range = sorted([params['x_min'], params['x_max']])
        y_range = sorted([params['y_min'], params['y_max']])
        
        x_axis = self.stack_data.get('x', np.arange(self.nx, dtype=np.float32))
        y_axis = self.stack_data.get('y', np.arange(self.ny, dtype=np.float32))
        
        x_mask = (x_axis >= x_range[0]) & (x_axis <= x_range[1])
        y_mask = (y_axis >= y_range[0]) & (y_axis <= y_range[1])
        
        if not (np.any(x_mask) and np.any(y_mask)):
            messagebox.showwarning("Save AXB", "No pixels in selected X/Y range.")
            return

        img = self.d[:, :, self.current_idx]
        cropped_img = img[x_mask, :][:, y_mask]
        
        data = {
            't': '2d',
            'd': cropped_img,
            'x': x_axis[x_mask],
            'y': y_axis[y_mask],
            'xl': self.stack_data.get('xl', 'X'),
            'yl': self.stack_data.get('yl', 'Y'),
            'dl': f"{os.path.basename(self.stack_data.get('dl', 'image'))}_idx{self.current_idx}",
            'e': float(self.z_axis[self.current_idx])
        }
        
        from axb_save import axb_save
        initial_dir = self.stack_data.get('image_dir') or AXIS_STATE.get('DefPath') or os.getcwd()
        axb_save(data, initialdir=initial_dir)

    def save_range_average_image_axb(self):
        """Calculates and saves the average image across the energy range specified in Export Range as an AXB file."""
        cropped = self._get_cropped_data()
        if not cropped: return
        
        cropped_d = cropped['d'] # shape (nx, ny, nz)
        avg_d = np.mean(cropped_d, axis=2) # average across energy/Z dimension
        
        z_min = cropped['z'][0]
        z_max = cropped['z'][-1]
        nz_count = len(cropped['z'])
        
        base_dl = os.path.basename(self.stack_data.get('dl', 'stack'))
        name_no_ext = os.path.splitext(base_dl)[0]
        
        data = {
            't': '2d',
            'd': avg_d,
            'x': cropped['x'],
            'y': cropped['y'],
            'xl': cropped.get('xl', 'X'),
            'yl': cropped.get('yl', 'Y'),
            'dl': f"{name_no_ext}_avg_{nz_count}imgs_{z_min:.2f}-{z_max:.2f}eV",
            'e': float(np.mean(cropped['z']))
        }
        
        from axb_save import axb_save
        initial_dir = self.stack_data.get('image_dir') or AXIS_STATE.get('DefPath') or os.getcwd()
        default_filename = f"{name_no_ext}_avg_{z_min:.2f}-{z_max:.2f}eV.axb"
        saved_file = axb_save(data, initialdir=initial_dir, initialfile=default_filename)
        if saved_file:
            messagebox.showinfo("Saved", f"Average image ({nz_count} images, {z_min:.2f} - {z_max:.2f} eV) saved to:\n{saved_file}")

    def save_all_images_axb(self):
        """Saves all images in stack as individual AXB files, respecting X/Y export ranges."""
        params = self.get_export_params()
        if not params: return
        
        x_range = sorted([params['x_min'], params['x_max']])
        y_range = sorted([params['y_min'], params['y_max']])
        
        x_axis = self.stack_data.get('x', np.arange(self.nx, dtype=np.float32))
        y_axis = self.stack_data.get('y', np.arange(self.ny, dtype=np.float32))
        
        x_mask = (x_axis >= x_range[0]) & (x_axis <= x_range[1])
        y_mask = (y_axis >= y_range[0]) & (y_axis <= y_range[1])
        
        if not (np.any(x_mask) and np.any(y_mask)):
            messagebox.showwarning("Save All AXB", "No pixels in selected X/Y range.")
            return

        out_dir = filedialog.askdirectory(title="Select Folder for All AXB Images")
        if not out_dir: return

        n = self.nz
        count = 0
        from axb_save import axb_save_silent
        for i in range(n):
            img = self.d[:, :, i]
            cropped_img = img[x_mask, :][:, y_mask]
            
            data = {
                't': '2d',
                'd': cropped_img,
                'x': x_axis[x_mask],
                'y': y_axis[y_mask],
                'xl': self.stack_data.get('xl', 'X'),
                'yl': self.stack_data.get('yl', 'Y'),
                'dl': f"frame_{i:03d}",
                'e': float(self.z_axis[i])
            }
            filename = os.path.join(out_dir, f"frame_{i:03d}_{self.z_axis[i]:.2f}eV.axb")
            res = axb_save_silent(data, filename)
            if res: count += 1
        
        messagebox.showinfo("Success", f"Saved {count} cropped images to:\n{out_dir}")

    def load_mask_and_extract(self):
        """Loads a mask (.axb) or ROI (.roi) and extracts a spectrum."""
        file_path = filedialog.askopenfilename(
            title="Select Mask or ROI File",
            filetypes=[("Mask/ROI", "*.axb *.roi"), ("AXIS Binary", "*.axb"), ("ROI files", "*.roi"), ("All files", "*.*")]
        )
        if not file_path: return
        
        try:
            mask = None
            if file_path.endswith('.roi'):
                # Load ROI thresholds
                with open(file_path, 'r') as f:
                    lines = f.readlines()
                min_val, max_val = None, None
                for line in lines:
                    if line.lower().startswith("min:"): min_val = float(line.split(":")[1].strip())
                    elif line.lower().startswith("max:"): max_val = float(line.split(":")[1].strip())
                
                if min_val is not None and max_val is not None:
                    # Apply to average image
                    avg_img = np.mean(self.d, axis=2)
                    mask = (avg_img >= min_val) & (avg_img <= max_val)
                else:
                    messagebox.showerror("Error", "Invalid ROI file.")
                    return
            
            elif file_path.endswith('.axb'):
                # Load Mask Image
                print(f"DEBUG: Loading mask from {file_path}")
                data = axb_load(filename=file_path, silent=False) # Enable debug prints
                if data and data.get('t') == '2d':
                    mask_img = data['d']
                    print(f"DEBUG: Mask shape: {mask_img.shape}, Stack shape: {self.nx}x{self.ny}")
                    print(f"DEBUG: Mask min: {np.min(mask_img)}, max: {np.max(mask_img)}")
                    print(f"DEBUG: Mask non-zero count: {np.count_nonzero(mask_img)}")
                    
                    # Check dimensions
                    if mask_img.shape != (self.nx, self.ny):
                        # Try to resize? Or warn?
                        if messagebox.askyesno("Dimension Mismatch", f"Mask is {mask_img.shape}, Stack is {self.nx}x{self.ny}.\nAttempt to resize mask?"):
                            mask_img = zoom(mask_img, (self.nx / mask_img.shape[0], self.ny / mask_img.shape[1]), order=0)
                        else:
                            return
                    
                    mask = mask_img > 0
                    print(f"DEBUG: Mask pixels selected: {np.sum(mask)}")
                else:
                    messagebox.showerror("Error", "Invalid AXB file.")
                    return
            
            if mask is not None:
                if not np.any(mask):
                    messagebox.showwarning("Mask", "No pixels selected by this mask.")
                    return
                
                # Store mask for overlay
                self.current_mask = mask
                self.update_display()
                
                # Store for re-extraction
                info = {'type': 'mask', 'data': mask, 'label': f"Mask: {os.path.basename(file_path)}"}
                if self.selection_target.get() == 'I': self.selection_I_info = info
                else: self.selection_I0_info = info
                
                selected_pixels = self.d[mask, :]
                avg_spectrum = np.mean(selected_pixels, axis=0)
                self.process_selection(avg_spectrum, f"Mask: {os.path.basename(file_path)}")
                
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load mask: {e}")

    def clear_mask(self):
        self.current_mask = None
        self.update_display()

    def open_pca_ca(self):
        """
        Opens the PCA and Cluster Analysis dialog.
        """
        if self.d is None:
            messagebox.showwarning("Warning", "No stack data available.")
            return

        # 1. Get cropped data based on Export Ranges
        cropped = self._get_cropped_data()
        if not cropped:
            return  # _get_cropped_data shows its own warning if range is invalid

        d_cropped = cropped['d']
        z_cropped = cropped['z']
        nz_cropped = len(z_cropped)

        if self.is_od_stack:
            # Best case: stack already converted to OD
            d_for_pca = d_cropped
            data_label = "OD"

        elif self.spectrum_I0:
            # I0 available (from file or region selection) — compute OD on-the-fly.
            # Both sources are raw photon counts from the same stack, so units match.
            try:
                # Need to crop the I0 spectrum to match the cropped Z axis
                params = self.get_export_params()
                e_range = sorted([params['e_min'], params['e_max']])
                z_mask = (self.z_axis >= e_range[0]) & (self.z_axis <= e_range[1])
                I0_cropped = self.spectrum_I0['data'][z_mask]

                if len(I0_cropped) != nz_cropped:
                    # Fallback/Safety check
                    print(f"PCA/CA Error: I0 crop length {len(I0_cropped)} != Z crop length {nz_cropped}")
                    messagebox.showerror("Error", "I0 range mismatch during cropping.")
                    return

                I0_reshaped = I0_cropped.reshape(1, 1, nz_cropped)
                with np.errstate(divide='ignore', invalid='ignore'):
                    ratio = d_cropped / I0_reshaped
                    d_for_pca = -np.log(ratio)
                d_for_pca = np.nan_to_num(d_for_pca, nan=0.0, posinf=0.0, neginf=0.0)
                data_label = "OD (computed)"
                print(f"open_pca_ca: OD computed on-the-fly (cropped). "
                      f"Range: {d_for_pca.min():.3f} to {d_for_pca.max():.3f}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to compute OD: {e}")
                return

        else:
            # No OD and no I0 available
            if not messagebox.askyesno("Warning",
                    "No Optical Density (OD) conversion has been done and no I0 is available.\n\n"
                    "For best results, either:\n"
                    "  • Select an I0 region from the image (Select I0 + polygon), or\n"
                    "  • Load an I0 file saved by the Align Stack tool, then click 'Convert Stack to OD'.\n\n"
                    "Do you want to proceed with raw transmitted intensity anyway?"):
                return
            d_for_pca = d_cropped
            data_label = "Intensity"

        # 2. Launch Dialogue with full metadata (x, y, z, labels)
        stack_to_analyze = cropped.copy()
        stack_to_analyze['d'] = d_for_pca
        stack_to_analyze['dl'] = f"{self.stack_data.get('dl', 'Stack')} [{data_label}] (Cropped)"

        dialog = PCACADialog(self, stack_to_analyze)
        dialog.focus_set()

    def toggle_playback(self):
        """Toggles the animation of the stack."""
        self.is_playing = not self.is_playing
        if self.is_playing:
            self.btn_play.config(text="■", fg="red")
            self._animate_step()
        else:
            self.btn_play.config(text="▶", fg="black")

    def _animate_step(self):
        """Increments the stack index and schedules the next frame."""
        if not self.is_playing:
            return
            
        next_idx = (self.current_idx + 1) % self.nz
        self.slider.set(next_idx) # This triggers on_slider -> update_display
        
        self.after(self.play_ms, self._animate_step)

    def save_movie_gif(self):
        """Exports the stack as an animated GIF using current contrast settings."""
        try:
            import imageio
        except ImportError:
            messagebox.showerror("Error", "imageio library not found.\nPlease install it to export movies.")
            return

        initial_dir = self.stack_data.get('image_dir') or AXIS_STATE.get('DefPath') or os.getcwd()
        
        filename = filedialog.asksaveasfilename(
            title="Save Stack as GIF",
            initialfile="m.gif",
            defaultextension=".gif",
            filetypes=[("GIF files", "*.gif"), ("All files", "*.*")],
            initialdir=initial_dir
        )
        if not filename: return

        from axis_log import log
        log(f"Exporting stack movie to {filename}...")
        
        frames = []
        for i in range(self.nz):
            img = self.d[:, :, i]
            
            # Apply current contrast settings (consistent with update_display)
            if self.auto_contrast.get():
                try:
                    vmin, vmax = np.nanpercentile(img, [2, 98])
                    if vmin == vmax: vmin, vmax = np.nanmin(img), np.nanmax(img)
                except:
                    vmin, vmax = np.nanmin(img), np.nanmax(img)
            else:
                vmin, vmax = np.nanmin(img), np.nanmax(img)
            
            if vmin == vmax or np.isnan(vmin) or np.isnan(vmax):
                frame_uint8 = np.zeros((self.ny, self.nx), dtype=np.uint8)
            else:
                # Scale to 0-255
                frame_norm = (img - vmin) / (vmax - vmin)
                frame_norm = np.clip(frame_norm, 0, 1)
                frame_uint0 = (frame_norm * 255).astype(np.uint8)
                # Correct orientation for imageio (matches matplotlib imshow(img.T, origin='lower'))
                frame_uint8 = np.flipud(frame_uint0.T)
            
            frames.append(frame_uint8)

        try:
            # duration is seconds per frame
            imageio.mimsave(filename, frames, duration=self.play_ms/1000.0, loop=0)
            messagebox.showinfo("Success", f"Movie saved successfully to:\n{filename}")
            log(f"Successfully saved GIF: {filename}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save GIF: {e}")
            log(f"Error saving GIF: {e}")

    def reset_export_ranges(self):
        """Resets the export ranges to the full stack dimensions."""
        if not hasattr(self, 'ent_e_min'): return 
        
        def fmt(val):
            s = f"{val:.4f}".rstrip('0').rstrip('.')
            return s if s else "0"

        # Energy (Z)
        z = self.z_axis
        self.ent_e_min.delete(0, tk.END); self.ent_e_min.insert(0, fmt(z[0]))
        self.ent_e_max.delete(0, tk.END); self.ent_e_max.insert(0, fmt(z[-1]))
        
        # X
        x_axis = self.stack_data.get('x', np.arange(self.nx, dtype=np.float32))
        self.ent_x_min.delete(0, tk.END); self.ent_x_min.insert(0, fmt(x_axis[0]))
        self.ent_x_max.delete(0, tk.END); self.ent_x_max.insert(0, fmt(x_axis[-1]))
            
        # Y
        y_axis = self.stack_data.get('y', np.arange(self.ny, dtype=np.float32))
        self.ent_y_min.delete(0, tk.END); self.ent_y_min.insert(0, fmt(y_axis[0]))
        self.ent_y_max.delete(0, tk.END); self.ent_y_max.insert(0, fmt(y_axis[-1]))

        self.update_display()
        self.update_spectrum_plot()

    def convert_energy_wavelength(self):
        """Converts the stack Z-axis between Energy (eV) and Wavelength (nm)."""
        current_zl = self.stack_data.get('zl', 'Energy (eV)')
        
        with np.errstate(divide='ignore', invalid='ignore'):
            if "nm" in current_zl.lower() or "nanometer" in current_zl.lower():
                new_z = 1239.84193 / self.z_axis
                new_zl = "Energy (eV)"
            else:
                new_z = 1239.84193 / self.z_axis
                new_zl = "Wavelength (nm)"
            new_z[~np.isfinite(new_z)] = 0.0

        self.z_axis = new_z
        self.stack_data['z'] = new_z
        self.stack_data['zl'] = new_zl
        
        self.reset_export_ranges()
        
        from axis_log import log
        log(f"Converted stack Z-axis to {new_zl}")
        messagebox.showinfo("Success", f"Converted stack Z-axis to {new_zl}.")

    def get_export_params(self):
        """Returns the current min/max values from the range entry fields."""
        try:
            return {
                'e_min': float(self.ent_e_min.get()), 'e_max': float(self.ent_e_max.get()),
                'x_min': float(self.ent_x_min.get()), 'x_max': float(self.ent_x_max.get()),
                'y_min': float(self.ent_y_min.get()), 'y_max': float(self.ent_y_max.get())
            }
        except ValueError:
            messagebox.showerror("Error", "Check Export Range values for non-numeric input.")
            return None

    def _get_cropped_data(self):
        """Calculates and returns a cropped subset of the stack data for export."""
        params = self.get_export_params()
        if not params: return None
        
        e_range = sorted([params['e_min'], params['e_max']])
        x_range = sorted([params['x_min'], params['x_max']])
        y_range = sorted([params['y_min'], params['y_max']])
        
        z = self.z_axis
        z_mask = (z >= e_range[0]) & (z <= e_range[1])
        x_axis = self.stack_data.get('x', np.arange(self.nx, dtype=np.float32))
        x_mask = (x_axis >= x_range[0]) & (x_axis <= x_range[1])
        y_axis = self.stack_data.get('y', np.arange(self.ny, dtype=np.float32))
        y_mask = (y_axis >= y_range[0]) & (y_axis <= y_range[1])
        
        if not (np.any(z_mask) and np.any(x_mask) and np.any(y_mask)):
            messagebox.showwarning("Save", "No data in selected export range.")
            return None
            
        cropped_d = self.d[x_mask, :, :][:, y_mask, :][:, :, z_mask]
        
        return {
            't': '3d', # CRITICAL: ncb_save requires this
            'd': cropped_d,
            'x': x_axis[x_mask], 'y': y_axis[y_mask], 'z': z[z_mask],
            'xl': self.stack_data.get('xl'), 'yl': self.stack_data.get('yl'), 'zl': self.stack_data.get('zl'),
            'dl': self.stack_data.get('dl')
        }

def launch_stack_process(stack_data, parent=None):
    if not parent:
        parent = tk.Tk()
        parent.withdraw()

    dialog = StackProcessDialog(parent, stack_data)
    return dialog
