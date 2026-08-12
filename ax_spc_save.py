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

def ax_spc_save(s, filename, silent=False):
    """
    Saves an aXis 1D data structure to a text file in standard format.
    Format:
    Line 1: Label
    Line 2: Number of points
    Line 3+: x y
    """
    if not isinstance(s, dict) or s.get('t') != '1d':
        if not silent: print("Error: Input is not a valid 1D aXis data structure.")
        return False

    try:
        x = s.get('x', np.array([]))
        y = s.get('d', np.array([]))
        label = s.get('dl', 'Spectrum')
        n = len(x)

        with open(filename, 'w') as f:
            f.write(f"{label}\n")
            f.write(f"{n}\n")
            for i in range(n):
                f.write(f"{x[i]:.6f} {y[i]:.6e}\n")
        
        if not silent:
            print(f"Successfully saved spectrum to {filename}")
        return True
    except Exception as e:
        if not silent:
            print(f"Error saving spectrum to {filename}: {e}")
        return False
