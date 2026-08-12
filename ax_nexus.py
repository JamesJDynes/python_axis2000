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
from tkinter import filedialog, ttk, messagebox
import os
import h5py
import numpy as np
from ax_config import save_config

try:
    from axis_com import AXIS_STATE
    from sdf_com import SDF_STATE # Reusing SDF_STATE for recent nexus paths to avoid redefining everywhere
except ImportError:
    AXIS_STATE = {}
    SDF_STATE = {}

from read_nexus import read_nexus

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
        text_area.config(state=tk.DISABLED)

class AxNexusDialog(tk.Toplevel):
    def __init__(self, parent, group_leader=None):
        super().__init__(parent)
        self.transient(parent)
        self.grab_set()
        self.parent = parent
        self.result = None

        self.title("Read STXM NeXus (HDF5) files")

        self.nexus_path = tk.StringVar(value=SDF_STATE.get('nexus_path', ''))
        self.nexus_lastfile = tk.StringVar(value=SDF_STATE.get('nexus_lastfile', ''))
        self.nexus_type = tk.StringVar(value="Unknown")
        self.nexus_channel_list = []
        self.nexus_region_list = []
        self.nexus_image_list = [] 
        
        self.selected_channel_var = tk.StringVar()
        self.selected_region_var = tk.StringVar()
        self.selected_image_var = tk.StringVar()
        self.file_path = None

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
        self.path_entry = tk.Entry(file_row, textvariable=self.nexus_path, width=40)
        self.path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        
        file_row2 = tk.Frame(main_frame)
        file_row2.pack(fill=tk.X, pady=2)
        tk.Label(file_row2, text="File:").pack(side=tk.LEFT)
        self.file_entry = tk.Entry(file_row2, textvariable=self.nexus_lastfile, width=30)
        self.file_entry.pack(side=tk.LEFT, padx=5)
        tk.Button(file_row2, text="Browse...", command=self.browse_file).pack(side=tk.LEFT)
        tk.Button(file_row2, text="Structure (H5)", command=self.display_header).pack(side=tk.LEFT, padx=5)

        self.header_display = tk.Text(main_frame, height=8, wrap=tk.WORD)
        self.header_display.pack(fill=tk.X, expand=True, pady=5)

        type_row = tk.Frame(main_frame)
        type_row.pack(fill=tk.X, pady=5)
        tk.Label(type_row, text="Type:").pack(side=tk.LEFT)
        tk.Label(type_row, textvariable=self.nexus_type, width=20, relief=tk.SUNKEN).pack(side=tk.LEFT, padx=5)
        
        tk.Button(type_row, text="Map", command=self.load_stack_map).pack(side=tk.LEFT, padx=5)
        tk.Button(type_row, text="1 image", command=self.load_stack_image).pack(side=tk.LEFT)

        dropdown_row = tk.Frame(main_frame)
        dropdown_row.pack(fill=tk.X, pady=5)
        
        tk.Label(dropdown_row, text="Channel:").pack(side=tk.LEFT)
        self.channel_menu = ttk.OptionMenu(dropdown_row, self.selected_channel_var, "None")
        self.channel_menu.config(width=15)
        self.channel_menu.pack(side=tk.LEFT, padx=5)
        
        tk.Label(dropdown_row, text="Region:").pack(side=tk.LEFT, padx=(10, 0))
        self.region_menu = ttk.OptionMenu(dropdown_row, self.selected_region_var, "None")
        self.region_menu.config(width=15)
        self.region_menu.pack(side=tk.LEFT, padx=5)
        
        tk.Label(dropdown_row, text="Image #:").pack(side=tk.LEFT, padx=(10, 0))
        self.image_combo = ttk.Combobox(dropdown_row, textvariable=self.selected_image_var, state="readonly")
        self.image_combo.config(width=25)
        self.image_combo.pack(side=tk.LEFT, padx=5)

        button_row = tk.Frame(main_frame)
        button_row.pack(fill=tk.X, pady=10)
        tk.Button(button_row, text="OK", command=self.on_ok).pack(side=tk.RIGHT, padx=5)
        tk.Button(button_row, text="Cancel", command=self.on_cancel).pack(side=tk.RIGHT)

    def load_initial_file_info(self):
        initial_file = os.path.join(self.nexus_path.get(), self.nexus_lastfile.get())
        if initial_file and os.path.exists(initial_file):
            self.file_path = initial_file
            self.update_file_details()

    def browse_file(self):
        filename = pickfile2(title='Select STXM NeXus (HDF5) file', filetypes=[("NeXus/HDF5", "*.h5 *.hdf5 *.nx *.nxs"), ("All files", "*.*")])
        if filename:
            self.file_path = filename
            t = ax_name(filename)
            self.nexus_path.set(t[0])
            self.nexus_lastfile.set(t[1] + '.' + t[2])
            
            SDF_STATE['nexus_path'] = t[0]
            SDF_STATE['nexus_lastfile'] = t[1] + '.' + t[2]
            save_config(SDF_STATE)
            
            self.update_file_details()

    def update_file_details(self):
        if not hasattr(self, 'header_display'): return
        if not self.file_path or not os.path.exists(self.file_path):
            self.nexus_type.set("File not found")
            self.header_display.delete('1.0', tk.END)
            return

        try:
            # Read header structure returning choices
            header_info = read_nexus(self.file_path, header_only=True)
            if not header_info:
                raise ValueError("Failed to parse HDF5 standard structure")

            self.nexus_type.set(header_info.get('Type', 'NeXus Data'))
            
            self.header_display.delete('1.0', tk.END)
            self.header_display.insert(tk.END, header_info.get('Tree', 'Valid HDF5 File'))

            # Update channel dropdown
            channel_names = header_info.get('Channels', [])
            self.nexus_channel_list = channel_names
            menu = self.channel_menu["menu"]
            menu.delete(0, "end")
            if channel_names:
                for option in channel_names:
                    menu.add_command(label=option, command=tk._setit(self.selected_channel_var, option))
                
                # Default channel selection: prioritize CHAN_17 over CHAN_19 or first channel
                default_ch = None
                for ch in channel_names:
                    if "chan_17" in ch.lower() or "chan17" in ch.lower():
                        default_ch = ch
                        break
                if not default_ch:
                    for ch in channel_names:
                        if "17" in ch:
                            default_ch = ch
                            break
                if not default_ch:
                    default_ch = channel_names[0]

                self.selected_channel_var.set(default_ch)
            else:
                self.selected_channel_var.set("None")

            # Update region dropdown
            region_names = header_info.get('Regions', ["Region 1"])
            self.nexus_region_list = region_names
            menu_reg = self.region_menu["menu"]
            menu_reg.delete(0, "end")
            if region_names:
                for option in region_names:
                    menu_reg.add_command(label=option, command=tk._setit(self.selected_region_var, option))
                self.selected_region_var.set(region_names[0])
            else:
                self.selected_region_var.set("None")

            # Update image dropdown
            image_labels = header_info.get('Images', ["1: Image 1"])
            self.nexus_image_list = image_labels
            self.image_combo['values'] = image_labels
            if image_labels:
                self.image_combo.current(0)
            else:
                self.selected_image_var.set("None")

        except Exception as e:
            self.nexus_type.set(f"Error: {e}")
            self.header_display.delete('1.0', tk.END)
            self.header_display.insert(tk.END, f"Error reading NeXus file: {e}")
            messagebox.showerror("Header Error", f"Failed to read file:\n{e}")

    def display_header(self):
        if self.file_path and os.path.exists(self.file_path):
            try:
                header_info = read_nexus(self.file_path, header_only=True)
                HeaderViewer(self, f"NeXus Structure: {os.path.basename(self.file_path)}", header_info.get('Tree', ''))
            except Exception as e:
                messagebox.showerror("Error", f"Could not map HDF5 file: {e}")
        else:
            messagebox.showwarning("No File", "No valid NeXus file selected.")

    def get_selected_indices(self):
        ch_str = self.selected_channel_var.get()
        reg_str = self.selected_region_var.get()
        img_str = self.selected_image_var.get()
        return ch_str, reg_str, img_str

    def _update_global_state_and_close(self):
        SDF_STATE['nexus_path'] = self.nexus_path.get()
        SDF_STATE['nexus_lastfile'] = self.nexus_lastfile.get()
        save_config(SDF_STATE)
        self.destroy()

    def load_stack_map(self):
        if not self.file_path: return
        ch, reg, img = self.get_selected_indices()
        self.result = read_nexus(self.file_path, channel=ch, region=reg, map=True)
        self._update_global_state_and_close()

    def load_stack_image(self):
        if not self.file_path: return
        ch, reg, img = self.get_selected_indices()
        
        try:
            img_idx = int(img.split(':')[0]) - 1 # 0 index
        except:
             img_idx = 0
             
        self.result = read_nexus(self.file_path, channel=ch, region=reg, one_image=img_idx)
        self._update_global_state_and_close()

    def on_ok(self):
        if not self.file_path:
            self.result = None
            self.destroy()
            return
        
        ch, reg, img = self.get_selected_indices()
        self.result = read_nexus(self.file_path, channel=ch, region=reg) # Load whole stack
        
        # Manually pump global EV variables expected by stack_process for spectral plotting
        try:
             from stack_process_com import STACK_PROCESS_STATE
             if isinstance(self.result, dict) and 'e' in self.result and len(self.result['e']) > 1:
                  ev = np.array(self.result['e'])
                  AXIS_STATE['ev'] = ev
                  STACK_PROCESS_STATE['ev'] = ev
        except ImportError:
             pass

        self._update_global_state_and_close()

    def on_cancel(self):
        self.result = None
        self.destroy()

def ax_nexus(group_leader=None):
    parent = group_leader if group_leader else tk.Tk()
    if not group_leader:
        parent.withdraw()
    dialog = AxNexusDialog(parent, group_leader=group_leader)
    if not group_leader:
        parent.destroy()
    return dialog.result
