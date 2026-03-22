import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_readlist(list_file):
    """Reads a list of filenames from a file."""
    try:
        with open(list_file, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"Error reading list file: {e}")
        return []

def get_path(file1, list=None):
    """Placeholder for finding the correct path."""
    return os.path.dirname(file1) + os.sep

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def read_bnl(file):
    """Placeholder for reading a BNL/NSLS .nc file."""
    print(f"Reading BNL file: {file}")
    # Populate global state (sd) and return image structure
    AXIS_STATE['sd'] = {'wavelength': 1.75, 'dwell_time': 1.0} # 1.75 nm -> ~708 eV
    return {'t': '2d', 'd': np.random.rand(100, 100)}

def sav_als(data, file, scale=None):
    """Placeholder for saving in ALS ascii format."""
    print(f"Saving ALS file: {file}")
    if scale:
        print(f"  with scale factor: {scale}")
    return file

def ncdf2als(file=None, list_file=None, outlist=None, one=False, scale=None, delE=0.0):
    """
    Converts one or a series of NSLS image files (*.nc) into ALS ascii format (*.img).
    """
    
    if list_file:
        filename_list = stack_readlist(list_file)
    elif file:
        filename_list = [file]
    else:
        fltr = "*.nc" if one else "*.sl"
        initial_file = filedialog.askopenfilename(
            title="Select input file or list",
            filetypes=[("NC/SL files", fltr), ("All files", "*.*")]
        )
        if not initial_file: return
        
        if initial_file.lower().endswith('.sl'):
            filename_list = stack_readlist(initial_file)
            list_file = initial_file
        else:
            filename_list = [initial_file]
            
    if not filename_list:
        print("No files to process.")
        return
        
    # --- Resolve paths ---
    new_path = get_path(filename_list[0], list=list_file)
    if not new_path:
        print("Could not resolve file path.")
        return
        
    resolved_list = [os.path.join(new_path, os.path.basename(f)) for f in filename_list]
    
    # --- Prepare output list if requested ---
    out_f = None
    if outlist:
        base, _ = os.path.splitext(outlist)
        outlist_path = base + '.lst'
        try:
            out_f = open(outlist_path, 'w')
        except IOError as e:
            print(f"Error opening output list file: {e}")

    # --- Process files ---
    print(f"First file to process is {resolved_list[0]}")
    
    for f in resolved_list:
        print(f"Processing file: {f}")
        
        t = ax_name(f)
        ext = t[2]
        
        if ext.lower() != 'nc':
            print("  Skipping non-.nc file.")
            continue
            
        # Read the .nc file
        tmp = read_bnl(f)
        if not tmp: continue
        
        # Update metadata
        sd = AXIS_STATE.get('sd', {})
        energy = 12398.0 / sd.get('wavelength', 1.0) + delE
        sd['wavelength'] = 12398.0 / energy
        
        # Prepare for saving
        out_file = os.path.join(t[0], t[1] + '.img')
        
        # Save in ALS format
        sav_als(tmp, file=out_file, scale=scale)
        
        if out_f:
            out_f.write(os.path.basename(out_file) + '\n')
            
    if out_f:
        out_f.close()
        print(f"Wrote list file: {outlist_path}")
        
    print("Conversion complete.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ncdf2als ---")
    
    # Create dummy files
    os.makedirs("test_ncdf", exist_ok=True)
    nc_files = []
    for i in range(2):
        fname = os.path.join("test_ncdf", f"img_{i}.nc")
        with open(fname, "w") as f: f.write("dummy nc data")
        nc_files.append(os.path.basename(fname))
        
    list_file = "test.sl"
    with open(list_file, "w") as f:
        f.write("\n".join(nc_files))
        
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: list_file
    
    # Run the function
    ncdf2als(outlist="output.lst")
    
    # Verify output
    # This test primarily checks the flow and that the save function is called.
    # A real test would check the content of the saved files.
    
    # Cleanup
    import shutil
    if os.path.exists("test_ncdf"): shutil.rmtree("test_ncdf")
    if os.path.exists(list_file): os.remove(list_file)
    if os.path.exists("output.lst"): os.remove("output.lst")
    
    print("\nTest complete.")
