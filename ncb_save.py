import numpy as np
import os
import struct
from tkinter import filedialog

def axis_log(message):
    print(f"LOG: {message}")

def ncb_save(stack_data, file=None, silent=False, initialdir=None, initialfile=None):
    """
    Saves a 3D stack to a binary file (.ncb).
    Format: 
    - Header: nx (int32), ny (int32), nz (int32)
    - Data: Float32 array (nx * ny * nz)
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
        
        # Prepare header and data
        # Using Little-Endian (<) as standard for new files
        header = np.array([nx, ny, nz], dtype='<i4')
        data_flat = d.flatten(order='F').astype('<f4') # Fortran order for IDL compatibility
        
        with open(file, 'wb') as f:
            f.write(header.tobytes())
            f.write(data_flat.tobytes())

        if not silent: axis_log(f"Successfully saved stack to {file}")
        return file

    except Exception as e:
        if not silent: axis_log(f"Fatal error writing NCB file: {e}")
        return None
