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
from tkinter import filedialog, ttk, messagebox, simpledialog
import os
import numpy as np
from ax_config import save_config

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from sdf_com import SDF_STATE
except ImportError:
    AXIS_STATE = {}
    SDF_STATE = {}

# --- Placeholder functions for missing modules ---
from read_sdf import read_sdf

def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

class HeaderViewer(tk.Toplevel):
    def __init__(self, parent, title, content):
        super().__init__(parent)
        self.title(title)
        self.geometry("600x400")
        
        text_area = tk.Text(self, wrap=tk.NONE)
        text_area.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar_y = tk.Scrollbar(self, command=text_area.yview)
        scrollbar_y.pack(side=tk.RIGHT, fill=tk.Y)
        text_area.config(yscrollcommand=scrollbar_y.set)
        
        scrollbar_x = tk.Scrollbar(self, orient=tk.HORIZONTAL, command=text_area.xview)
        scrollbar_x.pack(side=tk.BOTTOM, fill=tk.X)
        text_area.config(xscrollcommand=scrollbar_x.set)
        
        text_area.insert(tk.END, content)
        text_area.config(state=tk.DISABLED) # Read-only

class AxSdfDialog(tk.Toplevel):
    def __init__(self, parent, group_leader=None):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.parent = parent
        self.result = None

        self.title("Read Self Defining Format files")

        # Initialize state variables
        self.sdf_path = tk.StringVar(value=SDF_STATE.get('sdf_path', ''))
        self.sdf_lastfile = tk.StringVar(value=SDF_STATE.get('sdf_lastfile', ''))
        self.sdf_type = tk.StringVar(value="Unknown")
        self.sdf_channel_list = []
        self.sdf_region_list = []
        self.sdf_image_list = [] 
        
        self.selected_channel_var = tk.StringVar()
        self.selected_region_var = tk.StringVar()
        self.selected_image_var = tk.StringVar()
        
        self.norm_value = tk.DoubleVar(value=SDF_STATE.get('norm_value', 220.0))
        self.norm_flag = tk.BooleanVar(value=SDF_STATE.get('norm_flag', True))
        self.xy_correct_flag = tk.BooleanVar(value=SDF_STATE.get('xy_correct_flag', False))
        self.sdf_silent = tk.BooleanVar(value=SDF_STATE.get('sdf_silent', False))

        self.create_widgets()
        self.load_initial_file_info()
        self.protocol("WM_DELETE_WINDOW", self.on_cancel)
        self.wait_window(self)

    def create_widgets(self):
        main_frame = tk.Frame(self, padx=10, pady=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        file_row = tk.Frame(main_frame)
        file_row.pack(fill=tk.X, pady=2)
        tk.Label(file_row, text="Path:").pack(side=tk.LEFT)
        self.path_entry = tk.Entry(file_row, textvariable=self.sdf_path, width=40)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        file_row2 = tk.Frame(main_frame)
        file_row2.pack(fill=tk.X, pady=2)
        tk.Label(file_row2, text="File:").pack(side=tk.LEFT)
        self.file_entry = tk.Entry(file_row2, textvariable=self.sdf_lastfile, width=30)
        self.file_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(file_row2, text="Browse...", command=self.browse_file).pack(side=tk.LEFT)
        tk.Button(file_row2, text="Parameters", command=self.display_header).pack(side=tk.LEFT, padx=5)

        self.header_display = tk.Text(main_frame, height=8, wrap=tk.WORD)
        self.header_display.pack(fill=tk.X, expand=True, pady=5)

        type_row = tk.Frame(main_frame)
        type_row.pack(fill=tk.X, pady=5)
        tk.Label(type_row, text="Type:").pack(side=tk.LEFT)
        tk.Label(type_row, textvariable=self.sdf_type, width=20, relief=tk.SUNKEN).pack(side=tk.LEFT, padx=5)
        
        tk.Button(type_row, text="Map", command=self.load_stack_map).pack(side=tk.LEFT, padx=5)
        tk.Button(type_row, text="1 image", command=self.load_stack_image).pack(side=tk.LEFT)

        dropdown_row = tk.Frame(main_frame)
        dropdown_row.pack(fill=tk.X, pady=5)
        
        # Channel
        tk.Label(dropdown_row, text="Channel:").pack(side=tk.LEFT)
        self.channel_menu = ttk.OptionMenu(dropdown_row, self.selected_channel_var, "None")
        self.channel_menu.config(width=15)
        self.channel_menu.pack(side=tk.LEFT, padx=5)
        
        # Region
        tk.Label(dropdown_row, text="Region:").pack(side=tk.LEFT, padx=(10, 0))
        self.region_menu = ttk.OptionMenu(dropdown_row, self.selected_region_var, "None")
        self.region_menu.config(width=15)
        self.region_menu.pack(side=tk.LEFT, padx=5)
        
        # Image (Combobox for large lists)
        tk.Label(dropdown_row, text="Image #:").pack(side=tk.LEFT, padx=(10, 0))
        self.image_combo = ttk.Combobox(dropdown_row, textvariable=self.selected_image_var, state="readonly")
        self.image_combo.config(width=25)
        self.image_combo.pack(side=tk.LEFT, padx=5)

        button_row = tk.Frame(main_frame)
        button_row.pack(fill=tk.X, pady=10)
        tk.Button(button_row, text="OK", command=self.on_ok).pack(side=tk.RIGHT, padx=5)
        tk.Button(button_row, text="Cancel", command=self.on_cancel).pack(side=tk.RIGHT)

    def load_initial_file_info(self):
        print(f"DEBUG: SDF_STATE on load: {SDF_STATE}")
        initial_file = os.path.join(SDF_STATE.get('sdf_path', ''), SDF_STATE.get('sdf_lastfile', ''))
        if initial_file and os.path.exists(initial_file + '.hdr'):
            self.file_path = initial_file + '.hdr'
            self.sdf_path.set(SDF_STATE['sdf_path'])
            self.sdf_lastfile.set(SDF_STATE['sdf_lastfile'])
            self.update_file_details()
        else:
            print(f"DEBUG: Initial file not found: {initial_file}.hdr")

    def browse_file(self):
        filename = pickfile2(title='Select SDF file', filetypes=[("SDF Header", "*.hdr"), ("All files", "*.*")])
        if filename:
            self.file_path = filename
            t = ax_name(filename)
            self.sdf_path.set(t[0])
            self.sdf_lastfile.set(t[1])
            
            # Update global state
            SDF_STATE['sdf_path'] = t[0]
            SDF_STATE['sdf_lastfile'] = t[1]
            save_config(SDF_STATE) # Save to disk
            print(f"DEBUG: Updated SDF_STATE: {SDF_STATE}")
            
            self.update_file_details()

    def update_file_details(self):
        if not hasattr(self, 'header_display'): return
        if not self.file_path or not os.path.exists(self.file_path):
            self.sdf_type.set("File not found")
            self.header_display.delete('1.0', tk.END)
            return

        try:
            # Read header only to get file type and dropdown options
            header_info = read_sdf(self.file_path, header_only=True, silent=False)
            
            if not header_info:
                raise ValueError("Failed to parse header")

            self.sdf_type.set(header_info.get('Type', 'Unknown'))
            
            # Update header preview
            with open(self.file_path, 'r') as f:
                preview_lines = [f.readline() for _ in range(10)]
            self.header_display.delete('1.0', tk.END)
            self.header_display.insert(tk.END, "".join(preview_lines))

            # Update channel dropdown
            channel_names = [cl['Name'] for cl in header_info.get('Channel_labels', [])]
            self.sdf_channel_list = channel_names
            if channel_names:
                self.channel_menu.set_menu(channel_names[0], *channel_names)
                self.selected_channel_var.set(channel_names[0])
            else:
                self.channel_menu.set_menu("None")
                self.selected_channel_var.set("None")

            # Update region dropdown
            n_regions = header_info.get('n_regions', 0)
            if n_regions == 0 and 'ScanDefinition' in header_info:
                 sd = header_info['ScanDefinition']
                 if isinstance(sd, list): sd = sd[0]
                 if 'Regions' in sd:
                     regs = sd['Regions']
                     if isinstance(regs, list): 
                         n_regions = len(regs)
                         if n_regions > 1 and isinstance(regs[0], int):
                             n_regions = 1
                     else: n_regions = 1
            
            if n_regions == 0: n_regions = 1 
            
            region_names = [f"Region {i+1}" for i in range(n_regions)]
            if n_regions > 1: region_names.append("all regions")
            self.sdf_region_list = region_names
            if region_names:
                self.region_menu.set_menu(region_names[0], *region_names)
                self.selected_region_var.set(region_names[0])
            else:
                self.region_menu.set_menu("None")
                self.selected_region_var.set("None")

            # Update image dropdown with Energies
            stack_axis = header_info.get('StackAxis')
            if not stack_axis and 'ScanDefinition' in header_info:
                 sd = header_info['ScanDefinition']
                 if isinstance(sd, list): sd = sd[0]
                 stack_axis = sd.get('StackAxis')
            
            image_labels = []
            if stack_axis and 'Points' in stack_axis:
                points = stack_axis['Points']
                unit = stack_axis.get('Unit', [''])[0]
                
                if isinstance(points, list):
                    if len(points) > 1 and isinstance(points[0], int) and isinstance(points[1], (int, float)):
                        points = points[1:] # Skip count
                    
                    for i, pt in enumerate(points):
                        image_labels.append(f"{i+1}: {pt} {unit}")
                elif isinstance(points, (int, float)):
                    image_labels.append(f"1: {points} {unit}")
            
            if not image_labels:
                image_labels = ["1: Image 1"]

            self.sdf_image_list = image_labels
            
            # Update Combobox
            self.image_combo['values'] = image_labels
            if image_labels:
                self.image_combo.current(0)
            else:
                self.selected_image_var.set("None")

        except Exception as e:
            self.sdf_type.set(f"Error: {e}")
            self.header_display.delete('1.0', tk.END)
            self.header_display.insert(tk.END, f"Error reading header: {e}")
            messagebox.showerror("Header Error", f"Failed to read SDF header:\n{e}")

    def display_header(self):
        if self.file_path and os.path.exists(self.file_path):
            try:
                with open(self.file_path, 'r') as f:
                    content = f.read()
                # Use custom viewer instead of messagebox
                HeaderViewer(self, f"SDF Parameters: {os.path.basename(self.file_path)}", content)
            except Exception as e:
                messagebox.showerror("Error", f"Could not read header file: {e}")
        else:
            messagebox.showwarning("No File", "No valid SDF file selected.")

    def get_selected_indices(self):
        # Channel
        ch_str = self.selected_channel_var.get()
        try:
            ch_idx = self.sdf_channel_list.index(ch_str) + 1
        except ValueError:
            ch_idx = 1
            
        # Region
        reg_str = self.selected_region_var.get()
        try:
            reg_idx = self.sdf_region_list.index(reg_str) + 1
        except ValueError:
            reg_idx = 1
        if reg_idx > len(self.sdf_region_list) - 1: reg_idx = 0 
        
        # Image
        img_str = self.selected_image_var.get()
        try:
            img_idx = int(img_str.split(':')[0])
        except ValueError:
            img_idx = 1
            
        return ch_idx, reg_idx, img_idx

    def _update_global_state_and_close(self):
        """Saves current path/file to global state before closing."""
        SDF_STATE['sdf_path'] = self.sdf_path.get()
        SDF_STATE['sdf_lastfile'] = self.sdf_lastfile.get()
        save_config(SDF_STATE) # Save to disk
        self.destroy()

    def load_stack_map(self):
        if not self.file_path: return
        ch, reg, img = self.get_selected_indices()
        self.result = read_sdf(self.file_path, channel=ch, region=reg, map=True)
        self._update_global_state_and_close()

    def load_stack_image(self):
        if not self.file_path: return
        ch, reg, img = self.get_selected_indices()
        self.result = read_sdf(self.file_path, channel=ch, region=reg, one_image=img)
        self._update_global_state_and_close()

    def on_ok(self):
        if not self.file_path:
            self.result = None
            self.destroy()
            return
        
        ch, reg, img = self.get_selected_indices()
        self.result = read_sdf(self.file_path, channel=ch, region=reg, all_regions=(reg==0))
        self._update_global_state_and_close()

    def on_cancel(self):
        self.result = None
        self.destroy()
    
    def on_channel_select(self, value): pass
    def on_region_select(self, value): pass
    def on_image_select(self, value): pass
    def on_norm_toggle(self): pass
    def on_xy_correct_toggle(self): pass
    def on_silent_toggle(self): pass

def ax_sdf(group_leader=None):
    parent = group_leader if group_leader else tk.Tk()
    if not group_leader:
        parent.withdraw()
    dialog = AxSdfDialog(parent, group_leader=group_leader)
    if not group_leader:
        parent.destroy()
    return dialog.result
