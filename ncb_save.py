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

def axis_log(message):
    print(f"LOG: {message}")

def ncb_save(stack_data, file=None, silent=False, initialdir=None, initialfile=None, idl_compat=True):
    """
    Saves a 3D stack to a binary file (.ncb).
    Format: 
    - Header (if idl_compat=False): nx (int32), ny (int32), nz (int32)
    - Data: Float32 array (nx * ny * nz)
    - idl_compat: If True, saves headerless Big-Endian data and creates a .dat file.
    """
    if not isinstance(stack_data, dict) or stack_data.get('t') != '3d':
        if not silent: axis_log("Error: Input is not a valid 3D stack structure.")
        return None

    if not file:
        file = filedialog.asksaveasfilename(
            title="Save Stack as NCB",
            defaultextension=".ncb",
            filetypes=[("NCB Stack", "*.ncb"), ("All files", "*.*")],
            initialdir=initialdir,
            initialfile=initialfile
        )
    
    if not file:
        if not silent: axis_log("Save cancelled.")
        return None

    try:
        d = stack_data['d'] # Shape (nx, ny, nz)
        nx, ny, nz = d.shape
        ev = stack_data.get('z', stack_data.get('x_axis', np.arange(nz)))
        
        # Revert to Little-Endian (<) as standard for IDL on Windows .ncb files
        # Only use Big-Endian (>) for .axb files (XDR standard)
        dtype = '<f4'
        data_flat = d.flatten(order='F').astype(dtype) # Fortran order for IDL compatibility
        
        with open(file, 'wb') as f:
            if not idl_compat:
                header = np.array([nx, ny, nz], dtype='<i4')
                f.write(header.tobytes())
            f.write(data_flat.tobytes())

        # If IDL compat, also write a .dat file
        if idl_compat:
            dat_file = os.path.splitext(file)[0] + '.dat'
            with open(dat_file, 'w') as f:
                # Line 1: nx ny scale (scale=-1.0 for real data)
                f.write(f"{nx} {ny} -1.0\n")
                
                # Line 2 & 3: X and Y scales
                x = stack_data.get('x', [0.0, 0.0])
                if len(x) < 2: x = [0.0, 0.0]
                y = stack_data.get('y', [0.0, 0.0])
                if len(y) < 2: y = [0.0, 0.0]
                
                f.write(f"{x[0]} {x[-1]}\n")
                f.write(f"{y[0]} {y[-1]}\n")
                
                # Line 4: Number of images
                f.write(f"{nz}\n")
                
                # Line 5: Energies (One per line to match IDL printf in stack_wb.pro)
                for val in ev:
                    f.write(f"{val:.6g}\n")
                
                # Line 6+: File names (One per line)
                filenames = stack_data.get('filename_list', [f"image_{i+1}.tif" for i in range(nz)])
                for name in filenames:
                    f.write(f"{name}\n")
                    
            if not silent: axis_log(f"Companion metadata saved to {dat_file}")

        if not silent: axis_log(f"Successfully saved stack to {file}")
        return file

    except Exception as e:
        if not silent: axis_log(f"Fatal error writing NCB file: {e}")
        return None
