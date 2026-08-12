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

import h5py
import numpy as np
import os
from PIL import Image
from tkinter import filedialog

def peem_load(filename=None, silent=False):
    """
    Loads a PEEM stack from an HDF5 header and a folder of TIFF images.
    """
    if filename is None:
        filename = filedialog.askopenfilename(
            title="Select PEEM Header (HDF5)",
            filetypes=[("HDF5 files", "*.hdf5 *.h5"), ("All files", "*.*")]
        )
        
    if not filename or not os.path.exists(filename):
        if not silent: print("Load cancelled or file not found.")
        return 0

    if not silent: print(f"Reading PEEM header: {filename}")
    
    try:
        with h5py.File(filename, 'r') as f:
            # 1. Search for energies, times, and filenames in HDF5
            fov = None # New variable for scaling
            z_axis_data = None
            z_label = "Index"
            tiff_filenames = None
            
            def find_peem_metadata(name, node):
                nonlocal z_axis_data, z_label, tiff_filenames, fov
                if isinstance(node, h5py.Dataset):
                    base = os.path.basename(name).lower()
                    
                    # 1. Detect Z-axis (Energy or Time)
                    # Prioritize 'ENERGY' or 'TIME' in standard data groups
                    if ('entry1/data' in name) or ('entry1/collection' in name):
                        if ('energy' in base) and z_axis_data is None:
                            z_axis_data = node[()]
                            z_label = "Energy (eV)"
                        elif ('time' in base or base == 't') and z_axis_data is None:
                            z_axis_data = node[()]
                            z_label = "Time (s)"
                    
                    # 2. Detect TIFF list
                    # CLS specific path check
                    is_cls_path = "retiga_r6/file_path/data" in name.lower()
                    
                    # Generic search: check if parent or node name indicates filenames
                    parent_name = os.path.dirname(name).lower()
                    is_potential_list = (('file' in base or 'name' in base) or ('file' in parent_name or 'name' in parent_name))
                    
                    if (is_cls_path or is_potential_list) and tiff_filenames is None:
                        try:
                            data = node[()]
                            # Ensure it's a 1D array of strings or bytes
                            if hasattr(data, 'shape') and len(data.shape) == 1 and data.size > 0:
                                # Peek at first element to see if it's string-like
                                first_val = data[0]
                                if isinstance(first_val, (bytes, str)):
                                    if isinstance(first_val, bytes):
                                        tiff_filenames = [d.decode('utf-8') for d in data]
                                    else:
                                        tiff_filenames = list(data)
                                    if not silent: print(f"Found TIFF list at: {name} ({len(tiff_filenames)} items)")
                        except Exception as e:
                            pass
                    
                    # 3. Detect FOV (Scaling)
                    if ('field_of_view' in name.lower() or 'fov' in name.lower()) and fov is None:
                        try:
                            val = node[()]
                            if isinstance(val, (np.ndarray, list)) and len(val) > 0:
                                fov = float(val[0])
                            else:
                                fov = float(val)
                            if not silent: print(f"Found FOV: {fov} um at {name}")
                        except:
                            pass

            f.visititems(find_peem_metadata)
            
            if z_axis_data is None:
                if not silent: print("Warning: No Energy or Time metadata found in HDF5.")
            
            if tiff_filenames is None:
                if not silent: print("Error: No TIFF filename list found in HDF5.")
                return 0
                
            # 2. Locate the TIFF folder
            # User example: HDF5=P260309008.hdf5, Folder=P20260309
            # General rule: Folder is likely in the same directory as HDF5, or nearby.
            # 2. Locate the TIFF folder or base path
            base_dir = os.path.dirname(filename)
            hdf5_name = os.path.basename(filename)
            short_name = os.path.splitext(hdf5_name)[0]
            
            # Check if strings in tiff_filenames already point to valid files relative to base_dir
            first_t_path = os.path.join(base_dir, tiff_filenames[0])
            if os.path.exists(first_t_path) or os.path.exists(first_t_path + ".tiff") or os.path.exists(first_t_path + ".tif"):
                tiff_dir = base_dir
            else:
                # Try discovery if simple relative path doesn't work
                short_date = short_name[:7] if len(short_name) >= 7 else short_name
                full_date = "P20" + short_name[1:7] if (short_name.startswith('P') and len(short_name) >= 7) else short_name
                
                folder_candidates = [short_name, full_date, short_date, "images", "tiffs"]
                tiff_dir = None
                for cand in folder_candidates:
                    path = os.path.join(base_dir, cand)
                    if os.path.isdir(path):
                        tiff_dir = path
                        break
                
                if not tiff_dir:
                    tiff_dir = filedialog.askdirectory(title=f"Select TIFF folder for {short_name}", initialdir=base_dir)
                    
            if not tiff_dir or not os.path.isdir(tiff_dir):
                if not silent: print(f"Error: Could not locate TIFF folder for {filename}")
                return 0

            # 3. Load the TIFFs
            if not silent: print(f"Loading {len(tiff_filenames)} images from {tiff_dir}...")
            
            stack_data = []
            final_z = []
            resolved_image_dir = tiff_dir # Fallback for save path
            
            for i, tname in enumerate(tiff_filenames):
                tpath = os.path.join(tiff_dir, tname)
                # Handle potential extension mismatch or missing extension in HDF5 list
                if not os.path.exists(tpath):
                    # Try common extensions
                    for ext in ['.tiff', '.tif', '.TIFF', '.TIF']:
                        if os.path.exists(tpath + ext):
                            tpath += ext
                            break
                        # Or if tname already had an extension but file has a different one
                        root, _ = os.path.splitext(tpath)
                        if os.path.exists(root + ext):
                            tpath = root + ext
                            break

                if os.path.exists(tpath):
                    # For saving processed stacks, we want the folder containing images
                    if tiff_dir and i == 0:
                        resolved_image_dir = os.path.dirname(os.path.abspath(tpath))

                    with Image.open(tpath) as img:
                        # Convert to grayscale array
                        data = np.array(img).astype(np.float32)
                        # Transpose to match (nx, ny) convention and flip vertically
                        stack_data.append(np.flip(data.T, axis=1))
                        if z_axis_data is not None and i < len(z_axis_data):
                            final_z.append(z_axis_data[i])
                        else:
                            final_z.append(float(i))
                else:
                    if not silent: print(f"Warning: Could not find TIFF: {tpath}")

            if not stack_data:
                if not silent: print("Error: No images were loaded.")
                return 0

            # 4. Construct the 3D structure (nx, ny, nz)
            # stack_data is a list of (nx, ny) arrays
            full_stack = np.stack(stack_data, axis=2) # (nx, ny, nz)
            nx, ny, nz = full_stack.shape
            
            # 5. Handle Scaling
            x_label = 'X (pixels)'
            y_label = 'Y (pixels)'
            if fov is not None:
                pixel_size = fov / nx
                x_axis = np.arange(nx) * pixel_size
                y_axis = np.arange(ny) * pixel_size
                x_label = 'X (um)'
                y_label = 'Y (um)'
            else:
                x_axis = np.arange(nx)
                y_axis = np.arange(ny)

            z_axis = np.array(final_z)

            s = {
                't': '3d',
                'd': full_stack,
                'x': x_axis,
                'y': y_axis,
                'z': z_axis,
                'e': z_axis, # Fallback/Compatibility
                'xl': x_label,
                'yl': y_label,
                'zl': 'Energy (eV)',
                'dl': short_name,
                'path': filename,
                'image_dir': resolved_image_dir
            }
            
            if not silent: print(f"Successfully loaded PEEM stack: {nx}x{ny}x{nz}")
            return s

    except Exception as e:
        if not silent: print(f"Error loading PEEM stack: {e}")
        import traceback
        if not silent: traceback.print_exc()
        return 0

if __name__ == "__main__":
    # Test (requires interactivity)
    print("PEEM Load Module")
    # s = peem_load()
