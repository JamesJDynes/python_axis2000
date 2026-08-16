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
from tkinter import filedialog

def axb_load(filename=None, silent=False):
    """
    Loads an AXIS binary file (.axb).
    Supports both raw binary (nx, ny, data) and full AXIS structure (XDR strings, axes, etc.).
    """
    if not filename:
        filename = filedialog.askopenfilename(
            title="Select AXB Image",
            filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")]
        )
        
    if not filename or not os.path.exists(filename):
        if not silent: print("Load cancelled or file not found.")
        return 0

    # Support ASCII .roi threshold text files
    if filename.lower().endswith('.roi'):
        try:
            min_val, max_val = None, None
            with open(filename, 'r', encoding='utf-8', errors='ignore') as f_roi:
                for line in f_roi:
                    if line.lower().startswith('min:'): min_val = float(line.split(':')[1].strip())
                    elif line.lower().startswith('max:'): max_val = float(line.split(':')[1].strip())
            
            if min_val is not None and max_val is not None:
                from axis_com import AXIS_STATE
                cur_buf = AXIS_STATE.get('CurBuf', 1)
                ref_data = AXIS_STATE.get('Data', {}).get(cur_buf)
                if (not ref_data or ref_data.get('t') != '2d') and AXIS_STATE.get('Stack'):
                    stk = AXIS_STATE['Stack']
                    avg_img = np.mean(stk['d'], axis=2)
                    ref_data = {'t': '2d', 'd': avg_img, 'x': stk.get('x', np.arange(avg_img.shape[0])), 'y': stk.get('y', np.arange(avg_img.shape[1]))}
                
                if ref_data and ref_data.get('t') == '2d':
                    img = ref_data['d']
                    mask_d = ((img >= min_val) & (img <= max_val)).astype(np.float32)
                    return {
                        't': '2d',
                        'd': mask_d,
                        'x': ref_data.get('x', np.arange(mask_d.shape[0])),
                        'y': ref_data.get('y', np.arange(mask_d.shape[1])),
                        'xl': ref_data.get('xl', 'X'),
                        'yl': ref_data.get('yl', 'Y'),
                        'dl': f"ROI ({min_val:.2f}-{max_val:.2f})"
                    }
        except Exception as e:
            if not silent: print(f"Error parsing ROI file: {e}")
            return 0

    if not silent: print(f"Reading from file: {filename}")
    
    try:
        file_size = os.path.getsize(filename)
        
        with open(filename, 'rb') as f:
            # Helper to read XDR string
            def read_xdr_string(f_obj):
                len_bytes = f_obj.read(4)
                if len(len_bytes) < 4: return None
                length = struct.unpack('>i', len_bytes)[0]
                if length < 0 or length > 10000: return None # Sanity check
                
                # IDL compatibility: Check for redundant 4-byte length header
                curr_pos = f_obj.tell()
                peek_bytes = f_obj.read(4)
                if len(peek_bytes) == 4:
                    peek_len = struct.unpack('>i', peek_bytes)[0]
                    if peek_len == length:
                        # Found redundant length, keep the pointer here
                        pass
                    else:
                        # Not a redundant length, backtrack
                        f_obj.seek(curr_pos)
                else:
                    f_obj.seek(curr_pos)

                s_bytes = f_obj.read(length)
                padding = (4 - (length % 4)) % 4
                f_obj.read(padding)
                try:
                    return s_bytes.decode('ascii').strip('\x00')
                except:
                    return s_bytes.decode('ascii', errors='ignore').strip('\x00')

            # Try reading as full AXB structure first
            f.seek(0)
            typ = read_xdr_string(f)
            
            # IDL compatibility: Some IDL versions put a 4-byte version/type integer at the start
            if typ not in ['1d', '2d', '3d']:
                f.seek(4)
                typ = read_xdr_string(f)
                if not silent and typ in ['1d', '2d', '3d']:
                    print("DEBUG: Detected IDL-style AXB with 4-byte header.")

            if typ in ['1d', '2d', '3d']:
                # It's likely a full AXB file
                dl = read_xdr_string(f)
                xl = read_xdr_string(f)
                
                if typ == '2d':
                    yl = read_xdr_string(f)
                    
                    nx_bytes = f.read(4)
                    nx = struct.unpack('>i', nx_bytes)[0]
                    
                    x_bytes = f.read(nx * 4)
                    x = np.frombuffer(x_bytes, dtype='>f4').astype(np.float32)
                    
                    ny_bytes = f.read(4)
                    ny = struct.unpack('>i', ny_bytes)[0]
                    
                    y_bytes = f.read(ny * 4)
                    y = np.frombuffer(y_bytes, dtype='>f4').astype(np.float32)
                    
                    d_bytes = f.read(nx * ny * 4)
                    d = np.frombuffer(d_bytes, dtype='>f4').astype(np.float32)
                    d = d.reshape((nx, ny), order='F')
                    
                    # Read Energy if available (4 bytes float)
                    e = 0.0
                    if f.tell() + 4 <= file_size:
                        e_bytes = f.read(4)
                        e = struct.unpack('>f', e_bytes)[0]
                    
                    # Read redundant strings if available
                    xl_redun = read_xdr_string(f)
                    yl_redun = read_xdr_string(f)
                    dl_redun = read_xdr_string(f)

                    if not silent: print(f"LOG: Loaded AXB 2D image: {dl} ({nx}x{ny}) E={e:.2f}")
                    
                    return {
                        't': '2d',
                        'd': d,
                        'x': x,
                        'y': y,
                        'dl': dl,
                        'xl': xl,
                        'yl': yl,
                        'e': e
                    }
                
                elif typ == '1d':
                    nx_bytes = f.read(4)
                    nx = struct.unpack('>i', nx_bytes)[0]
                    
                    x_bytes = f.read(nx * 4)
                    x = np.frombuffer(x_bytes, dtype='>f4').astype(np.float32)
                    
                    d_bytes = f.read(nx * 4)
                    d = np.frombuffer(d_bytes, dtype='>f4').astype(np.float32)
                    
                    dn_bytes = f.read(nx * 4)
                    dn = np.frombuffer(dn_bytes, dtype='>f4').astype(np.float32)
                    
                    # Redundant strings
                    xl_redun = read_xdr_string(f)
                    dl_redun = read_xdr_string(f)
                    
                    if not silent: print(f"LOG: Loaded AXB 1D spectrum: {dl} ({nx} points)")
                    
                    return {
                        't': '1d',
                        'x': x,
                        'd': d,
                        'dn': dn,
                        'dl': dl,
                        'xl': xl
                    }
            
            # Fallback to Raw Binary (Simple Format)
            f.seek(0)
            header_bytes = f.read(8)
            if len(header_bytes) < 8: return 0
            
            # Try Little-Endian
            nx_le, ny_le = struct.unpack('<ii', header_bytes)
            expected_size_le = 8 + (nx_le * ny_le * 4)
            
            # Try Big-Endian
            nx_be, ny_be = struct.unpack('>ii', header_bytes)
            expected_size_be = 8 + (nx_be * ny_be * 4)
            
            nx, ny = 0, 0
            dtype = '<f4'
            
            if file_size == expected_size_le:
                nx, ny = nx_le, ny_le
                dtype = '<f4'
            elif file_size == expected_size_be:
                nx, ny = nx_be, ny_be
                dtype = '>f4'
            else:
                # Try XDR raw (no header, just data) - unlikely for .axb but possible
                return 0
            
            if nx > 0 and ny > 0:
                count = nx * ny
                data = np.fromfile(f, dtype=dtype, count=count)
                d = data.reshape((nx, ny), order='F')
                if d.dtype != np.float32: d = d.astype(np.float32)
                
                if not silent: print(f"LOG: Loaded Raw 2D image: {os.path.basename(filename)}")
                
                return {
                    't': '2d',
                    'd': d,
                    'dl': os.path.splitext(os.path.basename(filename))[0]
                }

    except Exception as e:
        if not silent: print(f"Error reading AXB file: {e}")
        return 0
