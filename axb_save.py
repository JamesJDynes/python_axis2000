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

def axb_save(s, file=None, silent=False, idl_compat=True, **kwargs):
    """
    Writes an aXis data structure to an XDR-like binary file (.axb).
    This is a Python implementation of the IDL procedure AXB_SAVE.
    idl_compat: If True (default), writes IDL-style redundant headers.
    """
    if not isinstance(s, dict):
        if not silent: axis_log("Error: Input is not a valid aXis data structure.")
        return None

    if not file:
        file = filedialog.asksaveasfilename(
            title="Save as AXIS Binary",
            defaultextension=".axb",
            filetypes=[("AXIS Binary", "*.axb"), ("All files", "*.*")],
            **kwargs
        )
    
    if not file:
        if not silent: axis_log("Save cancelled.")
        return None

    try:
        with open(file, 'wb') as f:
            def write_xdr_string(f_obj, s_val, doubled=False):
                s_bytes = s_val.encode('ascii')
                length = len(s_bytes)
                f_obj.write(struct.pack('>i', length))
                if doubled:
                    # IDL redundant length header
                    f_obj.write(struct.pack('>i', length))
                f_obj.write(s_bytes)
                padding = (4 - (length % 4)) % 4
                f_obj.write(b'\0' * padding)

            typ = s.get('t', '')
            dl = s.get('dl', '')
            xl = s.get('xl', '')

            if idl_compat:
                # Write version/type integer (1=1d, 2=2d, 3=3d)
                v_map = {'1d': 1, '2d': 2, '3d': 3}
                f.write(struct.pack('>i', v_map.get(typ, 0)))

            # Write initial headers
            # Note: typ usually NOT doubled in IDL AXB for some reason observed in hex dump
            write_xdr_string(f, typ, doubled=False)
            write_xdr_string(f, dl, doubled=idl_compat)
            write_xdr_string(f, xl, doubled=idl_compat)

            if typ == '1d':
                x = s.get('x', np.array([])).astype('>f4') # Big-endian float32
                d = s.get('d', np.array([])).astype('>f4')
                dn = s.get('dn', np.array([])).astype('>f4')
                nx = len(x)
                if len(d) != nx:
                     # Handle mismatch if any
                     pass

                f.write(struct.pack('>i', nx))
                f.write(x.tobytes())
                f.write(d.tobytes())
                
                # Check dn length and pad/clip if necessary to match x
                if len(dn) != nx:
                    dn = np.zeros(nx, dtype='>f4')
                f.write(dn.tobytes())
                # Redundant writes to match IDL version
                write_xdr_string(f, xl, doubled=idl_compat)
                write_xdr_string(f, dl, doubled=idl_compat)

            elif typ == '2d':
                yl = s.get('yl', '')
                d = s.get('d', np.array([[]])).astype('>f4')
                nx, ny = d.shape
                
                # Ensure x and y match dimensions
                x = s.get('x', np.arange(nx, dtype=np.float32)).astype('>f4')
                y = s.get('y', np.arange(ny, dtype=np.float32)).astype('>f4')
                
                if len(x) != nx:
                    x = np.arange(nx, dtype=np.float32).astype('>f4')
                if len(y) != ny:
                    y = np.arange(ny, dtype=np.float32).astype('>f4')

                e = float(s.get('e', 0.0))

                write_xdr_string(f, yl, doubled=idl_compat)
                f.write(struct.pack('>i', nx))
                f.write(x.tobytes())
                f.write(struct.pack('>i', ny))
                f.write(y.tobytes())
                f.write(d.tobytes(order='F')) # Write in Fortran/IDL order
                f.write(struct.pack('>f', e))
                # Redundant writes
                write_xdr_string(f, xl, doubled=idl_compat)
                write_xdr_string(f, yl, doubled=idl_compat)
                write_xdr_string(f, dl, doubled=idl_compat)

            else:
                raise ValueError(f"Unsupported data type for AXB save: {typ}")

        if not silent: axis_log(f"Successfully wrote AXIS binary file: {file}")
        return file

    except Exception as e:
        if not silent: axis_log(f"Fatal error writing AXB file {file}: {e}")
        return None

if __name__ == "__main__":
    pass
