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

def read_nexus(filename, channel="None", region="Region 1", one_image=None, map=False, header_only=False, silent=False):
    """
    Reads data from a NeXus (HDF5) file and maps it to the aXis2000 's' dictionary schema:
    s = {'t': '3d', 'd': stack_data, 'x': x_coords, 'y': y_coords, 'z': z_coords, ...}
    """
    if not silent: print(f"DEBUG: read_nexus called for {filename}")

    if not filename or not os.path.exists(filename):
        if not silent: print(f"Error: NeXus file not found: {filename}")
        return 0

    try:
        with h5py.File(filename, 'r') as f:
            
            # --- Header Only Mode (For Dialog Population) ---
            if header_only:
                info = {'Type': 'NeXus Data', 'Channels': [], 'Regions': ['Region 1'], 'Images': []}
                tree_str = []
                
                def visit_func(name, node):
                    indent = "  " * name.count('/')
                    if isinstance(node, h5py.Dataset):
                        tree_str.append(f"{indent}- {os.path.basename(name)} (Dataset: {node.shape}, {node.dtype})")
                        # Guess channels based on 2D or 3D datasets
                        if len(node.shape) in [2, 3] and node.size > 100:
                            dataset_name = os.path.basename(name)
                            if dataset_name.lower() == "data":
                                # Extract parent folder name as the channel
                                parent_name = name.split('/')[-2] if '/' in name else name
                                info['Channels'].insert(0, parent_name) # Prioritize datasets named 'data'
                            elif "image" not in dataset_name.lower():
                                info['Channels'].append(dataset_name)
                                
                    elif isinstance(node, h5py.Group):
                        tree_str.append(f"{indent}+ {os.path.basename(name)} (Group)")
                
                f.visititems(visit_func)
                info['Tree'] = "\n".join(tree_str)
                
                # Deduplicate channels and provide fallback
                ch_list = list(dict.fromkeys(info['Channels']))
                # Prioritize CHAN_17 as default channel if present
                chan17_matches = [c for c in ch_list if 'chan_17' in c.lower() or 'chan17' in c.lower()]
                if not chan17_matches:
                    chan17_matches = [c for c in ch_list if '17' in c]
                if chan17_matches:
                    match = chan17_matches[0]
                    ch_list.remove(match)
                    ch_list.insert(0, match)

                info['Channels'] = ch_list
                if not info['Channels']:
                    info['Channels'] = ['Unknown Data']
                    
                # Try to find Energy/Z axis to populate image dropdown
                best_energies = []
                
                def find_best_energy(name, node):
                    nonlocal best_energies
                    if isinstance(node, h5py.Dataset) and os.path.basename(name).lower() == 'energy':
                        raw_e = node[()]
                        if len(raw_e.shape) > 0:
                            unique_e = np.unique(raw_e)
                            if len(unique_e) > len(best_energies):
                                best_energies = unique_e
                                
                f.visititems(find_best_energy)
                
                if len(best_energies) > 0:
                    z_shape = len(best_energies)
                    info['Images'] = [f"{i+1}: {e:.2f} eV" for i, e in enumerate(best_energies)]

                if not info['Images']:
                     # Fallback to checking the first channel's first dimension
                     ch_name = info['Channels'][0] if info['Channels'] else None
                     if ch_name:
                         # Brute force find the dataset
                         ds = None
                         def find_ds(name, node):
                             nonlocal ds
                             if isinstance(node, h5py.Dataset) and os.path.basename(name) == ch_name:
                                 ds = node
                         f.visititems(find_ds)
                         if ds is not None and len(ds.shape) == 3:
                             z_shape = ds.shape[0]
                             info['Images'] = [f"{i+1}: Image {i+1}" for i in range(z_shape)]
                             
                return info

            # --- Data Extraction Mode ---
            
            # 1. Locate the requested dataset/channel
            target_ds = None
            def find_target(name, node):
                nonlocal target_ds
                if isinstance(node, h5py.Dataset):
                    # For NeXus, the channel name is often a parent Group (e.g. `DNM_SIS3820_CHAN_17/data`)
                    # We match if the channel name is ANY part of the path, prioritizing datasets named 'data' or the channel itself
                    path_parts = name.split('/')
                    if channel in path_parts:
                        if os.path.basename(name) == channel or os.path.basename(name) == 'data':
                            target_ds = node
                            return True # Stop visit
                            
            f.visititems(find_target)
            
            # Fallback if channel name wasn't exact
            if target_ds is None:
                 def find_any_data(name, node):
                     nonlocal target_ds
                     if isinstance(node, h5py.Dataset) and len(node.shape) in [2, 3] and node.size > 100 and target_ds is None:
                         target_ds = node
                 f.visititems(find_any_data)
                 
            if target_ds is None:
                if not silent: print(f"Error: Could not locate data array for channel {channel}")
                return 0

            data = target_ds[()] # Load into memory
            
            # 1.5 Extract Axes Early to guide reshaping
            nx, ny, nz = 0, 0, 0
            x_coords, y_coords, z_coords = None, None, None
            x_unit, y_unit, z_unit = "pixels", "pixels", "index"

            # Try common STXM NeXus paths for axes X and Y first
            x_paths = ['/entry1/instrument/sample/x', '/entry0/instrument/sample_x/data', '/entry0/control/sample_x']
            y_paths = ['/entry1/instrument/sample/y', '/entry0/instrument/sample_y/data', '/entry0/control/sample_y']
            
            for xp in x_paths:
                if xp in f:
                    raw_x = f[xp][()]
                    if isinstance(raw_x, np.ndarray) and len(raw_x.shape) >= 1 and len(raw_x) > 1:
                         x_coords = np.unique(raw_x)
                         if len(x_coords) > 1:
                             nx = len(x_coords)
                             x_unit = 'mm'
                             break
                    
            for yp in y_paths:
                if yp in f:
                    raw_y = f[yp][()]
                    if isinstance(raw_y, np.ndarray) and len(raw_y.shape) >= 1 and len(raw_y) > 1:
                         y_coords = np.unique(raw_y)
                         if len(y_coords) > 1:
                             ny = len(y_coords)
                             y_unit = 'mm'
                             break

            # Now extract Z (Energy) knowing X and Y
            local_energy_path = f"{target_ds.parent.name}/energy"
            z_paths = [local_energy_path, '/entry1/instrument/monochromator/energy', '/entry/instrument/monochromator/energy', '/entry/data/energy', '/entry0/instrument/monochromator/energy']
            for probe in z_paths:
                if probe in f:
                    raw_z = f[probe][()]
                    if len(data.shape) == 3 and len(raw_z) == data.shape[0]:
                         z_coords = raw_z
                         nz = len(z_coords)
                         z_unit = 'eV'
                         break
                    elif len(data.shape) == 1:
                         unique_z = np.unique(raw_z)
                         # Explicitly reject arrays that match the XY pixel area (e.g. 10000 elements for 100x100)
                         # unless there is literally only 1 image.
                         if nx > 0 and ny > 0 and len(raw_z) == (nx * ny):
                             continue
                             
                         if len(unique_z) > 1 and len(unique_z) < len(raw_z):
                             z_coords = unique_z
                             nz = len(z_coords)
                             z_unit = 'eV'
                             break
                         elif len(unique_z) == len(raw_z):
                             z_coords = raw_z
                             nz = len(z_coords)
                             z_unit = 'eV'
                             break
                         elif len(unique_z) == 1:
                             z_coords = unique_z
                             nz = 1
                             z_unit = 'eV'
                             break
                    elif len(data.shape) == 2:
                         z_coords = raw_z
                         nz = len(z_coords)
                         z_unit = 'eV'
                         break



            # Nexus arrays are typically (Z, Y, X)
            if len(data.shape) == 3:
                _nz, _ny, _nx = data.shape
                # Fallback assignment if axes metadata was missing
                if nx == 0: nx = _nx
                if ny == 0: ny = _ny
                if nz == 0: nz = _nz
            elif len(data.shape) == 2:
                _ny, _nx = data.shape
                nz = 1
                if nx == 0: nx = _nx
                if ny == 0: ny = _ny
                data = data.reshape(1, ny, nx)
            elif len(data.shape) == 1:
                # 1D flattened array (e.g. 10000). Needs to be reshaped using axes lengths.
                if nx > 0 and ny > 0:
                    if nz == 0:
                        nz = max(1, len(data) // (nx * ny))
                    try:
                        data = data.reshape((nz, ny, nx))
                    except ValueError:
                        if not silent: print(f"Error: 1D data length {len(data)} does not match grid {nz}x{ny}x{nx}")
                        return 0
                else:
                    if not silent: print(f"Error: 1D data shape {data.shape} found but lacking X/Y axes metadata to reshape.")
                    return 0
            else:
                if not silent: print(f"Error: Unsupported data shape {data.shape}")
                return 0

            # Fill missing coordinates with arange if metadata failed
            if x_coords is None: x_coords = np.arange(nx)
            if y_coords is None: y_coords = np.arange(ny)
            if z_coords is None: z_coords = np.arange(nz)
            


            # 2.5 Extract extended metadata (dwell, polarization, time)
            dwell = 0.0
            polarization = 0.0
            start_time = ""
            end_time = ""
            
            # Common paths for NeXus metadata from STXM (CLS, ALS, Bessy)
            try:
                # Dwell (count_time) often lives next to data
                count_path_1 = f"{target_ds.parent.name}/count_time"
                count_path_2 = f"{target_ds.parent.parent.name}/monitor/count_time" # Sometimes in monitor
                
                if count_path_1 in f:
                    dwell = np.atleast_1d(f[count_path_1][()])[0] * 1000.0 # Convert s to ms typically
                elif count_path_2 in f:
                    dwell = np.atleast_1d(f[count_path_2][()])[0] * 1000.0

                # Top level metadata
                if '/entry1/start_time' in f:
                    start_time = str(f['/entry1/start_time'][()])
                if '/entry1/end_time' in f:
                    end_time = str(f['/entry1/end_time'][()])
                
                # Polarization
                for pol_path in ['/entry1/instrument/insertion_device/polarization', '/entry/instrument/insertion_device/polarization/value']:
                    if pol_path in f:
                        polarization = float(np.atleast_1d(f[pol_path][()])[0])
                        break
            except Exception as meta_ex:
                if not silent: print(f"Warning: Failed extracting extended metadata: {meta_ex}")

            # 3. Format into aXis2000 `s` dictionary structure
            # Note: The data shape expected by the GUI plots is typically (nx, ny, nz) 
            # while HDF5 provides (nz, ny, nx). We transpose to match `read_sdf` output:
            
            stack_data = np.transpose(data, axes=(2, 1, 0)) # (nx, ny, nz)

            xl_label = f"X ({x_unit})"
            yl_label = f"Y ({y_unit})"
            zl_label = f"Z ({z_unit})"

            if one_image is not None and nz > 1:
                # Load Single Image from Stack (2D)
                img_idx = min(max(0, one_image), nz - 1)
                img_data = stack_data[:, :, img_idx]
                
                s = {
                    't': '2d',
                    'd': img_data,
                    'x': x_coords,
                    'y': y_coords,
                    'e': z_coords, # Important for older compat
                    'xl': xl_label,
                    'yl': yl_label,
                    'dl': f"{os.path.basename(filename)} Img {img_idx+1}",
                    'channel': channel,
                    'dwell': dwell,
                    'polarization': polarization,
                    'start_time': start_time,
                    'end_time': end_time
                }
                return s
            else:
                # Load Complete Stack (3D)
                s = {
                    't': '3d',
                    'd': stack_data,
                    'x': x_coords,
                    'y': y_coords,
                    'z': z_coords,
                    'e': z_coords, # Many aXis2000 functions read 'e' instead of 'z' for energy
                    'xl': xl_label,
                    'yl': yl_label,
                    'zl': zl_label,
                    'dl': os.path.basename(filename),
                    'channel': channel,
                    'dwell': dwell,
                    'polarization': polarization,
                    'start_time': start_time,
                    'end_time': end_time
                }
                return s

    except Exception as e:
        if not silent: print(f"Error parsing NeXus HDF5 file: {e}")
        return 0

    return 0

if __name__ == "__main__":
    pass
