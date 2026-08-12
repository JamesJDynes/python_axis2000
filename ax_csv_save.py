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

import csv
import os
import numpy as np

def save_as_csv(data, filename=None, header_text=None):
    """
    Saves a 1D spectrum to a CSV file.
     Format:
     Row 1: # aXis2000 Spectrum Export
     Row 2: # Label: [dl]
     Row 3: # [header_text if provided]
     Row 4: X_Label, Y_Label
     Row 5+: Data points
    """
    if not data or data.get('t') != '1d':
        print("Error: Invalid data for CSV export.")
        return None

    if not filename:
        print("Error: No filename provided for CSV export.")
        return None

    x = data.get('x', [])
    y = data.get('d', [])
    xl = data.get('xl', 'X')
    yl = data.get('yl', 'Y')
    dl = data.get('dl', 'Spectrum')

    try:
        with open(filename, 'w', newline='') as f:
            # We'll use a standard CSV writer but also write some custom header lines with #
            f.write(f"# aXis2000 Spectrum Export\n")
            f.write(f"# Label: {dl}\n")
            if header_text:
                # Ensure header_text lines start with # if it's multiple lines
                for line in header_text.split('\n'):
                    f.write(f"# {line.strip()}\n")
            
            writer = csv.writer(f)
            # Column headers (with # to be treated as comment by default loaders)
            f.write(f"# {xl}, {yl}\n")
            
            # Data rows
            for i in range(len(x)):
                writer.writerow([f"{x[i]:.6f}", f"{y[i]:.8e}"])
        
        print(f"Successfully saved spectrum to {filename}")
        return filename
        
    except Exception as e:
        print(f"Error saving CSV: {e}")
        return None
