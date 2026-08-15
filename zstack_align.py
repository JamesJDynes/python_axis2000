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

import numpy as np
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.widgets import RectangleSelector
import os

from stack_align import StackAligner
from io_histogram import IoHistogramGUI
from spc_save import spc_save

try:
    from zstack_common import ZSTACK_STATE
except ImportError:
    ZSTACK_STATE = {}

from axis_log import log

class ZStackAlignGUI:
    def __init__(self, master, image_stack, apply_callback=None, filename=None, energies=None):
        self.master = master
        self.image_stack = image_stack
        self.apply_callback = apply_callback
        self.filename = filename if filename is not None else "Unknown File"
        self.energies = energies
        self.nx, self.ny, self.nz = image_stack.shape
        self.aligner = StackAligner()
        
        # State
        self.current_slice = 0
        self.ref_slice = 0
        self.x_shifts = np.zeros(self.nz)
        self.y_shifts = np.zeros(self.nz)
        self.errors = np.zeros(self.nz)
        
        self.subregion = None # (left, right, bottom, top)
        self.io_mask = None # 2D boolean mask
        self.manual_ref_point = None
        self.manual_cur_point = None
        self.picking_mode = 'none' # 'subregion', 'manual_ref', 'manual_cur'
        
        self.setup_ui()
        self.update_image_plot()
        self.update_shifts_plot()

    def setup_ui(self):
        self.master.title("Z-Stack Alignment")
        self.master.geometry("1000x800")
        
        # Split into left (plots) and right (controls)
        self.left_frame = tk.Frame(self.master)
        self.left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        self.right_frame = tk.Frame(self.master, width=300)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        
        # --- File Name Label ---
        self.lbl_file_img = tk.Label(self.left_frame, text=self.filename, font=("Arial", 11, "bold"), fg="#333333")
        self.lbl_file_img.pack(side=tk.TOP, pady=(2, 0), anchor='center')
        
        # --- Plots ---
        self.fig, (self.ax_img, self.ax_shifts, self.ax_errors) = plt.subplots(3, 1, figsize=(6, 10))
        self.fig.subplots_adjust(hspace=0.4)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.left_frame)
        self.canvas.draw()
        
        toolbar = NavigationToolbar2Tk(self.canvas, self.left_frame)
        toolbar.update()
        self.canvas.get_tk_widget().pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        
        # Rectangle Selector for Subregion
        self.rect_selector = RectangleSelector(
            self.ax_img, self.on_rect_select,
            useblit=True,
            button=[1], minspanx=5, minspany=5,
            spancoords='pixels', interactive=True
        )
        self.rect_selector.set_active(False)
        
        # Click handler for manual points and plot selection
        self.fig.canvas.mpl_connect('button_press_event', self.on_click)
        
        # Image slider
        self.slider_frame = tk.Frame(self.left_frame)
        self.slider_frame.pack(side=tk.BOTTOM, fill=tk.X)
        tk.Label(self.slider_frame, text="Current Image:").pack(side=tk.LEFT)
        self.slice_var = tk.IntVar(value=0)
        self.slice_slider = tk.Scale(self.slider_frame, from_=0, to=self.nz-1, orient=tk.HORIZONTAL, variable=self.slice_var, command=self.on_slice_change)
        self.slice_slider.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # --- Controls ---
        # Notebook for modes
        self.notebook = ttk.Notebook(self.right_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        self.frame_auto = ttk.Frame(self.notebook)
        self.frame_manual = ttk.Frame(self.notebook)
        
        self.notebook.add(self.frame_auto, text="Automatic Alignment")
        self.notebook.add(self.frame_manual, text="Manual Alignment")
        
        self.setup_auto_controls()
        self.setup_manual_controls()
        self.setup_global_controls()

    def setup_auto_controls(self):
        f = self.frame_auto
        
        # Reference Image
        tk.Label(f, text="Reference Image Index:").grid(row=0, column=0, sticky='w', pady=5)
        self.ref_var = tk.IntVar(value=0)
        tk.Spinbox(f, from_=0, to=self.nz-1, textvariable=self.ref_var, command=self.on_ref_change).grid(row=0, column=1, pady=5)
        
        tk.Button(f, text="Set Current as Reference", command=self.set_current_as_ref).grid(row=1, column=0, columnspan=2, pady=5)
        
        # Parameters
        tk.Label(f, text="Compare to:").grid(row=2, column=0, sticky='w', pady=5)
        self.comp_mode_var = tk.StringVar(value='neighbor')
        rf = tk.Frame(f)
        rf.grid(row=2, column=1, sticky='w')
        tk.Radiobutton(rf, text="Neighbor", variable=self.comp_mode_var, value='neighbor').pack(side=tk.LEFT)
        tk.Radiobutton(rf, text="Reference", variable=self.comp_mode_var, value='reference').pack(side=tk.LEFT)

        tk.Label(f, text="Max Shift (px, 0=None):").grid(row=3, column=0, sticky='w', pady=5)
        self.max_shift_var = tk.IntVar(value=0)
        tk.Entry(f, textvariable=self.max_shift_var, width=10).grid(row=3, column=1)
        
        tk.Label(f, text="Edge Enhancement:").grid(row=4, column=0, sticky='w', pady=5)
        self.edge_var = tk.StringVar(value='prewitt')
        ttk.Combobox(f, textvariable=self.edge_var, values=['none', 'sobel', 'prewitt', 'farid'], state="readonly", width=8).grid(row=4, column=1)
        
        tk.Label(f, text="Gauss Sigma:").grid(row=5, column=0, sticky='w', pady=5)
        self.gauss_var = tk.DoubleVar(value=0.0)
        tk.Entry(f, textvariable=self.gauss_var, width=10).grid(row=5, column=1)
        
        self.upsample_var = tk.BooleanVar(value=True)
        tk.Checkbutton(f, text="Upsampling (0.05px resolution)", variable=self.upsample_var).grid(row=6, column=0, columnspan=2, sticky='w', pady=5)
        
        # Subregion
        self.btn_subregion = tk.Button(f, text="Select Subregion", command=self.toggle_subregion)
        self.btn_subregion.grid(row=7, column=0, columnspan=2, pady=5)
        
        self.lbl_subregion = tk.Label(f, text="Subregion: None")
        self.lbl_subregion.grid(row=8, column=0, columnspan=2)
        
        tk.Button(f, text="Clear Subregion", command=self.clear_subregion).grid(row=9, column=0, columnspan=2, pady=2)
        
        # Calculate
        tk.Button(f, text="Calculate Image Shifts", command=self.calculate_auto_shifts, bg='lightgreen', font=('Arial', 10, 'bold')).grid(row=10, column=0, columnspan=2, pady=10)
        
        tk.Button(f, text="Smooth Shifts (Median)", command=self.smooth_all_shifts, bg='#e1f5fe').grid(row=11, column=0, columnspan=2, pady=5)

    def setup_manual_controls(self):
        f = self.frame_manual
        
        self.btn_man_ref = tk.Button(f, text="Pick Point on Reference Image", command=lambda: self.set_picking_mode('manual_ref'))
        self.btn_man_ref.pack(fill=tk.X, pady=5)
        
        self.lbl_man_ref = tk.Label(f, text="Ref Point: None")
        self.lbl_man_ref.pack()
        
        self.btn_man_cur = tk.Button(f, text="Pick Point on Current Image", command=lambda: self.set_picking_mode('manual_cur'))
        self.btn_man_cur.pack(fill=tk.X, pady=5)
        
        self.lbl_man_cur = tk.Label(f, text="Cur Point: None")
        self.lbl_man_cur.pack()
        
        tk.Button(f, text="Apply Manual Shift to Current", command=self.apply_manual_shift_current).pack(fill=tk.X, pady=20)
        
        tk.Label(f, text="For manual alignment:\n1. Go to Reference Image\n2. Pick Point\n3. Go to Image to align\n4. Pick same Point\n5. Apply", justify=tk.LEFT).pack(pady=10)

    def setup_global_controls(self):
        f = tk.Frame(self.right_frame)
        f.pack(side=tk.BOTTOM, fill=tk.X)
        
        self.fourier_var = tk.BooleanVar(value=True)
        tk.Checkbutton(f, text="Use Fourier Shift (Subpixel)", variable=self.fourier_var).pack(anchor='w')
        
        self.crop_var = tk.BooleanVar(value=False)
        tk.Checkbutton(f, text="Crop to Common Region", variable=self.crop_var).pack(anchor='w')
        
        tk.Button(f, text="Apply All Shifts to Stack", command=self.apply_all_shifts, bg='lightblue', font=('Arial', 10, 'bold')).pack(fill=tk.X, pady=5)
        
        tk.Button(f, text="Save Shifts (.map)", command=self.save_shifts).pack(fill=tk.X, pady=5)
        
        tk.Frame(f, height=2, bd=1, relief=tk.SUNKEN).pack(fill=tk.X, pady=10)
        
        tk.Button(f, text="Select Io from histogram", command=self.on_select_io_histogram, bg='orange').pack(fill=tk.X, pady=5)
        self.btn_save_io = tk.Button(f, text="Save Io Spectrum", command=self.save_io_spectrum, state=tk.DISABLED)
        self.btn_save_io.pack(fill=tk.X, pady=5)
        
        from ax_help import open_help
        tk.Button(f, text="? Help / Guide", command=lambda: open_help("alignment_guide.md"), bg="#e1f5fe", font=("Arial", 9, "bold")).pack(fill=tk.X, pady=5)
        tk.Button(f, text="Close", command=self.master.destroy).pack(fill=tk.X, pady=5)

    def on_slice_change(self, val):
        self.current_slice = int(val)
        self.update_image_plot()

    def on_ref_change(self):
        self.ref_slice = self.ref_var.get()
        self.slice_var.set(self.ref_slice)
        self.on_slice_change(self.ref_slice)

    def set_current_as_ref(self):
        self.ref_slice = self.current_slice
        self.ref_var.set(self.ref_slice)
        messagebox.showinfo("Reference Set", f"Reference image set to {self.ref_slice}")

    def toggle_subregion(self):
        if self.picking_mode == 'subregion':
            self.set_picking_mode('none')
            self.btn_subregion.config(relief=tk.RAISED)
        else:
            self.set_picking_mode('subregion')
            self.btn_subregion.config(relief=tk.SUNKEN)

    def set_picking_mode(self, mode):
        self.picking_mode = mode
        if mode == 'subregion':
            self.rect_selector.set_active(True)
        else:
            self.rect_selector.set_active(False)
            
        if mode == 'manual_ref':
            self.slice_var.set(self.ref_slice)
            self.on_slice_change(self.ref_slice)

    def on_rect_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata
        x2, y2 = erelease.xdata, erelease.ydata
        
        left, right = int(min(x1, x2)), int(max(x1, x2))
        bottom, top = int(min(y1, y2)), int(max(y1, y2))
        
        # Ensure within bounds
        left = max(0, left)
        right = min(self.nx, right)
        bottom = max(0, bottom)
        top = min(self.ny, top)
        
        self.subregion = (left, right, bottom, top)
        self.lbl_subregion.config(text=f"Subregion: [{left}:{right}, {bottom}:{top}]")
        self.set_picking_mode('none')
        self.btn_subregion.config(relief=tk.RAISED)

    def clear_subregion(self):
        self.subregion = None
        self.lbl_subregion.config(text="Subregion: None")
        self.update_image_plot()

    def on_click(self, event):
        if not event.inaxes: return
        
        # Click on Image axes
        if event.inaxes == self.ax_img:
            if self.picking_mode == 'manual_ref':
                self.manual_ref_point = (event.xdata, event.ydata)
                self.lbl_man_ref.config(text=f"Ref Point: {event.xdata:.1f}, {event.ydata:.1f}")
                self.set_picking_mode('none')
                self.update_image_plot()
            elif self.picking_mode == 'manual_cur':
                self.manual_cur_point = (event.xdata, event.ydata)
                self.lbl_man_cur.config(text=f"Cur Point: {event.xdata:.1f}, {event.ydata:.1f}")
                self.set_picking_mode('none')
                self.update_image_plot()
        
        # Click on Shift or Error axes - jump to slice
        elif event.inaxes in [self.ax_shifts, self.ax_errors]:
            idx = int(round(event.xdata))
            if 0 <= idx < self.nz:
                self.slice_var.set(idx)
                self.on_slice_change(idx)

    def apply_manual_shift_current(self):
        if not self.manual_ref_point or not self.manual_cur_point:
            messagebox.showerror("Error", "Need both reference and current points selected.")
            return
            
        dx = self.manual_ref_point[0] - self.manual_cur_point[0]
        dy = self.manual_ref_point[1] - self.manual_cur_point[1]
        
        self.x_shifts[self.current_slice] = dx
        self.y_shifts[self.current_slice] = dy
        
        self.update_shifts_plot()
        messagebox.showinfo("Shift Applied", f"Manual shift applied to image {self.current_slice}: dx={dx:.1f}, dy={dy:.1f}")

    def calculate_auto_shifts(self):
        upsample = 20 if self.upsample_var.get() else 5
        edge = self.edge_var.get()
        max_shift = self.max_shift_var.get()
        gauss = self.gauss_var.get()
        ref = self.ref_slice
        mode = self.comp_mode_var.get()
        
        try:
            self.master.config(cursor="wait")
            self.master.update()
            xs, ys, errs = self.aligner.calculate_shifts(
                self.image_stack, ref, 
                upsample_factor=upsample, 
                edge_enhancement=edge, 
                gauss_sigma=gauss, 
                max_shift=max_shift, 
                subregion=self.subregion,
                mode=mode
            )
            self.x_shifts = xs
            self.y_shifts = ys
            self.errors = errs
            self.update_shifts_plot()
            messagebox.showinfo("Success", "Automatic alignment finished.")
        except Exception as e:
            messagebox.showerror("Error", f"Alignment failed: {str(e)}")
        finally:
            self.master.config(cursor="")

    def apply_all_shifts(self):
        try:
            self.master.config(cursor="wait")
            self.master.update()
            crop = self.crop_var.get()
            fourier = self.fourier_var.get()
            
            # Determine fill value: 
            # If stack is likely OD (mean < 5 and contains values > 0), use 0.0.
            # Otherwise use the mean of the reference slice.
            # (Note: ZSTACK_STATE may also have 'is_od' set by the caller)
            is_od = ZSTACK_STATE.get('is_od', False)
            if not is_od:
                 # Heuristic check if not explicitly set
                 if np.mean(self.image_stack) < 5: 
                     is_od = True
            
            fill_val = 0.0 if is_od else np.mean(self.image_stack[:, :, self.ref_slice])
            
            aligned_stack = self.aligner.apply_shifts(
                self.image_stack, self.x_shifts, self.y_shifts, 
                crop=crop, fourier_shift=fourier, fill_value=fill_val
            )
            
            if self.apply_callback:
                self.apply_callback(aligned_stack, self.x_shifts, self.y_shifts)
            else:
                ZSTACK_STATE['image_stack'] = aligned_stack
                ZSTACK_STATE['x_shift'] = self.x_shifts
                ZSTACK_STATE['y_shift'] = self.y_shifts
            
            # Send back to standard state if needed
            messagebox.showinfo("Success", f"Shifts applied successfully! (Fill value: {fill_val:.3f})")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to apply shifts: {str(e)}")
        finally:
            self.master.config(cursor="")

    def save_shifts(self):
        filename = filedialog.asksaveasfilename(
            title="Save Shifts File",
            defaultextension=".map",
            initialfile="alignment_shifts.map",
            filetypes=[("Mapper Files", "*.map"), ("All files", "*.*")]
        )
        if filename:
            try:
                # Save as text: Index, X_shift, Y_shift
                data = np.column_stack((np.arange(self.nz), self.x_shifts, self.y_shifts))
                np.savetxt(filename, data, header="Index\tX_Shift\tY_Shift", fmt=["%d", "%.4f", "%.4f"])
                messagebox.showinfo("Saved", f"Shifts saved to {filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save shifts: {str(e)}")

    def on_select_io_histogram(self):
        # Pass energies to allow spectrum preview
        IoHistogramGUI(self.master, self.image_stack, self.energies, self.accept_io_mask)

    def accept_io_mask(self, mask):
        self.io_mask = mask
        self.btn_save_io.config(state=tk.NORMAL)
        self.update_image_plot()
        num_pixels = np.sum(mask)
        messagebox.showinfo("Io Selection", f"Io mask accepted: {num_pixels} pixels selected.")

    def save_io_spectrum(self):
        if self.io_mask is None: return
        
        # Calculate average spectrum from masked pixels
        # self.image_stack is (nx, ny, nz)
        # self.io_mask is (nx, ny)
        
        masked_data = self.image_stack[self.io_mask, :] # (num_pixels, nz)
        if masked_data.shape[0] == 0:
             messagebox.showwarning("Empty Mask", "No pixels selected in mask.")
             return
             
        avg_spec = np.mean(masked_data, axis=0)
        
        # Get energy from state, AXIS_STATE or use indices
        energies = self.energies
        if energies is None or len(energies) != self.nz:
             from axis_com import AXIS_STATE
             # Try common energy keys
             energies = AXIS_STATE.get('ev')
             if energies is None:
                  stack = AXIS_STATE.get('Stack')
                  if stack: energies = stack.get('e') if 'e' in stack else stack.get('z')
             
        if energies is None or len(energies) != self.nz:
             energies = np.arange(self.nz)
             
        data_to_save = {
            't': '1d',
            'x': energies,
            'd': avg_spec,
            'xl': 'Energy (eV)',
            'yl': 'Intensity',
            'dl': f"Io Spectrum (Average of {np.sum(self.io_mask)} pixels)"
        }
        
        filename = spc_save(data_to_save)
        if filename:
             messagebox.showinfo("Success", f"Io Spectrum saved to {filename}")

    def update_image_plot(self):
        self.ax_img.clear()
        img = self.image_stack[:, :, self.current_slice]
        
        # Display transposed if needed depending on standard convention
        # We will use transpose(1, 0) if usually x is horizontal, y is vertical
        self.ax_img.imshow(img.T, cmap='gray', origin='lower')
        self.ax_img.set_title(f"Image {self.current_slice}")
        
        if self.subregion:
            left, right, bottom, top = self.subregion
            # Plot rectangle
            rect = plt.Rectangle((left, bottom), right-left, top-bottom, fill=False, color='red', linewidth=2)
            self.ax_img.add_patch(rect)
            
        if self.io_mask is not None:
             # Create a red overlay for pixels in the mask
             # Need to handle transpose consistent with imshow(img.T)
             overlay = np.zeros((*self.io_mask.shape, 4)) # RGBA
             overlay[self.io_mask] = [1, 0, 0, 0.5] # Red with 50% alpha
             self.ax_img.imshow(overlay.transpose(1, 0, 2), origin='lower')
            
        if self.manual_ref_point and self.current_slice == self.ref_slice:
            self.ax_img.plot(self.manual_ref_point[0], self.manual_ref_point[1], 'r+', markersize=12)
            
        if self.manual_cur_point and self.current_slice != self.ref_slice:
            self.ax_img.plot(self.manual_cur_point[0], self.manual_cur_point[1], 'y+', markersize=12)

        self.canvas.draw_idle()

    def update_shifts_plot(self):
        self.ax_shifts.clear()
        self.ax_shifts.plot(self.x_shifts, 'r-o', label='X Shift', markersize=4)
        self.ax_shifts.plot(self.y_shifts, 'b-s', label='Y Shift', markersize=4)
        self.ax_shifts.set_title("Image Shifts")
        self.ax_shifts.set_ylabel("Pixels")
        self.ax_shifts.legend(fontsize=8)
        self.ax_shifts.grid(True)
        
        self.ax_errors.clear()
        self.ax_errors.plot(self.errors, 'g-h', label='RMS Error', markersize=4)
        self.ax_errors.set_title("Alignment Error")
        self.ax_errors.set_xlabel("Image Index")
        self.ax_errors.set_ylabel("Error")
        self.ax_errors.grid(True)
        
        self.canvas.draw_idle()
        
        # Update summary stats if calculated
        if np.any(self.errors != 0):
            avg_err = np.mean(self.errors)
            max_err = np.max(self.errors)
            log(f"Alignment Summary: Avg Error={avg_err:.3f}, Max Error={max_err:.3f}")

    def smooth_all_shifts(self):
        """Applies median filtering to the calculated shifts to remove outliers."""
        if not messagebox.askyesno("Smooth Shifts", "Apply median filter to handle spikes in shift data?"):
            return
            
        self.x_shifts = self.aligner.smooth_shifts(self.x_shifts)
        self.y_shifts = self.aligner.smooth_shifts(self.y_shifts)
        self.update_shifts_plot()
        log("Applied median smoothing to alignment shifts.")

def zstack_align():
    image_stack = ZSTACK_STATE.get('image_stack')
    if image_stack is None:
        messagebox.showerror("Error", "No valid 3D image stack found in ZSTACK_STATE.")
        return
        
    root = tk.Toplevel() # Use Toplevel so it can pop up from aXis2000 main window
    app = ZStackAlignGUI(root, image_stack)
    root.focus_set()
    root.transient() # Optional: keep on top of main window

if __name__ == "__main__":
    print("--- Testing zstack_align GUI ---")
    ZSTACK_STATE['image_stack'] = np.random.rand(100, 100, 10)
    root = tk.Tk()
    app = ZStackAlignGUI(root, ZSTACK_STATE['image_stack'])
    root.mainloop()

