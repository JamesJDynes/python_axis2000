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

def spc_load(filename=None, filter=None, silent=False):
    """
    Loads a spectrum from a text file.
    Format:
    Line 1: Header/Title
    Line 2: Number of points (integer)
    Line 3+: Data (Energy Intensity)
    
    Handles IDL format where Line 1 might be '% 1d' and Line 2 is the real header.
    Also strips leading '%' from header.
    """
    if not filename:
        file_types = [("Text files", "*.txt"), ("All files", "*.*")]
        if filter:
            file_types.insert(0, ("Filtered", filter))
            
        filename = filedialog.askopenfilename(
            title="Select Spectrum File",
            filetypes=file_types
        )
        
    if filename:
        filename = os.path.normpath(filename)
        
    if not filename or not os.path.exists(filename):
        # Try appending extensions if not found
        if filename:
            found = False
            target_dir = os.path.dirname(filename)
            base_name = os.path.basename(filename)
            
            # 1. Try common extensions
            for ext in ['', '.txt', '.TXT', '.dat', '.DAT', '.spc', '.SPC']:
                test_path = filename + ext
                if os.path.exists(test_path):
                    filename = test_path
                    found = True
                    break
            
            # 2. Fuzzy matching: Check if any file in the directory starts with this name (ignoring punctuation differences like . vs -)
            if not found and os.path.isdir(target_dir):
                files_in_dir = os.listdir(target_dir)
                
                # Normalize base_name by replacing special chars with underscores
                norm_base = base_name.lower().replace('.', '_').replace('-', '_')
                
                # Try to find a file that starts with our base_log (case insensitive, punctuation-agnostic)
                for f in files_in_dir:
                    f_normalized = f.lower().replace('.', '_').replace('-', '_')
                    if f_normalized.startswith(norm_base):
                        filename = os.path.join(target_dir, f)
                        if not silent: print(f"Notice: Exact match not found. Using fuzzy match (normalized): {f}")
                        found = True
                        break
            
            if not found and not silent:
                print(f"Load cancelled or file not found: {filename}")
                return 0
        else:
            if not silent: print("Load cancelled.")
            return 0

    if not silent: print(f"Reading from file: {filename}")
    
    try:
        with open(filename, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
            
        header_line = ""
        num_points = 0
        start_data = 0
        
        if len(lines) > 0:
            line1 = lines[0]
            
            # --- XAS Detection ---
            if line1.startswith("*"):
                # It's an X-ray Absorption Data file. Scan for Formula or Common name as label.
                for line in lines:
                    if "Formula:" in line:
                        header_line = line.split("Formula:", 1)[1].strip()
                        if header_line: break
                    if "Common name:" in line:
                        header_line = line.split("Common name:", 1)[1].strip()
                        if header_line: break
                
                # Find start of data (first line that looks like numeric pairs)
                for i, line in enumerate(lines):
                    try:
                        parts = line.replace(',', ' ').split()
                        if len(parts) >= 2:
                            float(parts[0]); float(parts[1])
                            start_data = i
                            break
                    except: continue
                
            # Check if line1 is data (if not already handled by XAS check)
            elif is_data_1 := False: # Placeholder for logic below
                pass # Original logic continues
            
            # (Original logic for other formats)
            else:
                is_data_1 = False
                try:
                    parts = line1.replace(',', ' ').split()
                    if len(parts) >= 2:
                        float(parts[0]); float(parts[1])
                        is_data_1 = True
                except ValueError: pass
                
                if is_data_1:
                    header_line = ""
                    start_data = 0
                else:
                    # Line 1 is not data. Check if it's a format tag like "% 1d"
                    if line1.startswith("%"):
                        # It's likely a tag. Check Line 2.
                        if len(lines) > 1:
                            line2 = lines[1]
                            # Try to parse as int, potentially with %
                            try:
                                count_str = line2.lstrip("%").strip()
                                num_points = int(count_str)
                                # Line 1 is header (tag), Line 2 is count
                                header_line = line1
                                start_data = 2
                            except ValueError:
                                # Line 2 is not count. Check if it's data.
                                is_data_2 = False
                                try:
                                    parts = line2.replace(',', ' ').split()
                                    if len(parts) >= 2:
                                        float(parts[0]); float(parts[1])
                                        is_data_2 = True
                                except ValueError: pass
                                
                                if is_data_2:
                                    # Line 1 is header, Line 2 is data
                                    header_line = line1
                                    start_data = 1
                                else:
                                    # Line 2 is NOT count and NOT data. It must be the REAL header.
                                    header_line = line2
                                    start_data = 2
                                    # Check Line 3 for count
                                    if len(lines) > 2:
                                        try:
                                            count_str = lines[2].lstrip("%").strip()
                                            num_points = int(count_str)
                                            start_data = 3
                                        except ValueError: pass
                    else:
                        # Line 1 is standard header
                        header_line = line1
                        start_data = 1
                        # Check Line 2 for count
                        if len(lines) > 1:
                            try:
                                count_str = lines[1].lstrip("%").strip()
                                num_points = int(count_str)
                                start_data = 2
                            except ValueError: pass

        # Clean header
        if header_line.startswith("%"):
            header_line = header_line.lstrip("%").strip()

        if not silent:
            print(f"DEBUG: FILENAME: {filename}")
            print(f"DEBUG: METADATA: {header_line}")
            print("File type is: 1d")
            print(f"Header is: {header_line}")
            
        x = []
        y = []
        
        for i in range(start_data, len(lines)):
            line = lines[i].strip()
            if not line: continue
            
            parts = line.replace(',', ' ').split()
            if len(parts) >= 2:
                try:
                    val_x = float(parts[0])
                    val_y = float(parts[1])
                    x.append(val_x)
                    y.append(val_y)
                except ValueError:
                    continue
        
        if num_points > 0 and len(x) != num_points:
            if not silent: print(f"Warning: Expected {num_points} points, read {len(x)}.")
        elif num_points == 0:
            if not silent: print("Warning: Could not find explicit point count. Attempting to read all data.")
            
        if not silent: print(f"{len(x)} point spectrum read.")
        
        # Use filename as label if header is generic or empty
        basename = os.path.splitext(os.path.basename(filename))[0]
        if not header_line or len(header_line) < 3:
            label = basename
        else:
            label = header_line 
            
        return {
            't': '1d',
            'x': np.array(x),
            'd': np.array(y),
            'dl': label,
            'header': header_line, # Store raw header
            'xl': 'Energy (eV)',
            'yl': 'Intensity',
            'path': filename
        }

    except Exception as e:
        if not silent: print(f"Error reading spectrum file: {e}")
        return 0
