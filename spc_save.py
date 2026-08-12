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
from tkinter import filedialog

def spc_save(data, filename=None, header_text=None):
    """
    Saves a 1D spectrum to a text file.
    Format:
    Line 1: Header/Title (or custom text)
    Line 2: Number of points
    Line 3+: Energy Intensity
    """
    if not data or data.get('t') != '1d':
        print("Error: Invalid data for spectrum save.")
        return None

    if not filename:
        filename = filedialog.asksaveasfilename(
            title="Save Spectrum",
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        
    if not filename: return None

    x = data['x']
    y = data['d']
    num_points = len(x)
    
    # Default header if none provided
    if header_text is None:
        header_text = data.get('dl', 'Spectrum')
        
    # Ensure header is single line for standard format, or handle multi-line?
    # Standard format usually expects 1 line header, then count.
    # If user provides multi-line, we might break compatibility with some readers.
    # But let's write what they give.
    
    try:
        with open(filename, 'w') as f:
            # Prefix header and count with % for AXIS format / IDL compatibility
            # IDL format (spc_save.pro) writes 4 lines of header:
            # 1. % type
            # 2. % label
            # 3. % count
            # 4. % x-label
            # We use exactly '% ' prefix (two characters) as expected by strmid(typ, 2, 2)
            typ = str(data.get('t', '1d')).strip()
            f.write(f"% {typ}\n")
            
            label = str(header_text).strip()
            f.write(f"% {label}\n")
            
            f.write(f"% {num_points}\n")
            
            xl = str(data.get('xl', 'Energy (eV)')).strip()
            f.write(f"% {xl}\n")
            
            for i in range(num_points):
                # IDL: printf, iunit, s.x(i), '  ',s.d(i)
                # This usually results in a space between the two values if they are default width.
                # We'll use a standard format that IDL's readf can definitely parse safely.
                f.write(f"{x[i]:12.4f}  {y[i]:14.6f}\n")
        
        print(f"Saved spectrum to {filename}")
        return filename
        
    except Exception as e:
        print(f"Error saving spectrum: {e}")
        return None
