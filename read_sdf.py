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
import os
import re
import glob

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from sdf_com import SDF_STATE
except ImportError:
    AXIS_STATE = {}
    SDF_STATE = {}

def tokenize(text):
    """
    Splits text into tokens for SDF parsing.
    Tokens: strings, numbers, =, {, }, (, ), comma
    """
    # Remove comments
    lines = text.splitlines()
    clean_lines = []
    for line in lines:
        line = line.strip()
        if not line or line.startswith(';') or line.startswith('#'):
            continue
        clean_lines.append(line)
    
    full_text = ' '.join(clean_lines)
    
    # Regex to split but keep delimiters
    tokens = re.findall(r'\{|\}|\(|\)|=|;|,|"[^"]*"|\'[^\']*\'|[^\{\}\(\)=,;\s]+', full_text)
    return tokens

def parse_value(token):
    """Converts a token to int, float, or string."""
    if token.startswith('"') and token.endswith('"'): return token[1:-1]
    if token.startswith("'") and token.endswith("'"): return token[1:-1]
    
    try:
        return int(token)
    except ValueError:
        try:
            return float(token)
        except ValueError:
            return token

def is_key(tokens, index):
    """Checks if the token at index is likely a key (followed by =)."""
    if index + 1 < len(tokens) and tokens[index+1] == '=':
        return True
    return False

def parse_sdf(filename):
    """
    Robust SDF parser using tokenization.
    Handles space-separated lists.
    """
    print(f"DEBUG: Parsing SDF header: {filename}")
    if not os.path.exists(filename):
        print(f"Error: SDF header file not found: {filename}")
        return {}

    try:
        with open(filename, 'r') as f:
            content = f.read()
            
        tokens = tokenize(content)
        
        data = {}
        stack = [data]
        i = 0
        n = len(tokens)
        
        while i < n:
            token = tokens[i]
            
            if token == '}' or token == ')':
                if len(stack) > 1:
                    stack.pop()
                i += 1
                continue
            
            current_container = stack[-1]
            if isinstance(current_container, list):
                if token == ',':
                    i += 1
                    continue
                
                if token == '{' or token == '(':
                    is_dict = False
                    if i + 2 < n and tokens[i+2] == '=':
                        is_dict = True
                    
                    new_container = {} if is_dict else []
                    current_container.append(new_container)
                    stack.append(new_container)
                    i += 1
                    continue
                
                val = parse_value(token)
                current_container.append(val)
                i += 1
                continue

            key = token
            
            if not is_key(tokens, i):
                i += 1
                continue

            i += 1 # Skip key
            i += 1 # Skip '='
            if i >= n: break
            
            val_token = tokens[i]
            
            if val_token == '{' or val_token == '(':
                is_dict = False
                if i + 2 < n and tokens[i+2] == '=':
                    is_dict = True
                elif i + 1 < n and (tokens[i+1] == '{' or tokens[i+1] == '('):
                     is_dict = False
                
                if key == 'Channel_labels' or key == 'Channels':
                    is_dict = False

                new_container = {} if is_dict else []
                
                if key in current_container:
                    if isinstance(current_container[key], list) and not isinstance(current_container[key][0], (int, float, str)):
                         current_container[key].append(new_container)
                    else:
                         current_container[key] = [current_container[key], new_container]
                else:
                    current_container[key] = new_container
                    
                stack.append(new_container)
                i += 1
            else:
                values = []
                while i < n:
                    curr = tokens[i]
                    if curr in ['}', ')']: break
                    if curr == ',': 
                        i += 1
                        continue
                    if is_key(tokens, i): break
                    
                    values.append(parse_value(curr))
                    i += 1
                
                final_val = values[0] if len(values) == 1 else values
                
                if key in current_container:
                    if isinstance(current_container[key], list):
                        current_container[key].append(final_val)
                    else:
                        current_container[key] = [current_container[key], final_val]
                else:
                    current_container[key] = final_val

    except Exception as e:
        print(f"Error parsing SDF file: {e}")
        return {}

    # Post-processing
    if 'Channels' in data and 'Channel_labels' not in data:
        data['Channel_labels'] = data['Channels']

    if 'Channel_labels' in data:
        cl = data['Channel_labels']
        if isinstance(cl, dict):
            if 'Name' in cl:
                names = cl['Name']
                if not isinstance(names, list): names = [names]
                data['Channel_labels'] = [{'Name': n} for n in names]
            else:
                data['Channel_labels'] = [cl]
        elif isinstance(cl, list):
            valid_channels = []
            for item in cl:
                if isinstance(item, dict) and 'Name' in item:
                    name = item['Name']
                    if isinstance(name, list): name = name[0]
                    valid_channels.append({'Name': name})
            
            if valid_channels:
                data['Channel_labels'] = valid_channels

    # Promote StackAxis and Type if nested
    if 'ScanDefinition' in data:
         sd = data['ScanDefinition']
         if isinstance(sd, list): sd = sd[0]
         
         if 'StackAxis' in sd and 'StackAxis' not in data:
             data['StackAxis'] = sd['StackAxis']
             
         if 'Type' in sd and 'Type' not in data:
             data['Type'] = sd['Type']

    return data

def read_sdf(filename, channel=1, region=1, one_image=None, all_regions=False, map=False, header_only=False, silent=False, group=None):
    """
    Reads data from a Self-Defining Format (SDF) file.
    """
    if not silent: print(f"DEBUG: read_sdf called with one_image={one_image}")

    if not filename: return 0
    
    if not filename.endswith('.hdr'):
        filename += '.hdr'

    sdf_header = parse_sdf(filename)
    
    if header_only:
        return sdf_header

    # --- Determine Data Filename ---
    header_dir = os.path.dirname(filename)
    base_name = os.path.splitext(os.path.basename(filename))[0]
    
    # Try to find the correct file for the requested image
    target_file = None
    
    # Strategy 1: Monolithic .dat file
    dat_file = os.path.join(header_dir, f"{base_name}.dat")
    if os.path.exists(dat_file):
        target_file = dat_file
        if not silent: print(f"DEBUG: Found monolithic data file: {dat_file}")
    
    # Strategy 2: Individual .xim files with _aXXX.xim suffix
    if not target_file and one_image:
        img_idx = one_image - 1
        xim_file = os.path.join(header_dir, f"{base_name}_a{img_idx:03d}.xim")
        if os.path.exists(xim_file):
            target_file = xim_file
            if not silent: print(f"DEBUG: Found individual image file: {xim_file}")

    # Only fail here if we are looking for a specific image AND didn't find it.
    # If we are loading a stack (one_image is None), we might find individual files later.
    if not target_file and one_image:
        if not silent: print(f"Error: Could not locate data file for image {one_image}")
        return 0
        
    scan_type = sdf_header.get('Type', 'Unknown')
    
    try:
        nx = 0
        ny = 0
        nz = 0
        x_coords = None
        y_coords = None
        z_coords = None
        x_unit = ""
        y_unit = ""
        z_unit = ""
        
        # --- Parse Dimensions ---
        if 'ScanDefinition' in sdf_header:
            sd = sdf_header['ScanDefinition']
            if isinstance(sd, list): sd = sd[0]
            
            if 'Regions' in sd:
                regions = sd['Regions']
                region_def = None
                if isinstance(regions, list): 
                    for item in regions:
                        if isinstance(item, dict):
                            region_def = item
                            break
                elif isinstance(regions, dict): 
                    region_def = regions
                
                if region_def:
                    if 'PAxis' in region_def and isinstance(region_def['PAxis'], dict):
                        p_axis = region_def['PAxis']
                        pts = p_axis.get('Points', [])
                        if isinstance(pts, list) and len(pts) > 0:
                            nx = int(pts[0])
                            x_coords = np.array(pts[1:], dtype=np.float32)
                            x_unit = p_axis.get('Unit', [''])[0]
                    elif 'X' in region_def and isinstance(region_def['X'], dict): 
                        x_def = region_def['X']
                        pts = x_def.get('Points')
                        
                        # Handle list with count
                        if isinstance(pts, list):
                            if len(pts) > 1 and isinstance(pts[0], int) and isinstance(pts[1], (int, float)):
                                nx = pts[0]
                                x_coords = np.array(pts[1:], dtype=np.float32)
                            else:
                                nx = int(pts[0]) if len(pts) > 0 else 0
                        elif isinstance(pts, (int, float)):
                            nx = int(pts)
                        
                        if x_coords is None and nx > 0:
                             # Fallback if no coords but count exists
                             pass

                    if 'QAxis' in region_def and isinstance(region_def['QAxis'], dict):
                        q_axis = region_def['QAxis']
                        pts = q_axis.get('Points', [])
                        if isinstance(pts, list) and len(pts) > 0:
                            ny = int(pts[0])
                            y_coords = np.array(pts[1:], dtype=np.float32)
                            y_unit = q_axis.get('Unit', [''])[0]
                    elif 'Y' in region_def and isinstance(region_def['Y'], dict): 
                        y_def = region_def['Y']
                        pts = y_def.get('Points')
                        
                        if isinstance(pts, list):
                            if len(pts) > 1 and isinstance(pts[0], int) and isinstance(pts[1], (int, float)):
                                ny = pts[0]
                                y_coords = np.array(pts[1:], dtype=np.float32)
                            else:
                                ny = int(pts[0]) if len(pts) > 0 else 0
                        elif isinstance(pts, (int, float)):
                            ny = int(pts)
            
            # Fallback to direct X/Y in ScanDefinition
            if nx == 0 and 'X' in sd and isinstance(sd['X'], dict): nx = int(sd['X'].get('Points', 0))
            if ny == 0 and 'Y' in sd and isinstance(sd['Y'], dict): ny = int(sd['Y'].get('Points', 0))
        
        # Fallback to top-level
        if nx == 0 and 'X' in sdf_header and isinstance(sdf_header['X'], dict): 
            x_def = sdf_header['X']
            pts = x_def.get('Points')
            if isinstance(pts, list):
                if len(pts) > 1 and isinstance(pts[0], int) and isinstance(pts[1], (int, float)):
                    nx = pts[0]
                    x_coords = np.array(pts[1:], dtype=np.float32)
                else:
                    nx = int(pts[0]) if len(pts) > 0 else 0
            elif isinstance(pts, (int, float)):
                nx = int(pts)

        if ny == 0 and 'Y' in sdf_header and isinstance(sdf_header['Y'], dict): 
            y_def = sdf_header['Y']
            pts = y_def.get('Points')
            if isinstance(pts, list):
                if len(pts) > 1 and isinstance(pts[0], int) and isinstance(pts[1], (int, float)):
                    ny = pts[0]
                    y_coords = np.array(pts[1:], dtype=np.float32)
                else:
                    ny = int(pts[0]) if len(pts) > 0 else 0
            elif isinstance(pts, (int, float)):
                ny = int(pts)
        
        if 'StackAxis' in sdf_header:
            sa = sdf_header['StackAxis']
            if isinstance(sa, dict) and 'Points' in sa:
                points = sa['Points']
                if isinstance(points, list): 
                    # Handle count at start
                    if len(points) > 1 and isinstance(points[0], int) and isinstance(points[1], (int, float)):
                        points = points[1:]
                    
                    nz = len(points)
                    z_coords = np.array(points, dtype=np.float32)
                    z_unit = sa.get('Unit', [''])[0]
                else: nz = 1

        scan_type = sdf_header.get('Type', 'Unknown')
        if isinstance(scan_type, list):
            scan_type = " ".join([str(t) for t in scan_type])
        scan_type = str(scan_type).strip()
        
        # --- Handle Line Scans (Line vs Energy) ---
        scan_type_clean = scan_type.lower()
        is_linescan = 'line' in scan_type_clean and 'scan' in scan_type_clean
        
        if is_linescan:
            # Case 1: Multiple energies stored in stack axis (nz > 1)
            if nz > 1:
                # Determine spatial dimension (use nx if > 1, else ny)
                n_spatial = nx if nx > 1 else ny
                if n_spatial == 0: n_spatial = 1 # Safety
                line_data = np.zeros((n_spatial, nz), dtype=np.float32)
                
                for i in range(nz):
                    img_idx = i
                    target_file = None
                    xim_file = os.path.join(header_dir, f"{base_name}_a{img_idx:03d}.xim")
                    if os.path.exists(xim_file): target_file = xim_file
                    if not target_file:
                        xim_file_num = os.path.join(header_dir, f"{base_name}_{img_idx:03d}.xim")
                        if os.path.exists(xim_file_num): target_file = xim_file_num

                    if target_file:
                        try:
                            with open(target_file, 'r') as f:
                                content = f.read()
                                data_values = [float(x) for x in content.split() if x.replace('.','',1).isdigit() or 'e' in x]
                                data = np.array(data_values, dtype=np.float32)
                            if len(data) >= n_spatial:
                                line_data[:, i] = data[:n_spatial]
                        except:
                            pass
                
                s = {
                    't': '2d',
                    'd': line_data,
                    'x': x_coords if x_coords is not None else np.arange(nx),
                    'y': z_coords if z_coords is not None else np.arange(nz),
                    'xl': f"Position ({x_unit})" if x_unit else "Position",
                    'yl': f"Energy ({z_unit})" if z_unit else "Energy",
                    'dl': f"{os.path.basename(filename)} Line Scan"
                }
                return s
            
            # Case 2: Single 2D block (nx points x ny energies or vice versa)
            elif nx > 1 and ny > 1:
                # Flexible search for data file
                current_target = target_file
                if not current_target:
                    # Strategy A: base_name_a.xim (Common for some Line Scans)
                    xim_a = os.path.join(header_dir, f"{base_name}_a.xim")
                    if os.path.exists(xim_a):
                        current_target = xim_a
                    
                    if not current_target:
                        # Strategy B: last 3 digits + .dat (e.g., 009.dat)
                        short_name = "".join(filter(str.isdigit, base_name))[-3:]
                        if short_name:
                            alt_dat = os.path.join(header_dir, f"{short_name}.dat")
                            if os.path.exists(alt_dat):
                                current_target = alt_dat

                data = None
                if current_target and os.path.exists(current_target):
                    try:
                        with open(current_target, 'r') as f:
                            # Skip potential header lines in monolithic .dat
                            lines = f.readlines()
                            content = ""
                            for line in lines:
                                if not re.search(r'[a-zA-Z]', line) or ',' in line:
                                    content += line + " "
                            
                            data_values = [float(x) for x in content.replace(',',' ').split() if x.replace('.','',1).replace('-','',1).isdigit() or 'e' in x.lower()]
                            data = np.array(data_values, dtype=np.float32)
                    except:
                        pass
                
                if data is not None and len(data) >= nx * ny:
                    img = data[:nx*ny].reshape((ny, nx))
                    
                    # Determine axis labels from header if possible
                    xl = "X"
                    yl = "Y"
                    try:
                        xl = f"{sdf_header['ScanDefinition']['Regions'][1]['PAxis']['Name'][0]} ({x_unit})"
                        yl = f"{sdf_header['ScanDefinition']['Regions'][1]['QAxis']['Name'][0]} ({y_unit})"
                    except:
                        pass

                    s = {
                        't': '2d',
                        'd': img.T.astype(np.float32),
                        'x': x_coords if x_coords is not None else np.arange(nx),
                        'y': y_coords if y_coords is not None else np.arange(ny),
                        'xl': xl,
                        'yl': yl,
                        'dl': f"{os.path.basename(filename)} Line Scan"
                    }
                    return s
                else:
                    return 0 # Prevent fall-through to stack

        if (nx > 1 and ny > 1):
            
            # --- Load Full Stack ---
            if one_image is None:
                if not silent: print(f"DEBUG: Loading full stack of {nz} images...")
                
                stack_data = np.zeros((nx, ny, nz), dtype=np.float32)
                
                for i in range(nz):
                    img_idx = i
                    target_file = None
                    
                    # Strategy 2: _aXXX.xim
                    xim_file = os.path.join(header_dir, f"{base_name}_a{img_idx:03d}.xim")
                    if os.path.exists(xim_file):
                        target_file = xim_file
                    
                    # Strategy 3: _XXX.xim
                    if not target_file:
                        xim_file_num = os.path.join(header_dir, f"{base_name}_{img_idx:03d}.xim")
                        if os.path.exists(xim_file_num):
                            target_file = xim_file_num

                    if target_file:
                        try:
                            # Text read
                            with open(target_file, 'r') as f:
                                for _ in range(10):
                                    line = f.readline()
                                    if not re.search(r'[a-zA-Z]', line): break
                                f.seek(0)
                                content = f.read()
                                data_values = [float(x) for x in content.split() if x.replace('.','',1).isdigit() or 'e' in x]
                                data = np.array(data_values, dtype=np.float32)
                        except:
                            data = np.zeros(nx*ny, dtype=np.float32)

                        if len(data) == nx * ny:
                            img = data.reshape((ny, nx)).T
                            stack_data[:, :, i] = img
                        else:
                            print(f"Warning: Image {i} size mismatch. Expected {nx*ny}, got {len(data)}")
                    else:
                        print(f"Warning: Could not find file for image {i}")

                xl_label = f"X ({x_unit})" if x_unit else "X-pixels"
                yl_label = f"Y ({y_unit})" if y_unit else "Y-pixels"
                zl_label = f"Z ({z_unit})" if z_unit else "Z-Axis"
                
                # Ensure z_coords matches nz
                if z_coords is not None and len(z_coords) > nz:
                    z_coords = z_coords[:nz]
                elif z_coords is None:
                    z_coords = np.arange(nz)
                
                s = {
                    't': '3d',
                    'd': stack_data,
                    'x': x_coords if x_coords is not None else np.arange(nx),
                    'y': y_coords if y_coords is not None else np.arange(ny),
                    'z': z_coords,
                    'xl': xl_label,
                    'yl': yl_label,
                    'zl': zl_label,
                    'dl': f"{os.path.basename(filename)} Stack"
                }
                return s

            # --- Load Single Image ---
            elif target_file: # Only if target_file was found earlier
                img_idx = one_image - 1
                # target_file is already set
                
                with open(target_file, 'r') as f:
                     content = f.read()
                     data_values = [float(x) for x in content.split() if x.replace('.','',1).isdigit() or 'e' in x]
                     data = np.array(data_values, dtype=np.float32)
                
                img = data.reshape((ny, nx))
                
                xl_label = f"X ({x_unit})" if x_unit else "X-pixels"
                yl_label = f"Y ({y_unit})" if y_unit else "Y-pixels"

                s = {
                    't': '2d', 
                    'd': img.T.astype(np.float32),
                    'x': x_coords if x_coords is not None else np.arange(nx), 
                    'y': y_coords if y_coords is not None else np.arange(ny),
                    'xl': xl_label,
                    'yl': yl_label,
                    'dl': f"{os.path.basename(filename)} Img {one_image} Ch {channel}"
                }
                return s

    except Exception as e:
        if not silent: print(f"Error reading SDF data: {e}")
        return 0

    return 0

if __name__ == "__main__":
    pass
