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
from tkinter import messagebox, filedialog, simpledialog, ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.widgets import RectangleSelector, PolygonSelector
from matplotlib.path import Path
import os
import copy

try:
    from axis_com import AXIS_STATE, BUFFER_COLORS
except ImportError:
    AXIS_STATE = {}
    BUFFER_COLORS = {}

from axb_save import axb_save
from axb_load import axb_load
from spc_save import spc_save

class MultiROIGUI:
    def __init__(self, master, stack):
        self.master = tk.Toplevel(master)
        self.master.title("Multi-ROI Selection & Extraction")
        self.stack = stack
        self.nx, self.ny, self.nz = stack['d'].shape
        self.z_axis = stack['z']
        
        self.rois = [] # List of {'type': 'rect'|'poly', 'path': Path, 'color': color, 'artist': artist}
        self.current_roi_idx = 0 # To track color/buffer index (1-9)
        
        self._setup_ui()
        self._setup_plot()
        
        self.selector = None
        self.mode = tk.StringVar(value="none")
        
    def _setup_ui(self):
        self.ctrl_frame = tk.Frame(self.master)
        self.ctrl_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)
        
        tk.Label(self.ctrl_frame, text="ROI Selection Mode:", font=("Arial", 10, "bold")).pack(pady=(0, 5))
        
        self.rect_btn = tk.Button(self.ctrl_frame, text="Add Rectangle", command=self._start_rect)
        self.rect_btn.pack(fill=tk.X, pady=2)
        
        self.poly_btn = tk.Button(self.ctrl_frame, text="Add Polygon", command=self._start_poly)
        self.poly_btn.pack(fill=tk.X, pady=2)
        
        self.clear_btn = tk.Button(self.ctrl_frame, text="Clear All ROIs", command=self._clear_rois)
        self.clear_btn.pack(fill=tk.X, pady=10)
        
        ttk.Separator(self.ctrl_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        self.extract_btn = tk.Button(self.ctrl_frame, text="Extract & Plot", command=self._extract_spectra, bg="#e1f5fe")
        self.extract_btn.pack(fill=tk.X, pady=2)
        
        self.save_spc_btn = tk.Button(self.ctrl_frame, text="Save Spectra", command=self._save_spectra)
        self.save_spc_btn.pack(fill=tk.X, pady=2)
        
        ttk.Separator(self.ctrl_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=5)
        
        self.save_map_btn = tk.Button(self.ctrl_frame, text="Save ROI Map", command=self._save_roi_map)
        self.save_map_btn.pack(fill=tk.X, pady=2)
        
        self.load_map_btn = tk.Button(self.ctrl_frame, text="Read ROI Map", command=self._load_roi_map)
        self.load_map_btn.pack(fill=tk.X, pady=2)
        
        self.close_btn = tk.Button(self.ctrl_frame, text="Close", command=self.master.destroy)
        self.close_btn.pack(side=tk.BOTTOM, fill=tk.X, pady=5)

    def _setup_plot(self):
        self.fig, self.ax = plt.subplots(figsize=(7, 7))
        self.canvas = FigureCanvasTkAgg(self.fig, master=self.master)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # Display Average Image
        avg_img = np.mean(self.stack['d'], axis=2)
        self.img_artist = self.ax.imshow(avg_img.T, origin='lower', cmap='gray', aspect='equal',
                                         extent=[self.stack['x'][0], self.stack['x'][-1], 
                                                 self.stack['y'][0], self.stack['y'][-1]])
        self.ax.set_title(f"Select ROIs: {self.stack.get('dl', 'Stack')}")
        self.ax.set_xlabel(self.stack.get('xl', 'X'))
        self.ax.set_ylabel(self.stack.get('yl', 'Y'))
        
        self.toolbar = NavigationToolbar2Tk(self.canvas, self.master)
        self.canvas.draw()

    def _get_next_color(self):
        # Match buffer colors 1-9
        self.current_roi_idx += 1
        buf_num = ((self.current_roi_idx - 1) % 9) + 1
        color = BUFFER_COLORS.get(buf_num, 'blue')
        return color

    def _start_rect(self):
        self._cancel_selector()
        props = dict(edgecolor='red', linewidth=2, fill=False)
        self.selector = RectangleSelector(self.ax, self._on_rect_select, useblit=True,
                                         button=[1], minspanx=1, minspany=1, spancoords='data',
                                         interactive=True, props=props)
        self.selector.set_visible(True)
        self.master.config(cursor="cross")

    def _start_poly(self):
        self._cancel_selector()
        props = dict(color='red', linewidth=2)
        self.selector = PolygonSelector(self.ax, self._on_poly_select, useblit=True, props=props)
        self.master.config(cursor="cross")

    def _cancel_selector(self):
        if self.selector:
            self.selector.set_visible(False)
            self.selector = None
        self.master.config(cursor="")

    def _on_rect_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata
        x2, y2 = erelease.xdata, erelease.ydata
        
        # Define Path
        verts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
        path = Path(verts)
        
        color = self._get_next_color()
        # Draw permanent rectangle
        rect = plt.Rectangle((min(x1, x2), min(y1, y2)), abs(x2-x1), abs(y2-y1),
                            fill=False, color=color, linewidth=2)
        self.ax.add_patch(rect)
        
        self.rois.append({'type': 'rect', 'path': path, 'color': color, 'artist': rect})
        self.canvas.draw()
        self._cancel_selector()

    def _on_poly_select(self, verts):
        if len(verts) < 3: return
        path = Path(verts)
        color = self._get_next_color()
        
        poly = plt.Polygon(verts, fill=False, color=color, linewidth=2)
        self.ax.add_patch(poly)
        
        self.rois.append({'type': 'poly', 'path': path, 'color': color, 'artist': poly})
        self.canvas.draw()
        self._cancel_selector()

    def _clear_rois(self):
        for roi in self.rois:
            roi['artist'].remove()
        self.rois = []
        self.current_roi_idx = 0
        self.canvas.draw()

    def _extract_spectra(self):
        if not self.rois:
            messagebox.showwarning("Extract", "No ROIs defined.")
            return
            
        # Create grid of points in data coordinates
        # Map pixels to physical coordinates
        x_mesh, y_mesh = np.meshgrid(self.stack['x'], self.stack['y'], indexing='ij')
        points = np.vstack((x_mesh.flatten(), y_mesh.flatten())).T
        
        extracted_results = []
        
        for i, roi in enumerate(self.rois):
            mask = roi['path'].contains_points(points).reshape((self.nx, self.ny))
            if not np.any(mask):
                messagebox.showwarning("Warning", f"ROI {i+1} covers no data pixels.")
                continue
            
            # Extract mean spectrum from 3D data
            # stack['d'] is (nx, ny, nz)
            roi_data = self.stack['d'][mask, :] # returns (n_pixels_in_mask, nz)
            mean_spec = np.mean(roi_data, axis=0)
            
            extracted_results.append({
                'label': f"ROI {i+1}",
                'color': roi['color'],
                'd': mean_spec
            })
            
        if extracted_results:
            self._show_plot_window(extracted_results)

    def _show_plot_window(self, results):
        plot_win = tk.Toplevel(self.master)
        plot_win.title("Extracted ROI Spectra")
        
        fig, ax = plt.subplots(figsize=(8, 5))
        for res in results:
            ax.plot(self.z_axis, res['d'], label=res['label'], color=res['color'])
        
        ax.set_xlabel(self.stack.get('zl', 'Energy'))
        ax.set_ylabel("Intensity")
        ax.set_title("Multi-ROI Extraction")
        ax.legend()
        ax.grid(True)
        
        canvas = FigureCanvasTkAgg(fig, master=plot_win)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        Toolbar = NavigationToolbar2Tk(canvas, plot_win)
        canvas.draw()

    def _save_spectra(self):
        if not self.rois: return
        
        base_name = simpledialog.askstring("Save Spectra", "Enter base name for spectra:", initialvalue="comp")
        if not base_name: return
        
        # Determine energy for sorting/labeling if needed, but standard asks for name.
        # We'll extract and save.
        
        x_mesh, y_mesh = np.meshgrid(self.stack['x'], self.stack['y'], indexing='ij')
        points = np.vstack((x_mesh.flatten(), y_mesh.flatten())).T
        
        save_dir = os.path.dirname(self.stack.get('path', ''))
        if not save_dir:
            save_dir = AXIS_STATE.get('DefPath', os.getcwd())
        
        for i, roi in enumerate(self.rois):
            mask = roi['path'].contains_points(points).reshape((self.nx, self.ny))
            if not np.any(mask): continue
            
            mean_spec = np.mean(self.stack['d'][mask, :], axis=0)
            
            s_out = {
                't': '1d', 'x': self.z_axis, 'd': mean_spec,
                'xl': self.stack.get('zl', 'Energy'), 'yl': 'Intensity',
                'dl': f"{base_name}_comp{i+1}"
            }
            
            filename = f"{base_name}_comp{i+1}.txt"
            filepath = os.path.join(save_dir, filename)
            
            # Use spc_save if available
            spc_save(s_out, filename=filepath)
            print(f"Saved: {filepath}")
            
        messagebox.showinfo("Saved", f"Extracted {len(self.rois)} spectra with base name '{base_name}'")

    def _save_roi_map(self):
        if not self.rois: return
        
        filename = filedialog.asksaveasfilename(title="Save ROI Map", defaultextension=".axb",
                                              initialdir=AXIS_STATE.get('DefPath'),
                                              filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")])
        if not filename: return
        
        # Create label image
        # 0 = bg, 1 = ROI 1, etc.
        label_map = np.zeros((self.nx, self.ny), dtype=int)
        
        x_mesh, y_mesh = np.meshgrid(self.stack['x'], self.stack['y'], indexing='ij')
        points = np.vstack((x_mesh.flatten(), y_mesh.flatten())).T
        
        for i, roi in enumerate(self.rois):
            mask = roi['path'].contains_points(points).reshape((self.nx, self.ny))
            label_map[mask] = i + 1
            
        s_map = {
            't': '2d',
            'd': label_map.astype(np.float32),
            'x': self.stack['x'],
            'y': self.stack['y'],
            'xl': self.stack.get('xl', 'X'),
            'yl': self.stack.get('yl', 'Y'),
            'dl': "ROI Map"
        }
        
        axb_save(s_map, filename)
        messagebox.showinfo("Saved", f"ROI Map saved to {filename}")

    def _load_roi_map(self, filename=None):
        if not filename:
            filename = filedialog.askopenfilename(title="Open ROI Map", filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")])
        if not filename: return
        
        data = axb_load(filename=filename)
        if not data or data.get('t') != '2d':
            messagebox.showerror("Error", "Selected file is not a valid 2D AXIS binary map.")
            return
            
        if data['d'].shape != (self.nx, self.ny):
            messagebox.showerror("Error", f"ROI Map dimensions {data['d'].shape} do not match stack dimensions {(self.nx, self.ny)}.")
            return
            
        self._clear_rois()
        
        labels = np.unique(data['d'].astype(int))
        for lab in labels:
            if lab == 0: continue
            
            mask = (data['d'].astype(int) == lab)
            
            # Use current_roi_idx to determine color (lab is usually index+1)
            # We'll set current_roi_idx to lab - 1 so _get_next_color returns lab color.
            self.current_roi_idx = lab - 1
            color = self._get_next_color()
            
            # Add a pseudo-ROI from mask
            self.rois.append({
                'type': 'mask',
                'mask': mask,
                'color': color,
                'artist': self.ax.contour(self.stack['x'], self.stack['y'], mask.T, [0.5], colors=[color], origin='lower')
            })
            
        self.canvas.draw()
        messagebox.showinfo("Loaded", f"Loaded ROI Map from {filename}. {len(self.rois)} regions found.")

    def _extract_spectra_from_masks(self):
        # Helper for masks loaded from file
        pass

    # Override extraction logic to handle 'mask' type as well
    def _extract_spectra(self):
        if not self.rois:
            messagebox.showwarning("Extract", "No ROIs defined.")
            return
            
        x_mesh, y_mesh = np.meshgrid(self.stack['x'], self.stack['y'], indexing='ij')
        points = np.vstack((x_mesh.flatten(), y_mesh.flatten())).T
        
        extracted_results = []
        
        for i, roi in enumerate(self.rois):
            if 'mask' in roi:
                mask = roi['mask']
            else:
                mask = roi['path'].contains_points(points).reshape((self.nx, self.ny))
                
            if not np.any(mask):
                continue
            
            roi_data = self.stack['d'][mask, :]
            mean_spec = np.mean(roi_data, axis=0)
            
            extracted_results.append({
                'label': f"ROI {i+1}",
                'color': roi['color'],
                'd': mean_spec
            })
            
        if extracted_results:
            self._show_plot_window(extracted_results)

def launch_multi_roi(stack, master):
    return MultiROIGUI(master, stack)
