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
import copy
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.widgets import RectangleSelector, Cursor
import os
import re

# --- Import application components ---
from axis_dialog import AxisDialog
from spc_load import spc_load
from plotbuf import PlotBuf
from axis_add import axis_add
from ax_image_append import ax_image_append
from ax_9pad import ax_9pad
from ax_file_load import ax_file_load
from ax_clear_dialog import ax_clear_dialog
from ax_sdf import ax_sdf
from axb_load import axb_load
from axb_save import axb_save
from tif_load import tif_load
from read_raw_image import read_raw_image
from stack_process import launch_stack_process
from ax_overplot import OverplotDialog
from ax_spectra_ops import SpectraOpsDialog
from ncb_load import ncb_load
from ncb_save import ncb_save
from ax_rgb_composite import RGBCompositeDialog
from axis_log import log
from ax_calibration import CalibrationDialog
from ax_zoom_dialog import ZoomDialog
from axis_app_mixins_1 import AxisAppMixin1
from axis_app_mixins_2 import AxisAppMixin2
from ax_nexus_viewer import launch_nexus_viewer

# --- Import and initialize shared state ---
from axis_com import AXIS_STATE, BUFFER_COLORS
AXIS_STATE.update({
    'CurBuf': 1,
    'Data': [None] * 10,
    'Label': [' 0  Working Buffer'] + [f" {i}  Empty" for i in range(1, 10)],
    'copy_flag': False,
    'option_vars': {},
    'Xrng': [0.0, 0.0],
    'Yrng': [0.0, 0.0],
    'rectangle_selector': None,
    'mpl_cursor': None,
    'Stack': None,
    'scalebar_pos': None,
    'setting_scalebar_pos': False,
    'overplot_mode': None,
    'overplot_buffers': [],
    'overplot_current_idx': 0,
    'overplot_clicks': [],
    'overplot_configs': {},
    'calibration_dialog': None,
    'cursor_ref_pos': None,
    'DefPath': os.getcwd(),
    'truncate_points_x1': None,
    'truncate_mode_active': False
})

def stack_process(filename, **kwargs):
    messagebox.showinfo("Stack Process", f"Stack processing would be launched for file:\n{filename}")

class Axis2000App(AxisAppMixin1, AxisAppMixin2):
    def __init__(self, master):
        self.master = master
        AXIS_STATE['master'] = master
        AXIS_STATE['app_instance'] = self
        
        AXIS_STATE['option_vars']['Axes'] = tk.BooleanVar(value=True)
        AXIS_STATE['option_vars']['Symbols'] = tk.BooleanVar(value=False)
        AXIS_STATE['option_vars']['ScaleBar'] = tk.BooleanVar(value=True)
        AXIS_STATE['option_vars']['Equal'] = tk.BooleanVar(value=True)
        
        callbacks = {
            'exit': self.master.quit,
            'quit': self.master.destroy,
            'nexus_viewer': self._open_nexus_viewer,
            'help': self._open_help,
            'show_license': self._show_license_dialog,
            'reset_colors': lambda: messagebox.showinfo("Not Implemented", "Reset Colors not implemented"),
            'copy_buffer_start': self.start_copy_mode,
            'clear_buffer': self._clear_buffers_dialog,
            'on_buffer_select': self.handle_buffer_selection,
            'on_thumb_click': self.handle_thumb_click,
            'on_option_change': self.handle_option_change,
            'apply_gui_zoom': self._apply_gui_zoom,
            'apply_color_scale': self._apply_color_scale,
            'reset_color_scale': self._reset_color_scale
        }
        
        self.dialog = AxisDialog(self.master, app_callbacks=callbacks, option_vars=AXIS_STATE['option_vars'])
        self.dialog.pack(fill=tk.BOTH, expand=True)
        self._register_dialog_widgets()
        
        # Bind slider event
        self.dialog.stack_slider.config(command=self._on_stack_slider_change)

        self.menubar = tk.Menu(self.master)
        self.master.config(menu=self.menubar)
        self._create_menus()
        
        # Bind events
        self.cid_click = AXIS_STATE['canvas_main'].mpl_connect('button_press_event', self._on_plot_click)
        self.cid_move = AXIS_STATE['canvas_main'].mpl_connect('motion_notify_event', self._on_mouse_move)
        
        # Bind right-click for context menu
        self.dialog.canvas_main.get_tk_widget().bind("<Button-3>", self._show_canvas_context_menu)
        
        # Bind double-click to copy image to clipboard
        self.dialog.canvas_main.get_tk_widget().bind("<Double-Button-1>", lambda e: self._copy_to_clipboard())
        
        # Initialize Cursor
        self._init_cursor()
        
        self._update_buffer_labels()
        self._update_thumbnails()
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()
        
        log("aXis2000 Initialized.")

    def _register_dialog_widgets(self):
        AXIS_STATE['fig_main'] = self.dialog.fig_main
        AXIS_STATE['canvas_main'] = self.dialog.canvas_main
        AXIS_STATE['ax_main'] = self.dialog.ax_main
        AXIS_STATE['thumb_axes'] = self.dialog.thumb_axes
        AXIS_STATE['thumb_canvases'] = self.dialog.thumb_canvases
        AXIS_STATE['buffer_list_widget'] = self.dialog.buffer_list
        AXIS_STATE['Uprompt'] = self.dialog.uprompt
        AXIS_STATE['stack_slider'] = self.dialog.stack_slider
        AXIS_STATE['stack_label'] = self.dialog.stack_label
        AXIS_STATE['ent_xmin'] = self.dialog.ent_xmin
        AXIS_STATE['ent_xmax'] = self.dialog.ent_xmax
        AXIS_STATE['ent_ymin'] = self.dialog.ent_ymin
        AXIS_STATE['ent_ymax'] = self.dialog.ent_ymax
        # Color Scale Widgets
        AXIS_STATE['ent_cmin'] = self.dialog.ent_cmin_v
        AXIS_STATE['ent_cmax'] = self.dialog.ent_cmax_v
        # Profile Widgets
        AXIS_STATE['fig_yz'] = self.dialog.fig_yz
        AXIS_STATE['ax_yz'] = self.dialog.ax_yz
        AXIS_STATE['canvas_yz'] = self.dialog.canvas_yz
        AXIS_STATE['fig_xz'] = self.dialog.fig_xz
        AXIS_STATE['ax_xz'] = self.dialog.ax_xz
        AXIS_STATE['canvas_xz'] = self.dialog.canvas_xz
        
        # Connect mouse motion event for interactive profile inspection
        self.dialog.canvas_main.mpl_connect('motion_notify_event', self._on_mouse_move)

    def _init_cursor(self):
        ax = AXIS_STATE.get('ax_main')
        if ax:
            vline, = ax.plot([], [], color='red', linestyle='-', linewidth=1.5, alpha=0.8, visible=False)
            hline, = ax.plot([], [], color='red', linestyle='-', linewidth=1.5, alpha=0.8, visible=False)
            AXIS_STATE['cursor_vline'] = vline
            AXIS_STATE['cursor_hline'] = hline

    def _update_buffer_labels(self):
        listbox = AXIS_STATE.get('buffer_list_widget')
        if listbox:
            listbox.delete(0, tk.END)
            for label in AXIS_STATE['Label']:
                listbox.insert(tk.END, label)
            listbox.selection_set(AXIS_STATE['CurBuf'])

    def _update_thumbnails(self):
        thumb_axes = AXIS_STATE.get('thumb_axes', [])
        thumb_canvases = AXIS_STATE.get('thumb_canvases', [])
        for i in range(9):
            buf_num = i + 1
            PlotBuf(buf_num, target_ax=thumb_axes[i], target_canvas=thumb_canvases[i])

    def _clear_buffers_dialog(self):
        selected_buffers = ax_clear_dialog(self.master, AXIS_STATE['Label'])
        if selected_buffers:
            for buf_num in selected_buffers:
                AXIS_STATE['Data'][buf_num] = None
                AXIS_STATE['Label'][buf_num] = f" {buf_num}  Empty"
            self._update_buffer_labels()
            self._update_thumbnails()
            if AXIS_STATE['CurBuf'] in selected_buffers:
                PlotBuf(AXIS_STATE['CurBuf'])
                self._update_zoom_fields()
            log(f"Cleared buffers: {selected_buffers}")

    def _update_working_buffer(self, buf_num):
        if buf_num == 0: return 
        
        data = AXIS_STATE['Data'][buf_num]
        if data:
            AXIS_STATE['Data'][0] = copy.deepcopy(data)
            AXIS_STATE['Data'][0]['source_buf'] = buf_num
            AXIS_STATE['Label'][0] = f" 0  {data.get('dl', 'Data')} (Copy of {buf_num})"
        else:
            AXIS_STATE['Data'][0] = None
            AXIS_STATE['Label'][0] = " 0  Working Buffer"
        self._update_buffer_labels()

    def _load_data(self, loader_func, save_prompt=True, **kwargs):
        """Generic handler for loading data. save_prompt controls stack save dialog."""
        data = loader_func(**kwargs)
        if isinstance(data, dict):
            # Update Default Path for future saves
            path = data.get('path') or data.get('image_dir')
            if path:
                if os.path.isfile(path): path = os.path.dirname(path)
                AXIS_STATE['DefPath'] = path
                log(f"Current Path: {path}")

            cur_buf = AXIS_STATE['CurBuf']
            if cur_buf == 0: cur_buf = 1
            if data.get('t') == '3d':
                AXIS_STATE['Stack'] = data
                shape = data['d'].shape
                nx, ny, nz = shape if len(shape) == 3 else (shape[0], shape[1], 1)
                
                x = data.get('x', np.arange(nx))
                y = data.get('y', np.arange(ny))
                z = data.get('z', np.arange(nz))
                
                x_unit = data.get('xl', '').split('(')[-1].strip(')') if '(' in data.get('xl', '') else ''
                y_unit = data.get('yl', '').split('(')[-1].strip(')') if '(' in data.get('yl', '') else ''
                z_unit = data.get('zl', '').split('(')[-1].strip(')') if '(' in data.get('zl', '') else ''
                
                log(f"Reading 3D data: {data.get('dl', 'Unknown')}")
                log(f"size:  {nx} x {ny} pixels")
                if len(x) > 1: log(f"X ({x_unit}):    {x[0]:.3f}  to    {x[-1]:.3f}")
                if len(y) > 1: log(f"Y ({y_unit}):    {y[0]:.3f}  to    {y[-1]:.3f}")
                log(f" #  images/channels = {nz}")
                if len(z) > 1: log(f"Z ({z_unit}):    {z[0]:.2f}  to    {z[-1]:.2f}")
                
                # Direct Save Prompt (Only if save_prompt is True)
                if save_prompt:
                    # Extract scan number (last 3 digits) from data label
                    full_name = data.get('dl', 'stack')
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
                    
                    save_path = filedialog.asksaveasfilename(
                        title="Save Original Stack",
                        initialfile=default_name,
                        initialdir=data.get('image_dir'),
                        defaultextension=".ncb",
                        filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
                    )
                    
                    if save_path:
                        ncb_save(data, save_path)
                        hdr_file = os.path.splitext(save_path)[0] + '.hdr'
                        try:
                            with open(hdr_file, 'w') as f:
                                f.write(f"Type = 'NEXAFS Image Scan'\n")
                                x_str = " ".join([f"{val:.4f}" for val in x])
                                f.write(f"X = {{ Points = {{ {len(x)} {x_str} }} }}\n")
                                y_str = " ".join([f"{val:.4f}" for val in y])
                                f.write(f"Y = {{ Points = {{ {len(y)} {y_str} }} }}\n")
                                z_str = " ".join([f"{val:.4f}" for val in z])
                                f.write(f"StackAxis = {{ Points = {{ {len(z)} {z_str} }} }}\n")
                            log(f"Saved original stack to {save_path}")
                        except Exception as e:
                            log(f"Error saving header: {e}")
                        
                        # Store path for display
                        data['path'] = save_path

                launch_stack_process(data, self.master)
                stack_data = data['d']
                avg_map = np.mean(stack_data, axis=2)
                
                # Protocol Singularity: Geometric Truth Injection
                # Convert coordinates to numpy to ensure PlotBuf can read them cleanly
                x_coords = np.array(data.get('x', np.arange(stack_data.shape[0])))
                y_coords = np.array(data.get('y', np.arange(stack_data.shape[1])))
                
                lx = abs(x_coords[-1] - x_coords[0]) if len(x_coords) > 1 else 1.0
                ly = abs(y_coords[-1] - y_coords[0]) if len(y_coords) > 1 else 1.0
                physical_aspect = lx / ly if ly > 0 else 1.0
                
                display_data = {
                    't': '2d', 'd': avg_map, 
                    'x': x_coords, 'y': y_coords, 
                    'xl': data.get('xl', 'X'), 'yl': data.get('yl', 'Y'), 
                    'dl': f"{data['dl']} (Avg)",
                    'is_stack_slice': True,
                    'force_aspect': physical_aspect # Immutable geometric tag
                }
                nz = data['d'].shape[2]
                
                AXIS_STATE['Data'][cur_buf] = display_data
                AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {display_data['dl']}"
                
                # Store the stack with its aspect tag
                data['force_aspect'] = physical_aspect
                AXIS_STATE['Stack'] = data
                
                slider = AXIS_STATE.get('stack_slider')
                if slider:
                    slider.config(state='normal', from_=0, to=nz-1)
            else:
                AXIS_STATE['Data'][cur_buf] = data
                AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {data.get('dl', 'Data')}"
                log(f"Loaded data into Buffer {cur_buf}")
                slider = AXIS_STATE.get('stack_slider')
                if slider: slider.config(state='disabled')
            
            # Protocol Armageddon: The Global Centered Refresh 
            # 1. Update working buffer (0) from source data
            self._update_working_buffer(cur_buf)
            self._update_buffer_labels()
            
            # 2. Trigger main plot refresh FIRST to lock in centered geometry
            # We specifically avoid calling _update_thumbnails here to prevent 
            # thumbnail rendering from bleeding into the main canvas state.
            self.master.update_idletasks()
            self.handle_destination_selection(cur_buf)
            
            # 3. Queue secondary visual components with sufficient delay
            self.master.after(200, self._update_thumbnails)
            
            # If it was a stack, move slider to 0 (which triggers _display_stack_slice)
            if isinstance(data, dict) and data.get('t') == '3d':
                # We use a longer delay for the slider to ensure the initial Averaged Map
                # is perfectly centered before the first slice overwrites it.
                self.master.after(400, lambda: self.dialog.stack_slider.set(0))
            
            self._update_zoom_fields()
        elif isinstance(data, str) and data.endswith('.ncb'):
            stack_process(data)
        elif data is not None and data != 0:
             log(f"Loaded data of unknown type or cancelled: {type(data)}")

    def _load_ncb_stack(self):
        data = ncb_load()
        if isinstance(data, dict) and data.get('t') == '3d':
            self._load_data(lambda **k: data, save_prompt=False)

    def _on_stack_slider_change(self, value):
        if AXIS_STATE.get('Stack'):
            idx = int(value)
            self._display_stack_slice(idx)

    def _display_stack_slice(self, idx):
        stack = AXIS_STATE.get('Stack')
        if not stack: return
        cur_buf = AXIS_STATE['CurBuf']
        # Ultimate Hammer v2.0 Sync: 
        # Always update both Buffer 0 and Buffer 1 to keep them as identical twins
        slice_data = stack['d'][:, :, idx]
        z_val = stack['z'][idx]
        z_unit = stack.get('zl', '').split('(')[-1].strip(')')
        
        # Explicit coordinate cast for consistent plotting
        x_coords = np.array(stack.get('x', np.arange(slice_data.shape[0])))
        y_coords = np.array(stack.get('y', np.arange(slice_data.shape[1])))
        
        display_data = {
            't': '2d', 'd': slice_data, 
            'x': x_coords, 'y': y_coords, 
            'xl': stack.get('xl', 'X'), 'yl': stack.get('yl', 'Y'), 
            'dl': f"{stack['dl']} (E={z_val:.2f} {z_unit})",
            'is_stack_slice': True,
            'force_aspect': stack.get('force_aspect') # Pass along the geometric tag
        }
        
        # Update BOTH 0 and 1
        for b in [0, 1]:
            AXIS_STATE['Data'][b] = copy.deepcopy(display_data)
            AXIS_STATE['Label'][b] = f" {b}  {display_data['dl']}"
        
        label_widget = AXIS_STATE.get('stack_label')
        if label_widget:
            label_widget.config(text=f"Idx: {idx} E={z_val:.2f}")
        
        self._update_buffer_labels()
        PlotBuf(cur_buf) # Plot whichever one is currently selected
        self._update_zoom_fields()

    def _save_data_axb(self):
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data_to_save = AXIS_STATE.get('Data', [])[cur_buf]
        if data_to_save:
            axb_save(data_to_save)
            log(f"Saved Buffer {cur_buf} to AXB")
        else:
            messagebox.showwarning("Empty Buffer", "Current buffer is empty. Nothing to save.")

    def start_copy_mode(self):
        AXIS_STATE['copy_flag'] = True
        prompt_widget = AXIS_STATE.get('Uprompt')
        if prompt_widget:
            prompt_widget.delete('1.0', tk.END)
            prompt_widget.insert(tk.END, f"Copy buffer {AXIS_STATE['CurBuf']} to...\nSelect destination buffer or thumbnail.")
        log("Select destination buffer to copy.")

    def handle_buffer_selection(self, event):
        widget = event.widget
        selection_indices = widget.curselection()
        if not selection_indices: return
        self.handle_destination_selection(selection_indices[0])

    def handle_thumb_click(self, buf_num):
        self.handle_destination_selection(buf_num)

    def handle_destination_selection(self, dest_buf):
        self._modify_point_stop() # Exit point mod mode if active
        self._delete_points_stop() # Exit range delete mode if active
        self._truncate_spectra_stop() # Exit truncate mode if active
        
        if not AXIS_STATE.get('copy_flag'):
             # Clear overplot when switching buffers normally
             if 'overplot_list' in AXIS_STATE:
                  del AXIS_STATE['overplot_list']
             if 'overplot_configs' in AXIS_STATE:
                  del AXIS_STATE['overplot_configs']
                  
        if AXIS_STATE.get('copy_flag'):
            source_buf = AXIS_STATE['CurBuf']
            source_data = AXIS_STATE['Data'][source_buf]
            if source_data is not None:
                AXIS_STATE['Data'][dest_buf] = copy.deepcopy(source_data)
                AXIS_STATE['Label'][dest_buf] = f" {dest_buf}  {source_data.get('dl', '')}"
                log(f"Copied Buffer {source_buf} to Buffer {dest_buf}")
            AXIS_STATE['copy_flag'] = False
            self._update_buffer_labels()
            self._update_thumbnails()
        AXIS_STATE['CurBuf'] = dest_buf
        self._update_buffer_labels()
        self._update_thumbnails()
        AXIS_STATE['Xrng'] = [0.0, 0.0]
        AXIS_STATE['Yrng'] = [0.0, 0.0]
        
        data = AXIS_STATE['Data'][dest_buf]
        if data:
            path = data.get('path') or data.get('image_dir')
            if path:
                log(f"Current Path: {path}")

        PlotBuf(dest_buf)
        self._update_zoom_fields()
        
    def handle_option_change(self):
        PlotBuf(AXIS_STATE['CurBuf'])
        self._update_zoom_fields()

    def _set_scalebar_position(self):
        AXIS_STATE['setting_scalebar_pos'] = True
        messagebox.showinfo("Scale Bar Position", "Click on the image to set the new scale bar position.")
        log("Click on image to set scale bar position.")

    def _reset_scalebar_position(self):
        AXIS_STATE['scalebar_pos'] = None
        cur_buf = AXIS_STATE.get('CurBuf', 1)
        PlotBuf(cur_buf)
        log("Reset scale bar position to lower right.")

    def _show_canvas_context_menu(self, event):
        """Displays a right-click context menu on the main canvas."""
        menu = tk.Menu(self.master, tearoff=0)
        
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        data = AXIS_STATE.get('Data', [])[cur_buf]
        
        menu.add_command(label=f"Copy Plot (Image) - Buffer {cur_buf}", command=self._copy_to_clipboard)
        menu.add_command(label="Copy Data (CSV) to Clipboard", command=self._copy_data_to_clipboard)
        
        menu.add_separator()
        
        if data and data.get('t') == '2d':
            menu.add_command(label="Reset Zoom (Normal)", command=self._zoom_image_normal)
            menu.add_command(label="Flip Vertical", command=self._image_flip_v)
            menu.add_command(label="Flip Horizontal", command=self._image_flip_h)
        else:
            menu.add_command(label="Reset Zoom (Normal)", command=self._zoom_spectra_normal)
            
        menu.post(event.x_root, event.y_root)

    def _open_help(self):
        messagebox.showinfo("Help", "aXis2000 Python Port\n- Use File/Stacks to load data.\n- Click thumbnails to switch buffers.\n- Use Write to export results.")

    def _open_nexus_viewer(self):
        launch_nexus_viewer(self.master)
        log("Opened Nexus File Viewer.")

    def _show_license_dialog(self):
        """Displays the About & License dialog with image, app info, and scrollable GPLv3 text."""
        dialog = tk.Toplevel(self.master)
        dialog.title("About & License - aXis2000")
        dialog.geometry("640x580")
        dialog.transient(self.master)
        dialog.grab_set()

        # Header Frame
        header_frame = tk.Frame(dialog, bg="#1e293b", padx=15, pady=15)
        header_frame.pack(fill=tk.X)

        # Try loading an image logo if available
        logo_img = None
        try:
            from PIL import Image, ImageTk
            logo_path = os.path.join(os.getcwd(), "logo", "logo000.png")
            if not os.path.exists(logo_path):
                logo_path = os.path.join(os.getcwd(), "aXis2000.ico")
            if os.path.exists(logo_path):
                img = Image.open(logo_path)
                img.thumbnail((70, 70))
                logo_img = ImageTk.PhotoImage(img)
                lbl_logo = tk.Label(header_frame, image=logo_img, bg="#1e293b")
                lbl_logo.image = logo_img  # keep reference
                lbl_logo.pack(side=tk.LEFT, padx=(0, 15))
        except Exception:
            pass

        info_text_frame = tk.Frame(header_frame, bg="#1e293b")
        info_text_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        lbl_title = tk.Label(info_text_frame, text="aXis2000 (Python Version)", font=("Arial", 14, "bold"), fg="#ffffff", bg="#1e293b")
        lbl_title.pack(anchor="w")

        lbl_subtitle = tk.Label(info_text_frame, text="Analysis of X-ray Images and Spectra | Version 1 May 2026", font=("Arial", 9, "italic"), fg="#cbd5e1", bg="#1e293b")
        lbl_subtitle.pack(anchor="w", pady=(2, 5))

        lbl_credits = tk.Label(
            info_text_frame,
            text="Created by James J. Dynes (Canadian Light Source)\nOriginal IDL Version by Adam P. Hitchcock (McMaster University)",
            font=("Arial", 9),
            fg="#e2e8f0",
            bg="#1e293b",
            justify=tk.LEFT
        )
        lbl_credits.pack(anchor="w")

        # License summary header
        lic_bar = tk.Frame(dialog, bg="#0f172a", padx=15, pady=6)
        lic_bar.pack(fill=tk.X)
        lbl_lic_tag = tk.Label(lic_bar, text="License: GNU General Public License v3.0 (GPLv3)", font=("Arial", 10, "bold"), fg="#38bdf8", bg="#0f172a")
        lbl_lic_tag.pack(anchor="w")

        # License Text Area
        txt_frame = tk.Frame(dialog, padx=10, pady=10)
        txt_frame.pack(fill=tk.BOTH, expand=True)

        txt_scrollbar = tk.Scrollbar(txt_frame)
        txt_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        txt_license = tk.Text(txt_frame, wrap=tk.WORD, yscrollcommand=txt_scrollbar.set, font=("Consolas", 9), bg="#f8fafc", fg="#334155")
        txt_license.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        txt_scrollbar.config(command=txt_license.yview)

        # Load LICENSE file text
        license_path = os.path.join(os.getcwd(), "LICENSE")
        if os.path.exists(license_path):
            try:
                with open(license_path, "r", encoding="utf-8", errors="ignore") as f:
                    license_content = f.read()
                txt_license.insert(tk.END, license_content)
            except Exception as e:
                txt_license.insert(tk.END, f"Error loading LICENSE file: {e}")
        else:
            txt_license.insert(tk.END, "GNU General Public License v3.0 (GPLv3)\n\nLicense file not found.")
        
        txt_license.config(state=tk.DISABLED)

        # Bottom Button Frame
        btn_frame = tk.Frame(dialog, pady=10)
        btn_frame.pack(fill=tk.X)
        btn_close = tk.Button(btn_frame, text="Close", width=12, command=dialog.destroy, font=("Arial", 10, "bold"))
        btn_close.pack()
