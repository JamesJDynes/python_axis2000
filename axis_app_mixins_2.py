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
from tkinter import messagebox, simpledialog, filedialog, ttk
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector, PolygonSelector, EllipseSelector, Cursor
from matplotlib.path import Path
import copy
import os
import re
import io
try:
    from PIL import Image
except ImportError:
    Image = None

from axis_com import AXIS_STATE, BUFFER_COLORS
FERRIHYDRITE_COLOR = '#8B3103'
from plotbuf import PlotBuf
from ax_overplot import OverplotDialog
from ax_spectra_ops import SpectraOpsDialog
from ax_rgb_composite import RGBCompositeDialog
from axis_log import log
from ax_zoom_dialog import ZoomDialog
from ncb_load import ncb_load
from ncb_save import ncb_save
from axb_load import axb_load
from read_raw_image import read_raw_image
from tif_load import tif_load
from spc_load import spc_load
from spc_save import spc_save
from ax_file_load import ax_file_load
from ax_sdf import ax_sdf
from ax_nexus import ax_nexus

def _create_smart_callout(ax, label, x_pt, y_pt, z_pt=None, bg_color='gold', border_color='black'):
    """
    Computes smart callout offsets and horizontal/vertical text alignments
    so callout text boxes stay 100% inside the visible plot area.
    """
    if not ax: return None
    try:
        xlim = sorted(ax.get_xlim())
        ylim = sorted(ax.get_ylim())
        x_min, x_max = xlim[0], xlim[1]
        y_min, y_max = ylim[0], ylim[1]
        
        dx_span = x_max - x_min if x_max != x_min else 1.0
        dy_span = y_max - y_min if y_max != y_min else 1.0
        
        x_frac = (x_pt - x_min) / dx_span
        y_frac = (y_pt - y_min) / dy_span
        
        ha = 'right' if x_frac > 0.60 else 'left'
        off_x = -12 if ha == 'right' else 12
        
        va = 'top' if y_frac > 0.65 else 'bottom'
        off_y = -12 if va == 'top' else 12
        
        if z_pt is not None:
            text_str = f"{label}: {x_pt:.2f}, {z_pt:.4f}"
        else:
            text_str = f"{label}: ({x_pt:.2f}, {y_pt:.2f})"
            
        return ax.annotate(
            text_str,
            xy=(x_pt, y_pt),
            xytext=(off_x, off_y),
            textcoords="offset points",
            ha=ha,
            va=va,
            fontsize=9,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc=bg_color, ec=border_color, alpha=0.9),
            zorder=15
        )
    except Exception:
        return None
from axb_save import axb_save
from ax_9pad import ax_9pad
from ax_calibration import CalibrationDialog
from ax_stack_fit import StackFitDialog
from ax_svd import run_svd_stack_mapping, SVDDialog
from ax_clip_dialog import ClipNumericalDialog, ClipHistogramDialog
from ax_mask_dialog import GenerateMaskDialog
from peem_load import peem_load
from img_save import img_save
from img_load import img_load
from ax_sf_dialog import ScatteringFactorsDialog
from ax_regress_spectra import ax_regress_spectra
from ax_multi_roi import launch_multi_roi
from ax_stack_ops import launch_stack_ops
from ax_sgm_stack_load import ax_sgm_stack_load
from ax_write_xas import ax_write_xas
from ax_csv_save import save_as_csv
from scipy.ndimage import rotate
from scipy.signal import savgol_filter
from ax_image_repair import ImageRepairDialog, repair_line, repair_point, repair_region, auto_despike

class AxisAppMixin2:
    def _open_stack_fit(self):
        stack = AXIS_STATE.get('Stack')
        use_current = False
        if stack:
            use_current = messagebox.askyesno("Select Stack", "Use currently loaded stack?")
        
        if not use_current:
            stack = ncb_load()
            if not stack or stack.get('t') != '3d':
                return
        
        ref_spectra = []
        
        # Ask to load from PAR file
        use_par = messagebox.askyesno("Load Spectra", "Load reference spectra from a parameter (.par) file?")
        
        if use_par:
            par_file = filedialog.askopenfilename(
                title="Select Parameter File",
                filetypes=[("Parameter files", "*.par"), ("All files", "*.*")]
            )
            if par_file:
                try:
                    with open(par_file, 'r') as f:
                        lines = [line.strip() for line in f if line.strip()]
                    
                    base_dir = os.path.dirname(par_file)
                    for line in lines:
                        spec_path = line
                        if not os.path.isabs(spec_path):
                            spec_path = os.path.join(base_dir, spec_path)
                        
                        if os.path.exists(spec_path):
                            spec = spc_load(filename=spec_path, silent=True)
                            if spec and spec.get('t') == '1d':
                                spec['path'] = spec_path
                                # Use filename as label
                                name = os.path.splitext(os.path.basename(spec_path))[0]
                                if not spec.get('dl') or spec.get('dl').startswith('%'):
                                     spec['dl'] = name
                                ref_spectra.append(spec)
                                log(f"Loaded ref from par: {name}")
                            else:
                                log(f"Failed to load spectrum from par: {spec_path}")
                        else:
                            log(f"Spectrum file not found: {spec_path}")
                    
                    if not ref_spectra:
                        messagebox.showerror("Error", "No valid spectra loaded from .par file.")
                        return
                        
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to read .par file: {e}")
                    return
            else:
                return # Cancelled par load
        else:
            # Manual Load
            n_refs = simpledialog.askinteger("Reference Spectra", "How many reference spectra do you want to fit?", minvalue=1, maxvalue=10)
            if not n_refs: return
            
            for i in range(n_refs):
                messagebox.showinfo("Load Spectrum", f"Please select file for Reference Spectrum {i+1}")
                # Use spc_load() directly to get correct file dialog
                spec = spc_load()
                if not spec or spec.get('t') != '1d':
                    messagebox.showerror("Error", f"Failed to load spectrum {i+1}. Aborting.")
                    return
                # Use filename as label if available
                if spec.get('path'):
                    name = os.path.splitext(os.path.basename(spec['path']))[0]
                    spec['dl'] = name
                ref_spectra.append(spec)
            
            # Ask to save PAR
            if messagebox.askyesno("Save Parameters", "Save this set of spectra to a .par file?"):
                par_save_path = filedialog.asksaveasfilename(
                    title="Save Parameter File",
                    defaultextension=".par",
                    filetypes=[("Parameter files", "*.par"), ("All files", "*.*")]
                )
                if par_save_path:
                    try:
                        with open(par_save_path, 'w') as f:
                            for spec in ref_spectra:
                                path = spec.get('path', spec.get('dl'))
                                f.write(f"{path}\n")
                        log(f"Saved parameter file: {par_save_path}")
                    except Exception as e:
                        log(f"Error saving .par file: {e}")

        # Open dialog to confirm and set options
        StackFitDialog(self.master, stack, ref_spectra, lambda swap: self._do_stack_fit_external(stack, ref_spectra, swap))

    def _open_curve_fit(self):
        """Opens the 1D Curve Fit (Linear Regression) interface."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        spc = AXIS_STATE['Data'][cur_buf]
        
        if not spc or spc.get('t') != '1d':
            messagebox.showwarning("Curve Fit", "Current buffer must contain a 1D spectrum.")
            return
            
        # Calling the refactored ax_regress_spectra
        # It handles its own sub-dialogs for file loading if needed (IDL compatible)
        # It returns a list of buffers used (original, components, constant, residuals, fit)
        result_bufs = ax_regress_spectra(spc=spc, axis=True)
        
        if result_bufs:
            self._update_buffer_labels()
            self._update_thumbnails()
            
            # User wants to "plot all the results in the buffer 0"
            # We'll use our overplot logic to show them all together.
            # result_bufs includes the start buffer (now the FIT), components, constant, and residuals.
            # We also add Buffer 0 (the ORIGINAL we just saved).
            overlay_list = [0] + result_bufs
            
            # Switch to Buffer 0
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels() # Update selection
            
            # Generate the overlay plot
            self._plot_overlaid(overlay_list)
            
            messagebox.showinfo("Fit Complete", f"Curve fit completed.\nResults stored in buffers (Residual in the last buffer).\nOriginal saved in Buffer 0.")

    def _do_stack_fit_external(self, stack, ref_spectra, swap_nx_ny=False):
        stack_d = stack['d'] # (nx, ny, nz)
        stack_z = stack['z']
        nx, ny, nz = stack_d.shape
        
        # Apply Swap if requested
        if swap_nx_ny:
            log(f"Swapping dimensions for fit: {nx}x{ny} -> {ny}x{nx}")
            flat = stack_d.flatten(order='F')
            stack_d = flat.reshape((ny, nx, nz), order='F')
            nx, ny = ny, nx
        
        n_refs = len(ref_spectra)
        A = np.zeros((nz, n_refs))
        ref_names = []
        
        log(f"DEBUG: Stack Z range: {min(stack_z):.2f} to {max(stack_z):.2f}")
        
        # --- Auto-Align Logic ---
        ref_mins = [min(s['x']) for s in ref_spectra]
        ref_maxs = [max(s['x']) for s in ref_spectra]
        avg_ref_min = np.mean(ref_mins)
        avg_ref_max = np.mean(ref_maxs)
        
        if max(stack_z) < 100 and avg_ref_min > 100:
            log(f"Warning: Stack Z appears to be indices (0-{max(stack_z)}), but refs are Energy ({avg_ref_min:.1f}-{avg_ref_max:.1f}).")
            if messagebox.askyesno("Auto-Align", f"Stack energy axis seems missing.\nAuto-align to reference range ({avg_ref_min:.1f} - {avg_ref_max:.1f} eV)?"):
                stack_z = np.linspace(avg_ref_min, avg_ref_max, nz)
                # Update global stack object so extraction works later
                stack['z'] = stack_z
                stack['zl'] = "Energy (eV)"
                log(f"Auto-aligned Stack Z to: {min(stack_z):.2f} - {max(stack_z):.2f}")
        
        for i, spec in enumerate(ref_spectra):
            ref_x = spec['x']
            ref_y = spec['d']
            # Use the label we set in _open_stack_fit (filename)
            ref_names.append(spec.get('dl', f'Ref {i+1}'))
            
            if min(ref_x) > min(stack_z) or max(ref_x) < max(stack_z):
                log(f"Warning: Ref {i+1} range does not cover stack range.")
            
            A[:, i] = np.interp(stack_z, ref_x, ref_y)
            log(f"DEBUG: A[:, {i}] mean={np.mean(A[:, i]):.4f}, std={np.std(A[:, i]):.4f}")
            
        # Revert to Reshape (F-order) as requested
        log("Preparing data for fit (Reshape F-order)...")
        S_flat = stack_d.reshape((nx*ny, nz), order='F')
        
        log("Starting Stack Fit... (this may take a moment)")
        
        try:
            c, residuals, rank, s = np.linalg.lstsq(A, S_flat.T, rcond=None)
            
            log(f"DEBUG: Coeffs shape: {c.shape}")
            
            # Reshape maps back to (n_refs, nx, ny) using F order
            maps = c.reshape((n_refs, nx, ny), order='F')
            
            # Calculate Residual Map
            recon = np.dot(A, c)
            diff = S_flat.T - recon
            rms = np.sqrt(np.mean(diff**2, axis=0))
            rms_map = rms.reshape((nx, ny), order='F')
            
            if swap_nx_ny:
                pass
            
            cur_buf = AXIS_STATE['CurBuf']
            if cur_buf == 0: cur_buf = 1
            
            # Determine base path for saving
            stack_path = stack.get('path')
            if stack_path:
                save_dir = os.path.dirname(stack_path)
                default_root = os.path.splitext(os.path.basename(stack_path))[0]
            else:
                save_dir = AXIS_STATE.get('sdf_path', '.')
                default_root = os.path.splitext(stack.get('dl', 'stack'))[0]
            
            # Ask user for root filename
            root_name = simpledialog.askstring("Save Fit Results", "Enter root filename for output maps:", initialvalue=default_root)
            if not root_name: root_name = default_root # Fallback if cancelled/empty
            
            # 1. Load Reference Spectra
            for i, spec in enumerate(ref_spectra):
                next_buf = cur_buf + i
                if next_buf > 9: next_buf = 1 + (next_buf % 9)
                
                # Ensure we store a copy so we don't modify original if it was from another buffer
                s = copy.deepcopy(spec)
                # Update DL to match ref_names for consistency
                s['dl'] = ref_names[i]
                AXIS_STATE['Data'][next_buf] = s
                AXIS_STATE['Label'][next_buf] = f" {next_buf}  {s.get('dl', f'Ref {i+1}')}"
                log(f"Loaded Ref {i+1} into Buffer {next_buf}")
                
            # Update cur_buf pointer
            cur_buf += n_refs
            
            # 2. Load Component Maps
            for i in range(n_refs):
                next_buf = cur_buf + i
                if next_buf > 9: next_buf = 1 + (next_buf % 9)
                
                # Extract spectrum name prefix (before first dash)
                spec_name_full = ref_names[i]
                if '-' in spec_name_full:
                    spec_prefix = spec_name_full.split('-')[0]
                else:
                    spec_prefix = spec_name_full # Fallback if no dash
                
                s = {
                    't': '2d',
                    'd': maps[i, :, :],
                    'x': stack['x'] if not swap_nx_ny else np.arange(nx),
                    'y': stack['y'] if not swap_nx_ny else np.arange(ny),
                    'xl': stack['xl'] if not swap_nx_ny else "X (swapped)",
                    'yl': stack['yl'] if not swap_nx_ny else "Y (swapped)",
                    'dl': f"{spec_prefix} Map"
                }
                
                AXIS_STATE['Data'][next_buf] = s
                AXIS_STATE['Label'][next_buf] = f" {next_buf}  {s['dl']}"
                log(f"Loaded {s['dl']} into Buffer {next_buf}")
                
                # Auto-Save
                try:
                    # Clean filename
                    spec_prefix_clean = "".join(c for c in spec_prefix if c.isalnum() or c in ('-', '_'))
                    filename = f"{root_name}_{spec_prefix_clean}.axb"
                    filepath = os.path.join(save_dir, filename)
                    
                    axb_save(s, filepath)
                    log(f"Auto-saved map to: {filename}")
                except Exception as e:
                    log(f"Error auto-saving map {i+1}: {e}")
            
            # Update cur_buf pointer
            cur_buf += n_refs
            
            # 3. Load Residual Map
            res_buf = cur_buf
            if res_buf > 9: res_buf = 1 + (res_buf % 9)
            
            s_res = {
                't': '2d',
                'd': rms_map,
                'x': stack['x'] if not swap_nx_ny else np.arange(nx),
                'y': stack['y'] if not swap_nx_ny else np.arange(ny),
                'xl': stack['xl'] if not swap_nx_ny else "X (swapped)",
                'yl': stack['yl'] if not swap_nx_ny else "Y (swapped)",
                'dl': "Fit Residuals (RMS)"
            }
            AXIS_STATE['Data'][res_buf] = s_res
            AXIS_STATE['Label'][res_buf] = f" {res_buf}  {s_res['dl']}"
            log(f"Loaded Residuals into Buffer {res_buf}")
            
            # Auto-Save Residual
            try:
                filename = f"{root_name}_Residual.axb"
                filepath = os.path.join(save_dir, filename)
                axb_save(s_res, filepath)
                log(f"Auto-saved residual to: {filename}")
            except Exception as e:
                log(f"Error auto-saving residual: {e}")
            
            self._update_buffer_labels()
            self._update_thumbnails()
            
            # Set current buffer to the first map
            start_buf = AXIS_STATE['CurBuf']
            if start_buf == 0: start_buf = 1
            
            target_buf = start_buf + n_refs
            if target_buf > 9: target_buf = 1 + (target_buf % 9)
            
            AXIS_STATE['CurBuf'] = target_buf
            self._update_working_buffer(target_buf)
            PlotBuf(target_buf)
            
            messagebox.showinfo("Fit Complete", "Stack fit completed.\nSpectra, Maps, and Residuals loaded and saved.")
            
        except Exception as e:
            log(f"Fit failed: {e}")
            messagebox.showerror("Error", f"Fit failed: {e}")

    def _open_stack_svd(self):
        """Opens Singular Value Decomposition (SVD) component mapping on 3D stack."""
        stack = AXIS_STATE.get('Stack')
        use_current = False
        if stack:
            use_current = messagebox.askyesno("Select Stack", "Use currently loaded stack?")
        
        if not use_current:
            stack = ncb_load()
            if not stack or stack.get('t') != '3d':
                return

        ref_spectra = []

        # Ask to load from PAR file or manual load
        use_par = messagebox.askyesno("Load Reference Spectra", "Load reference spectra from a parameter (.par) file?")
        if use_par:
            par_file = filedialog.askopenfilename(
                title="Select Parameter File",
                filetypes=[("Parameter files", "*.par"), ("All files", "*.*")]
            )
            if par_file:
                try:
                    with open(par_file, 'r') as f:
                        lines = [line.strip() for line in f if line.strip()]
                    base_dir = os.path.dirname(par_file)
                    for line in lines:
                        spec_path = line
                        if not os.path.isabs(spec_path):
                            spec_path = os.path.join(base_dir, spec_path)
                        if os.path.exists(spec_path):
                            spec = spc_load(filename=spec_path, silent=True)
                            if spec and spec.get('t') == '1d':
                                spec['path'] = spec_path
                                name = os.path.splitext(os.path.basename(spec_path))[0]
                                if not spec.get('dl') or spec.get('dl').startswith('%'):
                                    spec['dl'] = name
                                ref_spectra.append(spec)
                                log(f"Loaded ref from par: {name}")
                    if not ref_spectra:
                        messagebox.showerror("Error", "No valid reference spectra loaded from .par file.")
                        return
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to read .par file: {e}")
                    return
            else:
                return
        else:
            n_refs = simpledialog.askinteger("Reference Spectra", "How many reference spectra for SVD?", minvalue=1, maxvalue=10)
            if not n_refs: return
            for i in range(n_refs):
                messagebox.showinfo("Load Spectrum", f"Select file for Reference Spectrum {i+1}")
                spec = spc_load()
                if not spec or spec.get('t') != '1d':
                    messagebox.showerror("Error", f"Failed to load reference spectrum {i+1}. Aborting.")
                    return
                if spec.get('path'):
                    name = os.path.splitext(os.path.basename(spec['path']))[0]
                    spec['dl'] = name
                ref_spectra.append(spec)
            
            if messagebox.askyesno("Save Parameters", "Save this set of spectra to a .par file?"):
                par_save_path = filedialog.asksaveasfilename(
                    title="Save Parameter File",
                    defaultextension=".par",
                    filetypes=[("Parameter files", "*.par"), ("All files", "*.*")]
                )
                if par_save_path:
                    try:
                        with open(par_save_path, 'w') as f:
                            for spec in ref_spectra:
                                path = spec.get('path', spec.get('dl'))
                                f.write(f"{path}\n")
                        log(f"Saved parameter file: {par_save_path}")
                    except Exception as e:
                        log(f"Error saving .par file: {e}")

        SVDDialog(self.master, stack, ref_spectra, lambda pos_only, swap: self._do_stack_svd_external(stack, ref_spectra, pos_only, swap))

    def _do_stack_svd_external(self, stack, ref_spectra, pos_only=False, swap_nx_ny=False):
        n_refs = len(ref_spectra)
        
        stack_path = stack.get('path')
        if stack_path:
            save_dir = os.path.dirname(stack_path)
            default_root = os.path.splitext(os.path.basename(stack_path))[0] + "_SVD"
        else:
            save_dir = AXIS_STATE.get('sdf_path', '.')
            default_root = os.path.splitext(stack.get('dl', 'stack'))[0] + "_SVD"
            
        root_name = simpledialog.askstring("Save SVD Maps", "Enter root filename for output component maps:", initialvalue=default_root)
        if not root_name: root_name = default_root

        log("Starting SVD Component Mapping...")
        try:
            maps, rms_map, ref_names = run_svd_stack_mapping(stack, ref_spectra, pos_only=pos_only, swap_nx_ny=swap_nx_ny)
            
            cur_buf = AXIS_STATE['CurBuf']
            if cur_buf == 0: cur_buf = 1
            
            # 1. Load Reference Spectra
            for i, spec in enumerate(ref_spectra):
                next_buf = cur_buf + i
                if next_buf > 9: next_buf = 1 + (next_buf % 9)
                s = copy.deepcopy(spec)
                s['dl'] = ref_names[i]
                AXIS_STATE['Data'][next_buf] = s
                AXIS_STATE['Label'][next_buf] = f" {next_buf}  {s.get('dl', f'Ref {i+1}')}"
                log(f"Loaded Ref {i+1} into Buffer {next_buf}")

            cur_buf += n_refs

            # 2. Load Component Maps & Auto-Save .axb
            nx, ny = maps.shape[1], maps.shape[2]
            for i in range(n_refs):
                next_buf = cur_buf + i
                if next_buf > 9: next_buf = 1 + (next_buf % 9)
                
                spec_name_full = ref_names[i]
                spec_prefix = spec_name_full.split('-')[0] if '-' in spec_name_full else spec_name_full
                spec_prefix_clean = "".join(c for c in spec_prefix if c.isalnum() or c in ('-', '_'))
                
                s = {
                    't': '2d',
                    'd': maps[i, :, :],
                    'x': stack['x'] if not swap_nx_ny else np.arange(nx),
                    'y': stack['y'] if not swap_nx_ny else np.arange(ny),
                    'xl': stack['xl'] if not swap_nx_ny else "X (swapped)",
                    'yl': stack['yl'] if not swap_nx_ny else "Y (swapped)",
                    'dl': f"{spec_prefix} SVD Map"
                }
                
                AXIS_STATE['Data'][next_buf] = s
                AXIS_STATE['Label'][next_buf] = f" {next_buf}  {s['dl']}"
                log(f"Loaded SVD Map {s['dl']} into Buffer {next_buf}")
                
                try:
                    filename = f"{root_name}_{spec_prefix_clean}.axb"
                    filepath = os.path.join(save_dir, filename)
                    axb_save(s, filepath)
                    log(f"Auto-saved SVD map to: {filename}")
                except Exception as e:
                    log(f"Error saving SVD map {i+1}: {e}")

            cur_buf += n_refs

            # 3. Load Residual Map & Auto-Save .axb
            res_buf = cur_buf
            if res_buf > 9: res_buf = 1 + (res_buf % 9)
            s_res = {
                't': '2d',
                'd': rms_map,
                'x': stack['x'] if not swap_nx_ny else np.arange(nx),
                'y': stack['y'] if not swap_nx_ny else np.arange(ny),
                'xl': stack['xl'] if not swap_nx_ny else "X (swapped)",
                'yl': stack['yl'] if not swap_nx_ny else "Y (swapped)",
                'dl': "SVD Residuals (RMS)"
            }
            AXIS_STATE['Data'][res_buf] = s_res
            AXIS_STATE['Label'][res_buf] = f" {res_buf}  {s_res['dl']}"
            log(f"Loaded Residuals into Buffer {res_buf}")

            try:
                filename = f"{root_name}_Residual.axb"
                filepath = os.path.join(save_dir, filename)
                axb_save(s_res, filepath)
                log(f"Auto-saved SVD residual to: {filename}")
            except Exception as e:
                log(f"Error saving residual: {e}")

            self._update_buffer_labels()
            self._update_thumbnails()

            target_buf = (AXIS_STATE['CurBuf'] if AXIS_STATE['CurBuf'] != 0 else 1) + n_refs
            if target_buf > 9: target_buf = 1 + (target_buf % 9)
            
            AXIS_STATE['CurBuf'] = target_buf
            self._update_working_buffer(target_buf)
            PlotBuf(target_buf)

            messagebox.showinfo("SVD Complete", "SVD Component Mapping completed.\nMaps and Residuals loaded into buffers and saved to disk.")

        except Exception as e:
            log(f"SVD mapping failed: {e}")
            messagebox.showerror("Error", f"SVD mapping failed: {e}")

    def _copy_to_clipboard(self):
        """Copies the current plot image to the clipboard."""
        if Image is None:
            messagebox.showerror("Error", "Pillow (PIL) is not installed.")
            return

        fig = AXIS_STATE.get('fig_main')
        if not fig: return

        # Render figure to buffer
        buf = io.BytesIO()
        fig.savefig(buf, format='png', bbox_inches='tight', dpi=300)
        buf.seek(0)
        img = Image.open(buf)

        import sys
        import subprocess

        if sys.platform == 'darwin':
            # Mac OS clipboard logic
            try:
                import tempfile
                with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as tmp:
                    tmp_path = tmp.name
                    img.save(tmp_path, format='PNG')
                
                # Use osascript to copy the image to the clipboard
                script = f'set the clipboard to (read (POSIX file "{tmp_path}") as TIFF picture)'
                subprocess.run(['osascript', '-e', script], check=True)
                
                # Cleanup
                os.remove(tmp_path)
                
                log("Plot copied to clipboard (Mac).")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy to clipboard on Mac: {e}")
        else:
            # Windows Clipboard logic
            try:
                import win32clipboard
                
                output = io.BytesIO()
                img.convert("RGB").save(output, "BMP")
                data = output.getvalue()[14:] # Remove BMP header
                output.close()
                
                win32clipboard.OpenClipboard()
                win32clipboard.EmptyClipboard()
                win32clipboard.SetClipboardData(win32clipboard.CF_DIB, data)
                win32clipboard.CloseClipboard()
                log("Plot copied to clipboard.")
            except ImportError:
                messagebox.showwarning("Clipboard Error", "pywin32 (win32clipboard) is not installed.\nPlease install it to use this feature: pip install pywin32")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to copy to clipboard: {e}")

    def _copy_data_to_clipboard(self):
        """Copies the current buffer data as CSV text to the clipboard."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        if not data:
            messagebox.showwarning("Empty Buffer", "No data to copy.")
            return

        # Format as CSV
        try:
            output = io.StringIO()
            if data.get('t') == '1d':
                output.write(f"X ({data.get('xl', 'X')}), Y ({data.get('yl', 'Y')})\n")
                for xv, yv in zip(data['x'], data['d']):
                    output.write(f"{xv}, {yv}\n")
            elif data.get('t') == '2d':
                d = data['d']
                for row in d:
                    output.write(",".join(map(str, row)) + "\n")
            
            csv_text = output.getvalue()
            output.close()
            
            self.master.clipboard_clear()
            self.master.clipboard_append(csv_text)
            log(f"Buffer {cur_buf} data copied to clipboard as CSV.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to copy data: {e}")

    def _save_data_png(self):
        """Saves current buffer as PNG."""
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if data and data.get('t') == '2d':
            if img_save(data, format='PNG'):
                log(f"Saved Buffer {cur_buf} as PNG")
        else:
            messagebox.showwarning("Save PNG", "Current buffer must contain a 2D image.")

    def _save_data_tif(self):
        """Saves current buffer as TIFF."""
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if data and data.get('t') == '2d':
            if img_save(data, format='TIFF'):
                log(f"Saved Buffer {cur_buf} as TIFF")
        else:
            messagebox.showwarning("Save TIFF", "Current buffer must contain a 2D image.")

    def _save_data_jpg(self):
        """Saves current buffer as JPEG."""
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if data and data.get('t') == '2d':
            if img_save(data, format='JPEG'):
                log(f"Saved Buffer {cur_buf} as JPEG")
        else:
            messagebox.showwarning("Save JPEG", "Current buffer must contain a 2D image.")

    def _fix_distortion(self):
        """Transposes the current buffer's image data."""
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Fix Distortion", "Current buffer must contain a 2D image.")
            return
            
        # Transpose data
        data['d'] = data['d'].T
        
        # Swap axes
        data['x'], data['y'] = data['y'], data['x']
        data['xl'], data['yl'] = data['yl'], data['xl']
        
        data['dl'] += " (Transposed)"
        
        AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {data['dl']}"
        self._update_buffer_labels()
        PlotBuf(cur_buf)
        log(f"Transposed Buffer {cur_buf}")

    def _set_physical_dims(self):
        """Sets the physical dimensions (X/Y range) for the current stack."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Set Dims", "No stack loaded.")
            return
            
        x_range_str = simpledialog.askstring("Set Dimensions", "Enter X Range (um):")
        if not x_range_str: return
        y_range_str = simpledialog.askstring("Set Dimensions", "Enter Y Range (um):")
        if not y_range_str: return
        
        try:
            x_range = float(x_range_str)
            y_range = float(y_range_str)
            
            nx, ny, nz = stack['d'].shape
            stack['x'] = np.linspace(0, x_range, nx)
            stack['y'] = np.linspace(0, y_range, ny)
            stack['xl'] = "X (um)"
            stack['yl'] = "Y (um)"
            
            log(f"Set physical dimensions: {x_range} x {y_range} um")
            
            # Re-plot
            cur_buf = AXIS_STATE['CurBuf']
            PlotBuf(cur_buf)
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number.")

    def _set_aspect_ratio(self):
        """Sets the display aspect ratio."""
        current = AXIS_STATE.get('AspectRatio', 'auto')
        new_val = simpledialog.askstring("Set Aspect Ratio", f"Enter aspect ratio (float) or 'auto' or 'equal':\nCurrent: {current}")
        if not new_val: return
        
        if new_val.lower() in ['auto', 'equal']:
            AXIS_STATE['AspectRatio'] = new_val.lower()
        else:
            try:
                AXIS_STATE['AspectRatio'] = float(new_val)
            except ValueError:
                messagebox.showerror("Error", "Invalid input.")
                return
        
        PlotBuf(AXIS_STATE['CurBuf'])
        log(f"Aspect Ratio set to: {AXIS_STATE['AspectRatio']}")

    def _save_data_spc(self):
        """Saves the current buffer as a spectrum file."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Save Spectrum", "Current buffer must contain a 1D spectrum.")
            return
            
        # Ask for filename first
        filename = filedialog.asksaveasfilename(
            title="Save Spectrum",
            defaultextension=".txt",
            initialdir=AXIS_STATE.get('DefPath'),
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if not filename: return

        # Ask for metadata/header
        # Use existing header or label as default
        default_header = data.get('header', data.get('dl', 'Spectrum'))
        header_text = simpledialog.askstring("Spectrum Metadata", "Enter header text:", initialvalue=default_header)
        if header_text is None: return # Cancelled
        
        saved_file = spc_save(data, filename=filename, header_text=header_text)
        if saved_file:
            log(f"Saved Buffer {cur_buf} to SPC: {saved_file}")

    def _save_data_xas(self):
        """Saves current buffer as XAS."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        if data and data.get('t') == '1d':
            ax_write_xas(tmp=data)
        else:
            messagebox.showwarning("Save XAS", "Current buffer must contain a 1D spectrum.")

    def _save_data_csv(self):
        """Saves current buffer as CSV."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Save CSV", "Current buffer must contain a 1D spectrum.")
            return
            
        filename = filedialog.asksaveasfilename(
            title="Save Spectrum as CSV",
            defaultextension=".csv",
            initialdir=AXIS_STATE.get('DefPath'),
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")]
        )
        if not filename: return
        
        default_header = data.get('dl', 'Spectrum')
        header_text = simpledialog.askstring("CSV Metadata", "Enter header comment (optional):", initialvalue=default_header)
        
        saved_file = save_as_csv(data, filename=filename, header_text=header_text)
        if saved_file:
            log(f"Saved Buffer {cur_buf} to CSV: {saved_file}")

    def _view_metadata(self):
        """Displays metadata for the current buffer."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        
        if not data:
            messagebox.showinfo("Metadata", "Buffer is empty.")
            return
            
        info = f"Buffer: {cur_buf}\nLabel: {data.get('dl', '')}\nType: {data.get('t', 'Unknown')}\n"
        
        if 'header' in data:
            info += f"\nHeader:\n{data['header']}\n"
            
        if 'path' in data:
            info += f"\nSource File:\n{data['path']}\n"
            
        if data.get('t') == '3d':
            nx, ny, nz = data['d'].shape
            info += f"\nDimensions: {nx}x{ny}x{nz}\n"
            info += f"X: {data.get('xl', '')}\n"
            info += f"Y: {data.get('yl', '')}\n"
            info += f"Z: {data.get('zl', '')}\n"
            
        messagebox.showinfo("Metadata", info)

    def _convert_image_od(self):
        """Converts the current 2D image to Optical Density."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Convert to OD", "Current buffer must contain a 2D image.")
            return
            
        d = data['d']
        
        # Find max value as default I0
        i0_default = np.nanmax(d)
        
        i0_str = simpledialog.askstring("Convert to OD", f"Enter I0 value (Max={i0_default:.2f}):", initialvalue=str(i0_default))
        if not i0_str: return
        
        try:
            i0 = float(i0_str)
            if i0 <= 0:
                messagebox.showerror("Error", "I0 must be positive.")
                return
                
            # Calculate OD = -ln(I / I0)
            with np.errstate(divide='ignore', invalid='ignore'):
                ratio = d / i0
                od = -np.log(ratio)
            
            od = np.nan_to_num(od, nan=0.0, posinf=0.0, neginf=0.0)
            
            # Create new data structure
            new_data = copy.deepcopy(data)
            new_data['d'] = od
            new_data['dl'] += " (OD)"
            if 'source_buf' in new_data: del new_data['source_buf']
            
            # Store in Buffer 0
            AXIS_STATE['Data'][0] = new_data
            AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(0)
            self._update_zoom_fields()
            log(f"Converted Buffer {cur_buf} to OD (I0={i0:.2f}) -> Buffer 0")
            
        except ValueError:
            messagebox.showerror("Error", "Invalid number.")

    def _open_mask_threshold(self):
        """Opens the Threshold Mask dialog."""
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '2d':
            messagebox.showwarning("Generate Mask", "Current buffer must contain a 2D image.")
            return
        
        filename = cur_data.get('dl', 'mask')
        GenerateMaskDialog(self.master, cur_data, filename, self._save_roi_file, self._save_mask_image, self._send_mask_to_buffer)

    def _open_mask_minimum(self):
        """Opens the Minimum Mask dialog."""
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '2d':
            messagebox.showwarning("Generate Mask", "Current buffer must contain a 2D image.")
            return
            
        min_val = simpledialog.askfloat("Minimum Mask", "Enter Minimum Value:", initialvalue=0.5)
        if min_val is None: return
        
        d = cur_data['d']
        mask = d >= min_val
        
        # Ask what to do
        action = messagebox.askyesnocancel("Mask Action", "Mask generated.\nYes: Send to Buffer\nNo: Save to File\nCancel: Abort")
        if action is None: return
        
        # Create full structure for mask
        s = copy.deepcopy(cur_data)
        s['d'] = mask.astype(np.float32)
        s['dl'] = "Mask"
        if 'source_buf' in s: del s['source_buf']
        
        if action: # Send to Buffer
            buf_num = simpledialog.askinteger("Send to Buffer", "Enter buffer number (1-9):", minvalue=1, maxvalue=9)
            if buf_num:
                self._send_mask_to_buffer(buf_num, s)
        else: # Save to File
            filename = filedialog.asksaveasfilename(
                title="Save Mask Image",
                defaultextension=".axb",
                filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")]
            )
            if filename:
                self._save_mask_image(filename, s)

    def _save_roi_file(self, filename, min_val, max_val):
        try:
            with open(filename, 'w') as f:
                f.write(f"ROI Threshold\n")
                f.write(f"Min: {min_val}\n")
                f.write(f"Max: {max_val}\n")
            log(f"Saved ROI to {filename}")
        except Exception as e:
            log(f"Error saving ROI: {e}")

    def _save_mask_image(self, filename, s):
        try:
            # Save as AXB (0/1 image)
            # s is the full structure with mask data
            axb_save(s, filename)
            log(f"Saved Mask Image to {filename}")
        except Exception as e:
            log(f"Error saving Mask: {e}")

    def _send_mask_to_buffer(self, buf_num, s):
        try:
            # s is the full structure with mask data
            AXIS_STATE['Data'][buf_num] = s
            AXIS_STATE['Label'][buf_num] = f" {buf_num}  Mask"
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(buf_num)
            log(f"Sent Mask to Buffer {buf_num}")
        except Exception as e:
            log(f"Error sending mask to buffer: {e}")

    def _load_mask_to_buffer(self, filename=None, buf_num=None):
        """
        Loads a saved Mask image (.axb, .png, .tif) or ROI threshold file (.roi)
        into an aXis2000 image buffer (Buffers 1-9).
        """
        # Pre-check if any 2D image or stack is available
        has_2d_base = False
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        if 0 <= cur_buf < len(AXIS_STATE['Data']) and AXIS_STATE['Data'][cur_buf] and AXIS_STATE['Data'][cur_buf].get('t') == '2d':
            has_2d_base = True
        else:
            for b in range(1, len(AXIS_STATE['Data'])):
                if AXIS_STATE['Data'][b] and isinstance(AXIS_STATE['Data'][b], dict) and AXIS_STATE['Data'][b].get('t') == '2d':
                    has_2d_base = True
                    break
        if not has_2d_base and AXIS_STATE.get('Stack'):
            has_2d_base = True

        if not filename:
            filename = filedialog.askopenfilename(
                title="Select Mask Image (.axb) or ROI Threshold (.roi)",
                filetypes=[
                    ("Mask / ROI files", "*.axb *.roi *.png *.tif *.tiff"),
                    ("AXIS Binary Mask Image (.axb)", "*.axb"),
                    ("ROI Threshold Limits (.roi)", "*.roi"),
                    ("Graphics Mask (.png, .tif)", "*.png *.tif *.tiff"),
                    ("All files", "*.*")
                ]
            )
        if not filename or not os.path.exists(filename):
            return

        from axb_load import axb_load
        from img_load import img_load
        from tif_load import tif_load
        from plotbuf import PlotBuf

        ext = os.path.splitext(filename)[1].lower()
        data_dict = None

        if ext == '.roi':
            if not has_2d_base:
                messagebox.showwarning(
                    "2D Base Image Required for .roi Files",
                    "An .roi file contains intensity threshold limits (Min/Max), which must be applied to an active 2D image or stack.\n\n"
                    "• If you have an .axb binary mask image, you can load it directly.\n"
                    "• For .roi threshold files, please open your base 2D image (.axb) or stack FIRST, then load the .roi file."
                )
                return

            # Parse ROI threshold text file (Min: x, Max: y)
            min_val, max_val = None, None
            try:
                with open(filename, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        if line.lower().startswith('min:'):
                            min_val = float(line.split(':')[1].strip())
                        elif line.lower().startswith('max:'):
                            max_val = float(line.split(':')[1].strip())
            except Exception as e:
                messagebox.showerror("Error", f"Could not parse ROI file {filename}: {e}")
                return

            if min_val is None or max_val is None:
                messagebox.showerror("Error", f"Invalid ROI file format in {filename}. Expected 'Min:' and 'Max:' lines.")
                return

            # Find reference 2D image to apply threshold to
            ref_data = AXIS_STATE['Data'][cur_buf] if (0 <= cur_buf < len(AXIS_STATE['Data'])) else None
            ref_source = f"Buffer {cur_buf}"
            if not ref_data or ref_data.get('t') != '2d':
                for b in range(1, len(AXIS_STATE['Data'])):
                    if AXIS_STATE['Data'][b] and isinstance(AXIS_STATE['Data'][b], dict) and AXIS_STATE['Data'][b].get('t') == '2d':
                        ref_data = AXIS_STATE['Data'][b]
                        ref_source = f"Buffer {b}"
                        break

            # If no buffer image, check active stack
            if (not ref_data or ref_data.get('t') != '2d') and AXIS_STATE.get('Stack'):
                stk = AXIS_STATE['Stack']
                avg_img = np.mean(stk['d'], axis=2)
                ref_data = {
                    't': '2d',
                    'd': avg_img,
                    'x': stk.get('x', np.arange(avg_img.shape[0])),
                    'y': stk.get('y', np.arange(avg_img.shape[1])),
                    'xl': stk.get('xl', 'X'),
                    'yl': stk.get('yl', 'Y'),
                    'dl': stk.get('dl', 'Stack Average')
                }
                ref_source = "Active Stack Average"

            if not ref_data or ref_data.get('t') != '2d':
                messagebox.showerror("Error", "No active 2D image or stack available to apply ROI threshold to.")
                return

            ref_label = ref_data.get('dl', 'Image')
            log(f"Applying ROI Threshold [{min_val:.2f}, {max_val:.2f}] from {os.path.basename(filename)} to base image '{ref_label}' ({ref_source})")

            img = ref_data['d']
            mask_d = ((img >= min_val) & (img <= max_val)).astype(np.float32)

            data_dict = {
                't': '2d',
                'd': mask_d,
                'x': ref_data.get('x', np.arange(mask_d.shape[0])),
                'y': ref_data.get('y', np.arange(mask_d.shape[1])),
                'xl': ref_data.get('xl', 'X'),
                'yl': ref_data.get('yl', 'Y'),
                'dl': f"ROI ({min_val:.2f}-{max_val:.2f})",
                'path': filename
            }

        elif ext == '.axb':
            data_dict = axb_load(filename, silent=True)
        elif ext in ('.png', '.jpg', '.jpeg'):
            data_dict = img_load(filename, values=True)
        elif ext in ('.tif', '.tiff'):
            data_dict = tif_load(filename, values=True)

        if not isinstance(data_dict, dict) or data_dict.get('t') != '2d':
            messagebox.showerror("Error", f"Failed to load valid 2D mask from {filename}.")
            return

        if buf_num is None:
            default_buf = AXIS_STATE.get('CurBuf', 1)
            if default_buf == 0: default_buf = 1
            buf_num = simpledialog.askinteger(
                "Load Mask into Buffer",
                "Enter target Buffer Number (1-9):",
                initialvalue=default_buf,
                minvalue=1,
                maxvalue=9
            )

        if not buf_num:
            return

        AXIS_STATE['Data'][buf_num] = data_dict
        AXIS_STATE['Label'][buf_num] = f" {buf_num}  Mask ({os.path.basename(filename)})"
        AXIS_STATE['CurBuf'] = buf_num

        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(buf_num)
        log(f"Loaded Mask/ROI from {filename} into Buffer {buf_num}")
        messagebox.showinfo("Success", f"Loaded Mask/ROI into Buffer {buf_num}.")

    def _convert_energy_wavelength(self):
        """Converts 1D spectrum X-axis or 3D Stack Z-axis between Energy (eV) and Wavelength (nm / Å)."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        spc = AXIS_STATE['Data'][cur_buf] if (0 <= cur_buf < len(AXIS_STATE['Data'])) else None
        stack = AXIS_STATE.get('Stack')

        if not spc and not stack:
            messagebox.showwarning("Convert Energy / Wavelength", "No active 1D spectrum or 3D stack loaded.")
            return

        dlg = tk.Toplevel(self.master)
        dlg.title("Convert Energy <-> Wavelength")
        dlg.geometry("400x260")
        dlg.resizable(False, False)
        dlg.attributes('-topmost', True)

        tk.Label(dlg, text="Convert X / Z Axis Scale", font=("Arial", 11, "bold"), fg="#1565c0").pack(pady=(12, 5))

        target_desc = ""
        current_xl = "Energy (eV)"
        if spc and spc.get('t') == '1d':
            current_xl = spc.get('xl', 'Energy (eV)')
            target_desc = f"1D Spectrum in Buffer {cur_buf} ({spc.get('dl', 'Spectrum')})"
        elif stack:
            current_xl = stack.get('zl', 'Energy (eV)')
            target_desc = f"Active 3D Stack ({stack.get('dl', 'Stack')})"

        tk.Label(dlg, text=f"Target: {target_desc}\nCurrent Axis Unit: {current_xl}", font=("Arial", 8), fg="gray20").pack(pady=2)

        unit_var = tk.StringVar(value="nm")
        if "nm" in current_xl.lower() or "nanometer" in current_xl.lower():
            unit_var.set("ev")
        elif "å" in current_xl.lower() or "ang" in current_xl.lower():
            unit_var.set("ev")

        f_choice = tk.LabelFrame(dlg, text="Select Target Axis Units", font=("Arial", 8, "bold"))
        f_choice.pack(fill=tk.X, padx=15, pady=10)

        tk.Radiobutton(f_choice, text="Wavelength in Nanometers (nm)", variable=unit_var, value="nm", font=("Arial", 9)).pack(anchor='w', padx=10, pady=3)
        tk.Radiobutton(f_choice, text="Wavelength in Ångström (Å)", variable=unit_var, value="ang", font=("Arial", 9)).pack(anchor='w', padx=10, pady=3)
        tk.Radiobutton(f_choice, text="Energy in Electron-Volts (eV)", variable=unit_var, value="ev", font=("Arial", 9)).pack(anchor='w', padx=10, pady=3)

        def do_convert():
            target_unit = unit_var.get()

            def transform_arr(old_arr, new_u):
                arr = np.array(old_arr, dtype=np.float32)
                with np.errstate(divide='ignore', invalid='ignore'):
                    if new_u == "nm":
                        new_arr = 1239.84193 / arr
                        lbl = "Wavelength (nm)"
                    elif new_u == "ang":
                        new_arr = 12398.4193 / arr
                        lbl = "Wavelength (Å)"
                    else: # ev
                        new_arr = 1239.84193 / arr
                        lbl = "Energy (eV)"
                    new_arr[~np.isfinite(new_arr)] = 0.0
                return new_arr, lbl

            converted_items = []
            if spc and spc.get('t') == '1d':
                old_x = spc.get('x', [])
                if len(old_x) > 0:
                    new_x, lbl = transform_arr(old_x, target_unit)
                    spc['x'] = new_x
                    spc['xl'] = lbl
                    spc['dl'] = f"{spc.get('dl', 'Spectrum')} [{lbl}]"
                    converted_items.append(f"Buffer {cur_buf} 1D Spectrum -> {lbl}")

            if stack:
                old_z = stack.get('z', np.arange(stack['d'].shape[2]))
                if len(old_z) > 0:
                    new_z, lbl = transform_arr(old_z, target_unit)
                    stack['z'] = new_z
                    stack['zl'] = lbl
                    converted_items.append(f"3D Stack Z-Axis -> {lbl}")

            dlg.destroy()
            from plotbuf import PlotBuf
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(cur_buf)
            msg_text = "\n".join(converted_items) if converted_items else "Converted scale successfully."
            log(f"Energy/Wavelength Conversion: {msg_text}")
            messagebox.showinfo("Conversion Complete", f"Successfully converted axis units:\n\n{msg_text}")

        btn_f = tk.Frame(dlg)
        btn_f.pack(pady=5)
        tk.Button(btn_f, text="Convert", command=do_convert, bg="#c8e6c9", font=("Arial", 9, "bold"), width=12).pack(side=tk.LEFT, padx=5)
        tk.Button(btn_f, text="Cancel", command=dlg.destroy, width=10).pack(side=tk.LEFT, padx=5)

    def _open_stack_align(self):
        """Opens the Stack Alignment dialog."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Align Stack", "No stack loaded.")
            return
            
        from zstack_align import ZStackAlignGUI

        def on_apply(aligned_data, xs, ys):
            # Update stack in place in aXis2000
            new_stack = copy.deepcopy(stack)
            new_stack['d'] = aligned_data
            new_stack['dl'] += " (Aligned)"
            
            nx, ny, nz = aligned_data.shape
            if 'x' in new_stack: new_stack['x'] = new_stack['x'][:nx]
            if 'y' in new_stack: new_stack['y'] = new_stack['y'][:ny]
                
            AXIS_STATE['Stack'] = new_stack
            
            # Update currently displayed buffer if it shows a slice
            cur_buf = AXIS_STATE['CurBuf']
            if cur_buf == 0: cur_buf = 1
            
            # Show avg map for it
            avg_map = np.mean(aligned_data, axis=2)
            display_data = {'t': '2d', 'd': avg_map, 'x': new_stack['x'], 'y': new_stack['y'], 'xl': new_stack.get('xl', ''), 'yl': new_stack.get('yl', ''), 'dl': f"{new_stack['dl']} (Avg)"}
            AXIS_STATE['Data'][cur_buf] = display_data
            AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {display_data['dl']}"
            PlotBuf(cur_buf)
            
            log(f"Stack Alignment Applied. New size: {nx}x{ny}x{nz}")
            
            if messagebox.askyesno("Save Stack", "Save aligned stack?"):
                from ncb_save import ncb_save
                default_name = "stack_aligned.ncb"
                save_path = filedialog.asksaveasfilename(
                    title="Save Aligned Stack",
                    initialfile=default_name,
                    initialdir=stack.get('image_dir'),
                    defaultextension=".ncb",
                    filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
                )
                if save_path:
                    ncb_save(new_stack, save_path)
            
        align_window = tk.Toplevel(self.master)
        # Try to find energies in stack
        stack_energies = stack.get('e') if 'e' in stack else stack.get('z')
        app = ZStackAlignGUI(align_window, stack['d'], apply_callback=on_apply, filename=stack.get('dl', 'Stack'), energies=stack_energies)
        align_window.transient()

    def _do_stack_align(self, stack, mode, crop):
        pass

    # --- Linear Background Subtraction ---
    def _linear_background_start(self):
        ax = AXIS_STATE.get('ax_main')
        if not ax: return
        
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Linear BG", "Current buffer must contain a 1D spectrum.")
            return
            
        messagebox.showinfo("Linear Background", "Click START point and then END point on the spectrum.")
        
        AXIS_STATE['bg_mode'] = True
        AXIS_STATE['bg_points'] = []
        
        # Connect click event is handled in _on_plot_click

    def _calc_linear_bg(self):
        points = AXIS_STATE.get('bg_points', [])
        if len(points) != 2: return
        
        x1, y1 = points[0]
        x2, y2 = points[1]
        
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        x = data['x']
        y = data['d']
        
        # Calculate line: y = mx + c
        if x2 == x1: return # Vertical line
        m = (y2 - y1) / (x2 - x1)
        c = y1 - m * x1
        
        y_line = m * x + c
        y_new = y - y_line
        
        # Create new buffer
        new_data = copy.deepcopy(data)
        new_data['d'] = y_new
        new_data['dl'] += " (LinBG Sub)"
        
        next_buf = cur_buf + 1
        if next_buf > 9: next_buf = 1
        
        AXIS_STATE['Data'][next_buf] = new_data
        AXIS_STATE['Label'][next_buf] = f" {next_buf}  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = next_buf
        
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(next_buf)
        
        # Plot line on original buffer for feedback?
        # We can't easily draw on previous plot without replotting.
        # Let's just show result.
        
        AXIS_STATE['bg_mode'] = False
        AXIS_STATE['bg_points'] = []
        log(f"Subtracted Linear Background from Buffer {cur_buf} -> Buffer {next_buf}")

    def _open_zoom_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        ZoomDialog(self.master, cur_data, self._apply_zoom)

    def _apply_zoom(self, xmin, xmax, ymin, ymax):
        AXIS_STATE['Xrng'] = [xmin, xmax]
        AXIS_STATE['Yrng'] = [ymin, ymax]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()
        log(f"Zoom applied: X[{xmin:.2f}, {xmax:.2f}], Y[{ymin:.2f}, {ymax:.2f}]")

    def _apply_gui_zoom(self):
        try:
            ent_xmin = AXIS_STATE.get('ent_xmin')
            ent_xmax = AXIS_STATE.get('ent_xmax')
            ent_ymin = AXIS_STATE.get('ent_ymin')
            ent_ymax = AXIS_STATE.get('ent_ymax')

            if not ent_xmin or not ent_xmax or not ent_ymin or not ent_ymax:
                return

            xmin_str = ent_xmin.get().strip()
            xmax_str = ent_xmax.get().strip()
            ymin_str = ent_ymin.get().strip()
            ymax_str = ent_ymax.get().strip()

            if not (xmin_str and xmax_str and ymin_str and ymax_str):
                return

            xmin = float(xmin_str)
            xmax = float(xmax_str)
            ymin = float(ymin_str)
            ymax = float(ymax_str)

            if xmin >= xmax:
                messagebox.showerror("Error", f"X Min ({xmin}) must be less than X Max ({xmax}).")
                return
            if ymin >= ymax:
                messagebox.showerror("Error", f"Y Min ({ymin}) must be less than Y Max ({ymax}).")
                return

            self._apply_zoom(xmin, xmax, ymin, ymax)
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input. Please enter valid numbers.")

    def _apply_color_scale(self):
        """Applies color scale from GUI fields."""
        try:
            # Use AXIS_STATE to access widgets registered in axis_app.py
            ent_cmin = AXIS_STATE.get('ent_cmin')
            ent_cmax = AXIS_STATE.get('ent_cmax')
            
            if not ent_cmin or not ent_cmax: return

            cmin_str = ent_cmin.get()
            cmax_str = ent_cmax.get()
            
            if cmin_str and cmax_str:
                cmin = float(cmin_str)
                cmax = float(cmax_str)
                if cmin >= cmax:
                    messagebox.showerror("Error", "Min must be less than Max.")
                    return
                
                # Store in buffer data
                cur_buf = AXIS_STATE['CurBuf']
                data = AXIS_STATE['Data'][cur_buf]
                if data:
                    data['cmin'] = cmin
                    data['cmax'] = cmax
                
                PlotBuf(cur_buf)
                log(f"Color scale applied: {cmin:.2e} - {cmax:.2e}")
            else:
                self._reset_color_scale()
                
        except ValueError:
            messagebox.showerror("Error", "Invalid numerical input.")

    def _reset_color_scale(self):
        """Resets color scale back to original auto limits for the current buffer."""
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if data:
            if 'cmin' in data: del data['cmin']
            if 'cmax' in data: del data['cmax']
        
        PlotBuf(cur_buf)
        log(f"Color scale reset to original limits for Buffer {cur_buf}.")

    def _update_zoom_fields(self):
        """Updates zoom and color fields."""
        ax = AXIS_STATE.get('ax_main')
        if not ax: return
        
        # Zoom
        xlim = ax.get_xlim()
        ylim = ax.get_ylim()

        def _fmt_x(v):
            if v is None: return ""
            return f"{v:.2f}"

        def _fmt_y(v):
            if v is None: return ""
            abs_v = abs(v)
            if abs_v > 0 and (abs_v >= 1e6 or abs_v < 1e-4):
                return f"{v:.5e}"
            else:
                return f"{v:.5f}"

        if AXIS_STATE.get('ent_xmin'):
            AXIS_STATE['ent_xmin'].delete(0, tk.END); AXIS_STATE['ent_xmin'].insert(0, _fmt_x(xlim[0]))
            AXIS_STATE['ent_xmax'].delete(0, tk.END); AXIS_STATE['ent_xmax'].insert(0, _fmt_x(xlim[1]))
            AXIS_STATE['ent_ymin'].delete(0, tk.END); AXIS_STATE['ent_ymin'].insert(0, _fmt_y(ylim[0]))
            AXIS_STATE['ent_ymax'].delete(0, tk.END); AXIS_STATE['ent_ymax'].insert(0, _fmt_y(ylim[1]))
            
        # Color Scale
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        cur_data = AXIS_STATE.get('Data', [])[cur_buf] if 'Data' in AXIS_STATE else None
        
        ent_cmin = AXIS_STATE.get('ent_cmin')
        ent_cmax = AXIS_STATE.get('ent_cmax')
        
        if ent_cmin and ent_cmax:
            cmin = cur_data.get('actual_vmin') if isinstance(cur_data, dict) else None
            cmax = cur_data.get('actual_vmax') if isinstance(cur_data, dict) else None
            if cmin is None: cmin = AXIS_STATE.get('CMin_Actual')
            if cmax is None: cmax = AXIS_STATE.get('CMax_Actual')
            
            if cmin is not None and cmax is not None:
                try:
                    ent_cmin.delete(0, tk.END)
                    fmt_min = "{:.2e}" if (abs(cmin) >= 1000 or (abs(cmin) < 0.001 and cmin != 0)) else "{:.4g}"
                    ent_cmin.insert(0, fmt_min.format(cmin))
                    
                    ent_cmax.delete(0, tk.END)
                    fmt_max = "{:.2e}" if (abs(cmax) >= 1000 or (abs(cmax) < 0.001 and cmax != 0)) else "{:.4g}"
                    ent_cmax.insert(0, fmt_max.format(cmax))
                except Exception:
                    pass

    def _open_clip_numerical(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '2d':
            messagebox.showwarning("Clip", "Current buffer must contain a 2D image.")
            return
        ClipNumericalDialog(self.master, self._do_clip)

    def _open_clip_histogram(self):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '2d':
            messagebox.showwarning("Clip", "Current buffer must contain a 2D image.")
            return
        ClipHistogramDialog(self.master, cur_data['d'], self._do_clip)

    def _do_clip(self, min_val, max_val):
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        
        # Create copy for Buffer 0
        new_data = copy.deepcopy(data)
        d = new_data['d']
        
        # Clip image values:
        # Values below min_val are set to min_val (lowest limit -> black)
        # Values above max_val are set to max_val (highest limit -> white)
        nan_mask = np.isnan(d)
        d_clipped = np.clip(d, min_val, max_val)
        d_clipped[nan_mask] = np.nan
        new_data['d'] = d_clipped
        
        new_data['dl'] += f" (Clipped {min_val:.2f}-{max_val:.2f})"
        if 'source_buf' in new_data: del new_data['source_buf']
        
        AXIS_STATE['Data'][0] = new_data
        AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = 0
        
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        self._update_zoom_fields()
        log(f"Clipped Buffer {cur_buf} to range [{min_val:.2f}, {max_val:.2f}]")


    def _on_plot_click(self, event):
        if event.inaxes != AXIS_STATE.get('ax_main'): return
        if AXIS_STATE.get('zoom_mode_active'): return
        if AXIS_STATE.get('linescan_cid'): return
        if AXIS_STATE.get('delete_region_active'):
            self._delete_region_handle_click(event); return
        if AXIS_STATE.get('image_profile_active'):
            self._image_profile_handle_click(event); return
        if AXIS_STATE.get('rectangle_selector') and AXIS_STATE['rectangle_selector'].active: return
        if AXIS_STATE.get('stats_selector') and AXIS_STATE['stats_selector'].active: return # Don't handle click if stats selector active
        
        # Linear Background Mode
        if AXIS_STATE.get('bg_mode'):
            AXIS_STATE['bg_points'].append((event.xdata, event.ydata))
            
            # Draw high-contrast marker
            ax = AXIS_STATE.get('ax_main')
            ax.plot(event.xdata, event.ydata, 'ro', markeredgecolor='white', markeredgewidth=1.5, markersize=8)
            ax.plot(event.xdata, event.ydata, 'r+', markeredgecolor='red', markeredgewidth=2, markersize=12)
            AXIS_STATE['canvas_main'].draw()
            
            if len(AXIS_STATE['bg_points']) == 1:
                log(f"Linear Background: Point 1 set at X={event.xdata:.4f}, Y={event.ydata:.4f}. Click Point 2.")
            elif len(AXIS_STATE['bg_points']) == 2:
                # Draw line
                p1 = AXIS_STATE['bg_points'][0]
                p2 = AXIS_STATE['bg_points'][1]
                ax.plot([p1[0], p2[0]], [p1[1], p2[1]], 'r--', linewidth=1.5)
                AXIS_STATE['canvas_main'].draw()
                
                # Perform subtraction
                self._calc_linear_bg()
            return

        # Image Repair Mode
        if AXIS_STATE.get('image_repair_active'):
            repair_mode = AXIS_STATE.get('image_repair_mode')
            params = AXIS_STATE.get('image_repair_params', {})
            cur_buf = AXIS_STATE['CurBuf']
            data = AXIS_STATE['Data'][cur_buf]
            
            if not data or data.get('t') != '2d':
                messagebox.showwarning("Image Repair", "Current buffer must contain a 2D image.")
                return

            x_range, y_range = data['x'], data['y']
            
            if repair_mode == 'line':
                ori = params.get('orientation', 'H')
                method = params.get('method', 'Average')
                if ori == 'H':
                    idx = (np.abs(y_range - event.ydata)).argmin()
                else:
                    idx = (np.abs(x_range - event.xdata)).argmin()
                new_img, err = repair_line(data, idx, ori, method)
                desc = f" (Line {idx} {method} {ori})"
                
            elif repair_mode == 'point':
                ix = (np.abs(x_range - event.xdata)).argmin()
                iy = (np.abs(y_range - event.ydata)).argmin()
                method = params.get('method', 'Median')
                new_img, err = repair_point(data, ix, iy, method)
                desc = f" (Point {ix},{iy} {method})"
                
            elif repair_mode == 'region':
                if AXIS_STATE.get('repair_p1') is None:
                    AXIS_STATE['repair_p1'] = (event.xdata, event.ydata)
                    ax = AXIS_STATE.get('ax_main')
                    if ax:
                        ax.plot(event.xdata, event.ydata, 'ro', markeredgecolor='white', markeredgewidth=1.5, markersize=8)
                        ax.plot(event.xdata, event.ydata, 'r+', markeredgecolor='red', markeredgewidth=2, markersize=12)
                        AXIS_STATE['canvas_main'].draw()
                    log(f"Repair Region: Point 1 set at ({event.xdata:.3f}, {event.ydata:.3f}). Click Point 2.")
                    return
                else:
                    p1 = AXIS_STATE.pop('repair_p1')
                    p2 = (event.xdata, event.ydata)
                    ix1 = (np.abs(x_range - p1[0])).argmin()
                    ix2 = (np.abs(x_range - p2[0])).argmin()
                    iy1 = (np.abs(y_range - p1[1])).argmin()
                    iy2 = (np.abs(y_range - p2[1])).argmin()
                    
                    rect = (min(ix1, ix2), max(ix1, ix2), min(iy1, iy2), max(iy1, iy2))
                    new_img, err = repair_region(data, rect, 'Inpaint')
                    desc = f" (Region Fix {rect})"
            else: return

            if err:
                messagebox.showerror("Error", err)
                return
            
            new_struct = copy.deepcopy(data)
            new_struct['d'] = new_img
            new_struct['dl'] += desc
            if 'source_buf' in new_struct: del new_struct['source_buf']
            AXIS_STATE['Data'][0] = new_struct
            AXIS_STATE['Label'][0] = f" 0  {new_struct['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(0)
            return

        cal_dialog = AXIS_STATE.get('calibration_dialog')
        if cal_dialog and cal_dialog.winfo_exists(): cal_dialog.receive_click(event.xdata, event.ydata); return
        if AXIS_STATE.get('setting_scalebar_pos'):
            AXIS_STATE['scalebar_pos'] = (event.xdata, event.ydata); AXIS_STATE['setting_scalebar_pos'] = False; PlotBuf(AXIS_STATE['CurBuf']); return
        op_mode = AXIS_STATE.get('overplot_mode')
        if op_mode:
            buffers = AXIS_STATE['overplot_buffers']; idx = AXIS_STATE['overplot_current_idx']
            if idx >= len(buffers): AXIS_STATE['overplot_mode'] = None; return
            current_buf = buffers[idx]; clicks = AXIS_STATE['overplot_clicks']; clicks.append(event.ydata)
            if op_mode == 'shift':
                offset = clicks[0]; self._plot_overlaid(None, offset=offset, scale_factor=None, single_buffer=current_buf)
                AXIS_STATE['overplot_clicks'] = []; AXIS_STATE['overplot_current_idx'] += 1
                if AXIS_STATE['overplot_current_idx'] < len(buffers): messagebox.showinfo("Next", "Click MINIMUM.")
                else: AXIS_STATE['overplot_mode'] = None; messagebox.showinfo("Done", "Complete.")
            elif op_mode == 'scale_shift':
                if len(clicks) == 2:
                    y1, y2 = clicks; y_min = min(y1, y2); y_max = max(y1, y2); scale_range = y_max - y_min
                    self._plot_overlaid(None, offset=y_min, scale_factor=scale_range, single_buffer=current_buf)
                    AXIS_STATE['overplot_clicks'] = []; AXIS_STATE['overplot_current_idx'] += 1
                    if AXIS_STATE['overplot_current_idx'] < len(buffers): messagebox.showinfo("Next", "Click MIN/MAX.")
                    else: AXIS_STATE['overplot_mode'] = None; messagebox.showinfo("Done", "Complete.")
            return
        # Check cursor inside image data plot bounds
        ax = AXIS_STATE.get('ax_main')
        if ax:
            xlim = ax.get_xlim(); ylim = ax.get_ylim()
            x_min, x_max = sorted(xlim); y_min, y_max = sorted(ylim)
            if not (x_min <= event.xdata <= x_max and y_min <= event.ydata <= y_max):
                return

        cur_buf = AXIS_STATE.get('CurBuf', 1)
        cur_data = AXIS_STATE.get('Data', [])[cur_buf] if 'Data' in AXIS_STATE else None

        # Update X and Y intensity profile boxes & cursor displays
        self._update_profiles(event.xdata, event.ydata)

        # Retrieve current snapped coordinates from cursor labels
        z_val = 0.0
        if hasattr(self, 'dialog') and hasattr(self.dialog, 'cursor_z'):
            try:
                txt_z = self.dialog.cursor_z.cget("text")
                if isinstance(txt_z, str) and txt_z.strip():
                    z_val = float(txt_z)
            except Exception:
                pass

        x_val = event.xdata
        if hasattr(self, 'dialog') and hasattr(self.dialog, 'cursor_x'):
            try:
                txt_x = self.dialog.cursor_x.cget("text")
                if isinstance(txt_x, str) and txt_x.strip():
                    x_val = float(txt_x)
            except Exception:
                pass

        y_val = event.ydata
        if hasattr(self, 'dialog') and hasattr(self.dialog, 'cursor_y'):
            try:
                txt_y = self.dialog.cursor_y.cget("text")
                if isinstance(txt_y, str) and txt_y.strip():
                    y_val = float(txt_y)
            except Exception:
                pass

        ref_pos = AXIS_STATE.get('cursor_ref_pos')
        is_frozen = AXIS_STATE.get('diff_frozen', False)

        # Helper to clear previous drawn graphics on ax_main
        old_line = AXIS_STATE.get('diff_line')
        if old_line:
            try: old_line.remove()
            except Exception: pass
            AXIS_STATE['diff_line'] = None

        old_spec_artists = AXIS_STATE.get('spec_seg_artists', [])
        for art in old_spec_artists:
            try: art.remove()
            except Exception: pass
        AXIS_STATE['spec_seg_artists'] = []

        if ref_pos is None or is_frozen:
            # --- Click 1 OR Click 3 (Unfreeze & set new Point 1) ---
            AXIS_STATE['cursor_ref_pos'] = (x_val, y_val, z_val)
            AXIS_STATE['cursor_point2_pos'] = None
            AXIS_STATE['diff_frozen'] = False
            AXIS_STATE['frozen_diff'] = None

            if hasattr(self, 'dialog'):
                if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text="0.0000")
                if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text="0.0000")
                if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text="0.0000")

            if ax:
                artists = []
                if cur_data and isinstance(cur_data, dict) and cur_data.get('t') == '1d':
                    p1_m, = ax.plot([x_val], [z_val], 'o', color='gold', markeredgecolor='black', markeredgewidth=1.5, markersize=8, zorder=12)
                    txt1 = _create_smart_callout(ax, "P1", x_val, z_val, z_pt=z_val, bg_color='gold', border_color='black')
                    artists.extend([p1_m, txt1])
                else:
                    p1_dot, = ax.plot([x_val], [y_val], 'o', color='gold', markeredgecolor='black', markeredgewidth=2, markersize=10, zorder=12)
                    p1_plus, = ax.plot([x_val], [y_val], '+', color='black', markeredgewidth=2, markersize=14, zorder=13)
                    txt1 = _create_smart_callout(ax, "P1", x_val, y_val, z_pt=None, bg_color='gold', border_color='black')
                    artists.extend([p1_dot, p1_plus, txt1])

                AXIS_STATE['spec_seg_artists'] = artists
                if AXIS_STATE.get('canvas_main'):
                    AXIS_STATE['canvas_main'].draw()

            log(f"Point 1 reference set: X={x_val:.4f}, Y={y_val:.4f}, Z={z_val:.4f}")

        else:
            # --- Click 2: Set Point 2, calculate difference, freeze display & draw graphics ---
            rx, ry, rz = ref_pos
            dx = x_val - rx
            dy = y_val - ry
            dz = z_val - rz

            AXIS_STATE['cursor_point2_pos'] = (x_val, y_val, z_val)
            AXIS_STATE['diff_frozen'] = True
            AXIS_STATE['frozen_diff'] = (dx, dy, dz)

            if hasattr(self, 'dialog'):
                if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{dx:.4f}")
                if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{dy:.4f}")
                if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{dz:.4f}")

            if ax:
                if cur_data and isinstance(cur_data, dict) and cur_data.get('t') == '1d':
                    # --- 1D Spectrum: Highlight sub-segment in BLACK & display P1/P2 callouts ---
                    x_axis = np.array(cur_data.get('x', []))
                    d_arr = np.array(cur_data.get('d', []))
                    if len(x_axis) > 0 and len(d_arr) == len(x_axis):
                        ix1 = int(np.clip((np.abs(x_axis - rx)).argmin(), 0, len(x_axis) - 1))
                        ix2 = int(np.clip((np.abs(x_axis - x_val)).argmin(), 0, len(x_axis) - 1))
                        i_start, i_end = min(ix1, ix2), max(ix1, ix2)

                        sub_x = x_axis[i_start : i_end + 1]
                        sub_d = d_arr[i_start : i_end + 1]

                        artists = []
                        # Black segment overlay line
                        seg_line, = ax.plot(sub_x, sub_d, color='black', linewidth=2.5, zorder=10)
                        artists.append(seg_line)

                        # End point markers
                        p1_m, = ax.plot([rx], [rz], 'o', color='gold', markeredgecolor='black', markeredgewidth=1.5, markersize=8, zorder=11)
                        p2_m, = ax.plot([x_val], [z_val], 'o', color='orange', markeredgecolor='black', markeredgewidth=1.5, markersize=8, zorder=11)
                        artists.extend([p1_m, p2_m])

                        txt1 = _create_smart_callout(ax, "P1", rx, rz, z_pt=rz, bg_color='gold', border_color='black')
                        txt2 = _create_smart_callout(ax, "P2", x_val, z_val, z_pt=z_val, bg_color='orange', border_color='black')
                        artists.extend([txt1, txt2])
                        AXIS_STATE['spec_seg_artists'] = artists
                else:
                    # --- 2D Image: Draw connecting line between P1 and P2 + P2 callout ---
                    artists = AXIS_STATE.get('spec_seg_artists', [])
                    line_art, = ax.plot(
                        [rx, x_val], 
                        [ry, y_val], 
                        color='gold', 
                        linestyle='--', 
                        linewidth=2.0, 
                        zorder=10
                    )
                    p2_dot, = ax.plot([x_val], [y_val], 'o', color='orange', markeredgecolor='black', markeredgewidth=2, markersize=10, zorder=12)
                    p2_plus, = ax.plot([x_val], [y_val], '+', color='black', markeredgewidth=2, markersize=14, zorder=13)
                    txt2 = _create_smart_callout(ax, "P2", x_val, y_val, z_pt=None, bg_color='orange', border_color='black')
                    artists.extend([line_art, p2_dot, p2_plus, txt2])
                    AXIS_STATE['spec_seg_artists'] = artists
                    AXIS_STATE['diff_line'] = line_art

                if AXIS_STATE.get('canvas_main'):
                    AXIS_STATE['canvas_main'].draw()

            log(f"Point 2 set: X={x_val:.4f}, Y={y_val:.4f}, Z={z_val:.4f}. Frozen diff: dX={dx:.4f}, dY={dy:.4f}, dZ={dz:.4f}")

        # Extract spectrum ONLY if current active buffer is actually a stack slice/map
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        cur_data = AXIS_STATE.get('Data', [])[cur_buf] if 'Data' in AXIS_STATE else None
        stack = AXIS_STATE.get('Stack')
        
        is_stack_buf = cur_data and isinstance(cur_data, dict) and cur_data.get('is_stack_slice', False)
        
        if is_stack_buf and stack:
            x_phys, y_phys = event.xdata, event.ydata
            x_axis = stack['x']; y_axis = stack['y']
            x_idx = (np.abs(x_axis - x_phys)).argmin(); y_idx = (np.abs(y_axis - y_phys)).argmin()
            nx, ny, nz = stack['d'].shape
            if 0 <= x_idx < nx and 0 <= y_idx < ny:
                log(f"Extracting spectrum at ({x_idx}, {y_idx})")
                spectrum = stack['d'][x_idx, y_idx, :]; z_axis = stack['z']
                spec_struct = {'t': '1d', 'x': z_axis, 'd': spectrum, 'xl': stack.get('zl', 'Energy'), 'yl': 'Intensity', 'dl': f"Spec ({x_idx},{y_idx})"}
                next_buf = cur_buf + 1; 
                if next_buf > 9: next_buf = 1
                AXIS_STATE['Data'][next_buf] = spec_struct; AXIS_STATE['Label'][next_buf] = f" {next_buf}  {spec_struct['dl']}"
                self._update_buffer_labels(); self._update_thumbnails(); AXIS_STATE['CurBuf'] = next_buf; self._update_working_buffer(next_buf); PlotBuf(next_buf)

    def _on_mouse_move(self, event):
        """Dynamic mouse move update for coordinates, live line preview, crosshairs, and profiles."""
        if not event or event.inaxes is None or event.xdata is None or event.ydata is None:
            return
            
        x, y = event.xdata, event.ydata
        ax = AXIS_STATE.get('ax_main')
        
        # 1. Live preview line if image profile mode is active and Point 1 is set
        if AXIS_STATE.get('image_profile_active'):
            points = AXIS_STATE.get('image_profile_points', [])
            if len(points) == 1:
                p1 = points[0]
                if ax:
                    preview_line = AXIS_STATE.get('image_profile_preview_line')
                    if preview_line and preview_line in ax.lines:
                        preview_line.set_data([p1[0], x], [p1[1], y])
                    else:
                        lines = ax.plot([p1[0], x], [p1[1], y], 'r--', linewidth=1.5, alpha=0.9)
                        AXIS_STATE['image_profile_preview_line'] = lines[0]
                    canvas = AXIS_STATE.get('canvas_main')
                    if canvas and hasattr(canvas, 'draw_idle'):
                        try: canvas.draw_idle()
                        except: pass

        # 2. Status Dialog Cursor X/Y/Z Readouts & Difference Labels
        if hasattr(self, 'dialog') and self.dialog:
            try:
                if hasattr(self.dialog, 'cursor_x'): self.dialog.cursor_x.config(text=f"{x:.4f}")
                if hasattr(self.dialog, 'cursor_y'): self.dialog.cursor_y.config(text=f"{y:.4f}")
            except: pass
            
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        dataset = AXIS_STATE.get('Data', [])
        if dataset and 0 <= cur_buf < len(dataset):
            data = dataset[cur_buf]
            if data:
                if data.get('t') == '2d':
                    x_axis = data.get('x'); y_axis = data.get('y'); img_data = data.get('d')
                    if x_axis is not None and y_axis is not None and img_data is not None:
                        ix = (np.abs(x_axis - x)).argmin(); iy = (np.abs(y_axis - y)).argmin()
                        if 0 <= ix < img_data.shape[0] and 0 <= iy < img_data.shape[1]:
                            z_val = img_data[ix, iy]
                            if hasattr(self, 'dialog') and hasattr(self.dialog, 'cursor_z'):
                                try: self.dialog.cursor_z.config(text=f"{z_val:.4f}")
                                except: pass
                elif data.get('t') == '1d':
                    x_axis = data.get('x'); y_data = data.get('d')
                    if x_axis is not None and y_data is not None:
                        ix = (np.abs(x_axis - x)).argmin()
                        if 0 <= ix < len(y_data):
                            y_val = y_data[ix]
                            if hasattr(self, 'dialog') and hasattr(self.dialog, 'cursor_z'):
                                try: self.dialog.cursor_z.config(text=f"{y_val:.4f}")
                                except: pass
        ref_pos = AXIS_STATE.get('cursor_ref_pos')
        if ref_pos and hasattr(self, 'dialog') and self.dialog:
            rx, ry, rz = ref_pos; dx = x - rx; dy = y - ry
            cz = 0.0
            if hasattr(self.dialog, 'cursor_z'):
                z_text = self.dialog.cursor_z.cget("text")
                if z_text.strip(): 
                    try: cz = float(z_text)
                    except: pass
            dz = cz - rz
            try:
                if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{dx:.4f}")
                if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{dy:.4f}")
                if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{dz:.4f}")
            except: pass

        # 3. Crosshair hover overlay lines & Profile plot updates
        vline = AXIS_STATE.get('cursor_vline')
        hline = AXIS_STATE.get('cursor_hline')

        if ax and (vline is None or hline is None or getattr(vline, 'axes', None) != ax):
            vline, = ax.plot([], [], color='red', linestyle='-', linewidth=1.5, alpha=0.8, visible=False)
            hline, = ax.plot([], [], color='red', linestyle='-', linewidth=1.5, alpha=0.8, visible=False)
            AXIS_STATE['cursor_vline'] = vline
            AXIS_STATE['cursor_hline'] = hline

        if event.inaxes != ax or event.xdata is None or event.ydata is None:
            if vline and vline.get_visible(): 
                vline.set_visible(False)
                if AXIS_STATE.get('canvas_main'): AXIS_STATE['canvas_main'].draw_idle()
            if hline and hline.get_visible(): 
                hline.set_visible(False)
                if AXIS_STATE.get('canvas_main'): AXIS_STATE['canvas_main'].draw_idle()
            return

        if ax:
            xlim = ax.get_xlim(); ylim = ax.get_ylim()
            x_min, x_max = sorted(xlim); y_min, y_max = sorted(ylim)
            if not (x_min <= event.xdata <= x_max and y_min <= event.ydata <= y_max):
                if vline and vline.get_visible(): 
                    vline.set_visible(False)
                    if AXIS_STATE.get('canvas_main'): AXIS_STATE['canvas_main'].draw_idle()
                if hline and hline.get_visible(): 
                    hline.set_visible(False)
                    if AXIS_STATE.get('canvas_main'): AXIS_STATE['canvas_main'].draw_idle()
                return

            if vline and hline:
                vline.set_data([event.xdata, event.xdata], [y_min, y_max])
                hline.set_data([x_min, x_max], [event.ydata, event.ydata])
                vline.set_visible(True)
                hline.set_visible(True)
                if AXIS_STATE.get('canvas_main'): AXIS_STATE['canvas_main'].draw_idle()

        self._update_profiles(event.xdata, event.ydata)

    def _update_profiles(self, x_click=None, y_click=None):
        """
        Updates the X-profile (ax_xz) and Y-profile (ax_yz) plots as well as
        cursor and difference labels based on the click/hover coordinate.
        """
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        data = AXIS_STATE.get('Data', [])[cur_buf] if 'Data' in AXIS_STATE else None
        
        ax_main = AXIS_STATE.get('ax_main')
        ax_xz = AXIS_STATE.get('ax_xz')
        ax_yz = AXIS_STATE.get('ax_yz')
        canvas_xz = AXIS_STATE.get('canvas_xz')
        canvas_yz = AXIS_STATE.get('canvas_yz')

        if not data or not isinstance(data, dict):
            if ax_xz and canvas_xz:
                ax_xz.clear()
                canvas_xz.draw_idle()
            if ax_yz and canvas_yz:
                ax_yz.clear()
                canvas_yz.draw_idle()
            return

        if data.get('t') == '1d':
            if ax_xz and canvas_xz:
                ax_xz.clear()
                canvas_xz.draw_idle()
            if ax_yz and canvas_yz:
                ax_yz.clear()
                canvas_yz.draw_idle()

            d = np.array(data.get('d', []))
            x_axis = np.array(data.get('x', []))
            if len(d) > 0 and len(x_axis) > 0 and len(d) == len(x_axis):
                nx = len(x_axis)
                if x_click is None:
                    x_click = (x_axis[0] + x_axis[-1]) / 2.0
                
                x_idx = int(np.clip((np.abs(x_axis - x_click)).argmin(), 0, nx - 1))
                x_val = float(x_axis[x_idx])
                z_val = float(d[x_idx])
                y_val = float(y_click) if y_click is not None else z_val

                # Update Cursor UI Labels if dialog is available
                if hasattr(self, 'dialog'):
                    if hasattr(self.dialog, 'cursor_x'): self.dialog.cursor_x.config(text=f"{x_val:.4f}")
                    if hasattr(self.dialog, 'cursor_y'): self.dialog.cursor_y.config(text=f"{y_val:.4f}")
                    if hasattr(self.dialog, 'cursor_z'): self.dialog.cursor_z.config(text=f"{z_val:.4f}")

                    # Update Difference UI Labels: frozen or dynamic
                    if AXIS_STATE.get('diff_frozen') and AXIS_STATE.get('frozen_diff') is not None:
                        fdx, fdy, fdz = AXIS_STATE['frozen_diff']
                        if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{fdx:.4f}")
                        if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{fdy:.4f}")
                        if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{fdz:.4f}")
                    else:
                        ref_pos = AXIS_STATE.get('cursor_ref_pos')
                        if ref_pos and len(ref_pos) == 3:
                            rx, ry, rz = ref_pos
                            dx = x_val - rx
                            dy = y_val - ry
                            dz = z_val - rz
                            if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{dx:.4f}")
                            if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{dy:.4f}")
                            if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{dz:.4f}")
            return

        if data.get('t') != '2d':
            if ax_xz and canvas_xz:
                ax_xz.clear()
                canvas_xz.draw_idle()
            if ax_yz and canvas_yz:
                ax_yz.clear()
                canvas_yz.draw_idle()
            return

        d = data['d'] # 2D array (nx, ny)
        x_axis = np.array(data['x'])
        y_axis = np.array(data['y'])
        nx, ny = d.shape

        if x_click is None or y_click is None:
            x_click = (x_axis[0] + x_axis[-1]) / 2.0
            y_click = (y_axis[0] + y_axis[-1]) / 2.0

        x_idx = int(np.clip((np.abs(x_axis - x_click)).argmin(), 0, nx - 1))
        y_idx = int(np.clip((np.abs(y_axis - y_click)).argmin(), 0, ny - 1))
        x_val = float(x_axis[x_idx])
        y_val = float(y_axis[y_idx])
        z_val = float(d[x_idx, y_idx])

        # Update Cursor UI Labels if dialog is available
        if hasattr(self, 'dialog'):
            if hasattr(self.dialog, 'cursor_x'): self.dialog.cursor_x.config(text=f"{x_val:.4f}")
            if hasattr(self.dialog, 'cursor_y'): self.dialog.cursor_y.config(text=f"{y_val:.4f}")
            if hasattr(self.dialog, 'cursor_z'): self.dialog.cursor_z.config(text=f"{z_val:.4f}")

            # Update Difference UI Labels: frozen or dynamic
            if AXIS_STATE.get('diff_frozen') and AXIS_STATE.get('frozen_diff') is not None:
                fdx, fdy, fdz = AXIS_STATE['frozen_diff']
                if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{fdx:.4f}")
                if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{fdy:.4f}")
                if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{fdz:.4f}")
            else:
                ref_pos = AXIS_STATE.get('cursor_ref_pos')
                if ref_pos and len(ref_pos) == 3:
                    rx, ry, rz = ref_pos
                    dx = x_val - rx
                    dy = y_val - ry
                    dz = z_val - rz
                    if hasattr(self.dialog, 'diff_x'): self.dialog.diff_x.config(text=f"{dx:.4f}")
                    if hasattr(self.dialog, 'diff_y'): self.dialog.diff_y.config(text=f"{dy:.4f}")
                    if hasattr(self.dialog, 'diff_z'): self.dialog.diff_z.config(text=f"{dz:.4f}")

        # Compute exact shrunken image plot box bounds from ax_main
        left_frac, width_frac, bottom_frac_yz, height_frac_yz = None, None, None, None
        x0_yz = 0.15
        if ax_main and hasattr(ax_main, 'figure') and ax_main.figure:
            try:
                canvas_main = AXIS_STATE.get('canvas_main')
                canvas_xz = AXIS_STATE.get('canvas_xz')
                canvas_yz = AXIS_STATE.get('canvas_yz')
                
                box = ax_main.get_window_extent()
                fig_w = float(ax_main.figure.bbox.width)
                fig_h = float(ax_main.figure.bbox.height)

                if fig_w > 0 and fig_h > 0 and box.width > 0 and box.height > 0:
                    left_frac = float(box.x0 / fig_w)
                    width_frac = float(box.width / fig_w)

                    if canvas_main and canvas_yz:
                        h_main = float(canvas_main.get_tk_widget().winfo_height())
                        h_yz = float(canvas_yz.get_tk_widget().winfo_height())
                        
                        if h_main > 0 and h_yz > 0:
                            # Normalized vertical bounds of ax_main inside fig_main (0 at bottom, 1 at top)
                            norm_y0 = float(box.y0 / fig_h)
                            norm_y1 = float(box.y1 / fig_h)
                            
                            # Convert to pixels relative to top of widget container
                            top_px = (1.0 - norm_y1) * h_main
                            bottom_px = (1.0 - norm_y0) * h_main
                            
                            # Map to canvas_yz normalized figure coordinates
                            top_frac_yz = top_px / h_yz
                            bottom_frac_yz_raw = bottom_px / h_yz
                            
                            b_yz = 1.0 - bottom_frac_yz_raw
                            h_yz_frac = bottom_frac_yz_raw - top_frac_yz
                            
                            # Clamp strictly so it can NEVER shrink to 0 or go off-screen on Mac or extreme aspect ratios
                            b_yz = float(np.clip(b_yz, 0.05, 0.80))
                            h_yz_frac = float(np.clip(h_yz_frac, 0.12, 0.92 - b_yz))
                            
                            bottom_frac_yz = b_yz
                            height_frac_yz = h_yz_frac
                        else:
                            bottom_frac_yz = 0.08
                            height_frac_yz = 0.88
                    else:
                        bottom_frac_yz = 0.08
                        height_frac_yz = 0.88
            except Exception:
                bottom_frac_yz = 0.08
                height_frac_yz = 0.88

        # --- Render X-Profile (Horizontal cut along row y_idx) ---
        if ax_xz and canvas_xz:
            ax_xz.clear()
            profile_x = d[:, y_idx]
            ax_xz.plot(x_axis, profile_x, color='navy', linewidth=1.0)
            ax_xz.axvline(x_val, color='red', linestyle='--', alpha=0.7)
            
            if ax_main:
                ax_xz.set_xlim(ax_main.get_xlim())
            else:
                ax_xz.set_xlim(min(x_axis[0], x_axis[-1]), max(x_axis[0], x_axis[-1]))
                
            ax_xz.tick_params(left=False, labelleft=False, bottom=False, labelbottom=False)
            ax_xz.grid(True, alpha=0.3)
            
            if left_frac is not None and width_frac is not None:
                ax_xz.set_position([left_frac, 0.10, width_frac, 0.82])
                
            canvas_xz.draw_idle()

        # --- Render Y-Profile (Vertical cut along column x_idx) ---
        if ax_yz and canvas_yz:
            ax_yz.clear()
            profile_y = d[x_idx, :]
            ax_yz.plot(profile_y, y_axis, color='navy', linewidth=1.0)
            ax_yz.axhline(y_val, color='red', linestyle='--', alpha=0.7)
            
            if ax_main:
                ax_yz.set_ylim(ax_main.get_ylim())
            else:
                ax_yz.set_ylim(min(y_axis[0], y_axis[-1]), max(y_axis[0], y_axis[-1]))
                
            ax_yz.tick_params(left=False, labelleft=False, bottom=False, labelbottom=False)
            ax_yz.grid(True, alpha=0.3)
            
            if bottom_frac_yz is not None and height_frac_yz is not None:
                ax_yz.set_position([x0_yz, bottom_frac_yz, 0.80, height_frac_yz])
                
            canvas_yz.draw_idle()

    def _on_zoom_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata; x2, y2 = erelease.xdata, erelease.ydata
        AXIS_STATE['Xrng'], AXIS_STATE['Yrng'] = sorted([x1, x2]), sorted([y1, y2])
        AXIS_STATE['rectangle_selector'].set_active(False); AXIS_STATE['rectangle_selector'] = None
        AXIS_STATE['zoom_mode_active'] = False # Reset flag
        AXIS_STATE['canvas_main'].draw_idle(); PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()
        log(f"Zoom selected: X[{x1:.2f}, {x2:.2f}], Y[{y1:.2f}, {y2:.2f}]")

    def _zoom_spectra_cursor(self):
        ax = AXIS_STATE.get('ax_main')
        if not ax: return
        if AXIS_STATE.get('rectangle_selector') and AXIS_STATE['rectangle_selector'].active: return
        messagebox.showinfo("Zoom", "Click and drag on the plot to select the zoom area.")
        AXIS_STATE['zoom_mode_active'] = True # Set flag
        rs = RectangleSelector(ax, self._on_zoom_select, useblit=True, button=[1], minspanx=5, minspany=5, spancoords='pixels', interactive=False)
        AXIS_STATE['rectangle_selector'] = rs

    def _zoom_spectra_normal(self):
        AXIS_STATE['Xrng'], AXIS_STATE['Yrng'] = [0.0, 0.0], [0.0, 0.0]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()

    def _zoom_spectra_out_x2(self):
        xlim, ylim = AXIS_STATE.get('Xrng', [0,0]), AXIS_STATE.get('Yrng', [0,0])
        if xlim == [0,0]: xlim = AXIS_STATE['ax_main'].get_xlim()
        if ylim == [0,0]: ylim = AXIS_STATE['ax_main'].get_ylim()
        x_range = xlim[1] - xlim[0]; y_range = ylim[1] - ylim[0]
        AXIS_STATE['Xrng'] = [xlim[0] - x_range/2, xlim[1] + x_range/2]
        AXIS_STATE['Yrng'] = [ylim[0] - y_range/2, ylim[1] + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()

    def _zoom_spectra_numerical(self):
        self._open_zoom_dialog()
        
    def _zoom_image_numerical(self):
        self._open_zoom_dialog()

    def _zoom_image_normal(self):
        """Resets image zoom to full extent."""
        AXIS_STATE['Xrng'], AXIS_STATE['Yrng'] = [0.0, 0.0], [0.0, 0.0]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()
        log("Image zoom reset to full.")

    def _zoom_image_in(self):
        ax = AXIS_STATE.get('ax_main')
        if not ax: return
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d': messagebox.showwarning("Zoom", "Image Zoom requires a 2D image."); return
        xlim = ax.get_xlim(); ylim = ax.get_ylim()
        x_center = (xlim[0] + xlim[1]) / 2; y_center = (ylim[0] + ylim[1]) / 2
        x_range = (xlim[1] - xlim[0]) / 2; y_range = (ylim[1] - ylim[0]) / 2
        AXIS_STATE['Xrng'] = [x_center - x_range/2, x_center + x_range/2]
        AXIS_STATE['Yrng'] = [y_center - y_range/2, y_center + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()

    def _zoom_image_out(self):
        ax = AXIS_STATE.get('ax_main')
        if not ax: return
        cur_buf = AXIS_STATE['CurBuf']
        data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d': messagebox.showwarning("Zoom", "Image Zoom requires a 2D image."); return
        xlim = ax.get_xlim(); ylim = ax.get_ylim()
        x_center = (xlim[0] + xlim[1]) / 2; y_center = (ylim[0] + ylim[1]) / 2
        x_range = (xlim[1] - xlim[0]) * 2; y_range = (ylim[1] - ylim[0]) * 2
        AXIS_STATE['Xrng'] = [x_center - x_range/2, x_center + x_range/2]
        AXIS_STATE['Yrng'] = [y_center - y_range/2, y_center + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()

    def _display_9_spectra(self):
        fig = AXIS_STATE.get('fig_main'); canvas = AXIS_STATE.get('canvas_main'); 
        if not fig: return
        fig.clear(); axes = fig.subplots(3, 3)
        for i in range(9):
            buf_num = i + 1; ax = axes[i // 3, i % 3]; s = AXIS_STATE['Data'][buf_num]
            if isinstance(s, dict) and s.get('t') == '1d': ax.plot(s.get('x', []), s.get('d', [])); ax.set_title(f"Buf {buf_num}", fontsize=8)
            else: ax.text(0.5, 0.5, f"Buf {buf_num}\nEmpty", ha='center', va='center')
            ax.tick_params(axis='both', which='major', labelsize=6)
        fig.tight_layout(); canvas.draw()

    def _run_9pad_analysis(self):
        damage_spec, sdev_spec = ax_9pad()
        if damage_spec:
            buf_idx = simpledialog.askinteger("Buffer for Damage", "Store Damage spectrum in buffer #", initialvalue=1)
            if buf_idx: AXIS_STATE['Data'][buf_idx] = damage_spec; AXIS_STATE['Label'][buf_idx] = f" {buf_idx} {damage_spec['dl']}"; self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(buf_idx)
        if sdev_spec:
            buf_idx_sdev = simpledialog.askinteger("Buffer for Std Dev", "Store Std Dev spectrum in buffer #", initialvalue=2)
            if buf_idx_sdev: AXIS_STATE['Data'][buf_idx_sdev] = sdev_spec; AXIS_STATE['Label'][buf_idx_sdev] = f" {buf_idx_sdev} {sdev_spec['dl']}"; self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(buf_idx_sdev)

    def _open_scattering_factors(self):
        """Opens the Scattering Factors calculation dialog."""
        ScatteringFactorsDialog(self.master)

    def _image_flip_v(self):
        """Flip current image vertically."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        dataset = AXIS_STATE.get('Data', [])
        data = dataset[cur_buf]
        if data and data.get('t') == '2d':
            data['d'] = np.flipud(data['d'])
            log(f"Flipped Buffer {cur_buf} Vertically.")
            PlotBuf(cur_buf)
        else:
            messagebox.showwarning("Transform", "Current buffer must contain a 2D image.")

    def _image_flip_h(self):
        """Flip current image horizontally."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        dataset = AXIS_STATE.get('Data', [])
        data = dataset[cur_buf]
        if data and data.get('t') == '2d':
            data['d'] = np.fliplr(data['d'])
            log(f"Flipped Buffer {cur_buf} Horizontally.")
            PlotBuf(cur_buf)
        else:
            messagebox.showwarning("Transform", "Current buffer must contain a 2D image.")

    def _image_rotate_90(self):
        """Rotate current image 90 degrees CW."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        dataset = AXIS_STATE.get('Data', [])
        data = dataset[cur_buf]
        if data and data.get('t') == '2d':
            # Rotate data (CW)
            data['d'] = np.rot90(data['d'], k=-1)
            
            # Swap axes coordinates and labels
            x = data.get('x', np.arange(data['d'].shape[1]))
            y = data.get('y', np.arange(data['d'].shape[0]))
            xl = data.get('xl', 'X')
            yl = data.get('yl', 'Y')
            
            data['x'], data['y'] = y, x
            data['xl'], data['yl'] = yl, xl
            
            log(f"Rotated Buffer {cur_buf} 90 deg CW.")
            PlotBuf(cur_buf)
        else:
            messagebox.showwarning("Transform", "Current buffer must contain a 2D image.")

    def _image_rotate_arbitrary(self):
        """Rotate current image by an arbitrary angle."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        if data and data.get('t') == '2d':
            angle = simpledialog.askfloat("Rotate", "Enter angle in degrees (CCW):", initialvalue=0.0)
            if angle is None: return
            
            # Store original parameters for coordinate calculation
            x = data.get('x', np.arange(data['d'].shape[1]))
            y = data.get('y', np.arange(data['d'].shape[0]))
            x_min, x_max = x[0], x[-1]
            y_min, y_max = y[0], y[-1]
            cx, cy = (x_min + x_max)/2, (y_min + y_max)/2
            w0, h0 = x_max - x_min, y_max - y_min

            # Rotate actual data (reshape=True)
            data['d'] = rotate(data['d'], angle, reshape=True, order=1, cval=0.0)
            
            # New dimensions of the data array
            ny, nx = data['d'].shape
            
            # Recalculate physical extent (bounding box of rotated original box)
            theta = np.radians(abs(angle))
            wn = abs(w0 * np.cos(theta)) + abs(h0 * np.sin(theta))
            hn = abs(w0 * np.sin(theta)) + abs(h0 * np.cos(theta))
            
            data['x'] = np.linspace(cx - wn/2, cx + wn/2, nx)
            data['y'] = np.linspace(cy - hn/2, cy + hn/2, ny)
            
            log(f"Rotated Buffer {cur_buf} by {angle} deg.")
            PlotBuf(cur_buf)
        else:
            messagebox.showwarning("Transform", "Current buffer must contain a 2D image.")

    def _create_menus(self):
        # 1. Read Menu
        read_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Read", menu=read_menu)
        
        read_images_menu = tk.Menu(read_menu, tearoff=0); read_menu.add_cascade(label="Images", menu=read_images_menu)
        read_images_menu.add_command(label="AXIS", command=lambda: self._load_data(axb_load))
        read_images_menu.add_command(label="Raw Binary", command=lambda: self._load_data(read_raw_image))
        read_images_menu.add_command(label="Mask / ROI File (.axb, .roi)", command=self._load_mask_to_buffer)
        read_images_graphics_menu = tk.Menu(read_images_menu, tearoff=0); read_images_menu.add_cascade(label="Graphics", menu=read_images_graphics_menu)
        read_images_graphics_menu.add_command(label="PNG", command=lambda: self._load_data(img_load, values=True))
        read_images_graphics_menu.add_command(label="TIF", command=lambda: self._load_data(tif_load, values=True))
        read_images_graphics_menu.add_command(label="JPG", command=lambda: self._load_data(img_load, values=True))
        read_spectra_menu = tk.Menu(read_menu, tearoff=0); read_menu.add_cascade(label="Spectra", menu=read_spectra_menu)
        read_spectra_menu.add_command(label="AXIS", command=lambda: self._load_data(spc_load, filter='*.txt'))
        read_spectra_menu.add_command(label="XAS", command=lambda: self._load_data(spc_load, filter='*.xas'))
        read_spectra_menu.add_command(label="multi-column", command=lambda: self._load_data(ax_file_load, group_leader=self.master))
        read_menu.add_command(label="STXM (sdf)", command=lambda: self._load_data(ax_sdf, group_leader=self.master))
        read_menu.add_command(label="STXM (NeXus)", command=lambda: self._load_data(ax_nexus, group_leader=self.master))
        read_menu.add_command(label="PEEM Stack (HDF5+TIFFs)", command=lambda: self._load_data(peem_load))
        read_menu.add_command(label="SGM Stacks", command=self._load_sgm_stack)
        read_menu.add_separator()
        read_menu.add_command(label="Exit", command=self.master.quit)

        # 2. Write Menu
        write_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Write", menu=write_menu)
        
        write_images_menu = tk.Menu(write_menu, tearoff=0); write_menu.add_cascade(label="Images", menu=write_images_menu)
        write_images_menu.add_command(label="AXIS", command=self._save_data_axb)
        write_images_graphics_menu = tk.Menu(write_images_menu, tearoff=0); write_images_menu.add_cascade(label="Graphics", menu=write_images_graphics_menu)
        write_images_graphics_menu.add_command(label="PNG", command=self._save_data_png)
        write_images_graphics_menu.add_command(label="TIFF", command=self._save_data_tif)
        write_images_graphics_menu.add_command(label="JPG", command=self._save_data_jpg)
        
        write_spectra_menu = tk.Menu(write_menu, tearoff=0); write_menu.add_cascade(label="Spectra", menu=write_spectra_menu)
        write_spectra_menu.add_command(label="AXIS", command=self._save_data_spc)
        write_spectra_menu.add_command(label="XAS", command=self._save_data_xas)
        write_spectra_menu.add_command(label="CSV", command=self._save_data_csv)
        
        write_menu.add_separator()
        write_menu.add_command(label="Copy Plot (Image) to Clipboard", command=self._copy_to_clipboard)
        write_menu.add_command(label="Copy Data (CSV) to Clipboard", command=self._copy_data_to_clipboard)

        # 3. Zoom Menu
        zoom_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Zoom", menu=zoom_menu)
        zoom_spectra_menu = tk.Menu(zoom_menu, tearoff=0); zoom_menu.add_cascade(label="Spectra", menu=zoom_spectra_menu)
        zoom_spectra_menu.add_command(label="Cursor", command=self._zoom_spectra_cursor)
        zoom_spectra_menu.add_command(label="Normal", command=self._zoom_spectra_normal)
        zoom_spectra_menu.add_command(label="Out x2", command=self._zoom_spectra_out_x2)
        zoom_spectra_menu.add_command(label="Numerical", command=self._zoom_spectra_numerical)
        zoom_image_menu = tk.Menu(zoom_menu, tearoff=0); zoom_menu.add_cascade(label="Image", menu=zoom_image_menu)
        zoom_image_menu.add_command(label="Numerical", command=self._zoom_image_numerical)
        zoom_image_menu.add_command(label="Normal (Reset)", command=self._zoom_image_normal)
        zoom_image_menu.add_command(label="Box (Cursor)", command=self._zoom_spectra_cursor)
        zoom_image_menu.add_command(label="Out x2", command=self._zoom_spectra_out_x2)
        zoom_image_menu.add_command(label="Zoom In (Center)", command=self._zoom_image_in)
        zoom_image_menu.add_command(label="Zoom Out (Center)", command=self._zoom_image_out)

        # 4. Filter Menu
        filter_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Filters", menu=filter_menu)
        smooth_submenu = tk.Menu(filter_menu, tearoff=0); filter_menu.add_cascade(label="Smooth", menu=smooth_submenu)
        smooth_submenu.add_command(label="Point-binning", command=self._open_smooth_dialog)
        smooth_submenu.add_command(label="Savitzky-Golay", command=self._open_savgol_dialog)
        smooth_submenu.add_command(label="Median Filter", command=lambda: self._open_advanced_filter_dialog("median"))
        smooth_submenu.add_command(label="Lee Filter", command=lambda: self._open_advanced_filter_dialog("lee"))
        filter_menu.add_command(label="Deglitch (1D)", command=self._open_deglitch_dialog)
        filter_menu.add_command(label="Despike (2D)", command=self._open_despike_dialog)
        filter_menu.add_command(label="Convolve (Boxcar)", command=self._open_convolve_dialog)
        filter_menu.add_command(label="Clean FT", command=self._open_clean_ft_dialog)

        # 5. Images Menu
        images_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Images", menu=images_menu)
        images_clip_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Clip", menu=images_clip_menu)
        images_clip_menu.add_command(label="Numerical", command=self._open_clip_numerical)
        images_clip_menu.add_command(label="Histogram", command=self._open_clip_histogram)
        images_transform_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Transform", menu=images_transform_menu)
        images_transform_menu.add_command(label="Flip Vertical", command=self._image_flip_v)
        images_transform_menu.add_command(label="Flip Horizontal", command=self._image_flip_h)
        images_transform_menu.add_command(label="Rotate 90 (CW)", command=self._image_rotate_90)
        images_transform_menu.add_command(label="Rotate Arbitrary (Deg)", command=self._image_rotate_arbitrary)
        images_avg_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Average Pixels", menu=images_avg_menu)
        images_avg_menu.add_command(label="Whole Image", command=lambda: self._stats_all(ignore_zeros=False))
        images_avg_menu.add_command(label="Whole Image (> 0)", command=lambda: self._stats_all(ignore_zeros=True))
        images_avg_menu.add_command(label="Region (Polygon)", command=lambda: self._stats_roi_start(ignore_zeros=False))
        images_avg_menu.add_command(label="Region (Polygon, > 0)", command=lambda: self._stats_roi_start(ignore_zeros=True))
        images_ops_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Operations", menu=images_ops_menu)
        images_ops_menu.add_command(label="Math", command=self._open_image_math)
        images_menu.add_command(label="Convert to OD", command=self._convert_image_od)
        images_repair_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Image Repair", menu=images_repair_menu)
        images_repair_menu.add_command(label="Repair Tool Dashboard", command=self._open_image_repair_dialog)
        images_mask_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Generate Mask", menu=images_mask_menu)
        images_mask_menu.add_command(label="Threshold", command=self._open_mask_threshold)
        images_mask_menu.add_command(label="Minimum", command=self._open_mask_minimum)
        images_mask_menu.add_separator()
        images_mask_menu.add_command(label="Read Saved Mask/ROI to Buffer", command=self._load_mask_to_buffer)
        
        images_cmap_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Colormap", menu=images_cmap_menu)
        cmaps = [
            ("Grayscale", "gray"),
            ("Grayscale (Inverted)", "gray_r"),
            ("Viridis (Modern)", "viridis"),
            ("Plasma", "plasma"),
            ("Inferno", "inferno"),
            ("Magma", "magma"),
            ("Jet (Legacy)", "jet"),
            ("Rainbow", "rainbow"),
            ("Hot", "hot"),
            ("Cool", "cool"),
            ("Blue-White-Red", "bwr"),
            ("Terrain", "terrain")
        ]
        for label, cmap_name in cmaps:
            images_cmap_menu.add_command(label=label, command=lambda c=cmap_name: self._set_colormap(c))
            
        images_menu.add_command(label="Histogram", command=self._show_image_histogram)
        
        images_delete_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Delete Region", menu=images_delete_menu)
        images_delete_menu.add_command(label="Rectangle", command=lambda: self._delete_region_start('rect'))
        images_delete_menu.add_command(label="Polygon", command=lambda: self._delete_region_start('poly'))
        images_delete_menu.add_command(label="Circle", command=lambda: self._delete_region_start('circle'))
        images_delete_menu.add_command(label="Point", command=lambda: self._delete_region_start('point'))
        
        images_profile_menu = tk.Menu(images_menu, tearoff=0); images_menu.add_cascade(label="Profile", menu=images_profile_menu)
        images_profile_linear_menu = tk.Menu(images_profile_menu, tearoff=0); images_profile_menu.add_cascade(label="Linear", menu=images_profile_linear_menu)
        images_profile_linear_menu.add_command(label="Take Profile", command=self._image_profile_start)
        

        # 6. Stacks Menu
        stack_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Stacks", menu=stack_menu)
        stack_analyze_menu = tk.Menu(stack_menu, tearoff=0); stack_menu.add_cascade(label="Process", menu=stack_analyze_menu)
        stack_analyze_menu.add_command(label="Process (.ncb)", command=self._load_ncb_stack)
        stack_analyze_menu.add_command(label="Stack List Input", command=self._load_stack_list)
        stack_maps_menu = tk.Menu(stack_menu, tearoff=0); stack_menu.add_cascade(label="Maps", menu=stack_maps_menu)
        stack_maps_menu.add_command(label="Linear Combination Fit (Stack Fit)", command=self._open_stack_fit)
        stack_maps_menu.add_command(label="Singular Value Decomposition (SVD)", command=self._open_stack_svd)
        stack_menu.add_command(label="Fix Distortion (Transpose)", command=self._fix_distortion)
        stack_menu.add_command(label="Set Physical Dims", command=self._set_physical_dims)
        stack_menu.add_command(label="Set Aspect Ratio", command=self._set_aspect_ratio)
        stack_menu.add_command(label="Extract Spectrum (Click on Image)", state="disabled")
        stack_menu.add_command(label="Align", command=self._open_stack_align)
        stack_menu.add_separator()
        stack_menu.add_command(label="Multi ROI Selection", command=self._open_multi_roi)
        stack_menu.add_command(label="ROI", command=self._load_roi_map)
        stack_menu.add_command(label="Change Mesh", command=self._open_stack_mesh)
        stack_menu.add_command(label="Change Size", command=self._open_stack_size)
        stack_menu.add_command(label="Bin Stack (Spatial)", command=self._open_stack_binning)
        stack_menu.add_command(label="Combine Two Stacks", command=self._combine_stacks)

        # 7. Linescans Menu (New)
        linescan_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Linescans", menu=linescan_menu)
        
        linescan_add_lines_menu = tk.Menu(linescan_menu, tearoff=0)
        linescan_menu.add_cascade(label="Add lines", menu=linescan_add_lines_menu)
        linescan_add_lines_menu.add_command(label="Horizontal", command=self._linescan_add_horizontal_lines)
        linescan_add_lines_menu.add_command(label="Vertical", command=self._linescan_add_vertical_lines)
        
        linescan_menu.add_command(label="Normalize to I0", command=self._linescan_normalize_i0)
        linescan_menu.add_command(label="Line Fit", state="disabled") # Placeholder

        # 8. Spectra Menu
        spectra_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Spectra", menu=spectra_menu)
        spectra_ops_menu = tk.Menu(spectra_menu, tearoff=0); spectra_menu.add_cascade(label="Operations", menu=spectra_ops_menu)
        spectra_ops_menu.add_command(label="Math", command=self._open_spectra_math)
        spectra_ops_menu.add_command(label="Linear Background", command=self._linear_background_start)
        spectra_ops_menu.add_command(label="Curve Fit (Linear Regression)", command=self._open_curve_fit)
        spectra_ops_menu.add_command(label="Modify one point", command=self._modify_one_point_start)
        spectra_ops_menu.add_command(label="Normalization", command=self._open_normalization_dialog)
        spectra_ops_menu.add_command(label="Peak Area", command=self._open_peak_area)
        spectra_ops_menu.add_command(label="Integrate", command=self._integrate_spectrum)
        spectra_ops_menu.add_command(label="Differentiate", command=self._differentiate_spectrum)
        spectra_ops_menu.add_command(label="Delete points", command=self._delete_points_start)
        spectra_ops_menu.add_separator()
        spectra_ops_menu.add_command(label="Convert Energy <-> Wavelength (eV <-> nm)", command=self._convert_energy_wavelength)
        spectra_truncate_menu = tk.Menu(spectra_menu, tearoff=0); spectra_menu.add_cascade(label="Truncate", menu=spectra_truncate_menu)
        spectra_truncate_menu.add_command(label="Range (Select 2 points)", command=self._truncate_spectra_start)
        spectra_menu.add_command(label="Calibration", command=self._open_calibration_dialog)
        spectra_menu.add_command(label="Convert Energy <-> Wavelength (eV <-> nm)", command=self._convert_energy_wavelength)
        spectra_menu.add_command(label="View Metadata", command=self._view_metadata)

        # 9. Display Menu
        display_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Display", menu=display_menu)
        display_menu.add_command(label="9-Spectra-Display", command=self._display_9_spectra)
        display_menu.add_command(label="Scale bar position", command=self._set_scalebar_position)
        display_menu.add_command(label="Reset scale bar position", command=self._reset_scalebar_position)
        display_menu.add_command(label="Overplot Spectra", command=self._open_overplot_dialog)
        display_menu.add_command(label="RGB Composite", command=self._open_rgb_dialog)
        display_menu.add_command(label="Set Aspect Ratio", command=self._set_aspect_ratio)

        # 10. Utilities Menu
        utilities_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Utilities", menu=utilities_menu)
        utilities_menu.add_command(label="Scale bar position", command=self._set_scalebar_position)
        utilities_menu.add_command(label="Reset scale bar position", command=self._reset_scalebar_position)
        utilities_menu.add_command(label="9_pad analysis", command=self._run_9pad_analysis)
        utilities_menu.add_command(label="Calculate X-ray parameters (SF)", command=self._open_scattering_factors)

        # 11. Help Menu
        help_menu = tk.Menu(self.menubar, tearoff=0)
        self.menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="aXis2000 User Manual (Browser)", command=lambda: self._open_help("index.md"))
        help_menu.add_separator()
        help_menu.add_command(label="Getting Started Guide", command=lambda: self._open_help("getting_started.md"))
        help_menu.add_command(label="Stack Processing Guide", command=lambda: self._open_help("stack_processing.md"))
        help_menu.add_command(label="Stack Alignment Guide", command=lambda: self._open_help("alignment_guide.md"))
        help_menu.add_command(label="Filters & Smoothing Guide", command=lambda: self._open_help("filters_and_smoothing.md"))
        help_menu.add_command(label="PCA & Cluster Analysis Guide", command=lambda: self._open_help("pca_ca_analysis.md"))
        help_menu.add_command(label="Supported File Formats", command=lambda: self._open_help("file_formats.md"))
        help_menu.add_separator()
        help_menu.add_command(label="About & License (?)", command=self._show_license_dialog)


    def _prepare_working_buffer(self, operation_name):
        """Ensures the operation targets Buffer 0 (Working Buffer) to preserve originals."""
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        if cur_buf == 0:
            return True # Already in working buffer
            
        spc = AXIS_STATE['Data'][cur_buf]
        if not spc or spc.get('t') != '1d':
            messagebox.showwarning(operation_name, "Current buffer must contain a 1D spectrum.")
            return False
            
        # Silently copy to Buffer 0 to serve as the scratchpad
        log(f"{operation_name}: Copying Buffer {cur_buf} to Working Buffer 0.")
        AXIS_STATE['Data'][0] = copy.deepcopy(spc)
        AXIS_STATE['Label'][0] = f" 0  {spc.get('dl', 'Data')} (Working Copy)"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        return True

    def _open_smooth_dialog(self):
        """Prompts for number of points and performs binning smooth."""
        from ax_smooth import ax_smooth
        if not self._prepare_working_buffer("Smooth"):
            return
            
        k = simpledialog.askinteger("Smooth", "Number of points to combine into 1:", initialvalue=3, minvalue=1)
        if not k: return
        
        spc = AXIS_STATE['Data'][0]
        res = ax_smooth(spc, k)
        if res:
            # For Smooth, user might want it in a new buffer, but let's stick to 0 for now as the 'output' too?
            # Or just store back in 0.
            AXIS_STATE['Data'][0] = res
            log(f"Smoothed spectrum stored in Working Buffer 0")
            PlotBuf(0)

    def _modify_one_point_start(self):
        """Activates point modification mode (targets Buffer 0)."""
        if not self._prepare_working_buffer("Modify Point"):
            return

        AXIS_STATE['mod_point_active'] = True
        AXIS_STATE['zoom_mode_active'] = False # Disable zoom
        if AXIS_STATE.get('rectangle_selector'):
            AXIS_STATE['rectangle_selector'].set_active(False)

        # Connect event
        canvas = AXIS_STATE.get('canvas_main')
        if canvas:
            if hasattr(self, '_mod_point_cid'):
                canvas.mpl_disconnect(self._mod_point_cid)
            self._mod_point_cid = canvas.mpl_connect('button_press_event', self._on_mod_point_click)

        messagebox.showinfo("Modify Point", "Point Modification Mode Active (Buffer 0):\n- Left-Click: Add Point\n- Right-Click: Delete Point\n\nOriginal preserved. Click any Main Buffer thumbnail to exit.")
        log("Modify Point Mode: Ready in Buffer 0.")

    def _modify_point_stop(self):
        """Deactivates point modification mode."""
        if AXIS_STATE.get('mod_point_active'):
            AXIS_STATE['mod_point_active'] = False
            canvas = AXIS_STATE.get('canvas_main')
            if canvas and hasattr(self, '_mod_point_cid'):
                canvas.mpl_disconnect(self._mod_point_cid)
            log("Modify Point Mode: Deactivated.")

    def _on_mod_point_click(self, event):
        """Click handler for adding/deleting spectrum points."""
        if not AXIS_STATE.get('mod_point_active'): return
        if not event.inaxes: return
        
        cur_buf = AXIS_STATE['CurBuf']
        spc = AXIS_STATE['Data'][cur_buf]
        if not spc or spc.get('t') != '1d': return # Safety
        
        x_data = np.array(spc.get('x', []))
        y_data = np.array(spc.get('d', []))
        
        if event.button == 1: # Left Click: Add Point
            new_x = event.xdata
            new_y = event.ydata
            
            # Combine and re-sort
            updated_x = np.append(x_data, new_x)
            updated_y = np.append(y_data, new_y)
            
            sort_idx = np.argsort(updated_x)
            spc['x'] = updated_x[sort_idx]
            spc['d'] = updated_y[sort_idx]
            log(f"Added point at ({new_x:.3f}, {new_y:.3e})")
            
        elif event.button == 3: # Right Click: Delete Point
            if len(x_data) == 0: return
            
            # Distance in data units (might need scaling, but Euclidean usually works for nearby points)
            # Better: Normalize by data range for distance
            x_range = np.max(x_data) - np.min(x_data) if len(x_data) > 1 else 1.0
            y_range = np.max(y_data) - np.min(y_data) if len(y_data) > 1 else 1.0
            
            dist = np.hypot((x_data - event.xdata)/x_range, (y_data - event.ydata)/y_range)
            nearest_idx = np.argmin(dist)
            
            # Delete point
            spc['x'] = np.delete(x_data, nearest_idx)
            spc['d'] = np.delete(y_data, nearest_idx)
            log(f"Deleted point {nearest_idx} at ({x_data[nearest_idx]:.3f}, {y_data[nearest_idx]:.3e})")

        # Update and Refresh
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(cur_buf)

    def _delete_points_start(self):
        """Activates multi-point deletion mode (targets Buffer 0)."""
        if not self._prepare_working_buffer("Delete Points"):
            return

        AXIS_STATE['delete_points_active'] = True
        AXIS_STATE['delete_points_x1'] = None
        AXIS_STATE['zoom_mode_active'] = False
        if AXIS_STATE.get('rectangle_selector'):
            AXIS_STATE['rectangle_selector'].set_active(False)

        canvas = AXIS_STATE.get('canvas_main')
        if canvas:
            if hasattr(self, '_delete_points_cid'):
                canvas.mpl_disconnect(self._delete_points_cid)
            self._delete_points_cid = canvas.mpl_connect('button_press_event', self._on_delete_points_click)

        messagebox.showinfo("Delete Points", "Delete Range Mode Active (Buffer 0):\n1. Click first boundary.\n2. Click second boundary.\n\nOriginal preserved. Click any Main Buffer thumbnail to exit.")
        log("Delete Points Mode: Ready in Buffer 0.")

    def _delete_points_stop(self):
        """Deactivates multi-point deletion mode."""
        if AXIS_STATE.get('delete_points_active'):
            AXIS_STATE['delete_points_active'] = False
            AXIS_STATE['delete_points_x1'] = None
            canvas = AXIS_STATE.get('canvas_main')
            if canvas and hasattr(self, '_delete_points_cid'):
                canvas.mpl_disconnect(self._delete_points_cid)
            log("Delete Points Mode: Deactivated.")

    def _on_delete_points_click(self, event):
        """Click handler for two-click range deletion."""
        if not AXIS_STATE.get('delete_points_active'): return
        if not event.inaxes: return
        
        if AXIS_STATE['delete_points_x1'] is None:
            # First click
            AXIS_STATE['delete_points_x1'] = event.xdata
            # Optional: Draw a vertical marker
            AXIS_STATE['ax_main'].axvline(event.xdata, color='red', linestyle='--', alpha=0.5)
            AXIS_STATE['canvas_main'].draw()
            log(f"Delete Points: First boundary set at X={event.xdata:.3f}. Click second boundary.")
        else:
            # Second click
            x1 = AXIS_STATE['delete_points_x1']
            x2 = event.xdata
            x_min, x_max = min(x1, x2), max(x1, x2)
            
            cur_buf = AXIS_STATE['CurBuf']
            spc = AXIS_STATE['Data'][cur_buf]
            if not spc or spc.get('t') != '1d': return
            
            x_data = np.array(spc.get('x', []))
            y_data = np.array(spc.get('d', []))
            
            mask = (x_data < x_min) | (x_data > x_max)
            spc['x'] = x_data[mask]
            spc['d'] = y_data[mask]
            
            n_del = len(x_data) - len(spc['x'])
            log(f"Deleted {n_del} points between {x_min:.3f} and {x_max:.3f}")
            
            AXIS_STATE['delete_points_x1'] = None # Reset for next pair
            self._update_buffer_labels()
            self._update_thumbnails()
            self._update_thumbnails()
            PlotBuf(cur_buf)

    def _truncate_spectra_start(self):
        """Activates spectrum truncation mode (targets Buffer 0)."""
        if not self._prepare_working_buffer("Truncate"):
            return

        AXIS_STATE['truncate_mode_active'] = True
        AXIS_STATE['truncate_points_x1'] = None
        AXIS_STATE['zoom_mode_active'] = False # Disable zoom
        if AXIS_STATE.get('rectangle_selector'):
            AXIS_STATE['rectangle_selector'].set_active(False)

        # Connect event
        canvas = AXIS_STATE.get('canvas_main')
        if canvas:
            if hasattr(self, '_truncate_cid'):
                canvas.mpl_disconnect(self._truncate_cid)
            self._truncate_cid = canvas.mpl_connect('button_press_event', self._on_truncate_click)

        messagebox.showinfo("Truncate", "Spectrum Truncation Mode Active (Buffer 0):\n- Click 1: Select start of range\n- Click 2: Select end of range\n\nOriginal preserved. Click any Main Buffer thumbnail to exit.")
        log("Truncate Mode: Select two boundary points.")

    def _truncate_spectra_stop(self):
        """Deactivates spectrum truncation mode."""
        if AXIS_STATE.get('truncate_mode_active'):
            AXIS_STATE['truncate_mode_active'] = False
            canvas = AXIS_STATE.get('canvas_main')
            if canvas and hasattr(self, '_truncate_cid'):
                canvas.mpl_disconnect(self._truncate_cid)
            log("Truncate Mode: Deactivated.")

    def _on_truncate_click(self, event):
        """Click handler for selecting truncation range."""
        if not AXIS_STATE.get('truncate_mode_active'): return
        if not event.inaxes: return
        
        if AXIS_STATE['truncate_points_x1'] is None:
            # First click
            AXIS_STATE['truncate_points_x1'] = event.xdata
            # Draw a vertical marker
            AXIS_STATE['ax_main'].axvline(event.xdata, color='green', linestyle='--', alpha=0.5)
            AXIS_STATE['canvas_main'].draw()
            log(f"Truncate: First boundary set at X={event.xdata:.3f}. Click second boundary.")
        else:
            # Second click
            x1 = AXIS_STATE['truncate_points_x1']
            x2 = event.xdata
            x_min, x_max = min(x1, x2), max(x1, x2)
            
            cur_buf = AXIS_STATE['CurBuf']
            spc = AXIS_STATE['Data'][cur_buf]
            if not spc or spc.get('t') != '1d': return
            
            x_data = np.array(spc.get('x', []))
            y_data = np.array(spc.get('d', []))
            
            # Keep range
            mask = (x_data >= x_min) & (x_data <= x_max)
            spc['x'] = x_data[mask]
            spc['d'] = y_data[mask]
            
            dropped = len(x_data) - len(spc['x'])
            log(f"Truncated spectrum to range [{x_min:.3f}, {x_max:.3f}]. {dropped} points removed.")
            
            AXIS_STATE['truncate_points_x1'] = None # Reset for next pair
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(cur_buf)
            
    def _load_stack_list(self):
        """Assembles a stack from a list of selected image files (AXB/TIF)."""
        files = filedialog.askopenfilenames(
            title="Select Image Files for Stack",
            filetypes=[("Image files", "*.axb *.tif *.tiff"), ("AXIS Binary", "*.axb"), ("TIFF files", "*.tif *.tiff"), ("All files", "*.*")]
        )
        if not files:
            return

        files = sorted(list(files))
        n_files = len(files)
        log(f"Assembling stack from {n_files} files...")

        stack_info = [] # List of (data_d, energy, filename)
        nx, ny = None, None

        for i, f in enumerate(files):
            ext = os.path.splitext(f)[1].lower()
            if ext == '.axb':
                data = axb_load(f, silent=True)
            elif ext in ('.tif', '.tiff'):
                # Note: tif_load handles its own dialog if no filename provided.
                # Here we need a version that takes a filename.
                # Looking at tif_load.py, it doesn't take filename as arg yet.
                # I'll need to use PIL directly or modify tif_load.
                # For now, let's assume we can use a helper or modify tif_load if needed.
                from PIL import Image
                try:
                    with Image.open(f) as img:
                        if img.mode not in ('L', 'I', 'F'):
                            img = img.convert('L')
                        d = np.array(img).T
                    data = {
                        't': '2d',
                        'd': d.astype(np.float32),
                        'x': np.arange(d.shape[0]),
                        'y': np.arange(d.shape[1]),
                        'dl': os.path.basename(f),
                        'e': 0.0
                    }
                except Exception as e:
                    log(f"Error loading {f}: {e}")
                    continue
            else:
                log(f"Skipping unknown file type: {f}")
                continue

            if data == 0 or not isinstance(data, dict):
                log(f"Failed to load {f}")
                continue

            # Verify dimensions
            if nx is None:
                nx, ny = data['d'].shape
            elif data['d'].shape != (nx, ny):
                messagebox.showerror("Error", f"File {os.path.basename(f)} has inconsistent dimensions ({data['d'].shape} vs {nx}x{ny}). All files must have the same size.")
                return

            stack_info.append((data['d'], data.get('e', 0.0), os.path.basename(f)))

        if not stack_info:
            messagebox.showwarning("Empty Stack", "No valid images were loaded.")
            return

        # Sort the stack_info
        # First check if any energies are non-zero
        all_energies = [item[1] for item in stack_info]
        if any(e != 0.0 for e in all_energies):
            # Sort by energy
            stack_info.sort(key=lambda x: x[1])
            log("Sorted stack by energy metadata.")
        else:
            # Sort by filename using a "natural sort" (numeric awareness)
            def natural_sort_key(s):
                return [int(text) if text.isdigit() else text.lower() for text in re.split('([0-9]+)', s)]
            stack_info.sort(key=lambda x: natural_sort_key(x[2]))
            log("Sorted stack by filename (natural sort).")

        # Unpack sorted data
        images = [item[0] for item in stack_info]
        energies = [item[1] for item in stack_info]
        filenames = [item[2] for item in stack_info]

        # Stack into 3D array (nx, ny, nz)
        stack_d = np.stack(images, axis=2)
        nz = stack_d.shape[2]

        # Handle Energies
        # If all energies are zero, prompt for a range
        if all(e == 0.0 for e in energies):
            start_e = simpledialog.askfloat("Energy Range", "Enter START Energy (eV):", initialvalue=280.0)
            if start_e is not None:
                end_e = simpledialog.askfloat("Energy Range", "Enter END Energy (eV):", initialvalue=300.0)
                if end_e is not None:
                    energies = np.linspace(start_e, end_e, nz)
                else:
                    energies = np.zeros(nz)
            else:
                energies = np.zeros(nz)
        else:
            energies = np.array(energies)

        # Create stack structure
        stack_struct = {
            't': '3d',
            'd': stack_d,
            'x': np.arange(nx), # Default pixels
            'y': np.arange(ny),
            'z': energies,
            'xl': 'X (pixels)',
            'yl': 'Y (pixels)',
            'zl': 'Energy (eV)',
            'dl': f"Stacked_{len(stack_info)}_images", # More descriptive
            'image_dir': os.path.dirname(files[0]),
            'filenames': filenames # Useful for debugging
        }

        # Load into app via the standard handler
        self._load_data(lambda **k: stack_struct, save_prompt=True)
        log(f"Assembled and loaded stack with {nz} images.")

    def _open_multi_roi(self):
        """Opens the Multi-ROI selection tool for image stacks."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Multi-ROI", "No stack loaded. Please load a 3D stack first.")
            return
        
        launch_multi_roi(stack, self.master)
        log("Opened Multi-ROI Selection Tool.")

    def _load_roi_map(self):
        """Loads an ROI map and extracts spectra from the current stack."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
             messagebox.showwarning("ROI Map", "No stack loaded. Please load a 3D stack first.")
             return
             
        filename = filedialog.askopenfilename(title="Open ROI Map", 
                                              filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")])
        if not filename: return
        
        # We can use the logic inside MultiROIGUI or just launch it and trigger load
        gui = launch_multi_roi(stack, self.master)
        gui._load_roi_map(filename=filename)
        log(f"Loaded ROI map from {filename}")

    def _open_stack_mesh(self):
        """Opens the Change Mesh (Resample) tool for the current stack."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Stack Mesh", "No stack loaded.")
            return
        launch_stack_ops(stack, self.master, 'mesh')

    def _open_stack_size(self):
        """Opens the Change Size (Crop) tool for the current stack."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Stack Size", "No stack loaded.")
            return
        launch_stack_ops(stack, self.master, 'size')

    def _open_stack_binning(self):
        """Perform spatial/pixel binning on the current stack."""
        stack = AXIS_STATE.get('Stack')
        if not stack:
            messagebox.showwarning("Stack Binning", "No stack loaded.")
            return
            
        factor = simpledialog.askinteger("Stack Binning", "Enter spatial binning factor (e.g. 2 for 2x2):", initialvalue=2, minvalue=2)
        if not factor:
            return
            
        d = stack['d']
        nx, ny, nz = d.shape
        new_nx = nx // factor
        new_ny = ny // factor
        
        if new_nx == 0 or new_ny == 0:
            messagebox.showerror("Error", f"Binning factor {factor} is too large for dimensions {nx}x{ny}.")
            return
            
        # Crop to multiple
        d_cropped = d[:new_nx*factor, :new_ny*factor, :]
        
        # Bin (mean)
        binned_d = d_cropped.reshape((new_nx, factor, new_ny, factor, nz)).mean(axis=(1, 3))
        
        # Adjust coordinates
        x_cropped = stack['x'][:new_nx*factor]
        y_cropped = stack['y'][:new_ny*factor]
        new_x = x_cropped.reshape((new_nx, factor)).mean(axis=1)
        new_y = y_cropped.reshape((new_ny, factor)).mean(axis=1)
        
        new_s = copy.deepcopy(stack)
        new_s['d'] = binned_d.astype(np.float32)
        new_s['x'] = new_x
        new_s['y'] = new_y
        new_s['dl'] = f"{stack.get('dl', 'Stack')} (Binned {factor}x{factor})"
        
        # Ask to save
        from ncb_save import ncb_save
        from tkinter import filedialog
        save_path = filedialog.asksaveasfilename(
            title="Save Binned Stack",
            initialfile="binned_stack.ncb",
            defaultextension=".ncb",
            filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
        )
        if save_path:
            success = ncb_save(new_s, save_path)
            if success:
                log(f"Binned stack saved to {save_path}")
        
        # Set as current stack and refresh UI
        AXIS_STATE['Stack'] = new_s
        log(f"Applied {factor}x{factor} spatial binning to stack.")
        # self._display_stack_slice is defined in axis_app.py but can be called 
        # or we can rely on slider event. Let's force slider to 0 to trigger update.
        slider = AXIS_STATE.get('stack_slider')
        if slider:
            slider.set(0)
            if hasattr(self, '_display_stack_slice'):
                self._display_stack_slice(0)

    def _combine_stacks(self):
        """Combine two stacks (concatenate along Z-axis)."""
        files = filedialog.askopenfilenames(
            title="Select two or more .ncb stacks to combine",
            filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
        )
        if not files or len(files) < 2:
            return

        from ncb_load import ncb_load
        
        # Load all selected stacks
        stacks = []
        for f in files:
            s = ncb_load(file=f, silent=True)
            if not isinstance(s, dict) or s.get('t') != '3d':
                messagebox.showerror("Error", f"File {os.path.basename(f)} is not a valid 3D stack.")
                return
            stacks.append(s)
            
        # Verify physical dimensions match (nx, ny)
        base_s = stacks[0]
        nx, ny, nz = base_s['d'].shape
        
        for s in stacks[1:]:
            snx, sny, snz = s['d'].shape
            if snx != nx or sny != ny:
                messagebox.showerror("Error", f"Mismatched spatial dimensions: {nx}x{ny} vs {snx}x{sny}")
                return
                
        # Concatenate along Z axis
        import numpy as np
        import copy
        
        d_concat = np.concatenate([s['d'] for s in stacks], axis=2)
        z_concat = np.concatenate([s.get('z', np.zeros(s['d'].shape[2])) for s in stacks])
        
        # Sort by energy
        sort_idx = np.argsort(z_concat)
        d_sorted = d_concat[:, :, sort_idx]
        z_sorted = z_concat[sort_idx]
        
        new_s = copy.deepcopy(base_s)
        new_s['d'] = d_sorted.astype(np.float32)
        new_s['z'] = z_sorted
        new_s['dl'] = f"Combined Stack ({len(files)} files)"
        
        # Ask to save
        from ncb_save import ncb_save
        
        save_path = filedialog.asksaveasfilename(
            title="Save Combined Stack",
            initialfile="combined_stack.ncb",
            defaultextension=".ncb",
            filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
        )
        
        if save_path:
            success = ncb_save(new_s, save_path)
            if success:
                log(f"Combined stack saved to {save_path}")
                new_s['path'] = save_path
        
        # Display the result
        self._load_data(lambda: new_s, save_prompt=False)
        log(f"Combined {len(files)} stacks successfully.")

    def _load_sgm_stack(self):
        """Invoke the specialized SGM directory/H5 loader."""
        self._load_data(ax_sgm_stack_load, save_prompt=True)

    def _open_savgol_dialog(self):
        """Opens a dialog to get Savitzky-Golay filter parameters."""
        if not self._prepare_working_buffer("Savitzky-Golay"):
            return
        dialog = tk.Toplevel(self.master)
        dialog.title("Savitzky-Golay Filter")
        
        # Center the dialog
        dialog.geometry("250x120")
        
        tk.Label(dialog, text="Window Length (odd):").grid(row=0, column=0, padx=10, pady=5, sticky='e')
        ent_win = tk.Entry(dialog, width=10)
        ent_win.insert(0, "5")
        ent_win.grid(row=0, column=1, padx=10, pady=5)
        
        tk.Label(dialog, text="Polynomial Order:").grid(row=1, column=0, padx=10, pady=5, sticky='e')
        ent_poly = tk.Entry(dialog, width=10)
        ent_poly.insert(0, "2")
        ent_poly.grid(row=1, column=1, padx=10, pady=5)
        
        def on_apply():
            try:
                win_len = int(ent_win.get())
                poly_order = int(ent_poly.get())
                if win_len % 2 == 0:
                    messagebox.showerror("Error", "Window Length must be an odd integer.")
                    return
                if poly_order >= win_len:
                    messagebox.showerror("Error", "Polynomial Order must be less than Window Length.")
                    return
                
                self._apply_savgol_filter(win_len, poly_order)
                dialog.destroy()
            except ValueError:
                messagebox.showerror("Error", "Please enter valid integers.")
        
        tk.Button(dialog, text="Apply Filter", command=on_apply).grid(row=2, column=0, columnspan=2, pady=10)

    def _apply_savgol_filter(self, window_len, poly_order):
        """Applies Savitzky-Golay filtering to the current buffer."""
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        dataset = AXIS_STATE.get('Data', [])
        data = dataset[cur_buf]
        if data and data.get('t') == '1d':
            # Check if we have enough data points
            if len(data['d']) < window_len:
                messagebox.showerror("Error", f"Window length ({window_len}) is greater than data length ({len(data['d'])}).")
                return
            
            # Apply filter
            data['d'] = savgol_filter(data['d'], window_length=window_len, polyorder=poly_order)
            log(f"Applied Savitzky-Golay filter (Win={window_len}, Poly={poly_order}) to Buffer {cur_buf}.")
            PlotBuf(cur_buf)
        else:
            messagebox.showwarning("Filter", "Savitzky-Golay filter is currently only for 1D spectra.")

    def _open_normalization_dialog(self):
        """Opens the XANES normalization tool."""
        if not self._prepare_working_buffer("Normalization"):
            return
        
        from ax_normalization import launch_normalization
        launch_normalization(self.master, self)

    def _norm_pick_start(self, dialog_ref, mode):
        """Initializes the interactive range picker for normalization."""
        self._norm_pick_active = True
        self._norm_pick_mode = mode
        self._norm_dialog_ref = dialog_ref
        self._norm_pick_x1 = None
        
        AXIS_STATE['zoom_mode_active'] = False
        if AXIS_STATE.get('rectangle_selector'):
            AXIS_STATE['rectangle_selector'].set_active(False)
            
        canvas = AXIS_STATE.get('canvas_main')
        if canvas:
            if hasattr(self, '_norm_pick_cid'):
                canvas.mpl_disconnect(self._norm_pick_cid)
            self._norm_pick_cid = canvas.mpl_connect('button_press_event', self._on_norm_pick_click)
        log(f"Pick Mode: Select {mode}-edge boundary 1.")

    def _on_norm_pick_click(self, event):
        """Click handler for selecting normalization boundaries."""
        if not getattr(self, '_norm_pick_active', False): return
        if not event.inaxes: return
        
        if getattr(self, '_norm_pick_x1', None) is None:
            self._norm_pick_x1 = event.xdata
            AXIS_STATE['ax_main'].axvline(event.xdata, color='blue', linestyle='--', alpha=0.5)
            AXIS_STATE['canvas_main'].draw()
            log(f"Pick boundary 1 at {event.xdata:.3f}. Click boundary 2.")
        else:
            x1 = self._norm_pick_x1
            x2 = event.xdata
            x_min, x_max = min(x1, x2), max(x1, x2)
            
            # Update the existing dialog
            dialog = getattr(self, '_norm_dialog_ref', None)
            if dialog:
                if self._norm_pick_mode == 'pre':
                    dialog.ent_pre_start.delete(0, tk.END)
                    dialog.ent_pre_start.insert(0, f"{x_min:.2f}")
                    dialog.ent_pre_end.delete(0, tk.END)
                    dialog.ent_pre_end.insert(0, f"{x_max:.2f}")
                else:
                    dialog.ent_post_start.delete(0, tk.END)
                    dialog.ent_post_start.insert(0, f"{x_min:.2f}")
                    dialog.ent_post_end.delete(0, tk.END)
                    dialog.ent_post_end.insert(0, f"{x_max:.2f}")
            
            self._norm_pick_active = False
            self._norm_pick_x1 = None
            canvas = AXIS_STATE.get('canvas_main')
            if canvas and hasattr(self, '_norm_pick_cid'):
                canvas.mpl_disconnect(self._norm_pick_cid)
            log(f"Normalization Pick Complete: {x_min:.3f} to {x_max:.3f}")
            PlotBuf(AXIS_STATE['CurBuf']) # Re-plot to clear the blue lines

    def _norm_pick_stop(self):
        """Safely disconnects normalization picker."""
        self._norm_pick_active = False
        canvas = AXIS_STATE.get('canvas_main')
        if canvas and hasattr(self, '_norm_pick_cid'):
            canvas.mpl_disconnect(self._norm_pick_cid)

    def _open_image_repair_dialog(self):
        """Opens the Advanced Image Repair suite."""
        ImageRepairDialog(self.master, self._image_repair_callback, self._image_repair_stop)

    def _image_repair_callback(self, active, mode, params):
        """Handles pick mode activation or automated runs."""
        if active and mode == 'auto':
            cur_buf = AXIS_STATE['CurBuf']
            data = AXIS_STATE['Data'][cur_buf]
            if not data or data.get('t') != '2d':
                messagebox.showwarning("Repair", "Target buffer must be a 2D image.")
                return
            
            new_img, msg = auto_despike(data, params.get('sigma', 5.0))
            new_struct = copy.deepcopy(data)
            new_struct['d'] = new_img
            new_struct['dl'] += f" (AutoDespike)"
            if 'source_buf' in new_struct: del new_struct['source_buf']
            AXIS_STATE['Data'][0] = new_struct
            AXIS_STATE['Label'][0] = f" 0  {new_struct['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(0)
            log(msg)
            return

        AXIS_STATE['image_repair_active'] = active
        AXIS_STATE['image_repair_mode'] = mode
        AXIS_STATE['image_repair_params'] = params
        if 'repair_p1' in AXIS_STATE: del AXIS_STATE['repair_p1']
        
        if active:
            log(f"Image Repair: {mode.upper()} mode active.")
        else:
            log("Image Repair: Pick mode stopped.")

    def _image_repair_stop(self):
        """Cleanup on dialog close."""
        AXIS_STATE['image_repair_active'] = False
        if 'repair_p1' in AXIS_STATE: del AXIS_STATE['repair_p1']

    # --- Peak Area (Spectra) ---
    def _open_peak_area(self):
        cur_buf = AXIS_STATE['CurBuf']; cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d': 
            messagebox.showwarning("Peak Area", "Current buffer must contain a 1D spectrum."); return
        messagebox.showinfo("Peak Area", "Drag a rectangle over the peak to calculate the area.")
        ax = AXIS_STATE['ax_main']
        if AXIS_STATE.get('peak_area_selector'):
            AXIS_STATE['peak_area_selector'].set_active(False)
        self.selector = RectangleSelector(ax, self._on_peak_area_select, useblit=True, button=[1])
        AXIS_STATE['peak_area_selector'] = self.selector

    def _on_peak_area_select(self, eclick, erelease):
        x1, x2 = sorted([eclick.xdata, erelease.xdata])
        cur_buf = AXIS_STATE['CurBuf']; s = AXIS_STATE['Data'][cur_buf]
        x, d = s['x'], s['d']
        mask = (x >= x1) & (x <= x2)
        if not np.any(mask): 
            messagebox.showwarning("Peak Area", "No data points in selection."); return
        x_sel, ds = x[mask], d[mask]
        
        # NumPy 2.0 compatibility: np.trapz was moved to np.trapezoid
        if hasattr(np, 'trapezoid'):
            area_raw = np.trapezoid(ds, x_sel)
        else:
            area_raw = np.trapz(ds, x_sel)
            
        y1, y2 = ds[0], ds[-1]
        baseline = np.linspace(y1, y2, len(x_sel))
        
        if hasattr(np, 'trapezoid'):
            area_net = np.trapezoid(ds - baseline, x_sel)
        else:
            area_net = np.trapz(ds - baseline, x_sel)
        messagebox.showinfo("Peak Area", f"Limits: {x1:.4f} to {x2:.4f}\n\nRaw Area: {area_raw:.6f}\nNet Area: {area_net:.6f}")
        if AXIS_STATE.get('peak_area_selector'):
            AXIS_STATE['peak_area_selector'].set_active(False)
            AXIS_STATE['peak_area_selector'] = None

    def _integrate_spectrum(self):
        """Performs cumulative integration of the current 1D spectrum."""
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Integrate", "Current buffer must contain a 1D spectrum."); return
        
        x = data['x']; d = data['d']
        
        # Cumulative trapezoidal integration
        # dx = np.diff(x)
        # y_avg = (d[:-1] + d[1:]) / 2.0
        # integral = np.zeros_like(d)
        # integral[1:] = np.cumsum(y_avg * dx)
        
        # Scipy has a cumulative_trapezoid, but let's do it manually with numpy for version safety
        dx = np.diff(x)
        y_avg = (d[:-1] + d[1:]) / 2.0
        integral_vals = np.zeros(len(d))
        integral_vals[1:] = np.cumsum(y_avg * dx)
        
        new_data = copy.deepcopy(data)
        new_data['d'] = integral_vals
        new_data['dl'] += " (Integrated)"
        new_data['yl'] = f"Integral of {data.get('yl', 'Intensity')}"
        if 'source_buf' in new_data: del new_data['source_buf']
        
        AXIS_STATE['Data'][0] = new_data
        AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        log(f"Integrated spectrum in Buffer {cur_buf}. Total Area: {integral_vals[-1]:.6f}")

    def _differentiate_spectrum(self):
        """Performs numerical differentiation of the current 1D spectrum."""
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Differentiate", "Current buffer must contain a 1D spectrum."); return
        
        x = data['x']; d = data['d']
        if len(d) < 2: return
        
        # Numerical gradient dy/dx
        try:
            deriv = np.gradient(d, x)
        except Exception as e:
            messagebox.showerror("Error", f"Differentiation failed: {e}"); return
        
        new_data = copy.deepcopy(data)
        new_data['d'] = deriv
        new_data['dl'] += " (Differentiated)"
        new_data['yl'] = f"d({data.get('yl', 'Intensity')})/dx"
        if 'source_buf' in new_data: del new_data['source_buf']
        
        AXIS_STATE['Data'][0] = new_data
        AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(0)
        log(f"Differentiated spectrum in Buffer {cur_buf}.")

    # --- Image Statistics ---
    def _stats_all(self, ignore_zeros=False):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data['t'] != '2d':
            messagebox.showwarning("Stats", "Current buffer must be a 2D image."); return
        img = data['d']
        vals = img[img > 0] if ignore_zeros else img
        avg, std = (np.mean(vals), np.std(vals)) if vals.size > 0 else (0.0, 0.0)
        messagebox.showinfo("Image Average", f"Target: Whole Image{' (nonzero)' if ignore_zeros else ''}\n\nAverage: {avg:.6f}\nStd Dev: {std:.6f}\nPixels: {vals.size}")

    def _stats_roi_start(self, ignore_zeros=False):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data['t'] != '2d':
            messagebox.showwarning("Stats", "Current buffer must be a 2D image."); return
        messagebox.showinfo("ROI Stats", "Select a polygon on the image.\nDouble-click to finish.")
        ax = AXIS_STATE['ax_main']
        if AXIS_STATE.get('stats_roi_selector'):
            AXIS_STATE['stats_roi_selector'].disconnect_events()
        AXIS_STATE['stats_roi_ignore_zeros'] = ignore_zeros
        poly = PolygonSelector(ax, self._on_stats_roi_finished, useblit=True, props=dict(color='r', alpha=0.5))
        AXIS_STATE['stats_roi_selector'] = poly

    def _on_stats_roi_finished(self, verts):
        if not verts or len(verts) < 3: return
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        img = data['d']; nx, ny = img.shape
        # Convert physical verts to indices
        xa, ya = data.get('x', np.arange(nx)), data.get('y', np.arange(ny))
        def to_idx(px, py):
            return (np.abs(xa - px)).argmin(), (np.abs(ya - py)).argmin()
        idx_verts = [to_idx(vx, vy) for vx, vy in verts]
        path = Path(idx_verts)
        gx, gy = np.meshgrid(np.arange(nx), np.arange(ny), indexing='ij')
        points = np.column_stack((gx.flatten(), gy.flatten()))
        mask = path.contains_points(points).reshape((nx, ny))
        vals = img[mask]
        if AXIS_STATE.get('stats_roi_ignore_zeros'): vals = vals[vals > 0]
        avg, std = (np.mean(vals), np.std(vals)) if vals.size > 0 else (0.0, 0.0)
        messagebox.showinfo("ROI Average", f"Target: ROI{' (nonzero)' if AXIS_STATE.get('stats_roi_ignore_zeros') else ''}\n\nAverage: {avg:.6f}\nStd Dev: {std:.6f}\nPixels: {np.sum(mask)}")
        if AXIS_STATE.get('stats_roi_selector'):
            AXIS_STATE['stats_roi_selector'].disconnect_events()
            AXIS_STATE['stats_roi_selector'] = None

    def _linescan_add_horizontal_lines(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Linescans", "Current buffer must be a 2D linescan image."); return
        
        numerical = messagebox.askyesno("Linescans", "Enter line locations numerically?")
        if numerical:
            y_coords = data['y']; y_min, y_max = min(y_coords), max(y_coords)
            dialog = LinescanNumericalDialog(self.master, "Horizontal Range", "Y Position", y_min, y_max, AXIS_STATE['Label'])
            if not dialog.result: return
            val1, val2, target_buf = dialog.result
            
            AXIS_STATE['linescan_mode'] = 'horizontal'
            AXIS_STATE['linescan_clicks'] = [(0, val1), (0, val2)]
            self._do_linescan_analysis(target_buf=target_buf)
        else:
            messagebox.showinfo("Linescans", "Click two points on the image to define the vertical range (Horizontal lines).")
            self._setup_linescan_selection('horizontal')

    def _linescan_add_vertical_lines(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Linescans", "Current buffer must be a 2D linescan image."); return
            
        numerical = messagebox.askyesno("Linescans", "Enter line locations numerically?")
        if numerical:
            x_coords = data['x']; x_min, x_max = min(x_coords), max(x_coords)
            dialog = LinescanNumericalDialog(self.master, "Vertical Range", "X Position", x_min, x_max, AXIS_STATE['Label'])
            if not dialog.result: return
            val1, val2, target_buf = dialog.result
            
            AXIS_STATE['linescan_mode'] = 'vertical'
            AXIS_STATE['linescan_clicks'] = [(val1, 0), (val2, 0)]
            self._do_linescan_analysis(target_buf=target_buf)
        else:
            messagebox.showinfo("Linescans", "Click two points on the image to define the horizontal range (Vertical lines).")
            self._setup_linescan_selection('vertical')

    def _setup_linescan_selection(self, mode):
        if AXIS_STATE.get('linescan_cid'):
            AXIS_STATE['canvas_main'].mpl_disconnect(AXIS_STATE['linescan_cid'])
        
        AXIS_STATE['linescan_mode'] = mode
        AXIS_STATE['linescan_clicks'] = []
        AXIS_STATE['linescan_cid'] = AXIS_STATE['canvas_main'].mpl_connect('button_press_event', self._on_linescan_click)
        
    def _on_linescan_click(self, event):
        if event.inaxes != AXIS_STATE['ax_main']: return
        
        AXIS_STATE['linescan_clicks'].append((event.xdata, event.ydata))
        ax = AXIS_STATE['ax_main']
        
        mode = AXIS_STATE['linescan_mode']
        if mode == 'horizontal':
            ax.axhline(event.ydata, color='red', linestyle='--')
        else:
            ax.axvline(event.xdata, color='red', linestyle='--')
            
        AXIS_STATE['canvas_main'].draw()
        
        if len(AXIS_STATE['linescan_clicks']) == 2:
            AXIS_STATE['canvas_main'].mpl_disconnect(AXIS_STATE['linescan_cid'])
            AXIS_STATE['linescan_cid'] = None
            self._do_linescan_analysis()

    def _do_linescan_analysis(self, target_buf=None):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        mode = AXIS_STATE['linescan_mode']; clicks = AXIS_STATE['linescan_clicks']
        img = data['d']; x_coords = data['x']; y_coords = data['y']
        
        if mode == 'horizontal':
            y1, y2 = clicks[0][1], clicks[1][1]; y_min, y_max = min(y1, y2), max(y1, y2)
            idx = np.where((y_coords >= y_min) & (y_coords <= y_max))[0]
            if len(idx) == 0: messagebox.showerror("Error", "No data points in selected range."); return
            spectrum = np.mean(img[:, idx], axis=1)
            new_x = x_coords; xl = data.get('xl', 'Energy'); label = f"Integrated {y_min:.3g}-{y_max:.3g}"
        else:
            x1, x2 = clicks[0][0], clicks[1][0]; x_min, x_max = min(x1, x2), max(x1, x2)
            idx = np.where((x_coords >= x_min) & (x_coords <= x_max))[0]
            if len(idx) == 0: messagebox.showerror("Error", "No data points in selected range."); return
            spectrum = np.mean(img[idx, :], axis=0)
            new_x = y_coords; xl = data.get('yl', 'Position'); label = f"Profile {x_min:.3g}-{x_max:.3g}"

        if target_buf is None:
            target_buf = simpledialog.askinteger("Linescans", "Destination Buffer (1-9):", initialvalue=1, minvalue=1, maxvalue=9)
        if target_buf is None: return
        
        AXIS_STATE['Data'][target_buf] = {
            't': '1d', 'd': spectrum.astype(np.float32), 'x': new_x.astype(np.float32),
            'xl': xl, 'yl': 'Intensity', 'dl': f"Linescan Seg from Buf {cur_buf}: {label}"
        }
        AXIS_STATE['Label'][target_buf] = f" {target_buf}  {label}"
        self._update_buffer_labels()
        self.handle_destination_selection(target_buf)

    def _linescan_normalize_i0(self):
        log("Normalization: Starting...")
        cur_buf = AXIS_STATE['CurBuf']
        labels = AXIS_STATE['Label']
        
        # Unified Dialog
        dialog = NormalizationBuffersDialog(self.master, cur_buf, labels)
        if not dialog.result:
            log("Normalization: User cancelled."); return
            
        i0_buf, ls_buf, target_buf = dialog.result
        log(f"Normalization: I0={i0_buf}, LS={ls_buf}, Target={target_buf}")

        # 1. Validate I0
        i0_data = AXIS_STATE['Data'][i0_buf]
        if not i0_data or i0_data.get('t') != '1d':
            messagebox.showerror("Error", f"Buffer {i0_buf} must contain a 1D spectrum."); return
            
        # 2. Validate Linescan
        ls_data = AXIS_STATE['Data'][ls_buf]
        if not ls_data or ls_data.get('t') != '2d':
            messagebox.showerror("Error", f"Buffer {ls_buf} must contain a 2D linescan image."); return
            
        # 3. Align and Calculate
        try:
            ls_energy = ls_data['x']; i0_energy = i0_data['x']; i0_vals = i0_data['d']
            
            if not np.array_equal(ls_energy, i0_energy):
                log(f"Normalization: Aligning I0 to Linescan energy scale...")
                i0_interp = np.interp(ls_energy, i0_energy, i0_vals)
            else:
                i0_interp = i0_vals
                
            img = ls_data['d']
            img_safe = np.where(img <= 0, 1e-10, img)
            i0_safe = np.where(i0_interp <= 0, 1e-10, i0_interp)
            
            if img.shape[0] != len(i0_safe):
                messagebox.showerror("Error", f"Dimension mismatch: Image rows ({img.shape[0]}) != I0 points ({len(i0_safe)})"); return

            ratio = i0_safe[:, np.newaxis] / img_safe 
            od = np.log(ratio)
            
        except Exception as e:
            log(f"Normalization EXCEPTION: {str(e)}")
            messagebox.showerror("Error", f"Math error: {str(e)}"); return
        
        # 4. Save and Show
        try:
            new_data = copy.deepcopy(ls_data)
            new_data['d'] = od.astype(np.float32)
            new_data['yl'] = "Optical Density"
            new_data['dl'] = f"OD {ls_data.get('dl', 'Linescan')} / I0(Buf {i0_buf})"
            if 'source_buf' in new_data: del new_data['source_buf']
            
            AXIS_STATE['Data'][target_buf] = new_data
            AXIS_STATE['Label'][target_buf] = f" {target_buf}  {new_data['dl']}"
            self._update_buffer_labels()
            log(f"Normalization: Saved to Buffer {target_buf}")
            self.handle_destination_selection(target_buf)
        except Exception as e:
            log(f"Normalization EXCEPTION during save: {str(e)}")
            messagebox.showerror("Error", f"Error saving result: {str(e)}")

    def _set_colormap(self, cmap_name):
        AXIS_STATE['cmap'] = cmap_name
        cur_buf = AXIS_STATE['CurBuf']
        PlotBuf(cur_buf)
        self._update_thumbnails()
        log(f"Colormap set to: {cmap_name}")

    def _show_image_histogram(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Histogram", "Current buffer must contain a 2D image."); return
            
        ImageHistogramDialog(self.master, data['d'], title=f"Histogram: {data.get('dl', 'Image')}")

    # --- Delete Region ---
    def _delete_region_start(self, mode):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Delete Region", "Current buffer must contain a 2D image."); return
            
        self._delete_region_cleanup()
        AXIS_STATE['delete_region_active'] = True
        AXIS_STATE['delete_region_mode'] = mode
        AXIS_STATE['delete_region_points'] = []
        
        ax = AXIS_STATE['ax_main']
        if mode == 'rect':
            props = dict(facecolor='red', edgecolor='white', alpha=0.3, fill=True)
            AXIS_STATE['delete_region_selector'] = RectangleSelector(ax, self._delete_region_onselect, useblit=True, props=props)
            log("Delete Region: RECT mode active. Drag to select.")
        elif mode == 'poly':
            props = dict(color='red', linewidth=2)
            AXIS_STATE['delete_region_selector'] = PolygonSelector(ax, self._delete_region_onselect, useblit=True, props=props)
            log("Delete Region: POLYGON mode active. Click points, double-click to finish.")
        elif mode == 'circle':
            props = dict(facecolor='red', edgecolor='white', alpha=0.3, fill=True)
            AXIS_STATE['delete_region_selector'] = EllipseSelector(ax, self._delete_region_onselect, useblit=True, props=props, interactive=True)
            log("Delete Region: CIRCLE/ELLIPSE mode active. Drag to define region.")
        elif mode == 'point':
            log("Delete Region: POINT mode active. Click pixel to delete.")

    def _delete_region_handle_click(self, event):
        mode = AXIS_STATE.get('delete_region_mode')
        points = AXIS_STATE.get('delete_region_points', [])
        points.append((event.xdata, event.ydata))
        
        ax = AXIS_STATE['ax_main']
        if mode == 'point':
            cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
            ix = (np.abs(data['x'] - event.xdata)).argmin()
            iy = (np.abs(data['y'] - event.ydata)).argmin()
            mask = np.zeros(data['d'].shape, dtype=bool)
            mask[ix, iy] = True
            self._delete_region_execute(mask, f"Point ({event.xdata:.3f}, {event.ydata:.3f})")
        elif mode == 'circle':
            # This is now handled by EllipseSelector
            pass

    def _delete_region_onselect(self, *args):
        mode = AXIS_STATE.get('delete_region_mode')
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        nx, ny = data['d'].shape
        x_mesh, y_mesh = np.meshgrid(data['x'], data['y'], indexing='ij')
        pts = np.vstack((x_mesh.flatten(), y_mesh.flatten())).T
        
        if mode == 'rect':
            eclick, erelease = args
            x1, y1 = eclick.xdata, eclick.ydata
            x2, y2 = erelease.xdata, erelease.ydata
            verts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
            path = Path(verts)
            mask = path.contains_points(pts).reshape((nx, ny))
            desc = f"Rect ({x1:.2f},{y1:.2f} to {x2:.2f},{y2:.2f})"
        elif mode == 'circle':
            eclick, erelease = args
            xmin, xmax = sorted([eclick.xdata, erelease.xdata])
            ymin, ymax = sorted([eclick.ydata, erelease.ydata])
            xc, yc = (xmin + xmax)/2, (ymin + ymax)/2
            a, b = (xmax - xmin)/2, (ymax - ymin)/2
            if a == 0: a = 1e-10
            if b == 0: b = 1e-10
            # Ellipse mask: ((x-xc)/a)^2 + ((y-yc)/b)^2 <= 1
            mask = (((x_mesh - xc)/a)**2 + ((y_mesh - yc)/b)**2) <= 1
            desc = f"Ellipse (Center {xc:.2f}, {yc:.2f})"
        else: # poly
            verts = args[0]
            path = Path(verts)
            mask = path.contains_points(pts).reshape((nx, ny))
            desc = "Polygon Region"
            
        self._delete_region_execute(mask, desc)

    def _delete_region_execute(self, mask, description):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not np.any(mask):
            messagebox.showwarning("Delete Region", "No pixels selected."); self._delete_region_cleanup(); return
            
        # Unified Dialog
        avg_val = np.mean(data['d'][mask])
        dialog = DeleteRegionDialog(self.master, avg_val, cur_buf, AXIS_STATE['Label'])
        if not dialog.result:
            self._delete_region_cleanup(); return
            
        new_val, target_buf = dialog.result
        
        # 3. Apply
        new_img = data['d'].copy()
        new_img[mask] = new_val
        
        # 4. Save
        new_data = copy.deepcopy(data)
        new_data['d'] = new_img.astype(np.float32)
        new_data['dl'] += f" (Deleted {description})"
        if 'source_buf' in new_data: del new_data['source_buf']
        
        AXIS_STATE['Data'][target_buf] = new_data
        AXIS_STATE['Label'][target_buf] = f" {target_buf}  {new_data['dl']}"
        self._update_buffer_labels()
        log(f"Delete Region: Modified image saved to Buffer {target_buf}")
        self._delete_region_cleanup()
        self.handle_destination_selection(target_buf)

    def _delete_region_cleanup(self):
        AXIS_STATE['delete_region_active'] = False
        if AXIS_STATE.get('delete_region_selector'):
            AXIS_STATE['delete_region_selector'].set_visible(False)
            AXIS_STATE['delete_region_selector'] = None
        AXIS_STATE['delete_region_points'] = []
        PlotBuf(AXIS_STATE['CurBuf'])

    # --- Image Profile ---
    def _image_profile_start(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Profile", "Current buffer must contain a 2D image."); return
            
        AXIS_STATE['image_profile_active'] = True
        AXIS_STATE['image_profile_points'] = []
        log("Image Profile: CLICK 1: Start Point, CLICK 2: End Point.")
        messagebox.showinfo("Profile", "Click 1: Start Point. Click 2: End Point.")

    def _image_profile_handle_click(self, event):
        points = AXIS_STATE.get('image_profile_points', [])
        points.append((event.xdata, event.ydata))
        
        ax = AXIS_STATE['ax_main']
        pt_idx = len(points)
        bg = 'gold' if pt_idx == 1 else 'orange'
        
        ax.plot(event.xdata, event.ydata, 'o', color=bg, markeredgecolor='black', markeredgewidth=2, markersize=10, zorder=12)
        ax.plot(event.xdata, event.ydata, '+', color='black', markeredgewidth=2, markersize=14, zorder=13)
        _create_smart_callout(ax, f"P{pt_idx}", event.xdata, event.ydata, bg_color=bg, border_color='black')
        AXIS_STATE['canvas_main'].draw()
        
        if len(points) == 1:
            log(f"Profile Start: Point 1 set at ({event.xdata:.4f}, {event.ydata:.4f}). Move mouse and click Point 2.")
        elif len(points) == 2:
            p1, p2 = points[0], points[1]
            ax.plot([p1[0], p2[0]], [p1[1], p2[1]], 'gold', linestyle='--', linewidth=2, zorder=10)
            AXIS_STATE['canvas_main'].draw()
            self._image_profile_execute(p1, p2)

    def _image_profile_execute(self, p1, p2):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        img = data['d']; x_coords = data['x']; y_coords = data['y']
        
        # 1. Calc profile points
        dist = np.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
        dx = np.abs(np.diff(x_coords)[0]); dy = np.abs(np.diff(y_coords)[0])
        n_pts = int(dist / min(dx, dy)) + 2
        n_pts = max(min(n_pts, 1000), 20) # Reasonable range
        
        line_x = np.linspace(p1[0], p2[0], n_pts)
        line_y = np.linspace(p1[1], p2[1], n_pts)
        dist_axis = np.linspace(0, dist, n_pts)
        
        # 2. Interpolate
        try:
            from scipy.interpolate import RegularGridInterpolator
            # STXM data is often (nx, ny) with x and y vectors
            interp = RegularGridInterpolator((x_coords, y_coords), img, bounds_error=False, fill_value=0)
            pts = np.array([line_x, line_y]).T
            profile_d = interp(pts)
        except Exception:
            # Nearest neighbor fallback
            profile_d = []
            for lx, ly in zip(line_x, line_y):
                ix = (np.abs(x_coords - lx)).argmin()
                iy = (np.abs(y_coords - ly)).argmin()
                profile_d.append(img[ix, iy])
            profile_d = np.array(profile_d)

        # 3. Destination Buffer
        target_buf = simpledialog.askinteger("Profile", "Destination Buffer (1-9):", initialvalue=0, minvalue=0, maxvalue=9)
        if target_buf is None: self._image_profile_cleanup(); return

        # 4. Save 1D Spectrum
        new_data = {
            't': '1d',
            'x': dist_axis.astype(np.float32),
            'd': profile_d.astype(np.float32),
            'xl': f"Distance from ({p1[0]:.2f}, {p1[1]:.2f})",
            'yl': data.get('yl', 'Intensity'),
            'dl': f"Profile of {data.get('dl', 'Image')}"
        }
        
        AXIS_STATE['Data'][target_buf] = new_data
        AXIS_STATE['Label'][target_buf] = f" {target_buf}  {new_data['dl']}"
        self._update_buffer_labels()
        log(f"Image Profile: Saved 1D profile to Buffer {target_buf}")
        
        self._image_profile_cleanup()
        self.handle_destination_selection(target_buf)

    def _image_profile_cleanup(self):
        AXIS_STATE['image_profile_active'] = False
        AXIS_STATE['image_profile_points'] = []
        preview_line = AXIS_STATE.pop('image_profile_preview_line', None)
        if preview_line and AXIS_STATE.get('ax_main'):
            try: preview_line.remove()
            except: pass
        PlotBuf(AXIS_STATE['CurBuf'])

    # --- Clean FT ---
    def _open_clean_ft_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Clean FT", "Current buffer must contain a 2D image."); return
            
        from ax_clean_ft import CleanFTDialog
        CleanFTDialog(self.master, data, self._apply_clean_ft)

    def _apply_clean_ft(self, new_img):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        new_data = copy.deepcopy(data)
        new_data['d'] = new_img.astype(np.float32)
        new_data['dl'] += " (Clean FT)"
        if 'source_buf' in new_data: del new_data['source_buf']
        
        AXIS_STATE['Data'][0] = new_data
        AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
        AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0)
        log("Clean FT: Filtered image saved to Buffer 0.")

    # --- Advanced Filters (Median/Lee) ---
    def _open_advanced_filter_dialog(self, filter_type):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data: messagebox.showwarning("Filter", "Buffer is empty."); return
        
        title = "Median Filter" if filter_type == "median" else "Lee Filter"
        size = simpledialog.askinteger(title, "Enter window size (pixels, e.g. 3, 5, 7):", initialvalue=3, minvalue=3, maxvalue=51)
        if not size: return
        
        try:
            from scipy.ndimage import median_filter, uniform_filter
            d = data['d'].astype(np.float32)
            
            if filter_type == "median":
                if data.get('t') == '2d':
                    result_d = median_filter(d, size=(size, size))
                else:
                    result_d = median_filter(d, size=size)
                suffix = f"Med{size}"
            else: # Lee Filter
                if data.get('t') == '2d':
                    img_mean = uniform_filter(d, (size, size))
                    img_sqr_mean = uniform_filter(d**2, (size, size))
                    img_var = np.maximum(0, img_sqr_mean - img_mean**2)
                    noise_var = np.var(d)
                    weights = img_var / (img_var + noise_var + 1e-10)
                    result_d = img_mean + weights * (d - img_mean)
                else:
                    d_mean = uniform_filter(d, size)
                    d_sqr_mean = uniform_filter(d**2, size)
                    d_var = np.maximum(0, d_sqr_mean - d_mean**2)
                    noise_var = np.var(d)
                    weights = d_var / (d_var + noise_var + 1e-10)
                    result_d = d_mean + weights * (d - d_mean)
                suffix = f"Lee{size}"
                
            # Save to Buffer 0
            new_data = copy.deepcopy(data)
            new_data['d'] = result_d.astype(np.float32)
            new_data['dl'] += f" ({suffix})"
            if 'source_buf' in new_data: del new_data['source_buf']
            
            AXIS_STATE['Data'][0] = new_data
            AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels()
            self._update_thumbnails()
            PlotBuf(0)
            log(f"Filter: {title} ({size}) -> Buffer 0")
            
        except Exception as e:
            messagebox.showerror("Filter Error", f"Failed to apply filter: {str(e)}")
            log(f"Filter Error: {str(e)}")

    def _open_deglitch_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '1d':
            messagebox.showwarning("Deglitch", "Target must be a 1D spectrum."); return
            
        thresh = simpledialog.askfloat("Deglitch", "Enter Threshold (Sigma, e.g. 5.0):", initialvalue=5.0, minvalue=1.0)
        if thresh is None: return
        
        try:
            from scipy.ndimage import median_filter
            d = data['d'].astype(np.float32)
            med = median_filter(d, size=3)
            diff = np.abs(d - med)
            std = np.std(diff)
            mask = diff > (thresh * std)
            count = np.sum(mask)
            
            new_d = d.copy()
            new_d[mask] = med[mask]
            
            new_data = copy.deepcopy(data)
            new_data['d'] = new_d
            new_data['dl'] += f" (Deglitch {thresh}s)"
            AXIS_STATE['Data'][0] = new_data
            AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0)
            log(f"Deglitch: Fixed {count} points (Thresh={thresh}) -> Buffer 0")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _open_despike_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data or data.get('t') != '2d':
            messagebox.showwarning("Despike", "Target must be a 2D image."); return
            
        thresh = simpledialog.askfloat("Despike", "Enter Threshold (Sigma, e.g. 5.0):", initialvalue=5.0, minvalue=1.0)
        if thresh is None: return
        
        try:
            from ax_image_repair import auto_despike
            new_img, msg = auto_despike(data, thresh)
            
            new_data = copy.deepcopy(data)
            new_data['d'] = new_img
            new_data['dl'] += f" (Despike {thresh}s)"
            AXIS_STATE['Data'][0] = new_data
            AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0)
            log(f"Despike: {msg} -> Buffer 0")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def _open_convolve_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if not data: return
        
        width = simpledialog.askinteger("Convolve", "Enter Boxcar Width (pixels, e.g. 3):", initialvalue=3, minvalue=2)
        if not width: return
        
        try:
            from scipy.ndimage import uniform_filter
            d = data['d'].astype(np.float32)
            if data.get('t') == '2d':
                result_d = uniform_filter(d, size=(width, width))
            else:
                result_d = uniform_filter(d, size=width)
                
            new_data = copy.deepcopy(data)
            new_data['d'] = result_d
            new_data['dl'] += f" (Convol {width})"
            AXIS_STATE['Data'][0] = new_data
            AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"
            AXIS_STATE['CurBuf'] = 0
            self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0)
            log(f"Convolve: Applied {width}pt boxcar -> Buffer 0")
        except Exception as e:
            messagebox.showerror("Error", str(e))

class ImageHistogramDialog(tk.Toplevel):
    def __init__(self, parent, data, title="Image Histogram"):
        super().__init__(parent)
        self.title(title)
        self.data = data
        self.create_widgets()
        self.plot_histogram()
        
    def create_widgets(self):
        self.fig = plt.Figure(figsize=(7, 5))
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
        # Add a close button
        btn_frame = tk.Frame(self, pady=5)
        btn_frame.pack(fill=tk.X)
        tk.Button(btn_frame, text="Close", command=self.destroy).pack()
        
    def plot_histogram(self):
        flat = self.data.flatten()
        valid_data = flat[np.isfinite(flat)]
        self.ax.clear()
        self.ax.hist(valid_data, bins=100, color='#2196F3', edgecolor='white', alpha=0.8)
        self.ax.set_title("Pixel Intensity Distribution")
        self.ax.set_xlabel("Value")
        self.ax.set_ylabel("Frequency")
        self.ax.grid(True, alpha=0.3)
        self.fig.tight_layout()
        self.canvas.draw()

        self.ax.grid(True, alpha=0.3)
        self.fig.tight_layout()
        self.canvas.draw()

class DeleteRegionDialog(simpledialog.Dialog):
    def __init__(self, parent, avg_val, cur_buf, labels):
        self.avg_val = avg_val
        self.cur_buf = cur_buf
        self.labels = labels
        self.result = None
        super().__init__(parent, title="Delete Region")

    def body(self, master):
        tk.Label(master, text=f"Region Average: {self.avg_val:.4f}", font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        tk.Label(master, text="Replacement Value:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.ent_val = tk.Entry(master, width=15)
        self.ent_val.grid(row=1, column=1, padx=5, pady=5)
        self.ent_val.insert(0, f"{self.avg_val:.4f}")
        
        tk.Label(master, text="Destination Buffer:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.dest_cb = ttk.Combobox(master, values=[self.labels[i] for i in range(1, 10)], width=30, state="readonly")
        self.dest_cb.grid(row=2, column=1, padx=5, pady=5)
        self.dest_cb.current(self.cur_buf-1 if 1 <= self.cur_buf <= 9 else 0)
        
        return self.ent_val

    def apply(self):
        try:
            val = float(self.ent_val.get())
            dest = int(self.dest_cb.get().split()[0])
            self.result = (val, dest)
        except Exception as err:
            messagebox.showerror("Error", f"Invalid input: {err}")

class NormalizationBuffersDialog(simpledialog.Dialog):
    def __init__(self, parent, cur_buf, labels):
        self.cur_buf = cur_buf
        self.labels = labels
        self.result = None
        super().__init__(parent, title="Linescan Normalization")

    def body(self, master):
        tk.Label(master, text="Select buffers for OD calculation:", font=("Arial", 10, "bold")).grid(row=0, column=0, columnspan=2, pady=10)
        
        # I0 Selection
        tk.Label(master, text="I0 Spectrum:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.i0_cb = ttk.Combobox(master, values=[self.labels[i] for i in range(1, 10)], width=30, state="readonly")
        self.i0_cb.grid(row=1, column=1, padx=5, pady=5)
        self.i0_cb.current(0) # Default to Buf 1
        
        # Linescan Selection
        tk.Label(master, text="Linescan Image:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.ls_cb = ttk.Combobox(master, values=[self.labels[i] for i in range(1, 10)], width=30, state="readonly")
        self.ls_cb.grid(row=2, column=1, padx=5, pady=5)
        if 1 <= self.cur_buf <= 9:
            self.ls_cb.current(self.cur_buf - 1)
        else:
            self.ls_cb.current(0)
            
        # Destination Selection
        tk.Label(master, text="Destination:").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.dest_cb = ttk.Combobox(master, values=[self.labels[i] for i in range(1, 10)], width=30, state="readonly")
        self.dest_cb.grid(row=3, column=1, padx=5, pady=5)
        self.dest_cb.current(0) # Default to Buf 1

        return self.i0_cb

    def apply(self):
        # Extract buffer numbers from the selection strings (e.g. " 1 Empty" -> 1)
        def get_buf(s):
            return int(s.split()[0])
            
        self.result = (
            get_buf(self.i0_cb.get()),
            get_buf(self.ls_cb.get()),
            get_buf(self.dest_cb.get())
        )

class LinescanNumericalDialog(simpledialog.Dialog):
    def __init__(self, parent, title, label_text, min_val, max_val, labels):
        self.label_text = label_text
        self.min_val = min_val
        self.max_val = max_val
        self.labels = labels
        self.result = None
        super().__init__(parent, title=title)

    def body(self, master):
        tk.Label(master, text=f"Data Range: {self.min_val:.4f} to {self.max_val:.4f}", font=("Arial", 9, "italic")).grid(row=0, column=0, columnspan=2, pady=10)
        
        tk.Label(master, text=f"{self.label_text} Start:").grid(row=1, column=0, sticky='e', padx=5, pady=5)
        self.ent_start = tk.Entry(master, width=15)
        self.ent_start.grid(row=1, column=1, padx=5, pady=5)
        self.ent_start.insert(0, f"{self.min_val:.4f}")
        
        tk.Label(master, text=f"{self.label_text} End:").grid(row=2, column=0, sticky='e', padx=5, pady=5)
        self.ent_end = tk.Entry(master, width=15)
        self.ent_end.grid(row=2, column=1, padx=5, pady=5)
        self.ent_end.insert(0, f"{self.max_val:.4f}")
        
        tk.Label(master, text="Destination:").grid(row=3, column=0, sticky='e', padx=5, pady=5)
        self.dest_cb = ttk.Combobox(master, values=[self.labels[i] for i in range(1, 10)], width=30, state="readonly")
        self.dest_cb.grid(row=3, column=1, padx=5, pady=5)
        self.dest_cb.current(0)
        
        return self.ent_start

    def apply(self):
        try:
            s = float(self.ent_start.get())
            e = float(self.ent_end.get())
            dest = int(self.dest_cb.get().split()[0])
            self.result = (s, e, dest)
        except Exception as err:
            messagebox.showerror("Error", f"Invalid input: {err}")
