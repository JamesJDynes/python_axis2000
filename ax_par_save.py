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

def ax_par_save(filename, n_components, names, files):
    """
    Saves a fit parameter file (*.par).
    The file format is:
    - First line: number of components (n)
    - Next n lines: short names of components
    - Next n lines: full paths to the spectral files for each component
    
    This is a Python conversion of the IDL procedure AX_PAR_SAVE.
    
    Args:
        filename (str): The path to the .par file to save.
        n_components (int): The number of components.
        names (list): A list of component names.
        files (list): A list of component file paths.
        
    Returns:
        int: 1 on success, 0 on failure.
    """
    
    # Ensure the filename has a .par extension
    if not filename.lower().endswith('.par'):
        base, _ = os.path.splitext(filename)
        filename = base + '.par'
        
    # Validate inputs
    if not (isinstance(names, list) and isinstance(files, list) and
            len(names) == n_components and len(files) == n_components):
        print("Error: Length of 'names' and 'files' lists must match 'n_components'.")
        return 0

    try:
        # Determine common base directory for all components
        if files:
            abs_files = [os.path.abspath(f) for f in files]
            try:
                common_dir = os.path.commonpath(abs_files)
            except ValueError:
                common_dir = ""
            
            if common_dir and not common_dir.endswith(os.sep):
                common_dir += os.sep
        else:
            common_dir = ""

        with open(filename, 'w') as f:
            # 1. Write the number of components
            f.write(f"{n_components:.5f}\n")
            
            # 2. Write the common base directory
            f.write(f"{common_dir}\n")
            
            # 3. Write pairs of (Name, RelativeFile)
            for i in range(n_components):
                f.write(f"{names[i]}\n")
                # Write relative path or just filename if in common_dir
                f_path = files[i]
                if common_dir and f_path.startswith(common_dir):
                    rel_f = f_path[len(common_dir):]
                else:
                    rel_f = os.path.basename(f_path)
                f.write(f"{rel_f}\n")
                
        print(f"Successfully saved IDL-compatible parameter file: {filename}")
        return 1
        
    except Exception as e:
        print(f"An error occurred while saving the parameter file: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_par_save ---")
    
    # Define test data
    n = 3
    test_names = ["CompA", "CompB", "CompC"]
    test_files = ["/path/A.txt", "/path/B.txt", "C:\\data\\C.txt"]
    test_filename = "test_params_output.par"
    
    # Run the function
    success = ax_par_save(test_filename, n, test_names, test_files)
    
    if success:
        print("\nSave function executed successfully.")
        
        # Verify the file content
        try:
            with open(test_filename, 'r') as f:
                lines = f.readlines()
            
            assert int(lines[0].strip()) == n
            assert lines[1].strip() == test_names[0]
            assert lines[4].strip() == test_files[0]
            
            print("File content verified successfully.")
            print("\nTest passed.")
            
        except Exception as e:
            print(f"\nFile verification failed: {e}")
            
    else:
        print("\nTest failed.")
        
    # Cleanup
    if os.path.exists(test_filename):
        os.remove(test_filename)
