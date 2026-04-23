import tkinter as tk
from tkinter import messagebox, simpledialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector, Cursor
import copy

from axis_com import AXIS_STATE, BUFFER_COLORS
from plotbuf import PlotBuf
from ax_overplot import OverplotDialog
from ax_spectra_ops import SpectraOpsDialog
from ax_rgb_composite import RGBCompositeDialog
from axis_log import log
from ax_zoom_dialog import ZoomDialog
from ncb_load import ncb_load
from axb_load import axb_load
from read_raw_image import read_raw_image
from tif_load import tif_load
from spc_load import spc_load
from ax_file_load import ax_file_load
from ax_sdf import ax_sdf
from axb_save import axb_save
from ax_9pad import ax_9pad
from ax_calibration import CalibrationDialog

class AxisAppMixin:
    def _plot_overlaid(self, buffers, rescale=False, offset=0, scale_factor=None, single_buffer=None):
        cur_buf = AXIS_STATE['CurBuf']
        cur_data = AXIS_STATE['Data'][cur_buf]
        ax = AXIS_STATE['ax_main']
        if single_buffer is None:
            ax.clear()
            x = cur_data['x']; d = cur_data['d']
            color = BUFFER_COLORS.get(cur_buf, 'blue')
            if cur_buf == 0 and 'source_buf' in cur_data: color = BUFFER_COLORS.get(cur_data['source_buf'], 'black')
            elif cur_buf == 0: color = 'black'
            ax.plot(x, d, label=f"Buf {cur_buf}", color=color)
            ax.set_title(f"Overplot (Primary: {cur_buf})")
            ax.set_xlabel(cur_data.get('xl', 'X-Axis')); ax.set_ylabel('Intensity')
        bufs_to_plot = [single_buffer] if single_buffer else buffers
        for buf_idx in bufs_to_plot:
            s = AXIS_STATE['Data'][buf_idx]
            if s and s.get('t') == '1d':
                x_s = s['x']; d_s = s['d']
                d_plot = d_s.copy()
                if scale_factor is not None:
                     d_min = np.min(d_s); d_range = np.max(d_s) - d_min
                     if d_range == 0: d_range = 1
                     d_norm = (d_s - d_min) / d_range
                     d_plot = d_norm * scale_factor + offset
                elif offset != 0: d_min = np.min(d_s); d_plot = d_s - d_min + offset
                elif rescale:
                    max_s = np.max(d_s) if len(d_s) > 0 else 1.0
                    max_primary = np.max(cur_data['d']) if len(cur_data['d']) > 0 else 1.0
                    if max_s != 0: d_plot = d_s * (max_primary / max_s)
                color = BUFFER_COLORS.get(buf_idx, 'blue')
                ax.plot(x_s, d_plot, label=f"Buf {buf_idx}", color=color)
        ax.legend(); ax.grid(True); AXIS_STATE['canvas_main'].draw()
 
    def _open_peak_area(self):
        # We'll use the RectangleSelector to pick limits on the X axis.
        cur_buf = AXIS_STATE['CurBuf']; cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d': 
            messagebox.showwarning("Peak Area", "Current buffer must contain a 1D spectrum."); return
        
        messagebox.showinfo("Peak Area", "Drag a rectangle over the peak of interest to calculate the area.")
        
        ax = AXIS_STATE['ax_main']
        # If there's an existing selector, clear it
        if AXIS_STATE.get('peak_area_selector'):
            AXIS_STATE['peak_area_selector'].set_active(False)
            
        rs = RectangleSelector(ax, self._on_peak_area_select, useblit=True, button=[1])
        AXIS_STATE['peak_area_selector'] = rs

    def _on_peak_area_select(self, eclick, erelease):
        x1, x2 = sorted([eclick.xdata, erelease.xdata])
        cur_buf = AXIS_STATE['CurBuf']; s = AXIS_STATE['Data'][cur_buf]
        x = s['x']; d = s['d']
        mask = (x >= x1) & (x <= x2)
        if not np.any(mask): 
            messagebox.showwarning("Peak Area", "No data points in selection."); return
        
        x_sel = x[mask]; d_sel = d[mask]
        area_raw = np.trapz(d_sel, x_sel)
        
        # Linear background: line between start and end
        y1, y2 = d_sel[0], d_sel[-1]
        baseline = np.linspace(y1, y2, len(x_sel))
        area_net = np.trapz(d_sel - baseline, x_sel)
        
        messagebox.showinfo("Peak Area", 
            f"Limits: {x1:.4f} to {x2:.4f}\n\n"
            f"Raw Area: {area_raw:.6f}\n"
            f"Net Area (linear baseline): {area_net:.6f}")
        
        # Cleanup
        if AXIS_STATE.get('peak_area_selector'):
            AXIS_STATE['peak_area_selector'].set_active(False)
            AXIS_STATE['peak_area_selector'] = None

    def _open_spectra_math(self):
        cur_buf = AXIS_STATE['CurBuf']; cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d': messagebox.showwarning("Math", "Current buffer must contain a 1D spectrum."); return
        SpectraOpsDialog(self.master, cur_buf, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_spectra_math)

    def _do_spectra_math(self, op, target_buf, const_val):
        cur_buf = AXIS_STATE['CurBuf']; s1 = AXIS_STATE['Data'][cur_buf]; d1 = s1['d']; x1 = s1['x']
        if "Constant" in op:
            x_new = x1
            if op == "Add Constant": d_new = d1 + const_val; label_suffix = f"+ {const_val}"
            elif op == "Subtract Constant": d_new = d1 - const_val; label_suffix = f"- {const_val}"
            elif op == "Multiply Constant": d_new = d1 * const_val; label_suffix = f"* {const_val}"
            elif op == "Divide Constant":
                if const_val == 0: messagebox.showerror("Error", "Cannot divide by zero."); return
                d_new = d1 / const_val; label_suffix = f"/ {const_val}"
        else:
            s2 = AXIS_STATE['Data'][target_buf]; d2 = s2['d']; x2 = s2['x']
            x_min = max(np.min(x1), np.min(x2)); x_max = min(np.max(x1), np.max(x2))
            if x_max <= x_min: messagebox.showerror("Error", "Spectra do not overlap."); return
            mask1 = (x1 >= x_min) & (x1 <= x_max); x_new = x1[mask1]; d1_sub = d1[mask1]
            d2_interp = np.interp(x_new, x2, d2)
            if op == "Add": d_new = d1_sub + d2_interp; label_suffix = f"+ Buf {target_buf}"
            elif op == "Subtract": d_new = d1_sub - d2_interp; label_suffix = f"- Buf {target_buf}"
            elif op == "Multiply": d_new = d1_sub * d2_interp; label_suffix = f"* Buf {target_buf}"
            elif op == "Divide":
                with np.errstate(divide='ignore', invalid='ignore'): d_new = d1_sub / d2_interp
                d_new = np.nan_to_num(d_new, nan=0.0, posinf=0.0, neginf=0.0); label_suffix = f"/ Buf {target_buf}"
        new_struct = copy.deepcopy(s1); new_struct['d'] = d_new; new_struct['x'] = x_new; new_struct['dl'] = f"{s1.get('dl', '')} {label_suffix}"
        if 'source_buf' in new_struct: del new_struct['source_buf']
        AXIS_STATE['Data'][0] = new_struct; AXIS_STATE['Label'][0] = f" 0  {new_struct['dl']}"; AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0); self._update_zoom_fields()
        log(f"Math Operation: {op} -> Result in Buffer 0")

    def _open_rgb_dialog(self): RGBCompositeDialog(self.master, AXIS_STATE['Data'], AXIS_STATE['Label'], self._do_rgb_composite)

    def _do_rgb_composite(self, r_idx, g_idx, b_idx):
        r_data = AXIS_STATE['Data'][r_idx]['d']; g_data = AXIS_STATE['Data'][g_idx]['d']; b_data = AXIS_STATE['Data'][b_idx]['d']
        if r_data.shape != g_data.shape or r_data.shape != b_data.shape: messagebox.showerror("Error", "Image dimensions do not match."); return
        def normalize(arr): mn, mx = np.min(arr), np.max(arr); return (arr - mn) / (mx - mn) if mx > mn else np.zeros_like(arr)
        rgb = np.dstack((normalize(r_data).T, normalize(g_data).T, normalize(b_data).T))
        top = tk.Toplevel(self.master); top.title(f"RGB Composite (R:{r_idx}, G:{g_idx}, B:{b_idx})")
        fig = plt.Figure(figsize=(6, 6)); ax = fig.add_subplot(111); ax.imshow(rgb, origin='lower', aspect='equal'); ax.set_title("RGB Composite"); ax.axis('off')
        canvas = FigureCanvasTkAgg(fig, master=top); canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True); canvas.draw()
        log(f"Created RGB Composite from Buffers {r_idx}, {g_idx}, {b_idx}")

    def _open_calibration_dialog(self):
        cur_buf = AXIS_STATE['CurBuf']; cur_data = AXIS_STATE['Data'][cur_buf]
        if not cur_data or cur_data.get('t') != '1d': messagebox.showwarning("Calibration", "Current buffer must contain a 1D spectrum."); return
        if AXIS_STATE.get('calibration_dialog'):
            try: AXIS_STATE['calibration_dialog'].destroy()
            except: pass
        AXIS_STATE['calibration_dialog'] = CalibrationDialog(self.master, self._apply_calibration)

    def _apply_calibration(self, axis, scale, offset):
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]; new_data = copy.deepcopy(data)
        if axis == 'x': new_data['x'] = new_data['x'] * scale + offset; new_data['dl'] += f" (X Cal: *{scale:.4f} +{offset:.4f})"
        elif axis == 'y': new_data['d'] = new_data['d'] * scale + offset; new_data['dl'] += f" (Y Cal: *{scale:.4f} +{offset:.4f})"
        if 'source_buf' in new_data: del new_data['source_buf']
        AXIS_STATE['Data'][0] = new_data; AXIS_STATE['Label'][0] = f" 0  {new_data['dl']}"; AXIS_STATE['CurBuf'] = 0
        self._update_buffer_labels(); self._update_thumbnails(); PlotBuf(0); self._update_zoom_fields()
        log(f"Applied {axis.upper()} Calibration")

    def _open_zoom_dialog(self): ZoomDialog(self.master, AXIS_STATE['Data'][AXIS_STATE['CurBuf']], self._apply_zoom)

    def _apply_zoom(self, xmin, xmax, ymin, ymax):
        AXIS_STATE['Xrng'] = [xmin, xmax]; AXIS_STATE['Yrng'] = [ymin, ymax]
        PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()
        log(f"Zoom applied: X[{xmin:.2f}, {xmax:.2f}], Y[{ymin:.2f}, {ymax:.2f}]")

    def _apply_gui_zoom(self):
        try:
            xmin = float(AXIS_STATE['ent_xmin'].get()); xmax = float(AXIS_STATE['ent_xmax'].get())
            ymin = float(AXIS_STATE['ent_ymin'].get()); ymax = float(AXIS_STATE['ent_ymax'].get())
            if xmin >= xmax or ymin >= ymax: messagebox.showerror("Error", "Min must be less than Max."); return
            self._apply_zoom(xmin, xmax, ymin, ymax)
        except ValueError: messagebox.showerror("Error", "Invalid numerical input.")

    def _update_zoom_fields(self):
        ax = AXIS_STATE.get('ax_main'); 
        if not ax: return
        xlim = ax.get_xlim(); ylim = ax.get_ylim()
        if AXIS_STATE.get('ent_xmin'):
            AXIS_STATE['ent_xmin'].delete(0, tk.END); AXIS_STATE['ent_xmin'].insert(0, f"{xlim[0]:.2f}")
            AXIS_STATE['ent_xmax'].delete(0, tk.END); AXIS_STATE['ent_xmax'].insert(0, f"{xlim[1]:.2f}")
            AXIS_STATE['ent_ymin'].delete(0, tk.END); AXIS_STATE['ent_ymin'].insert(0, f"{ylim[0]:.2f}")
            AXIS_STATE['ent_ymax'].delete(0, tk.END); AXIS_STATE['ent_ymax'].insert(0, f"{ylim[1]:.2f}")

    def _on_mouse_move(self, event):
        if event.inaxes != AXIS_STATE.get('ax_main'):
            self.dialog.cursor_x.config(text=" "); self.dialog.cursor_y.config(text=" "); self.dialog.cursor_z.config(text=" "); return
        x, y = event.xdata, event.ydata
        self.dialog.cursor_x.config(text=f"{x:.4f}"); self.dialog.cursor_y.config(text=f"{y:.4f}")
        cur_buf = AXIS_STATE['CurBuf']; data = AXIS_STATE['Data'][cur_buf]
        if data:
            if data.get('t') == '2d':
                x_axis = data.get('x'); y_axis = data.get('y'); img_data = data.get('d')
                if x_axis is not None and y_axis is not None and img_data is not None:
                    ix = (np.abs(x_axis - x)).argmin(); iy = (np.abs(y_axis - y)).argmin()
                    if 0 <= ix < img_data.shape[0] and 0 <= iy < img_data.shape[1]:
                        z_val = img_data[ix, iy]; self.dialog.cursor_z.config(text=f"{z_val:.4f}")
            elif data.get('t') == '1d':
                x_axis = data.get('x'); y_data = data.get('d')
                if x_axis is not None and y_data is not None:
                    ix = (np.abs(x_axis - x)).argmin()
                    if 0 <= ix < len(y_data):
                        y_val = y_data[ix]; self.dialog.cursor_z.config(text=f"{y_val:.4f}")
        ref_pos = AXIS_STATE.get('cursor_ref_pos')
        if ref_pos:
            rx, ry, rz = ref_pos; dx = x - rx; dy = y - ry
            cz = 0.0; z_text = self.dialog.cursor_z.cget("text")
            if z_text.strip(): 
                try: cz = float(z_text)
                except: pass
            dz = cz - rz
            self.dialog.diff_x.config(text=f"{dx:.4f}"); self.dialog.diff_y.config(text=f"{dy:.4f}"); self.dialog.diff_z.config(text=f"{dz:.4f}")

    def _on_plot_click(self, event):
        if event.inaxes != AXIS_STATE.get('ax_main'): return
        if AXIS_STATE.get('rectangle_selector') and AXIS_STATE['rectangle_selector'].active: return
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
        stack = AXIS_STATE.get('Stack')
        if stack:
            x_phys, y_phys = event.xdata, event.ydata
            x_axis = stack['x']; y_axis = stack['y']
            x_idx = (np.abs(x_axis - x_phys)).argmin(); y_idx = (np.abs(y_axis - y_phys)).argmin()
            nx, ny, nz = stack['d'].shape
            if 0 <= x_idx < nx and 0 <= y_idx < ny:
                log(f"Extracting spectrum at ({x_idx}, {y_idx})")
                spectrum = stack['d'][x_idx, y_idx, :]; z_axis = stack['z']
                spec_struct = {'t': '1d', 'x': z_axis, 'd': spectrum, 'xl': stack.get('zl', 'Energy'), 'yl': 'Intensity', 'dl': f"Spec ({x_idx},{y_idx})"}
                next_buf = AXIS_STATE['CurBuf'] + 1; 
                if next_buf > 9: next_buf = 1
                AXIS_STATE['Data'][next_buf] = spec_struct; AXIS_STATE['Label'][next_buf] = f" {next_buf}  {spec_struct['dl']}"
                self._update_buffer_labels(); self._update_thumbnails(); AXIS_STATE['CurBuf'] = next_buf; self._update_working_buffer(next_buf); PlotBuf(next_buf)
            return
        z_val = 0.0; z_text = self.dialog.cursor_z.cget("text")
        if z_text.strip(): 
            try: z_val = float(z_text)
            except: pass
        AXIS_STATE['cursor_ref_pos'] = (event.xdata, event.ydata, z_val)
        log(f"Reference point set: X={event.xdata:.4f}, Y={event.ydata:.4f}, Z={z_val:.4f}")

    def _on_zoom_select(self, eclick, erelease):
        x1, y1 = eclick.xdata, eclick.ydata; x2, y2 = erelease.xdata, erelease.ydata
        AXIS_STATE['Xrng'], AXIS_STATE['Yrng'] = sorted([x1, x2]), sorted([y1, y2])
        AXIS_STATE['rectangle_selector'].set_active(False); AXIS_STATE['rectangle_selector'] = None
        AXIS_STATE['canvas_main'].draw_idle(); PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()
        log(f"Zoom selected: X[{x1:.2f}, {x2:.2f}], Y[{y1:.2f}, {y2:.2f}]")

    def _zoom_spectra_cursor(self):
        ax = AXIS_STATE.get('ax_main'); 
        if not ax: return
        if AXIS_STATE.get('rectangle_selector') and AXIS_STATE['rectangle_selector'].active: return
        messagebox.showinfo("Zoom", "Click and drag to zoom."); 
        rs = RectangleSelector(ax, self._on_zoom_select, useblit=True, button=[1], minspanx=5, minspany=5, spancoords='pixels', interactive=False)
        AXIS_STATE['rectangle_selector'] = rs

    def _zoom_spectra_normal(self):
        AXIS_STATE['Xrng'], AXIS_STATE['Yrng'] = [0.0, 0.0], [0.0, 0.0]; PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()

    def _zoom_spectra_out_x2(self):
        xlim, ylim = AXIS_STATE.get('Xrng', [0,0]), AXIS_STATE.get('Yrng', [0,0])
        if xlim == [0,0]: xlim = AXIS_STATE['ax_main'].get_xlim()
        if ylim == [0,0]: ylim = AXIS_STATE['ax_main'].get_ylim()
        x_range = xlim[1] - xlim[0]; y_range = ylim[1] - ylim[0]
        AXIS_STATE['Xrng'] = [xlim[0] - x_range/2, xlim[1] + x_range/2]
        AXIS_STATE['Yrng'] = [ylim[0] - y_range/2, ylim[1] + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()

    def _zoom_spectra_numerical(self): self._open_zoom_dialog()

    def _zoom_image_in(self):
        ax = AXIS_STATE.get('ax_main'); 
        if not ax: return
        xlim = ax.get_xlim(); ylim = ax.get_ylim()
        x_center = (xlim[0] + xlim[1]) / 2; y_center = (ylim[0] + ylim[1]) / 2
        x_range = (xlim[1] - xlim[0]) / 2; y_range = (ylim[1] - ylim[0]) / 2
        AXIS_STATE['Xrng'] = [x_center - x_range/2, x_center + x_range/2]
        AXIS_STATE['Yrng'] = [y_center - y_range/2, y_center + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()

    def _zoom_image_out(self):
        ax = AXIS_STATE.get('ax_main'); 
        if not ax: return
        xlim = ax.get_xlim(); ylim = ax.get_ylim()
        x_center = (xlim[0] + xlim[1]) / 2; y_center = (ylim[0] + ylim[1]) / 2
        x_range = (xlim[1] - xlim[0]) * 2; y_range = (ylim[1] - ylim[0]) * 2
        AXIS_STATE['Xrng'] = [x_center - x_range/2, x_center + x_range/2]
        AXIS_STATE['Yrng'] = [y_center - y_range/2, y_center + y_range/2]
        PlotBuf(AXIS_STATE['CurBuf']); self._update_zoom_fields()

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

    def _create_menus(self):
        file_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="File", menu=file_menu)
        read_menu = tk.Menu(file_menu, tearoff=0); file_menu.add_cascade(label="Read", menu=read_menu)
        read_images_menu = tk.Menu(read_menu, tearoff=0); read_menu.add_cascade(label="Images", menu=read_images_menu)
        read_images_menu.add_command(label="AXIS", command=lambda: self._load_data(axb_load))
        read_images_menu.add_command(label="Raw Binary", command=lambda: self._load_data(read_raw_image))
        read_images_graphics_menu = tk.Menu(read_images_menu, tearoff=0); read_images_menu.add_cascade(label="Graphics", menu=read_images_graphics_menu)
        read_images_graphics_menu.add_command(label="PNG", command=lambda: self._load_data(img_load, values=True))
        read_images_graphics_menu.add_command(label="TIF", command=lambda: self._load_data(tif_load, values=True))
        read_spectra_menu = tk.Menu(read_menu, tearoff=0); read_menu.add_cascade(label="Spectra", menu=read_spectra_menu)
        read_spectra_menu.add_command(label="AXIS", command=lambda: self._load_data(spc_load, filter='*.txt'))
        read_spectra_menu.add_command(label="multi-column", command=lambda: self._load_data(ax_file_load, group_leader=self.master))
        read_menu.add_command(label="STXM (sdf)", command=lambda: self._load_data(ax_sdf, group_leader=self.master))
        write_menu = tk.Menu(file_menu, tearoff=0); file_menu.add_cascade(label="Write", menu=write_menu)
        write_menu.add_command(label="AXIS", command=self._save_data_axb)
        file_menu.add_separator(); file_menu.add_command(label="Exit", command=self.master.quit)
        
        spectra_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="Spectra", menu=spectra_menu)
        spectra_ops_menu = tk.Menu(spectra_menu, tearoff=0); spectra_menu.add_cascade(label="Operations", menu=spectra_ops_menu)
        spectra_ops_menu.add_command(label="Math", command=self._open_spectra_math)
        spectra_menu.add_command(label="Peak Area", command=self._open_peak_area)
        spectra_menu.add_command(label="Calibration", command=self._open_calibration_dialog)
        
        stack_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="Stack", menu=stack_menu)
        stack_analyze_menu = tk.Menu(stack_menu, tearoff=0); stack_menu.add_cascade(label="Analyze", menu=stack_analyze_menu)
        stack_analyze_menu.add_command(label="Process (.ncb)", command=self._load_ncb_stack)
        stack_menu.add_command(label="Extract Spectrum (Click on Image)", state="disabled")
        
        zoom_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="Zoom", menu=zoom_menu)
        zoom_spectra_menu = tk.Menu(zoom_menu, tearoff=0); zoom_menu.add_cascade(label="Spectra", menu=zoom_spectra_menu)
        zoom_spectra_menu.add_command(label="Cursor", command=self._zoom_spectra_cursor)
        zoom_spectra_menu.add_command(label="Normal", command=self._zoom_spectra_normal)
        zoom_spectra_menu.add_command(label="Out x2", command=self._zoom_spectra_out_x2)
        zoom_spectra_menu.add_command(label="Numerical", command=self._zoom_spectra_numerical)
        zoom_image_menu = tk.Menu(zoom_menu, tearoff=0); zoom_menu.add_cascade(label="Image", menu=zoom_image_menu)
        zoom_image_menu.add_command(label="Zoom In (Center)", command=self._zoom_image_in)
        zoom_image_menu.add_command(label="Zoom Out", command=self._zoom_image_out)
        zoom_image_menu.add_command(label="Box (Cursor)", command=self._zoom_spectra_cursor)

        display_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="Display", menu=display_menu)
        display_menu.add_command(label="9-Spectra-Display", command=self._display_9_spectra)
        display_menu.add_command(label="Scale bar position", command=self._set_scalebar_position)
        display_menu.add_command(label="Overplot Spectra", command=self._open_overplot_dialog)
        display_menu.add_command(label="RGB Composite", command=self._open_rgb_dialog)

        utilities_menu = tk.Menu(self.menubar, tearoff=0); self.menubar.add_cascade(label="Utilities", menu=utilities_menu)
        utilities_menu.add_command(label="9_pad analysis", command=self._run_9pad_analysis)
