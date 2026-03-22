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
import os
import re
from scipy.ndimage import zoom
from pca_ca_gui import PCACADialog

# Placeholder for shared state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

class StackProcessDialog(tk.Toplevel):
    def __init__(self, parent, stack_data):
        super().__init__(parent)
        self.title("Stack Process")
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
        
        self.roi_mode = False
        self.zoom_mode = False
        self.poly_selector = None
        self.rect_selector = None
        self.zoom_limits = None
        
        # Selection Mode: 'I' or 'I0'
        self.selection_target = tk.StringVar(value='I')
        
        self.create_widgets()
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
        
        # Display File Name
        file_name = self.stack_data.get('dl', 'Unknown File')
        self.lbl_file_img = tk.Label(img_frame, text=file_name, font=("Arial", 11, "bold"), fg="#333333")
        self.lbl_file_img.pack(side=tk.TOP, pady=(2, 0), anchor='center')
        
        # Reduced figure height further
        self.fig_img = plt.Figure(figsize=(5, 2.5))
        self.ax_img = self.fig_img.add_subplot(111)
        self.canvas_img = FigureCanvasTkAgg(self.fig_img, master=img_frame)
        self.canvas_img.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # --- Top Right: Controls ---
        ctrl_frame = tk.Frame(top_frame, width=200)
        ctrl_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)
        
        # Info
        self.lbl_info = tk.Label(ctrl_frame, text=f"Stack: {self.nx}x{self.ny}x{self.nz}")
        self.lbl_info.pack(pady=0)
        self.lbl_energy = tk.Label(ctrl_frame, text="Energy: ---")
        self.lbl_energy.pack(pady=0)
        
        # Slider
        tk.Label(ctrl_frame, text="Image Index:").pack(pady=(2, 0))
        self.slider = tk.Scale(ctrl_frame, from_=0, to=self.nz-1, orient=tk.HORIZONTAL, command=self.on_slider)
        self.slider.pack(fill=tk.X, pady=0)
        
        # Stack Editing (Row 1)
        row1 = tk.Frame(ctrl_frame)
        row1.pack(fill=tk.X, pady=2)
        tk.Button(row1, text="Remove Img", command=self.remove_current_image, bg="#ffcccc", width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(row1, text="Reshape", command=self.reshape_stack, width=8).pack(side=tk.LEFT, padx=2)
        
        # Row 1b: Swap/Flip
        row1b = tk.Frame(ctrl_frame)
        row1b.pack(fill=tk.X, pady=2)
        tk.Button(row1b, text="Swap NX/NY", command=self.swap_nx_ny, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(row1b, text="Flip V", command=self.flip_v, width=6).pack(side=tk.LEFT, padx=2)
        tk.Button(row1b, text="Flip H", command=self.flip_h, width=6).pack(side=tk.LEFT, padx=2)
        
        # Calibration (Row 2)
        tk.Button(ctrl_frame, text="Set Energy Axis", command=self.set_energy_axis).pack(fill=tk.X, pady=2)
        
        # --- Analysis Tools ---
        tk.Label(ctrl_frame, text="Spectrum Extraction:", font=("Arial", 9, "bold")).pack(pady=(5, 2))
        
        # Selection Target (I vs I0)
        mode_frame = tk.Frame(ctrl_frame)
        mode_frame.pack(fill=tk.X, pady=2)
        tk.Radiobutton(mode_frame, text="Select I", variable=self.selection_target, value='I', command=self.on_target_change).pack(side=tk.LEFT)
        tk.Radiobutton(mode_frame, text="Select I0", variable=self.selection_target, value='I0', command=self.on_target_change).pack(side=tk.LEFT, padx=5)
        tk.Button(mode_frame, text="Load I0", command=self.load_I0_spectrum, font=("Arial", 8)).pack(side=tk.RIGHT)
        
        # Convert to OD Button
        self.btn_convert_od = tk.Button(ctrl_frame, text="Convert Stack to OD", command=self.convert_stack_to_od, bg="#e6e6fa")
        self.btn_convert_od.pack(fill=tk.X, pady=5)
        
        # Toggles (Row 3)
        row3 = tk.Frame(ctrl_frame)
        row3.pack(fill=tk.X, pady=2)
        self.btn_roi = tk.Button(row3, text="ROI Mode", command=self.toggle_roi, width=10)
        self.btn_roi.pack(side=tk.LEFT, padx=2)
        self.btn_zoom = tk.Button(row3, text="Zoom Mode", command=self.toggle_zoom, width=10)
        self.btn_zoom.pack(side=tk.LEFT, padx=2)
        
        tk.Button(ctrl_frame, text="Reset Zoom", command=self.reset_zoom).pack(fill=tk.X, pady=2)
        tk.Button(ctrl_frame, text="Load Mask/ROI", command=self.load_mask_and_extract).pack(fill=tk.X, pady=2)
        
        # PCA / CA Analysis Button
        tk.Button(ctrl_frame, text="PCA / Cluster Analysis", command=self.open_pca_ca, bg="#ffe4b5").pack(fill=tk.X, pady=5)
        
        tk.Button(ctrl_frame, text="Clear Mask", command=self.clear_mask).pack(fill=tk.X, pady=2)
        
        self.lbl_roi_help = tk.Label(ctrl_frame, text="(Click image for single pixel)", font=("Arial", 8, "italic"))
        self.lbl_roi_help.pack(pady=0)
        
        # Status Indicators
        status_frame = tk.Frame(ctrl_frame)
        status_frame.pack(fill=tk.X, pady=2)
        self.lbl_status_I = tk.Label(status_frame, text="I: None", fg="red", width=10, anchor='w')
        self.lbl_status_I.pack(side=tk.LEFT)
        self.lbl_status_I0 = tk.Label(status_frame, text="I0: None", fg="red", width=10, anchor='w')
        self.lbl_status_I0.pack(side=tk.LEFT)
        
        tk.Button(ctrl_frame, text="Clear Selections", command=self.clear_selections).pack(fill=tk.X, pady=2)
        
        # Spectrum Actions (Row 4)
        row4 = tk.Frame(ctrl_frame)
        row4.pack(fill=tk.X, pady=5)
        self.btn_send = tk.Button(row4, text="Send to Buf", command=self.send_current_spectrum, state='disabled', width=10)
        self.btn_send.pack(side=tk.LEFT, padx=2)
        self.btn_save_txt = tk.Button(row4, text="Save Txt", command=self.save_current_spectrum, state='disabled', width=10)
        self.btn_save_txt.pack(side=tk.LEFT, padx=2)

        row5 = tk.Frame(ctrl_frame)
        row5.pack(fill=tk.X, pady=2)
        tk.Button(row5, text="Save Stack", command=self.save_stack, width=10).pack(side=tk.LEFT, padx=2)
        tk.Button(row5, text="Close", command=self.destroy, width=10).pack(side=tk.LEFT, padx=2)

        # AXB Export (Row 6)
        row6 = tk.Frame(ctrl_frame)
        row6.pack(fill=tk.X, pady=5)
        self.btn_save_crnt_axb = tk.Button(row6, text="Save Crnt AXB", command=self.save_current_image_axb, width=11, bg="#d1f2eb")
        self.btn_save_crnt_axb.pack(side=tk.LEFT, padx=2)
        self.btn_save_all_axb = tk.Button(row6, text="Save All AXB", command=self.save_all_images_axb, width=11, bg="#d1f2eb")
        self.btn_save_all_axb.pack(side=tk.LEFT, padx=2)

        # --- Bottom Frame: Spectrum Display ---
        spec_frame = tk.Frame(main_frame, height=150) # Reduced height
        spec_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, expand=True)
        
        self.fig_spec = plt.Figure(figsize=(5, 2.0)) # Reduced height
        self.ax_spec = self.fig_spec.add_subplot(111)
        self.canvas_spec = FigureCanvasTkAgg(self.fig_spec, master=spec_frame)
        self.canvas_spec.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        toolbar = NavigationToolbar2Tk(self.canvas_spec, spec_frame)
        toolbar.update()
        self.canvas_spec.get_tk_widget().pack(fill=tk.BOTH, expand=True)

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
        
        self.ax_img.imshow(img.T, origin='lower', aspect='auto', cmap='gray', extent=extent)
        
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
                self.ax_img.imshow(np.transpose(mask_overlay, (1, 0, 2)), origin='lower', aspect='auto', extent=extent, interpolation='nearest')
            else:
                print(f"Warning: Mask shape {self.current_mask.shape} does not match image {self.nx}x{self.ny}")
            
        self.ax_img.set_title(f"Image {self.current_idx + 1}/{self.nz}")
        
        # Apply Zoom
        if self.zoom_limits:
            self.ax_img.set_xlim(self.zoom_limits[0], self.zoom_limits[1])
            self.ax_img.set_ylim(self.zoom_limits[2], self.zoom_limits[3])
        
        # --- Add Scale Bar ---
        if extent:
            x_range = abs(extent[1] - extent[0])
            xl_str = self.stack_data.get('xl', '')
            
            units = "pixels"
            if "(um)" in xl_str: units = "um"
            elif "(nm)" in xl_str: units = "nm"
            elif "(mm)" in xl_str: units = "mm"
            elif "um" in xl_str: units = "um"
            
            if units == "pixels" and x_range < 1000 and x_range > 0:
                 units = "um"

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
        start_str = simpledialog.askstring("Set Energy Axis", "Enter Start Energy (eV):")
        if not start_str: return
        end_str = simpledialog.askstring("Set Energy Axis", "Enter End Energy (eV):")
        if not end_str: return
        
        try:
            start = float(start_str)
            end = float(end_str)
            
            self.z_axis = np.linspace(start, end, self.nz)
            self.stack_data['z'] = self.z_axis
            self.stack_data['zl'] = "Energy (eV)"
            
            self.update_display()
            self.update_spectrum_plot()
            
            messagebox.showinfo("Success", f"Energy axis set from {start} to {end} eV.")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number.")

    def calibrate_energy(self):
        """Calibrates the energy axis (Z-axis)."""
        shift_str = simpledialog.askstring("Calibrate Energy", "Enter energy shift (eV) to add to all images:\n(e.g. -0.5)")
        if not shift_str: return
        
        try:
            shift = float(shift_str)
            self.z_axis = self.z_axis + shift
            self.stack_data['z'] = self.z_axis
            
            self.update_display() # Update label
            self.update_spectrum_plot() # Update plot if active
            
            messagebox.showinfo("Success", f"Applied shift of {shift} eV.")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number.")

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
        
        x_idx, y_idx = self.get_indices(event.xdata, event.ydata)
        
        if 0 <= x_idx < self.nx and 0 <= y_idx < self.ny:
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
        
        if self.spectrum_I and self.spectrum_I0:
            I = self.spectrum_I['data']
            I0 = self.spectrum_I0['data']
            
            with np.errstate(divide='ignore', invalid='ignore'):
                ratio = I / I0
                od = -np.log(ratio)
            od = np.nan_to_num(od, nan=0.0, posinf=0.0, neginf=0.0)
            
            self.ax_spec.plot(self.z_axis, od, 'k-', label='OD = -ln(I/I0)')
            self.ax_spec.set_ylabel('Optical Density')
            self.ax_spec.set_title(f"OD: {self.spectrum_I['label']} / {self.spectrum_I0['label']}")
            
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
            self.ax_spec.set_title(f"I: {self.spectrum_I['label']}")
            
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
            self.ax_spec.set_title(f"I0: {self.spectrum_I0['label']}")
            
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
        
        saved_file = spc_save(self.current_result)
        if saved_file:
            messagebox.showinfo("Saved", f"Spectrum saved to:\n{saved_file}")

    def save_stack(self):
        # Save NCB
        initial_dir = self.stack_data.get('image_dir')
        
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
        
        ncb_file = ncb_save(self.stack_data, initialdir=initial_dir, initialfile=default_name)
        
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
        """Saves only the currently displayed image as an AXB file."""
        idx = self.current_idx
        img_data = self.d[:, :, idx]
        energy = self.z_axis[idx]
        z_unit = self.stack_data.get('zl', '').split('(')[-1].strip(')') if '(' in self.stack_data.get('zl', '') else 'eV'
        
        # Create a 2D struct with energy in label for visibility on reload
        s = {
            't': '2d',
            'd': img_data,
            'x': self.stack_data.get('x', np.arange(self.nx, dtype=np.float32)),
            'y': self.stack_data.get('y', np.arange(self.ny, dtype=np.float32)),
            'xl': self.stack_data.get('xl', 'X'),
            'yl': self.stack_data.get('yl', 'Y'),
            'dl': f"{self.stack_data.get('dl', 'stack')}_img_{idx+1} (E={energy:.2f} {z_unit})",
            'e': energy
        }
        
        saved_file = axb_save(s)
        if saved_file:
            messagebox.showinfo("Saved", f"Current image saved to:\n{saved_file}")

    def save_all_images_axb(self):
        """Saves all images in the stack as individual numbered AXB files."""
        if not messagebox.askyesno("Confirm", f"Save all {self.nz} images as individual AXB files?"):
            return
            
        # Get base filename and directory
        base_file = filedialog.asksaveasfilename(
            title="Base Filename for Export",
            defaultextension=".axb",
            filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")],
            initialfile=os.path.splitext(self.stack_data.get('dl', 'image'))[0]
        )
        if not base_file: return
        
        dirname = os.path.dirname(base_file)
        raw_basename = os.path.splitext(os.path.basename(base_file))[0]
        # Remove any trailing numbers or underscores to avoid doubling
        basename = re.sub(r'[_]*[0-9]*$', '', raw_basename)
        
        count = 0
        z_unit = self.stack_data.get('zl', '').split('(')[-1].strip(')') if '(' in self.stack_data.get('zl', '') else 'eV'
        
        for i in range(self.nz):
            img_data = self.d[:, :, i]
            energy = self.z_axis[i]
            
            # Filename format: name_1.axb, name_2.axb, etc.
            filename = os.path.join(dirname, f"{basename}_{i+1}.axb")
            
            s = {
                't': '2d',
                'd': img_data,
                'x': self.stack_data.get('x', np.arange(self.nx, dtype=np.float32)),
                'y': self.stack_data.get('y', np.arange(self.ny, dtype=np.float32)),
                'xl': self.stack_data.get('xl', 'X'),
                'yl': self.stack_data.get('yl', 'Y'),
                'dl': f"{basename}_{i+1} (E={energy:.2f} {z_unit})",
                'e': energy
            }
            # Silent save with IDL compatibility
            res = axb_save(s, file=filename, silent=True, idl_compat=True)
            if res: count += 1
            
        messagebox.showinfo("Export Complete", f"Successfully exported {count} images to:\n{dirname}")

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

        if self.is_od_stack:
            # Best case: stack already converted to OD
            d_for_pca = self.d
            data_label = "OD"

        elif self.spectrum_I0:
            # I0 available (from file or region selection) — compute OD on-the-fly.
            # Both sources are raw photon counts from the same stack, so units match.
            try:
                I0 = self.spectrum_I0['data'].reshape(1, 1, self.nz)
                with np.errstate(divide='ignore', invalid='ignore'):
                    ratio = self.d / I0
                    d_for_pca = -np.log(ratio)
                d_for_pca = np.nan_to_num(d_for_pca, nan=0.0, posinf=0.0, neginf=0.0)
                data_label = "OD (computed)"
                print(f"open_pca_ca: OD computed on-the-fly. "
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
            d_for_pca = self.d
            data_label = "Intensity"

        stack_to_analyze = {
            'd': d_for_pca,
            'z': self.z_axis,
            'dl': f"{self.stack_data.get('dl', 'Stack')} [{data_label}]"
        }

        dialog = PCACADialog(self, stack_to_analyze)
        dialog.focus_set()

def launch_stack_process(stack_data, parent=None):
    if not parent:
        parent = tk.Tk()
        parent.withdraw()

    dialog = StackProcessDialog(parent, stack_data)
    return dialog
