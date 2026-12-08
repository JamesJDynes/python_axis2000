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
from tkinter import messagebox, simpledialog, filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector, Cursor
import copy
import os

from axis_com import AXIS_STATE, BUFFER_COLORS
from plotbuf import PlotBuf
from ax_overplot import OverplotDialog
from ax_spectra_ops import SpectraOpsDialog
from ax_image_ops import ImageOpsDialog
from ax_rgb_composite import RGBCompositeDialog
from axis_log import log
from ax_calibration import CalibrationDialog

class AxisAppMixin1:
    def _plot_overlaid(self, buffers, rescale=False, offset=0, scale_factor=None, single_buffer=None):
        if 'overplot_list' not in AXIS_STATE:
            AXIS_STATE['overplot_list'] = []
        if 'overplot_configs' not in AXIS_STATE:
            AXIS_STATE['overplot_configs'] = {}
            
        cur_buf = AXIS_STATE['CurBuf']
        
        if single_buffer is None:
            AXIS_STATE['overplot_list'] = list(buffers)
            AXIS_STATE['overplot_configs'] = {
                b: {'offset': offset, 'scale_factor': scale_factor, 'rescale': rescale}
                for b in buffers
            }
        else:
            if single_buffer not in AXIS_STATE['overplot_list']:
                AXIS_STATE['overplot_list'].append(single_buffer)
            AXIS_STATE['overplot_configs'][single_buffer] = {
                'offset': offset,
                'scale_factor': scale_factor,
                'rescale': rescale
            }
            # Re-order to match selected order if available
            order = AXIS_STATE.get('overplot_selected_order')
            if order:
                AXIS_STATE['overplot_list'] = [b for b in order if b in AXIS_STATE['overplot_list']]
            
        PlotBuf(cur_buf)

    def _open_overplot_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d':
            messagebox.showwarning("Overplot", "Current buffer must contain a 1D spectrum.")
            return
        OverplotDialog(self.master, cur_buf, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_overplot)

    def _do_overplot(self, selected_buffers, mode, rescale):
        if not selected_buffers:
            # Clear overplot completely if no buffers are selected
            AXIS_STATE['overplot_list'] = []
            AXIS_STATE['overplot_configs'] = {}
            PlotBuf(AXIS_STATE['CurBuf'])
            log("Cleared overplot spectra.")
            return

        old_list = AXIS_STATE.get('overplot_list', [])
        old_configs = AXIS_STATE.get('overplot_configs', {})

        # Keep configs only for buffers that are still selected
        new_list = [b for b in selected_buffers if b in old_list]
        new_configs = {b: old_configs[b] for b in selected_buffers if b in old_configs}

        if mode == "standard":
            # For standard mode, reset configs of selected buffers to standard
            AXIS_STATE['overplot_mode'] = None
            AXIS_STATE['overplot_buffers'] = []
            AXIS_STATE['overplot_clicks'] = []
            AXIS_STATE['overplot_list'] = selected_buffers
            AXIS_STATE['overplot_configs'] = {
                b: {'offset': 0, 'scale_factor': None, 'rescale': rescale}
                for b in selected_buffers
            }
            PlotBuf(AXIS_STATE['CurBuf'])
            log(f"Overplotted buffers {selected_buffers}")
        elif mode in ("shift", "scale_shift"):
            # Determine which buffers in selected_buffers need to be newly aligned
            buffers_to_align = [b for b in selected_buffers if b not in old_configs]
            
            # Store the full selection order
            AXIS_STATE['overplot_selected_order'] = selected_buffers
            
            # Update state with existing/preserved ones first
            AXIS_STATE['overplot_list'] = new_list
            AXIS_STATE['overplot_configs'] = new_configs
            
            if not buffers_to_align:
                # No new alignment needed, just update the layout order and replot
                AXIS_STATE['overplot_list'] = selected_buffers
                AXIS_STATE['overplot_mode'] = None
                AXIS_STATE['overplot_buffers'] = []
                PlotBuf(AXIS_STATE['CurBuf'])
                log(f"Updated overplot layout: {selected_buffers}")
                return
                
            # There are new buffers to align!
            AXIS_STATE['overplot_mode'] = mode
            AXIS_STATE['overplot_buffers'] = buffers_to_align
            AXIS_STATE['overplot_current_idx'] = 0
            AXIS_STATE['overplot_clicks'] = []
            
            buf_idx = buffers_to_align[0]
            if mode == 'shift':
                messagebox.showinfo("Shift Mode", f"Click on the plot to place the MINIMUM for Buffer {buf_idx}.")
                log(f"Shift Mode: Waiting for click for Buffer {buf_idx}...")
            elif mode == 'scale_shift':
                messagebox.showinfo("Scale & Shift Mode", f"Buffer {buf_idx}:\n1. Click for MINIMUM.\n2. Click for MAXIMUM.")
                log(f"Scale & Shift Mode: Waiting for clicks for Buffer {buf_idx}...")

    def _open_spectra_math(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d':
            messagebox.showwarning("Math", "Current buffer must contain a 1D spectrum.")
            return
        SpectraOpsDialog(self.master, cur_buf, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_spectra_math)

    def _do_spectra_math(self, op, target_buf, const_val):
        cur_buf = AXIS_STATE['CurBuf']
        s1 = AXIS_STATE['Data'][cur_buf]
        d1 = s1['d']
        x1 = s1['x']
        
        if "Constant" in op:
            x_new = x1
            if op == "Add Constant": d_new = d1 + const_val; label_suffix = f"+ {const_val}"
            elif op == "Subtract Constant": d_new = d1 - const_val; label_suffix = f"- {const_val}"
            elif op == "Multiply Constant": d_new = d1 * const_val; label_suffix = f"* {const_val}"
            elif op == "Divide Constant":
                if const_val == 0: messagebox.showerror("Error", "Cannot divide by zero."); return
                d_new = d1 / const_val; label_suffix = f"/ {const_val}"
        else:
            s2 = AXIS_STATE['Data'][target_buf]
            d2 = s2['d']
            x2 = s2['x']
            x_min = max(np.min(x1), np.min(x2))
            x_max = min(np.max(x1), np.max(x2))
            if x_max <= x_min: messagebox.showerror("Error", "Spectra do not overlap."); return
            mask1 = (x1 >= x_min) & (x1 <= x_max)
            x_new = x1[mask1]
            d1_sub = d1[mask1]
            d2_interp = np.interp(x_new, x2, d2)
            
            if op == "Add": d_new = d1_sub + d2_interp; label_suffix = f"+ Buf {target_buf}"
            elif op == "Subtract": d_new = d1_sub - d2_interp; label_suffix = f"- Buf {target_buf}"
            elif op == "Multiply": d_new = d1_sub * d2_interp; label_suffix = f"* Buf {target_buf}"
            elif op == "Divide":
                with np.errstate(divide='ignore', invalid='ignore'): d_new = d1_sub / d2_interp
                d_new = np.nan_to_num(d_new, nan=0.0, posinf=0.0, neginf=0.0)
                label_suffix = f"/ Buf {target_buf}"
        
        new_struct = copy.deepcopy(s1)
        new_struct['d'] = d_new
        new_struct['x'] = x_new
        new_struct['dl'] = f"{s1.get('dl', '')} {label_suffix}"
        if 'source_buf' in new_struct: del new_struct['source_buf']
        
        AXIS_STATE['Data'][0] = new_struct
        AXIS_STATE['Label'][0] = f" 0  {new_struct['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        self._update_zoom_fields()
        log(f"Math Operation: {op} -> Result in Buffer 0")

    def _open_image_math(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '2d':
            messagebox.showwarning("Math", "Current buffer must contain a 2D image.")
            return
        ImageOpsDialog(self.master, cur_buf, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_image_math)

    def _do_image_math(self, op, target_buf, const_val):
        cur_buf = AXIS_STATE['CurBuf']
        s1 = AXIS_STATE['Data'][cur_buf]
        d1 = s1['d']
        
        if "Constant" in op:
            if op == "Add Constant": d_new = d1 + const_val; label_suffix = f"+ {const_val}"
            elif op == "Subtract Constant": d_new = d1 - const_val; label_suffix = f"- {const_val}"
            elif op == "Multiply Constant": d_new = d1 * const_val; label_suffix = f"* {const_val}"
            elif op == "Divide Constant":
                if const_val == 0: messagebox.showerror("Error", "Cannot divide by zero."); return
                d_new = d1 / const_val; label_suffix = f"/ {const_val}"
        else:
            s2 = AXIS_STATE['Data'][target_buf]
            d2 = s2['d']
            
            if d1.shape != d2.shape:
                messagebox.showerror("Error", f"Image dimensions do not match.\n{d1.shape} vs {d2.shape}")
                return
            
            if op == "Add": d_new = d1 + d2; label_suffix = f"+ Buf {target_buf}"
            elif op == "Subtract": d_new = d1 - d2; label_suffix = f"- Buf {target_buf}"
            elif op == "Multiply": d_new = d1 * d2; label_suffix = f"* Buf {target_buf}"
            elif op == "Divide":
                with np.errstate(divide='ignore', invalid='ignore'): d_new = d1 / d2
                d_new = np.nan_to_num(d_new, nan=0.0, posinf=0.0, neginf=0.0)
                label_suffix = f"/ Buf {target_buf}"
        
        new_struct = copy.deepcopy(s1)
        new_struct['d'] = d_new
        new_struct['dl'] = f"{s1.get('dl', '')} {label_suffix}"
        if 'source_buf' in new_struct: del new_struct['source_buf']
        
        AXIS_STATE['Data'][0] = new_struct
        AXIS_STATE['Label'][0] = f" 0  {new_struct['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        self._update_zoom_fields()
        log(f"Image Math: {op} -> Result in Buffer 0")

    def _open_rgb_dialog(self):
        RGBCompositeDialog(self.master, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_rgb_composite)

    def _do_rgb_composite(self, r_idx, g_idx, b_idx):
        r_data = AXIS_STATE['Data'][r_idx]['d']
        g_data = AXIS_STATE['Data'][g_idx]['d']
        b_data = AXIS_STATE['Data'][b_idx]['d']
        if r_data.shape != g_data.shape or r_data.shape != b_data.shape:
            messagebox.showerror("Error", "Image dimensions do not match.")
            return
        def normalize(arr):
            mn, mx = np.min(arr), np.max(arr)
            if mx - mn == 0: return np.zeros_like(arr)
            return (arr - mn) / (mx - mn)
        r_norm = normalize(r_data)
        g_norm = normalize(g_data)
        b_norm = normalize(b_data)
        rgb = np.dstack((r_norm.T, g_norm.T, b_norm.T))
        from matplotlib.backends.backend_tkagg import NavigationToolbar2Tk
        from PIL import Image

        top = tk.Toplevel(self.master)
        top.title(f"RGB Composite (R:{r_idx}, G:{g_idx}, B:{b_idx})")
        fig = plt.Figure(figsize=(6, 6))
        ax = fig.add_subplot(111)
        ax.imshow(rgb, origin='lower', aspect='equal')
        ax.set_title("RGB Composite")
        ax.axis('off')
        canvas = FigureCanvasTkAgg(fig, master=top)
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        canvas.draw()

        def save_rgb_tiff():
            """Save the RGB float array as a TIFF or PNG."""
            filename = filedialog.asksaveasfilename(
                title="Save RGB Image",
                defaultextension=".tif",
                filetypes=[
                    ("TIFF image", "*.tif *.tiff"),
                    ("PNG image", "*.png"),
                    ("All files", "*.*")
                ]
            )
            if not filename:
                return
            try:
                # rgb is (height, width, 3) float [0,1].
                # TIFF: no flipud — aXis reads it back with origin='lower' which corrects orientation.
                # PNG: add flipud so external viewers (row 0 = top) match the aXis display.
                ext = os.path.splitext(filename)[1].lower()
                if ext in ('.png',):
                    img_array = (np.flipud(rgb) * 255).astype(np.uint8)
                else:
                    img_array = (rgb * 255).astype(np.uint8)
                Image.fromarray(img_array, mode='RGB').save(filename)
                log(f"Saved RGB image to {filename}")
                messagebox.showinfo("Saved", f"RGB image saved to:\n{filename}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save: {e}")

        btn_frame = tk.Frame(top)
        btn_frame.pack(pady=4)
        tk.Button(btn_frame, text="Save TIFF / PNG", command=save_rgb_tiff,
                  bg="#c8e6c9", width=18).pack(side=tk.LEFT, padx=8)
        tk.Button(btn_frame, text="Close", command=top.destroy,
                  width=10).pack(side=tk.LEFT, padx=8)

        log(f"Created RGB Composite from Buffers {r_idx}, {g_idx}, {b_idx}")


    def _open_calibration_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d':
            messagebox.showwarning("Calibration", "Current buffer must contain a 1D spectrum.")
            return
        if AXIS_STATE.get('calibration_dialog'):
            try: AXIS_STATE['calibration_dialog'].destroy()
            except: pass
        dialog = CalibrationDialog(self.master, self._apply_calibration)
        AXIS_STATE['calibration_dialog'] = dialog

    def _apply_calibration(self, axis, scale, offset):
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        new_data = copy.deepcopy(data)
        if axis == 'x':
            new_data['x'] = new_data['x'] * scale + offset
            new_data['dl'] += f" (X Cal: *{scale:.4f} +{offset:.4f})"
            log(f"Applied X Calibration: Scale={scale:.4f}, Offset={offset:.4f}")
        elif axis == 'y':
            new_data['d'] = new_data['d'] * scale + offset
            new_data['dl'] += f" (Y Cal: *{scale:.4f} +{offset:.4f})"
            log(f"Applied Y Calibration: Scale={scale:.4f}, Offset={offset:.4f}")
        if 'source_buf' in new_data: del new_data['source_buf']
        AXIS_STATE['Data'][0] = new_data
        AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        self._update_zoom_fields()
