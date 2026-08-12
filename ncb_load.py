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
import struct
import glob
from tkinter import filedialog, simpledialog, messagebox
from read_sdf import parse_sdf

# Placeholder for shared state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def ncb_load(file=None, silent=False):
    """
    Loads a 3D stack from a binary file (.ncb).
    Auto-detects endianness based on file size consistency.
    Falls back to SDF header in same directory for raw binary files.
    Smartly guesses dimensions if file size implies cropping.
    """
    if not file:
        file = filedialog.askopenfilename(
            title="Select NCB Stack",
            filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")]
        )
    
    if not file or not os.path.exists(file):
        if not silent: print("Load cancelled or file not found.")
        return 0

    file_size = os.path.getsize(file)
    if not silent: print(f"DEBUG: Loading file: {file}")
    
    try:
        with open(file, 'rb') as f:
            # Debug: Print first 64 bytes
            header_bytes = f.read(64)
            if not silent:
                print(f"DEBUG: File size: {file_size}")
                print(f"DEBUG: First 64 bytes (HEX): {header_bytes.hex()}")
            
            f.seek(0)
            header_bytes = f.read(12)
            
            valid_header = False
            nx, ny, nz = 0, 0, 0
            x_start, x_stop = 0.0, 0.0
            y_start, y_stop = 0.0, 0.0
            found_dat_ranges = False
            dtype = '<f4'
            header_offset = 0
            scale = 1.0 # Legacy IDL scale factor
            
            # --- Try Legacy IDL .dat metadata file FIRST ---
            dat_file = os.path.splitext(file)[0] + '.dat'
            if os.path.exists(dat_file):
                if not silent: print(f"DEBUG: Found legacy .dat metadata: {dat_file}")
                try:
                    with open(dat_file, 'r') as df:
                        # Parse Header (supporting various spacing)
                        line1 = df.readline().split()
                        if len(line1) >= 3:
                            nx, ny = int(line1[0]), int(line1[1])
                            try:
                                scale = float(line1[2])
                            except ValueError:
                                scale = 1.0
                            
                            # Read Range lines
                            line2 = df.readline().split()
                            x_start, x_stop = float(line2[0]), float(line2[1])
                            line3 = df.readline().split()
                            y_start, y_stop = float(line3[0]), float(line3[1])
                            found_dat_ranges = True
                            
                            # Read nz
                            line4 = df.readline().strip()
                            if line4:
                                nz = int(line4)
                                
                            # Byte size check for data type
                            count = nx * ny * nz
                            if file_size == count * 2:
                                dtype = '<i2'
                                valid_header = True
                            elif file_size == count * 4:
                                dtype = '<f4'
                                valid_header = True
                            else:
                                # Headerless raw might have different size, but valid_header stays True if we have nx,ny,nz
                                valid_header = True
                                dtype = '<f4'
                                
                            if not silent: print(f"DEBUG: .dat dims: {nx}x{ny}x{nz}, scale: {scale}, dtype: {dtype}")
                except Exception as e:
                    if not silent: print(f"DEBUG: Error parsing .dat: {e}")

            if not valid_header and len(header_bytes) == 12:
                # Try Little-Endian
                nx_le, ny_le, nz_le = struct.unpack('<iii', header_bytes)
                expected_size_le = 12 + (nx_le * ny_le * nz_le * 4)
                
                # Try Big-Endian
                nx_be, ny_be, nz_be = struct.unpack('>iii', header_bytes)
                expected_size_be = 12 + (nx_be * ny_be * nz_be * 4)
                
                if not silent:
                    print(f"DEBUG: LE dims: {nx_le}x{ny_le}x{nz_le}, Expected size: {expected_size_le}")
                    print(f"DEBUG: BE dims: {nx_be}x{ny_be}x{nz_be}, Expected size: {expected_size_be}")

                if file_size == expected_size_le:
                    nx, ny, nz = nx_le, ny_le, nz_le
                    dtype = '<f4'
                    valid_header = True
                    header_offset = 12
                    if not silent: print("DEBUG: Detected Little-Endian format.")
                elif file_size == expected_size_be:
                    nx, ny, nz = nx_be, ny_be, nz_be
                    dtype = '>f4'
                    valid_header = True
                    header_offset = 12
                    if not silent: print("DEBUG: Detected Big-Endian format.")

            # Fallback 1: Check against current stack dimensions
            if not valid_header:
                current_stack = AXIS_STATE.get('Stack')
                if current_stack:
                    d = current_stack['d']
                    cnx, cny, cnz = d.shape
                    count = cnx * cny * cnz
                    
                    if file_size == count * 2:
                        print(f"DEBUG: File size matches current stack dimensions ({cnx}x{cny}x{cnz}) as int16.")
                        nx, ny, nz = cnx, cny, cnz
                        dtype = '<i2'
                        valid_header = True
                    elif file_size == count * 4:
                        print(f"DEBUG: File size matches current stack dimensions ({cnx}x{cny}x{cnz}) as float32.")
                        nx, ny, nz = cnx, cny, cnz
                        dtype = '<f4'
                        valid_header = True

            # Fallback 2: Look for Legacy IDL .dat metadata file
            if not valid_header:
                dat_file = os.path.splitext(file)[0] + '.dat'
                if os.path.exists(dat_file):
                    if not silent: print(f"DEBUG: Found legacy .dat metadata: {dat_file}")
                    try:
                        with open(dat_file, 'r') as df:
                            # Parse Header (supporting various spacing)
                            line1 = df.readline().split()
                            if len(line1) >= 3:
                                nx, ny = int(line1[0]), int(line1[1])
                                try:
                                    scale = float(line1[2])
                                except ValueError:
                                    scale = 1.0 # Fallback
                                valid_header = True
                                
                                # Skip Range lines
                                df.readline() # X start/stop
                                df.readline() # Y start/stop
                                
                                # Read nz
                                line4 = df.readline().strip()
                                if line4:
                                    nz = int(line4)
                                    
                                # Byte size check for data type
                                count = nx * ny * nz
                                if file_size == count * 2:
                                    dtype = '<i2'
                                elif file_size == count * 4:
                                    dtype = '<f4'
                                else:
                                    # Heuristic if size doesn't match perfectly
                                    dtype = '<f4'
                                
                                if not silent: print(f"DEBUG: .dat dims: {nx}x{ny}x{nz}, scale: {scale}")
                    except Exception as e:
                        if not silent: print(f"DEBUG: Error parsing .dat: {e}")

            # Fallback 3: Look for SDF header and Smart Search
            if not valid_header:
                dirname = os.path.dirname(file)
                hdr_files = glob.glob(os.path.join(dirname, "*.hdr"))
                
                for hdr_file in hdr_files:
                    # print(f"DEBUG: Checking SDF header: {hdr_file}")
                    try:
                        sdf_header = parse_sdf(hdr_file)
                        
                        tnx, tny, tnz = 0, 0, 0
                        
                        # Helper to extract int from Points (which might be a list)
                        def get_points_count(obj, key):
                            if key in obj and isinstance(obj[key], dict):
                                pts = obj[key].get('Points', 0)
                                if isinstance(pts, list) and len(pts) > 0:
                                    return int(pts[0])
                                try:
                                    return int(pts)
                                except:
                                    return 0
                            return 0

                        # Extract dimensions (same logic as read_sdf)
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
                                elif isinstance(regions, dict): region_def = regions
                                
                                if region_def:
                                    if 'PAxis' in region_def: tnx = get_points_count(region_def, 'PAxis')
                                    elif 'X' in region_def: tnx = get_points_count(region_def, 'X')

                                    if 'QAxis' in region_def: tny = get_points_count(region_def, 'QAxis')
                                    elif 'Y' in region_def: tny = get_points_count(region_def, 'Y')
                            
                            if tnx == 0: tnx = get_points_count(sd, 'X')
                            if tny == 0: tny = get_points_count(sd, 'Y')
                        
                        if tnx == 0: tnx = get_points_count(sdf_header, 'X')
                        if tny == 0: tny = get_points_count(sdf_header, 'Y')
                        
                        # Get nz from StackAxis
                        if 'StackAxis' in sdf_header:
                            tnz = get_points_count(sdf_header, 'StackAxis')
                        elif 'ScanDefinition' in sdf_header:
                             sd = sdf_header['ScanDefinition']
                             if isinstance(sd, list): sd = sd[0]
                             if 'StackAxis' in sd:
                                 tnz = get_points_count(sd, 'StackAxis')
                        
                        # print(f"DEBUG: SDF Dimensions: {tnx}x{tny}x{tnz}")
                        
                        if tnx > 0 and tny > 0 and tnz > 0:
                            # --- Smart Search for Cropped Dimensions ---
                            found_match = False
                            
                            # Iterate over possible nz (frames)
                            for test_nz in range(tnz, tnz - 10, -1): # Check down from original nz
                                if test_nz <= 0: continue
                                
                                # Check for remainder (header/footer)
                                for rem in [0, 442]:
                                    data_size = file_size - rem
                                    if data_size <= 0: continue
                                    
                                    if data_size % (test_nz * 2) == 0:
                                        pixels_per_frame = data_size // (test_nz * 2)
                                        
                                        for test_nx in range(tnx, tnx - 20, -1):
                                            if test_nx <= 0: continue
                                            if pixels_per_frame % test_nx == 0:
                                                test_ny = pixels_per_frame // test_nx
                                                if abs(test_ny - tny) <= 20:
                                                    print(f"DEBUG: Smart Match! {test_nx}x{test_ny}x{test_nz} (int16) + {rem} bytes header")
                                                    nx, ny, nz = test_nx, test_ny, test_nz
                                                    dtype = '<i2'
                                                    header_offset = rem
                                                    valid_header = True
                                                    found_match = True
                                                    break
                                        if found_match: break
                                if found_match: break
                            
                            if found_match: break
                                
                    except Exception as e:
                        print(f"DEBUG: Error parsing {hdr_file}: {e}")

            # Fallback 3: Manual Input (Last Resort)
            if not valid_header:
                print("Error: Could not determine valid dimensions from header, current stack, or local SDF files.")
                if messagebox.askyesno("Raw Binary", "Header not found or dimensions ambiguous.\nIs this a raw binary file?"):
                    dim_str = simpledialog.askstring("Input", "Enter dimensions (nx ny nz):")
                    if not dim_str: return 0
                    try:
                        nx, ny, nz = map(int, dim_str.split())
                    except ValueError:
                        print("Invalid dimensions.")
                        return 0
                    
                    count = nx * ny * nz
                    if file_size == count * 2:
                        dtype = '<i2'
                    elif file_size == count * 4:
                        dtype = '<f4'
                    else:
                        type_str = simpledialog.askstring("Input", "Enter data type (int16, float32):", initialvalue="int16")
                        if type_str == "int16": dtype = '<i2'
                        elif type_str == "float32": dtype = '<f4'
                        else: return 0
                    
                    valid_header = True
                else:
                    return 0

            if not valid_header: return 0

            # Read data
            f.seek(header_offset)
            count = nx * ny * nz
            data = np.fromfile(f, dtype=dtype, count=count)
            
            if len(data) != count:
                print(f"Error: Data size mismatch. Expected {count}, got {len(data)}")
                return 0
                
            # Reshape (Fortran order)
            d = data.reshape((nx, ny, nz), order='F')
            
            if d.dtype != np.float32:
                d = d.astype(np.float32)
            
            # Apply Legacy IDL Scale Factor
            if scale > 0 and scale != 1.0:
                d = d / scale
                if not silent: print(f"DEBUG: Applied intensity scale: {1.0/scale}")
            elif scale < 0:
                # scale < 0 often means data is already real in IDL sense
                pass
            
            # --- Metadata Loading ---
            # Default to pixels or found dat ranges
            if found_dat_ranges:
                x_coords = np.linspace(x_start, x_stop, nx)
                y_coords = np.linspace(y_start, y_stop, ny)
                xl_label = 'X (um)'
                yl_label = 'Y (um)'
            else:
                x_coords = np.arange(nx)
                y_coords = np.arange(ny)
                xl_label = 'X-pixels'
                yl_label = 'Y-pixels'
            
            z_coords = np.arange(nz)
            zl_label = 'Frame Index'
            
            # Helper to extract points array
            def get_points_array(obj, key):
                if key in obj and isinstance(obj[key], dict):
                    pts = obj[key].get('Points', [])
                    if isinstance(pts, list) and len(pts) > 1:
                        # Skip count if it's the first element
                        if isinstance(pts[0], int) or (isinstance(pts[0], str) and pts[0].isdigit()):
                            pts = pts[1:]
                        return np.array(pts, dtype=np.float32)
                return None

            # 1. Try to load legacy energy/filename info from .dat if we found one
            dat_file = os.path.splitext(file)[0] + '.dat'
            filename_list = []
            if os.path.exists(dat_file):
                try:
                    with open(dat_file, 'r') as df:
                        lines = [l.strip() for l in df.readlines() if l.strip()]
                        if len(lines) >= 4:
                            # nz was on line 4 (index 3)
                            # energies start from line 5 (index 4)
                            # But energies might be multiple per line or one per line
                            # IDL readf handles this. We'll read all tokens then split.
                            all_content = " ".join(lines[4:]).split()
                            if len(all_content) >= nz:
                                try:
                                    z_coords = np.array([float(x) for x in all_content[:nz]])
                                    zl_label = 'Energy (eV)'
                                    found_valid_z = True
                                    
                                    # Filenames are the remaining tokens or lines?
                                    # In the new format, filenames are after energies.
                                    # Heuristic: the remaining lines (not tokens) are filenames
                                    # because filenames can contain spaces.
                                    energy_tokens_read = 0
                                    line_idx = 4
                                    while energy_tokens_read < nz and line_idx < len(lines):
                                        energy_tokens_read += len(lines[line_idx].split())
                                        line_idx += 1
                                    
                                    filename_list = lines[line_idx:]
                                    if len(filename_list) > nz:
                                        filename_list = filename_list[:nz]
                                        
                                except:
                                    pass
                except:
                    pass

            # 2. Try to load from companion HDR if energy still missing
            if not found_valid_z:
                companion_hdr_file = os.path.splitext(file)[0] + '.hdr'
                # print(f"DEBUG: Found companion header: {companion_hdr_file}")
                try:
                    sdf = parse_sdf(companion_hdr_file)
                    
                    if 'X' in sdf:
                        pts = get_points_array(sdf, 'X')
                        if pts is not None and len(pts) == nx:
                            x_coords = pts
                            xl_label = 'X (um)'
                    
                    if 'Y' in sdf:
                        pts = get_points_array(sdf, 'Y')
                        if pts is not None and len(pts) == ny:
                            y_coords = pts
                            yl_label = 'Y (um)'

                    if 'StackAxis' in sdf:
                        pts = get_points_array(sdf, 'StackAxis')
                        if pts is not None and len(pts) == nz:
                            z_coords = pts
                            zl_label = 'Energy (eV)'
                            if np.max(z_coords) > 100: found_valid_z = True
                                
                except Exception as e:
                    print(f"DEBUG: Error parsing companion header: {e}")

            # If energy axis still not found or looks like indices, try looking for ANY matching SDF header in directory
            if not found_valid_z:
                print("DEBUG: Valid energy axis not found in companion HDR. Searching for matching SDF header in directory.")
                dirname = os.path.dirname(file)
                hdr_files = glob.glob(os.path.join(dirname, "*.hdr"))
                
                best_z = None
                best_x = None
                best_y = None
                
                for hdr_file in hdr_files:
                    try:
                        sdf_orig = parse_sdf(hdr_file)
                        
                        # Check if StackAxis length matches nz
                        found_z = False
                        if 'StackAxis' in sdf_orig:
                            pts = get_points_array(sdf_orig, 'StackAxis')
                            if pts is not None and len(pts) == nz:
                                # Prioritize if it looks like Energy (> 100)
                                if np.max(pts) > 100:
                                    best_z = pts
                                    print(f"DEBUG: Found matching ENERGY axis in {os.path.basename(hdr_file)}")
                                    
                                    # Try to get X/Y and calculate step size
                                    if 'X' in sdf_orig:
                                        pts_x = get_points_array(sdf_orig, 'X')
                                        if pts_x is not None and len(pts_x) > 1:
                                            dx = (pts_x[-1] - pts_x[0]) / (len(pts_x) - 1)
                                            # Generate new X axis for current nx
                                            x_coords = np.arange(nx) * dx
                                            xl_label = 'X (um)'
                                            
                                    if 'Y' in sdf_orig:
                                        pts_y = get_points_array(sdf_orig, 'Y')
                                        if pts_y is not None and len(pts_y) > 1:
                                            dy = (pts_y[-1] - pts_y[0]) / (len(pts_y) - 1)
                                            y_coords = np.arange(ny) * dy
                                            yl_label = 'Y (um)'
                                    
                                    break # Found a good one, stop searching
                                elif best_z is None:
                                    best_z = pts # Keep as fallback
                            
                    except Exception as e:
                        pass
                
                if best_z is not None:
                    z_coords = best_z
                    zl_label = 'Energy (eV)' if np.max(best_z) > 100 else 'Frame Index'

            s = {
                't': '3d',
                'd': d,
                'x': x_coords,
                'y': y_coords,
                'z': z_coords,
                'xl': xl_label,
                'yl': yl_label,
                'zl': zl_label,
                'dl': os.path.basename(file),
                'filename_list': filename_list,
                'path': file # Store full path for saving
            }
            
            return s

    except Exception as e:
        if not silent: print(f"Error reading NCB file: {e}")
        return 0
