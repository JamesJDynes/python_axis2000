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
import h5py
import os
import tempfile
import re
import pandas as pd
import tkinter as tk
from tkinter import filedialog, messagebox, Toplevel, Frame, Label, Button, Entry, Listbox, Scrollbar, END, SINGLE, BOTH, LEFT, RIGHT, TOP, X, Y, LabelFrame, StringVar, W, E, N, S
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from scipy.optimize import curve_fit
from scipy.signal import find_peaks
from axis_log import log

def ax_sgm_stack_load():
    """
    Specialized loader for SGM beamline unstitched data.
    Structure:
    ParentDir/
      Header.h5
      Energy_Folder_1/
        sdd1_0.bin, sdd2_0.bin, ...
        mcc_flyer_*.csv
      Energy_Folder_2/
        ...
    """
    # 1. Select the root directory or the .h5 header file
    path = filedialog.askopenfilename(
        title="Select SGM HDF5 Header or a file in the stack folder",
        filetypes=[("HDF5/Binary/CSV", "*.h5 *.bin *.csv"), ("All files", "*.*")]
    )
    if not path: return None

    root_dir = os.path.dirname(path)
    
    # Identify the .h5 header file if it exists
    h5_header = None
    if path.endswith('.h5'):
        h5_header = path
    else:
        # Look for .h5 in the same directory
        h5_files = [f for f in os.listdir(root_dir) if f.endswith('.h5')]
        if h5_files:
            h5_header = os.path.join(root_dir, h5_files[0])

    # 2. Crawl for energy folders
    # Pattern: Name_Energy_Unit (e.g., NaF_Na_1118_00eV)
    # We look for folders containing 'eV' and 'sdd' or 'mcc'
    energy_folders = []
    for entry in os.listdir(root_dir):
        entry_path = os.path.join(root_dir, entry)
        if os.path.isdir(entry_path):
            # Check for clues
            if 'eV' in entry.lower() or any(f.startswith('sdd') for f in os.listdir(entry_path)):
                energy_folders.append(entry)

    if not energy_folders:
        log(f"Search directory: {root_dir}")
        log(f"Contents of directory: {os.listdir(root_dir)}")
        messagebox.showerror("Error", f"No energy folders (e.g. *_eV) found in the selected directory:\n{root_dir}")
        return None

    # Parse energy from folder names
    folder_data = []
    for f in energy_folders:
        match = re.search(r'(\d+[._]\d+|\d+)(?=eV)', f, re.IGNORECASE)
        if match:
            energy_val = float(match.group(1).replace('_', '.'))
            folder_data.append({'name': f, 'energy': energy_val, 'path': os.path.join(root_dir, f)})

    # Sort by energy
    folder_data.sort(key=lambda x: x['energy'])
    
    if not folder_data:
        messagebox.showerror("Error", "Could not parse energy values from folder names.")
        return None

    log(f"Found {len(folder_data)} energy folders.")

    # 3. Prompt user for settings (Endianness, etc.)
    # We'll include these in the main selection dialog
    
    # Peek inside the first folder to see available detectors/channels
    first_folder = folder_data[0]['path']
    # SGM detectors can be .bin or .out (e.g. sdd1_0.bin or sdd10.out)
    sdd_files = sorted([f for f in os.listdir(first_folder) if f.startswith('sdd') and (f.endswith('.bin') or f.endswith('.out'))])
    
    mcc_file = next((f for f in os.listdir(first_folder) if f.startswith('mcc') and f.endswith('.csv')), None)
    csv_channels = []
    if mcc_file:
        try:
            # SGM CSVs often have header starting with #
            with open(os.path.join(first_folder, mcc_file), 'r') as f:
                header = f.readline().strip().lstrip('#').strip()
            csv_channels = [c.strip() for c in header.split(',') if c.strip() and not c.startswith('Unnamed')]
        except Exception as e:
            log(f"Error reading MCC CSV header {mcc_file}: {e}")

    log(f"Detected {len(sdd_files)} SDD files and {len(csv_channels)} CSV channels.")
    
    # 4. Prompt user to select a Detector/Channel and options
    selection_info = _select_sgm_channel_diag(sdd_files, csv_channels, h5_header, folder_data)
    if not selection_info: return None

    sel_det, sel_norm, opts = selection_info 
    mode, channel_name = sel_det
    
    big_endian = opts.get('be', True)
    dtype_str = opts.get('dtype', 'f4')
    header_offset = opts.get('offset', 0)
    order = opts.get('order', 'F')
    nx, ny = opts['nx'], opts['ny']
    xrf_roi = opts.get('xrf_roi', (0, 256))
    avg_spatial_pix = opts.get('avg_spatial_pix', False)
    do_broadcast = opts.get('do_broadcast', False)
    manual_mode = opts.get('manual_mode', 'Auto')
    snake_mode = opts.get('snake_mode', False)
    use_gauss = opts.get('use_gauss', False)
    gauss_params = opts.get('gauss_params', None)

    dtype = ('>' if big_endian else '<') + dtype_str
    log(f"Load settings: {dtype}, Offset={header_offset}, Order={order}, Dim={nx}x{ny}, XRF_ROI={xrf_roi}")
    
    # Effective dimensions for stack
    total_pix = nx * ny
    nx_eff = 1 if avg_spatial_pix else nx
    ny_eff = 1 if avg_spatial_pix else ny
    
    # 6. Bulk Load Data
    nz = len(folder_data)
    stack_data = np.zeros((nx_eff, ny_eff, nz), dtype=np.float32)
    energies = np.array([f['energy'] for f in folder_data])

    log(f"Loading {channel_name} into {nx_eff}x{ny_eff}x{nz} stack (Point Mode={avg_spatial_pix})...")
    
    for i, fdata in enumerate(folder_data):
        folder_path = fdata['path']
        
        # Load Raw Data
        img_raw = np.zeros(total_pix, dtype=np.float32)
        if mode == 'sdd':
            bin_path = os.path.join(folder_path, channel_name)
            if os.path.exists(bin_path):
                img_raw_full = np.fromfile(bin_path, dtype=dtype, offset=header_offset)
                # Mode Selection: Auto (default), 2D, or 4D
                n_total = img_raw_full.size
                expected_2d = nx * ny
                expected_4d = nx * ny * 256
                
                if manual_mode == "Force 4D":
                    is_4d = True
                elif manual_mode == "Force 2D":
                    is_4d = False
                else:
                    # Auto: If closer to 2D size than 4D size
                    is_4d = abs(n_total - expected_4d) < abs(n_total - expected_2d)
                
                if is_4d:
                    # 4D Spectral: ROI integration
                    n_spec = n_total // 256
                    spectra = img_raw_full[:n_spec*256].reshape((n_spec, 256))
                    integrated = np.sum(spectra[:, xrf_roi[0]:xrf_roi[1]], axis=1)
                    
                    if use_gauss and gauss_params:
                        # Gaussian Fitting Mode: Extract amplitude instead of simple sum
                        # gauss_params: [{'c': center, 's': sigma, 'a': amp_init}, ...]
                        # For simplicity, we use the sum of Gaussians or a specific one
                        # If multiple peaks defined, we'll sum them or pick primary
                        # Here we do a linear fit of the fixed Gaussian shape to each spectrum
                        def gaussian(x, a, c, s): return a * np.exp(-((x-c)**2)/(2*s**2))
                        
                        fit_weights = np.zeros(n_spec)
                        x = np.arange(256)
                        # Precompute total gaussian shape for fixed c, s
                        total_shape = np.zeros(256)
                        for p in gauss_params:
                            total_shape += gaussian(x, 1.0, p['c'], p['s'])
                        
                        # Linear least squares: amp = sum(data * shape) / sum(shape * shape)
                        # This is much faster than curve_fit for every pixel
                        num = np.sum(spectra * total_shape, axis=1)
                        den = np.sum(total_shape * total_shape)
                        integrated = num / (den + 1e-9)

                    if avg_spatial_pix:
                        img_raw = np.array([np.mean(integrated)])
                    elif len(integrated) < total_pix / 2 and do_broadcast:
                        # BROADCAST MODE: Fill whole map with average
                        img_raw = np.full(total_pix, np.mean(integrated), dtype=np.float32)
                    else:
                        img_raw = np.zeros(total_pix, dtype=np.float32)
                        n_copy = min(len(integrated), total_pix)
                        img_raw[:n_copy] = integrated[:n_copy]
                else:
                    # 2D Image: Load directly
                    if avg_spatial_pix:
                        img_raw = np.array([np.mean(img_raw_full)])
                    elif n_total < total_pix / 2 and do_broadcast:
                        img_raw = np.full(total_pix, np.mean(img_raw_full), dtype=np.float32)
                    else:
                        img_raw = np.zeros(total_pix, dtype=np.float32)
                        n_copy = min(n_total, total_pix)
                        img_raw[:n_copy] = img_raw_full[:n_copy].astype(np.float32)
        elif mode == 'csv':
            csv_file = next((f for f in os.listdir(folder_path) if f.startswith('mcc') and f.endswith('.csv')), None)
            if csv_file:
                try:
                    # Read skipping # and use clean names
                    df = pd.read_csv(os.path.join(folder_path, csv_file), comment='#', header=None)
                    # Use header from first_folder scan
                    df.columns = csv_channels
                    if channel_name in df.columns:
                        vals = df[channel_name].values
                        if len(vals) < total_pix:
                            # Try to interpolate ref to match image
                            try:
                                from scipy.ndimage import zoom
                                r_side = int(np.round(np.sqrt(len(vals))))
                                if r_side * r_side == len(vals):
                                     # 2D Interpolation (e.g. 17x17 to 272x272)
                                    ref_2d = vals.reshape((r_side, r_side))
                                    scale = int(np.round(np.sqrt(total_pix))) / r_side
                                    vals_interp = zoom(ref_2d, scale, order=1).flatten()
                                    n_copy = min(len(vals_interp), total_pix)
                                    img_raw[:n_copy] = vals_interp[:n_copy]
                                else:
                                    # 1D Linear Interpolation
                                    from scipy.interpolate import interp1d
                                    f_interp = interp1d(np.linspace(0,1,len(vals)), vals, kind='linear', fill_value="extrapolate")
                                    vals_interp = f_interp(np.linspace(0,1,total_pix))
                                    img_raw[:] = vals_interp
                            except:
                                # Fallback: Average
                                img_raw[:] = np.mean(vals)
                        else:
                            # Map Mode: Fill what we have
                            n_actual = min(len(vals), total_pix)
                            img_raw[:n_actual] = vals[:n_actual]
                except: pass
        
        if img_raw is not None:
            try:
                img_2d = img_raw.reshape((ny_eff, nx_eff), order=order)
                
                if snake_mode:
                    if order == 'C':
                        img_2d[1::2, :] = img_2d[1::2, ::-1] # Flip every other row
                    else:
                        img_2d[:, 1::2] = img_2d[::-1, 1::2] # Flip every other column
                
                stack_data[:, :, i] = img_2d.T
            except Exception as e:
                log(f"Reshape error at step {i}: {e}")
            
            # Load and Apply Normalization if requested
            if sel_norm:
                n_mode, n_name = sel_norm
                norm_data = None
                if n_mode == 'sdd':
                     pass
                elif n_mode == 'csv':
                    csv_file = next((f for f in os.listdir(folder_path) if f.startswith('mcc') and f.endswith('.csv')), None)
                    if csv_file:
                        try:
                            df = pd.read_csv(os.path.join(folder_path, csv_file), comment='#', header=None)
                            df.columns = csv_channels
                            if n_name in df.columns:
                                norm_data = df[n_name].values
                        except: pass
                
                if norm_data is not None and norm_data.size >= total_pix:
                    norm_2d = norm_data[:total_pix].reshape((ny, nx), order=order)
                    # Avoid division by zero
                    with np.errstate(divide='ignore', invalid='ignore'):
                        img_2d = img_2d / (norm_2d + 1e-9)
            
            stack_data[:, :, i] = img_2d.T

    # 7. Finalize Structure
    roi_str = f"{xrf_roi[0]}-{xrf_roi[1]}" if mode == 'sdd' else ""
    clean_det = channel_name.replace('.bin','').replace('.out','').replace('.csv','')
    out_name = f"SGM_{clean_det}"
    if roi_str: out_name += f"_ROI_{roi_str}"
    out_ncb = os.path.join(tempfile.gettempdir(), f"{out_name}.ncb")

    s = {
        't': '3d',
        'd': stack_data,
        'x': np.arange(nx), # Placeholder
        'y': np.arange(ny),
        'z': energies,
        'xl': 'X (pixels)',
        'yl': 'Y (pixels)',
        'zl': 'Energy (eV)',
        'dl': f"SGM_{channel_name}_{os.path.basename(root_dir)}",
        'path': out_ncb
    }

    # Try to add real coords from H5 if available
    if h5_header:
         try:
            with h5py.File(h5_header, 'r') as hf:
                 # Search Strategy: Any group with 'coordinates', 'map_data', or 'stack_metadata'
                 target_grp = None
                 def find_coords(name, node):
                     nonlocal target_grp
                     if target_grp is not None: return
                     low_name = name.lower()
                     if any(k in low_name for k in ['coordinates', 'map_data', 'stack_metadata']) and isinstance(node, h5py.Group):
                         # Prefer groups with spatial attributes/datasets
                         if any(k in node.attrs for k in ['xstart', 'nx']) or any(k in node for k in ['x', 'nx']):
                             target_grp = node
                 hf.visititems(find_coords)
                 
                 if target_grp:
                     log(f"Final Apply: Found coordinate group: {target_grp.name}")
                     c = target_grp
                     # 1. Try attributes first (New SGM style)
                     if 'xstart' in c.attrs and 'xstop' in c.attrs:
                         xs, xe = c.attrs['xstart'], c.attrs['xstop']
                         xr = c.attrs.get('xresolution', 1.0)
                         n_points = int(np.round(abs(xe - xs) / xr)) + 1
                         s['x'] = np.linspace(xs, xe, n_points).astype(np.float32)
                         
                         ys, ye = c.attrs.get('ystart', 0), c.attrs.get('ystop', 0)
                         yr = c.attrs.get('yresolution', 1.0)
                         n_y_points = int(np.round(abs(ye - ys) / yr)) + 1
                         s['y'] = np.linspace(ys, ye, n_y_points).astype(np.float32)
                         
                         s['xl'] = c.attrs.get('x_label', 'X (mm)')
                         s['yl'] = c.attrs.get('y_label', 'Y (mm)')
                     # 2. Dataset fallback
                     elif 'x' in c: s['x'] = c['x'][:]
                     elif 'xp' in c: s['x'] = c['xp'][:]
                     
                     if 'y' in c and 'x' not in s: # If didn't get y from attributes
                         s['y'] = c['y'][:]
                     elif 'yp' in c and 'x' not in s:
                         s['y'] = c['yp'][:]
                 else:
                     # Check root datasets
                     if 'nx' in hf: s['nx'] = int(hf['nx'][()])
                     if 'ny' in hf: s['ny'] = int(hf['ny'][()])
                     if 'xp' in hf: s['x'] = hf['xp'][:]
                     if 'yp' in hf: s['y'] = hf['yp'][:]
                 
                 if 'x' in s and 'y' in s:
                     log(f"Final coordinates applied: X={len(s['x'])}, Y={len(s['y'])}")
         except Exception as e:
             log(f"Error during final coordinate assembly: {e}")

    log(f"Successfully loaded SGM stack: {s['dl']}")
    return s

def _select_sgm_channel_diag(sdds, csvs, h5_header, folder_data):
    """Enhanced diagnostic selection dialog with dynamic XRF ROI support."""
    result = []
    
    # Try to get initial nx/ny and real coords from H5
    nx_init, ny_init = 272, 272
    x_coords, y_coords = None, None
    x_label, y_label = "X", "Y"
    
    if h5_header:
        print(f"DEBUG: Probing HDF5 Header: {h5_header}")
        try:
            with h5py.File(h5_header, 'r') as hf:
                # 1. Broad Search (Groups, Attributes, Datasets)
                target_grp = None
                print("DEBUG: All Groups in HDF5 Root (and search results):")
                def find_spatial_info(name, node):
                    nonlocal target_grp, nx_init, ny_init, x_coords, y_coords, x_label, y_label
                    if isinstance(node, h5py.Group):
                        print(f"  - {name}")
                        low_name = name.lower()
                        # Keywords for promising groups
                        if any(k in low_name for k in ['coordinates', 'map_data', 'stack_metadata']):
                            # Look for attributes first (New SGM Style)
                            if 'xstart' in node.attrs and 'xstop' in node.attrs:
                                xs, xe = node.attrs['xstart'], node.attrs['xstop']
                                xr = node.attrs.get('xresolution', 1.0)
                                nx_init = int(np.round(abs(xe - xs) / xr)) + 1
                                x_coords = np.linspace(xs, xe, nx_init)
                                
                                ys, ye = node.attrs.get('ystart', 0), node.attrs.get('ystop', 0)
                                yr = node.attrs.get('yresolution', 1.0)
                                ny_init = int(np.round(abs(ye - ys) / yr)) + 1
                                y_coords = np.linspace(ys, ye, ny_init)
                                
                                x_label = node.attrs.get('x_label', 'X (mm)')
                                y_label = node.attrs.get('y_label', 'Y (mm)')
                                target_grp = node
                            # Check for datasets inside group
                            elif any(k in node for k in ['nx', 'ny', 'x', 'y', 'xp', 'yp']):
                                target_grp = node

                    elif isinstance(node, h5py.Dataset):
                        # Global fallback if still default
                        if nx_init == 272 and name.endswith('nx'): nx_init = int(node[()])
                        if ny_init == 272 and name.endswith('ny'): ny_init = int(node[()])
                        
                hf.visititems(find_spatial_info)
                
                if target_grp and x_coords is None: # If found group but not attributes
                    print(f"DEBUG: Selected Discovery Group: {target_grp.name}")
                    c = target_grp
                    if 'nx' in c and nx_init == 272: nx_init = int(c['nx'][()])
                    elif 'x' in c: nx_init = len(c['x'])
                    elif 'xp' in c: nx_init = len(c['xp'])
                    
                    if 'ny' in c and ny_init == 272: ny_init = int(c['ny'][()])
                    elif 'y' in c: ny_init = len(c['y'])
                    elif 'yp' in c: ny_init = len(c['yp'])
                    
                    if 'x' in c: x_coords = c['x'][:]
                    elif 'xp' in c: x_coords = c['xp'][:]
                    if 'y' in c: y_coords = c['y'][:]
                    elif 'yp' in c: y_coords = c['yp'][:]
                
                print(f"DEBUG: Discovery Result: nx={nx_init}, ny={ny_init}, coords_found={x_coords is not None}")
                if x_coords is not None: print(f"DEBUG: X-Range: {x_coords[0]} to {x_coords[-1]}, Y-Range: {y_coords[0] if y_coords is not None else 'N/A'} to {y_coords[-1] if y_coords is not None else 'N/A'}")
        except Exception as e:
            print(f"DEBUG: HDF5 Discovery Exception: {e}")

    top = Toplevel()
    top.title("SGM XRF Diagnostic Loader")
    top.geometry("1100x600")
    top.transient()
    top.grab_set()

    # Main area: Left (List/Options), Right (XRF Plot)
    main_frame = Frame(top); main_frame.pack(fill=BOTH, expand=True, padx=10, pady=5)
    
    left_frame = Frame(main_frame, width=600); left_frame.pack(side=LEFT, fill=Y, expand=False)
    left_frame.pack_propagate(False) # Keep width fixed

    # --- BUTTONS AT TOP FOR ACCESSIBILITY ---
    def on_ok():
        s_idx = lb1.curselection()
        if not s_idx:
            messagebox.showwarning("Selection", "Select a detector to load.")
            return

        n_idx = lb2.curselection()
        sel_det = (items[s_idx[0]][0], items[s_idx[0]][1])
        sel_norm = (items[n_idx[0]-1][0], items[n_idx[0]-1][1]) if n_idx and n_idx[0] > 0 else None

        try:
            nx = int(nx_var.get())
            ny = int(ny_var.get())
            off = int(off_var.get())
            r_start = int(roi_start_var.get())
            r_end = int(roi_end_var.get())
        except:
            messagebox.showerror("Error", "Invalid numeric values.")
            return

        result.append((sel_det, sel_norm, {
            'nx': nx, 'ny': ny, 'be': be_var.get(), 'dtype': dtype_var.get(),
            'offset': off, 'order': ord_var.get(), 'xrf_roi': (r_start, r_end),
            'avg_spatial_pix': avg_spat_var.get(), 'do_broadcast': do_broadcast_var.get(),
            'manual_mode': manual_mode_var.get(), 'snake_mode': snake_var.get(),
            'use_gauss': use_gauss_var.get(), 'gauss_params': top._gauss_params
        }))
        top.destroy()

    btn_frame = Frame(left_frame, pady=5); btn_frame.pack(fill=X)
    Button(btn_frame, text="Integrate & Load Stack", command=on_ok, height=2, bg="#4CAF50", fg="white", font=("Arial", 10, "bold")).pack(side=LEFT, fill=X, expand=True, padx=2)
    Button(btn_frame, text="Cancel", command=top.destroy, height=2, bg="#f44336", fg="white", font=("Arial", 10, "bold")).pack(side=LEFT, fill=X, expand=True, padx=2)

    # 1. Lists
    list_frame = Frame(left_frame); list_frame.pack(fill=X, pady=2)
    
    f1 = Frame(list_frame); f1.pack(side=LEFT, fill=BOTH, expand=True)
    Label(f1, text="1. Detector:", font=("Arial", 9, "bold")).pack()
    sb1 = Scrollbar(f1); sb1.pack(side=RIGHT, fill=Y)
    lb1 = Listbox(f1, selectmode=SINGLE, yscrollcommand=sb1.set, height=10, exportselection=0)
    lb1.pack(fill=BOTH, expand=True); sb1.config(command=lb1.yview)

    f2 = Frame(list_frame); f2.pack(side=LEFT, fill=BOTH, expand=True, padx=(5,0))
    Label(f2, text="2. Normalization:", font=("Arial", 9, "bold")).pack()
    sb2 = Scrollbar(f2); sb2.pack(side=RIGHT, fill=Y)
    lb2 = Listbox(f2, selectmode=SINGLE, yscrollcommand=sb2.set, height=10, exportselection=0)
    lb2.pack(fill=BOTH, expand=True); sb2.config(command=lb2.yview)
    lb2.insert(END, "None"); lb2.select_set(0)

    sdd_notes = {
        'sdd1': '(90 degree above sample)',
        'sdd2': '(45 degree in front of sample, in plane)',
        'sdd3': '(90 degree side of sample)',
        'sdd4': '(45 degree in front of sample, 45 degree from plane)'
    }
    mcc_notes = {
        'ch1': '(Au mesh, Io)',
        'ch2': '(photodiode behind sample)',
        'ch3': '(auxillary1)',
        'ch4': '(TEY from sample)',
        'ch5': '(auxillary2)',
        'ch6': '(auxillary3)',
        'ch7': '(auxillary4)',
        'ch8': '(auxillary5)'
    }

    items = []
    for s in sdds: 
        # Clean name: sdd1_0.bin -> sdd1, sdd10.out -> sdd1
        base = os.path.splitext(s)[0]
        if '_' in base:
            short_name = base.split('_')[0]
        elif base.startswith('sdd') and len(base) > 4 and base.endswith('0'):
            # e.g. sdd10 -> sdd1
            short_name = base[:-1]
        else:
            short_name = base
            
        note = sdd_notes.get(short_name, '')
        items.append(('sdd', s, f"SDD: {short_name} {note}"))
        
    for c in csvs: 
        note = mcc_notes.get(c, '')
        items.append(('csv', c, f"MCC: {c} {note}"))
        
    for _, _, label in items:
        lb1.insert(END, label); lb2.insert(END, label)

    # 2. Diagnostic Options
    diag_frame = LabelFrame(left_frame, text="Dimensions & Format", padx=5, pady=5)
    diag_frame.pack(fill=X, pady=5)

    # Dimensions row
    dim_row = Frame(diag_frame); dim_row.pack(fill=X, pady=1)
    Label(dim_row, text="Dim (NX x NY):").pack(side=LEFT)
    nx_var = tk.StringVar(value=str(nx_init))
    ny_var = tk.StringVar(value=str(ny_init))
    tk.Entry(dim_row, textvariable=nx_var, width=5).pack(side=LEFT, padx=2)
    Label(dim_row, text="x").pack(side=LEFT)
    tk.Entry(dim_row, textvariable=ny_var, width=5).pack(side=LEFT, padx=2)

    # Type & Endian row (using a sub-frame for grid)
    opt_grid_frame = Frame(diag_frame); opt_grid_frame.pack(fill=X, pady=5)
    
    dtype_var = tk.StringVar(value="i4")
    tk.Radiobutton(opt_grid_frame, text="int32", variable=dtype_var, value="i4").grid(row=0, column=0, sticky=tk.W)
    tk.Radiobutton(opt_grid_frame, text="float32", variable=dtype_var, value="f4").grid(row=0, column=1, sticky=tk.W)
    
    Label(opt_grid_frame, text="Offset:").grid(row=0, column=2, padx=5, sticky=tk.W)
    off_var = tk.StringVar(value="0")
    tk.Entry(opt_grid_frame, textvariable=off_var, width=5).grid(row=0, column=3, padx=2, sticky=tk.W)

    # Point Mode & Broadcast check
    avg_spat_var = tk.BooleanVar(value=False)
    do_broadcast_var = tk.BooleanVar(value=False) 
    
    cb_frame = Frame(opt_grid_frame); cb_frame.grid(row=2, column=0, columnspan=4, sticky=tk.W)
    tk.Checkbutton(cb_frame, text="Average Spatial Points (Point Scan Mode)", variable=avg_spat_var).pack(side=LEFT)
    tk.Checkbutton(cb_frame, text="Broadcast Avg if Size Mismatch", variable=do_broadcast_var).pack(side=LEFT, padx=10)
    snake_var = tk.BooleanVar(value=True) # Default to True for fly scans
    tk.Checkbutton(cb_frame, text="Snake Scan", variable=snake_var, command=lambda: on_detector_change(None)).pack(side=LEFT)

    manual_mode_var = tk.StringVar(value="Auto")
    mode_row = Frame(opt_grid_frame); mode_row.grid(row=3, column=0, columnspan=4, sticky=tk.W)
    Label(mode_row, text="File Mode:").pack(side=LEFT)
    tk.Radiobutton(mode_row, text="Auto", variable=manual_mode_var, value="Auto", command=lambda: on_detector_change(None)).pack(side=LEFT)
    tk.Radiobutton(mode_row, text="Force 4D (Spectral)", variable=manual_mode_var, value="Force 4D", command=lambda: on_detector_change(None)).pack(side=LEFT)
    tk.Radiobutton(mode_row, text="Force 2D (Integrated)", variable=manual_mode_var, value="Force 2D", command=lambda: on_detector_change(None)).pack(side=LEFT)

    be_var = tk.BooleanVar(value=False) # Default to Little-Endian (False)
    tk.Checkbutton(opt_grid_frame, text="Big-Endian", variable=be_var).grid(row=1, column=0, padx=5, sticky=tk.W)
    
    ord_var = tk.StringVar(value="C")
    tk.Radiobutton(opt_grid_frame, text="F-order", variable=ord_var, value="F").grid(row=1, column=1, padx=5, sticky=tk.W)
    tk.Radiobutton(opt_grid_frame, text="C-order", variable=ord_var, value="C").grid(row=1, column=2, sticky=tk.W)

    # --- ADVANCED / HIGH SNR CONTROLS ---
    adv_frame = LabelFrame(left_frame, text="Gaussian Fit & Master SNR", padx=5, pady=5)
    adv_frame.pack(fill=X, pady=5)
    
    use_gauss_var = tk.BooleanVar(value=False)
    tk.Checkbutton(adv_frame, text="Use Gaussian Fit for Integration", variable=use_gauss_var, font=("Arial", 8, "bold"), fg="#1976D2").pack(anchor=tk.W)
    
    master_btn_frame = Frame(adv_frame)
    master_btn_frame.pack(fill=X, pady=2)
    
    top._master_spc = None
    top._gauss_params = [] # List of peak dicts {c, s, a}
    top._peak_markers = [] # Matplotlib artist refs

    def find_peaks_auto():
        if top._master_spc is None:
            compute_master()
            if top._master_spc is None: return

        # Get sensitivity from UI
        try:
            sens = float(sens_var.get())
            # Map 1-100 to a prominence factor (0.1 to 0.0001 of max)
            # Higher sensitivity = Lower prominence
            prom_factor = 0.5 * (101 - sens) / 1000.0 
        except:
            prom_factor = 0.05

        # Find peaks with prominence threshold
        max_h = np.max(top._master_spc)
        peaks, props = find_peaks(top._master_spc, prominence=max_h * prom_factor, distance=5 if sens > 80 else 10)

        # Clear old markers
        for m in top._peak_markers:
            try: m.remove()
            except: pass
        top._peak_markers = []

        if len(peaks) == 0:
            info_label.config(text="No peaks found with current threshold.", fg="orange")
            return

        # Sort peaks by intensity
        peak_intensities = top._master_spc[peaks]
        sorted_indices = np.argsort(peak_intensities)[::-1]
        peaks = peaks[sorted_indices]

        # Plot markers
        for p in peaks:
            h = top._master_spc[p]
            marker = ax.plot(p, h, 'v', color='orange', markersize=8, picker=True, pickradius=10)[0]
            top._peak_markers.append(marker)
        
        # Auto-select the strongest peak
        p0 = peaks[0]
        roi_start_var.set(str(max(0, p0 - 10)))
        roi_end_var.set(str(min(255, p0 + 10)))
        
        info_label.config(text=f"Found {len(peaks)} peaks. Strongest at Channel {p0}. Click markers to select.", fg="green")
        canvas.draw_idle()

    def on_pick(event):
        # When a peak marker is clicked
        if event.artist in top._peak_markers:
            xdata = event.artist.get_xdata()[0]
            roi_start_var.set(str(max(0, int(xdata) - 10)))
            roi_end_var.set(str(min(255, int(xdata) + 10)))
            info_label.config(text=f"Selected Peak at Channel {int(xdata)}", fg="blue")
            update_roi_lines()

    # Event connection will be done after canvas initialization below

    def compute_master():
        nonlocal top
        # Sum all spectra from all folders
        total_folders = len(folder_data)
        master_sum = np.zeros(256, dtype=np.float64)
        
        # Simple progress indication
        info_label.config(text="Computing Master Spectrum...\nPlease wait (summing folders)", fg="blue")
        top.update()
        
        dtype = ('>' if be_var.get() else '<') + dtype_var.get()
        off = int(off_var.get())
        
        for i, fdata in enumerate(folder_data):
            # Update label every 5 folders
            if i % 5 == 0:
                info_label.config(text=f"Summing Spectra: {i}/{total_folders} folders...")
                top.update()
                
            folder_path = fdata['path']
            s_idx = lb1.curselection()
            if not s_idx: break
            mode, det_name, _ = items[s_idx[0]]
            if mode != 'sdd': continue
            
            bin_path = os.path.join(folder_path, det_name)
            if os.path.exists(bin_path):
                data = np.fromfile(bin_path, dtype=dtype, offset=off)
                # Reshape to 4D or 2D
                target = int(nx_var.get()) * int(ny_var.get())
                is_4d = abs(len(data) - target*256) < abs(len(data) - target)
                
                if is_4d:
                    n_s = len(data) // 256
                    spectra = data[:n_s*256].reshape((n_s, 256))
                    master_sum += np.sum(spectra, axis=0) # Sum all pixels in this folder
                else:
                    # Not a 4D file, cannot make master XRF
                    pass
        
        top._master_spc = master_sum
        info_label.config(text="Master Spectrum Computed.", fg="green")
        
        # Plot it
        ax.clear()
        ax.plot(master_sum, 'r-', linewidth=1.5, label='High-SNR Master')
        ax.set_title("Master Sum (All Energies)")
        ax.legend()
        ax.grid(True)
        # Re-add ROI lines
        top._vline1 = ax.axvline(x=int(roi_start_var.get()), color='r', linestyle='--')
        top._vline2 = ax.axvline(x=int(roi_end_var.get()), color='r', linestyle='--')
        canvas.draw_idle()

    def save_master_csv():
        if top._master_spc is None:
            messagebox.showwarning("Warning", "Compute Master Spectrum first.")
            return
        
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV files", "*.csv")])
        if path:
            try:
                df = pd.DataFrame({
                    'Channel': np.arange(256),
                    'Intensity': top._master_spc
                })
                df.to_csv(path, index=False)
                messagebox.showinfo("Success", f"Master Spectrum saved to:\n{path}")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to save CSV: {e}")

    def fit_gauss():
        if top._master_spc is None:
            compute_master()
        
        # fit Gaussian in current ROI
        r1 = int(roi_start_var.get())
        r2 = int(roi_end_var.get())
        x = np.arange(r1, r2)
        y = top._master_spc[r1:r2]
        
        # Guess: amp = max, center = mean(x), sigma = 5
        guess = [np.max(y), (r1+r2)/2, 5.0]
        try:
            popt, _ = curve_fit(lambda x, a, c, s: a * np.exp(-((x-c)**2)/(2*s**2)), x, y, p0=guess)
            
            # Store result
            top._gauss_params = [{'a': popt[0], 'c': popt[1], 's': popt[2]}]
            
            # Overlay Fit
            fit_x = np.linspace(r1, r2, 100)
            fit_y = popt[0] * np.exp(-((fit_x-popt[1])**2)/(2*popt[2]**2))
            ax.plot(fit_x, fit_y, 'k-', linewidth=2, label=f'Fit: C={popt[1]:.1f}, S={abs(popt[2]):.1f}')
            ax.legend()
            canvas.draw_idle()
            
            info_label.config(text=f"Gaussian Fit Success: C={popt[1]:.1f}, Sigma={abs(popt[2]):.2f}", fg="green")
            use_gauss_var.set(True)
        except Exception as e:
            messagebox.showerror("Fit Error", f"Could not fit Gaussian: {e}")

    Button(master_btn_frame, text="1. Compute Master", command=compute_master, font=("Arial", 8)).pack(side=LEFT, fill=X, expand=True, padx=1)
    
    # Peak Sensitivity Control
    ps_frame = Frame(master_btn_frame)
    ps_frame.pack(side=LEFT, padx=2)
    Label(ps_frame, text="Sens (1-100):", font=("Arial", 7)).pack(side=TOP)
    sens_var = tk.StringVar(value="50")
    Entry(ps_frame, textvariable=sens_var, width=4, font=("Arial", 8)).pack(side=TOP)

    Button(master_btn_frame, text="1b. Find Peaks", command=find_peaks_auto, font=("Arial", 8), bg="#FFF9C4").pack(side=LEFT, fill=X, expand=True, padx=1)
    Button(master_btn_frame, text="2. Fit Gaussian", command=fit_gauss, font=("Arial", 8)).pack(side=LEFT, fill=X, expand=True, padx=1)
    Button(master_btn_frame, text="3. Save CSV", command=save_master_csv, font=("Arial", 8)).pack(side=LEFT, fill=X, expand=True, padx=1)

    # 3. XRF ROI
    roi_frame = LabelFrame(left_frame, text="XRF Region of Interest (ROI)", padx=5, pady=5)
    roi_frame.pack(fill=X, pady=5)
    
    Label(roi_frame, text="Start:").pack(side=LEFT)
    roi_start_var = tk.StringVar(value="0")
    tk.Entry(roi_frame, textvariable=roi_start_var, width=5).pack(side=LEFT, padx=2)
    
    Label(roi_frame, text="End:").pack(side=LEFT, padx=(10,0))
    roi_end_var = tk.StringVar(value="256")
    tk.Entry(roi_frame, textvariable=roi_end_var, width=5).pack(side=LEFT, padx=2)

    # 4. Data Info
    info_frame = LabelFrame(left_frame, text="File Information", padx=5, pady=5)
    info_frame.pack(fill=X, pady=5)
    info_label = Label(info_frame, text="Select a detector to see info...", justify=LEFT, font=("Arial", 8))
    info_label.pack(fill=X)
    
    def on_fix_dim():
        try:
            cur = lb1.curselection()
            if not cur: return
            mode, det_name, _ = items[cur[0]]
            nx_val = int(nx_var.get())
            if mode == 'sdd':
                mid_folder = folder_data[len(folder_data)//2]['path']
                bin_path = os.path.join(mid_folder, det_name)
                fsize = os.path.getsize(bin_path)
                n_specs = fsize // (256 * 4) # Assume 4-byte
                if n_specs > 0:
                    ny_var.set(str(max(1, n_specs // nx_val)))
                    on_detector_change(None)
            elif mode == 'csv':
                mid_folder = folder_data[len(folder_data)//2]['path']
                csv_file = next((f for f in os.listdir(mid_folder) if f.startswith('mcc') and f.endswith('.csv')), None)
                df = pd.read_csv(os.path.join(mid_folder, csv_file), comment='#', header=None)
                n_rows = len(df)
                ny_var.set(str(max(1, n_rows // nx_val)))
                on_csv_change(None)
        except: pass

    def on_square_dim():
        try:
            cur = lb1.curselection()
            if not cur: return
            mode, det_name, _ = items[cur[0]]
            n_specs = 0
            if mode == 'sdd':
                mid_folder = folder_data[len(folder_data)//2]['path']
                bin_path = os.path.join(mid_folder, det_name)
                fsize = os.path.getsize(bin_path)
                n_specs = fsize // (256 * 4) 
            elif mode == 'csv':
                mid_folder = folder_data[len(folder_data)//2]['path']
                csv_file = next((f for f in os.listdir(mid_folder) if f.startswith('mcc') and f.endswith('.csv')), None)
                df = pd.read_csv(os.path.join(mid_folder, csv_file), comment='#', header=None)
                n_specs = len(df)
            
            if n_specs > 0:
                side = int(np.round(np.sqrt(n_specs)))
                nx_var.set(str(side))
                ny_var.set(str(side))
                if mode == 'sdd': on_detector_change(None)
                else: on_csv_change(None)
        except: pass

    btn_row = Frame(info_frame); btn_row.pack(pady=2)
    tk.Button(btn_row, text="Fix NY", command=on_fix_dim, font=("Arial", 8)).pack(side=LEFT, padx=2)
    tk.Button(btn_row, text="Auto Square (17x17 etc)", command=on_square_dim, font=("Arial", 8)).pack(side=LEFT, padx=2)

    # Right Frame: Diagnostic Plot (Spectrum or Map)
    right_frame = Frame(main_frame); right_frame.pack(side=RIGHT, fill=BOTH, expand=True, padx=(10,0))
    fig = plt.Figure(figsize=(5, 5), dpi=100)
    ax = fig.add_subplot(111)
    
    ax.set_title("SGM Diagnostic Preview")
    ax.set_xlabel("Channels")
    ax.set_ylabel("Intensity")
    ax.grid(True)
    
    canvas = FigureCanvasTkAgg(fig, master=right_frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill=BOTH, expand=True)
    
    top._ax = ax # Reference for persistence
    top._vline1 = None
    top._vline2 = None
    
    toolbar_frame = Frame(right_frame); toolbar_frame.pack(fill=X, side=TOP)
    top._toolbar = NavigationToolbar2Tk(canvas, toolbar_frame)
    top._toolbar.update()
    
    # Connect pick event for peak markers
    canvas.mpl_connect('pick_event', on_pick)

    # Interactive ROI lines
    def update_roi_lines(*args):
        if top._vline1:
            try:
                top._vline1.set_xdata([int(roi_start_var.get())])
                top._vline2.set_xdata([int(roi_end_var.get())])
                canvas.draw_idle()
            except: pass
            
    roi_start_var.trace_add("write", update_roi_lines)
    roi_end_var.trace_add("write", update_roi_lines)

    def on_detector_change(event):
        s_idx = lb1.curselection()
        if not s_idx: return
        
        mode, det_name, _ = items[s_idx[0]]
        if mode != 'sdd': return
        
        try:
            # Load from middle energy folder for representation
            mid_idx = len(folder_data) // 2
            mid_folder = folder_data[mid_idx]['path']
            bin_path = os.path.join(mid_folder, det_name)
            
            if os.path.exists(bin_path):
                # Use current diagnostic settings to read preview
                dtype = ('>' if be_var.get() else '<') + dtype_var.get()
                off = int(off_var.get())
                data = np.fromfile(bin_path, dtype=dtype, offset=off)
                top._last_data = data # Store for integration preview
                
                n_total = len(data)
                nx_val = int(nx_var.get())
                ny_val = int(ny_var.get())
                target = nx_val * ny_val
                
                # Detect 2D vs 4D (Auto vs Force)
                manual_mode = manual_mode_var.get()
                if manual_mode == "Force 4D": 
                    is_4d = True
                elif manual_mode == "Force 2D": 
                    is_4d = False
                else:
                    # Auto logic: Does file size match NX*NY or NX*NY*256?
                    is_4d = abs(n_total - target*256) < abs(n_total - target)
                
                n_specs = n_total // 256 if is_4d else n_total
                
                status_text = f"File: {det_name}\n"
                status_text += f"Total File Values: {n_total}\n"
                status_text += f"MCC Data Points: {len(folder_data[0].get('csv_data', [])) if folder_data[0].get('csv_data') else '289'}\n"
                status_text += f"Mode: {'4D (Spectral)' if is_4d else '2D (Integrated)'}\n"
                if is_4d: status_text += f"Total Spectra: {n_specs}\n"
                status_text += f"Target Map: {nx_val}x{ny_val} ({target} pts)\n"
                
                # Check for byte-swapped garbage
                if n_total > 0:
                    max_val = np.max(np.abs(data))
                    if max_val > 1e12:
                        status_text += "!!! Probable Endian Mismatch !!!\n"
                        info_label.config(fg="orange")
                    elif max_val == 0:
                        status_text += "!!! All Zeros !!!\n"
                        info_label.config(fg="orange")
                
                if n_specs < target / 2:
                    status_text += "--- Reference Mode (Averaging) ---"
                    info_label.config(fg="blue")
                elif n_specs < target:
                    status_text += "!!! Data truncated (Aborted?) !!!"
                    info_label.config(fg="red")
                elif n_specs > target:
                    status_text += "(Has extra data points/overhead)"
                    info_label.config(fg="black")
                else:
                    status_text += "(Perfect size match)"
                    info_label.config(fg="green")
                info_label.config(text=status_text)

                if n_specs > 0:
                    ax.clear()
                    # Clear peak markers on detector change
                    top._peak_markers = [] 
                    if is_4d:
                        avg_xrf = np.mean(data[:n_specs*256].reshape((n_specs, 256)), axis=0)
                        ax.plot(avg_xrf, 'b-')
                        ax.set_title(f"4D Spectral: {det_name}")
                        ax.set_xlabel("Channels")
                        ax.set_ylabel("Intensity")
                        ax.grid(True)
                        # Re-add ROI lines
                        top._vline1 = ax.axvline(x=int(roi_start_var.get()), color='r', linestyle='--')
                        top._vline2 = ax.axvline(x=int(roi_end_var.get()), color='r', linestyle='--')
                    else:
                        # 2D data: Show Map
                        img_2d = data[:target].reshape((ny_val, nx_val))
                        extent = None
                        if x_coords is not None and y_coords is not None:
                            if len(x_coords) == nx_val and len(y_coords) == ny_val:
                                extent = [x_coords[0], x_coords[-1], y_coords[0], y_coords[-1]]
                        
                        try:
                            vmin, vmax = np.nanpercentile(img_2d, [2, 98])
                            if vmin == vmax: vmin, vmax = None, None
                        except:
                            vmin, vmax = None, None
                            
                        ax.imshow(img_2d, origin='lower', aspect='equal', cmap='viridis', extent=extent, vmin=vmin, vmax=vmax)
                        ax.set_title(f"2D Map Preview: {det_name}")
                        ax.set_xlabel(x_label if extent else "X (pixels)")
                        ax.set_ylabel(y_label if extent else "Y (pixels)")
                        top._vline1 = None
                        top._vline2 = None
                    
                    canvas.draw_idle()
        except Exception as e:
            log(f"Error updating Diagnostic preview: {e}")

    def on_csv_change(event):
        s_idx = lb1.curselection()
        if not s_idx: return
        mode, det_name, _ = items[s_idx[0]]
        if mode != 'csv': return
        
        try:
            mid_idx = len(folder_data) // 2
            mid_folder = folder_data[mid_idx]['path']
            csv_file = next((f for f in os.listdir(mid_folder) if f.startswith('mcc') and f.endswith('.csv')), None)
            if csv_file:
                # Preview CSV size
                df = pd.read_csv(os.path.join(mid_folder, csv_file), comment='#', header=None)
                n_rows = len(df)
                nx_val = int(nx_var.get())
                ny_val = int(ny_var.get())
                target = nx_val * ny_val
                
                status_text = f"CSV: {csv_file}\n"
                status_text += f"Column: {det_name}\n"
                status_text += f"Total Rows: {n_rows}\n"
                status_text += f"Expected Pixels: {target} ({nx_val}x{ny_val})\n"
                
                if n_rows < target / 2:
                    status_text += "--- Reference Mode (Averaging) ---"
                    info_label.config(fg="blue")
                elif n_rows < target:
                    status_text += "!!! Data truncated (Aborted?) !!!"
                    info_label.config(fg="red")
                else:
                    status_text += "(Map coverage OK)"
                    info_label.config(fg="green")
                info_label.config(text=status_text)
                
                # Plot something for reference? Maybe just clear?
                ax.clear()
                ax.plot(np.zeros(256)) # Placeholder or line preview
                ax.set_title(f"MCC Channel Preview - {det_name}")
                canvas.draw_idle()
        except Exception as e:
            info_label.config(text=f"Error reading CSV: {e}", fg="red")

    def on_lb_select(event):
        try:
            sel = lb1.curselection()
            if not sel: return
            item_type = items[sel[0]][0]
            if item_type == 'sdd': on_detector_change(None)
            else: on_csv_change(None)
        except: pass

    lb1.bind("<<ListboxSelect>>", on_lb_select)
    
    # Initialize with first detector if present
    if sdds:
        lb1.selection_clear(0, END)
        lb1.select_set(0)
        top.after(200, lambda: on_detector_change(None))

    top.wait_window()
    return result[0] if result else None
