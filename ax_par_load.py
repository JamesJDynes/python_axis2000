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

import os
from tkinter import filedialog

def ax_par_load(filename=None, silent=False):
    """
    Reads a fit parameter file (*.par).
    The file format is:
    - First line: number of components (n)
    - Next n lines: short names of components
    - Next n lines: full paths to the spectral files for each component
    
    This is a Python conversion of the IDL function AX_PAR_LOAD.
    
    Args:
        filename (str, optional): The path to the .par file. If not provided,
                                  a file dialog is opened.
        silent (bool): If True, suppress print statements.
        
    Returns:
        dict: A dictionary containing {'n': n_components, 'names': [...], 'files': [...]},
              or an empty dictionary on failure.
    """
    
    if not filename:
        filename = filedialog.askopenfilename(
            title="Select fit parameter file",
            filetypes=[("Parameter files", "*.par"), ("All files", "*.*")]
        )
        
    if not filename:
        return {}

    if not os.path.exists(filename):
        # Try appending .par if not present
        if not filename.lower().endswith('.par'):
            if os.path.exists(filename + '.par'):
                filename += '.par'
            elif os.path.exists(filename + '.PAR'):
                filename += '.PAR'
        
        if not os.path.exists(filename):
            if not silent:
                print(f"File not found or selection cancelled: {filename}")
            return {}

    try:
        with open(filename, 'r') as f:
            lines = [line.strip() for line in f.readlines() if line.strip()]
            
        if not lines:
            if not silent: print("Parameter file is empty.")
            return {}

        # Case 1: Detect format.
        # Standard .par: First line is n_components.
        # Fallback .par: First line is a file path (contains '.' or '/' or '\').
        
        try:
            line0 = lines[0]
            n_components = int(float(line0))
            
            # Check for IDL format: Line 1 is count, Line 2 is common directory
            line1 = lines[1]
            if any(c in line1 for c in [':', '/', '\\']) or os.path.isdir(line1):
                # IDL Format: 1 (count) + 1 (base_dir) + 2*N (pairs of name, file)
                base_dir = line1.strip()
                names = []
                files = []
                # Pairs start at index 2
                for i in range(n_components):
                    idx = 2 + 2*i
                    if idx + 1 < len(lines):
                        names.append(lines[idx])
                        f_path = lines[idx+1]
                        # Resolve relative to IDL base_dir
                        if not os.path.isabs(f_path):
                            files.append(os.path.join(base_dir, f_path))
                        else:
                            files.append(f_path)
            else:
                # Python Format: 1 (count) + N (names) + N (files)
                if len(lines) >= (1 + 2 * n_components):
                    names = lines[1 : 1 + n_components]
                    files = lines[1 + n_components : 1 + 2 * n_components]
                else:
                    if not silent: print(f"Warning: .par file {filename} shorter than expected.")
                    files = lines[1:]
                    n_components = len(files)
                    names = [os.path.basename(f).split('.')[0] for f in files]
                
        except (ValueError, IndexError):
            # Fallback: Simple path list
            if not silent: print(f"Notice: .par file {filename} has no header. Assuming pure path list.")
            files = lines
            n_components = len(files)
            names = [os.path.basename(f).split('.')[0] for f in files]

        # Final pass to resolve any remaining relative paths against the .par file's directory
        par_dir = os.path.dirname(os.path.abspath(filename))
        resolved_files = []
        for f_path in files:
            f_path = os.path.normpath(f_path)
            if not os.path.isabs(f_path):
                resolved_files.append(os.path.join(par_dir, f_path))
            else:
                resolved_files.append(f_path)
        
        if not silent:
            print(f"Read {n_components} components from {os.path.basename(filename)}")
            
        return {
            'n': n_components,
            'names': names,
            'files': resolved_files
        }
    except Exception as e:
        if not silent:
            print(f"An error occurred: {e}")
        return {}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_par_load ---")
    
    # Create a dummy parameter file
    dummy_par_file = "test_params.par"
    with open(dummy_par_file, "w") as f:
        f.write("3\n")
        f.write("ComponentA\n")
        f.write("ComponentB\n")
        f.write("ComponentC\n")
        f.write("/path/to/specA.txt\n")
        f.write("/path/to/specB.txt\n")
        f.write("C:\\data\\specC.txt\n")
        
    # Test the function
    params = ax_par_load(filename=dummy_par_file)
    
    if params:
        print("\nSuccessfully loaded parameters:")
        print(f"  Number of components: {params['n']}")
        print(f"  Names: {params['names']}")
        print(f"  Files: {params['files']}")
        
        # Assertions for verification
        assert params['n'] == 3
        assert params['names'][1] == "ComponentB"
        assert params['files'][2] == "C:\\data\\specC.txt"
        
        print("\nTest passed.")
    else:
        print("\nTest failed.")
        
    # Cleanup
    if os.path.exists(dummy_par_file):
        os.remove(dummy_par_file)
