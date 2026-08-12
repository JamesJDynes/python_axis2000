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
from tkinter import filedialog, messagebox
from PIL import Image

def img_save(data, filename=None, format='PNG'):
    """
    Saves a 2D aXis structure as an image file (PNG/TIFF).
    
    Args:
        data (dict): aXis 2D structure with 'd' (data), 'x', 'y' etc.
        filename (str, optional): Target filename. If None, prompts via dialog.
        format (str): 'PNG' or 'TIFF'.
    """
    if data is None or data.get('t') != '2d':
        print("Error: data must be a 2D aXis structure.")
        return False

    if not filename:
        if format.upper() == 'PNG':
            ext = ".png"; filetypes = [("PNG files", "*.png")]
        elif format.upper() == 'JPEG':
            ext = ".jpg"; filetypes = [("JPEG files", "*.jpg")]
        else:
            ext = ".tif"; filetypes = [("TIFF files", "*.tif *.tiff")]
        
        title = f"Save Image as {format.upper()}"
        filetypes.append(("All files", "*.*"))
        
        filename = filedialog.asksaveasfilename(
            title=title,
            defaultextension=ext,
            filetypes=filetypes
        )
    
    if not filename:
        return False

    try:
        # aXis data is stored as (nx, ny) with y increasing upward.
        # PNG is viewed in external viewers (row 0 = top) → transpose + flipud.
        # TIFF is read back into aXis which uses origin='lower' → transpose only, no flipud.
        d = data['d'].T  # (nx, ny) -> (ny, nx) = (height, width) for PIL

        d_min, d_max = np.nanmin(d), np.nanmax(d)

        if format.upper() in ['PNG', 'JPEG']:
            # Flip so external viewers show the same orientation as aXis
            d_disp = np.flipud(d)
            if d_max == d_min:
                img_data = np.zeros_like(d_disp, dtype=np.uint8)
            else:
                img_data = (255 * (d_disp - d_min) / (d_max - d_min)).astype(np.uint8)
            mode = 'L'
        else:
            # TIFF: no flip — aXis reads it back with origin='lower' which corrects orientation
            img_data = d.astype(np.float32)
            mode = 'F'

        img = Image.fromarray(img_data, mode=mode)
        img.save(filename)
        
        print(f"Successfully saved image to: {filename}")
        return True

    except Exception as e:
        msg = f"Failed to save image: {e}"
        print(msg)
        messagebox.showerror("Error", msg)
        return False

if __name__ == "__main__":
    # Test
    test_data = {
        't': '2d',
        'd': np.random.rand(100, 100).astype(np.float32),
        'x': np.arange(100),
        'y': np.arange(100),
        'dl': 'Test Image'
    }
    # img_save(test_data, "test.png", format='PNG')
