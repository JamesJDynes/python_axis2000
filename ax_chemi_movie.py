import os
import tkinter as tk
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def axis_log(message):
    print(f"LOG: {message}")

def read_sdf(file, **kwargs):
    """Placeholder for reading SDF file."""
    print(f"Reading SDF file: {file}")
    # Return a dummy filename for the converted file
    t = ax_name(file)
    return os.path.join(t[0], f"{t[1]}.ncb")

def ax_convert_to_odc(stack=None, roi_io=None, ecal=None):
    """Placeholder for OD conversion."""
    print(f"Converting {stack} to ODC...")
    t = ax_name(stack)
    return os.path.join(t[0], f"{t[1]}_odc.ncb")

def ax_par_load(file, silent=False):
    """Placeholder for loading parameter file."""
    print(f"Loading parameters from {file}")
    # Return dummy data
    return {'n': 3, 'names': ['CompA', 'CompB', 'CompC']}

def ax_svd(**kwargs):
    """Placeholder for SVD analysis."""
    print("Running SVD analysis...")

def ax_chemi_movie(file=None, overwrite=False, verbose=False, axis=False):
    """
    Processes a list of stacks in a macro fashion to generate time or
    potential series of component maps and color composites.
    """
    
    # --- Get and Read Parameter File ---
    if not file:
        file = pickfile2(title="Select Macro File", filetypes=[("List files", "*.lst"), ("All files", "*.*")])
        
    if not file or not os.path.exists(file):
        axis_log(f"{file or 'No file'} not found. AX_CHEMI_MOVIE terminated")
        return

    # --- Parse Parameters ---
    params = {}
    stack_files = []
    
    try:
        with open(file, 'r') as f:
            # Read parameters until 'end'
            for line in f:
                line = line.strip()
                if not line or line.startswith(';'): continue
                if line.lower() == 'end': break
                
                parts = line.split(maxsplit=1)
                if len(parts) == 2:
                    key, value = parts
                    params[key] = value
                    if verbose: print(f"{key} = {value}")
            
            # Read stack files
            for line in f:
                line = line.strip()
                if line and not line.startswith(';'):
                    stack_files.append(line)
                    
    except Exception as e:
        print(f"Error reading macro file: {e}")
        return

    n_stacks = len(stack_files)
    print(f"In {file}, there are {n_stacks} stacks")
    
    if verbose:
        print('\n######## STACK FILES #########')
        for i, s_file in enumerate(stack_files):
            print(f"{i+1}  {s_file}")

    # --- Process Stacks ---
    
    # Get number of components from coeff file
    coeff_file = params.get('coeff')
    if not coeff_file:
        print("Error: 'coeff' parameter file not specified in macro.")
        return
        
    pars = ax_par_load(coeff_file, silent=True)
    n_comps = pars.get('n', 0)
    comp_names = pars.get('names', [])
    
    # Prepare stack list files for component maps if needed
    map_copy_path = params.get('map_copy')
    map_name = params.get('map_name', 'map')
    sl_files = []
    if map_copy_path:
        sl_files = [os.path.join(map_copy_path, f"{map_name}_{name}.sl") for name in comp_names]
        print("Will generate stack lists:", sl_files)

    stack_odc_names = [""] * n_stacks
    
    for i, stack_path in enumerate(stack_files):
        print('#############')
        t = ax_name(stack_path)
        file_short = t[1]
        
        # 1. Convert to NCB format (simulated)
        ncb_file = read_sdf(stack_path, channel=1, auto_save=True, silent=True)
        t_ncb = ax_name(ncb_file)
        print(f"{file_short} converted to {t_ncb[1]}.{t_ncb[2]}")
        
        # 2. Convert to ODC (Optical Density Corrected)
        odc_file = ax_convert_to_odc(stack=ncb_file, roi_io=params.get('roi_io'), ecal=params.get('ecal'))
        t_odc = ax_name(odc_file)
        stack_odc_names[i] = t_odc[1] # Store base name
        print(f"{t_ncb[1]} converted to OD; wrote to {t_odc[1]}.{t_odc[2]}")
        
        # 3. Run SVD
        map_name_t = f"{t_odc[1]}_{map_name}"
        ax_svd(
            stack=odc_file,
            coeff=coeff_file,
            map_clip=params.get('map_clip', 'N'),
            map_name=map_name_t,
            map_copy=map_copy_path,
            overwrite=True,
            no_res_stack=True,
            silent=True,
            axis=axis
        )
        print(f"{t_odc[1]} converted to {map_name_t} component maps")
        
        if axis:
            axis_log(f"{t[1]} converted to maps")

    # --- Write Component Stack Lists ---
    if map_copy_path:
        for i in range(n_comps):
            sl_file_path = sl_files[i]
            print(f"opening stack list file {sl_file_path}")
            try:
                with open(sl_file_path, 'w') as f:
                    f.write(f"{map_copy_path}\n")
                    for j in range(n_stacks):
                        # Construct map filename
                        map_j = f"{stack_odc_names[j]}_{map_name}_{comp_names[i].strip()}.axb"
                        f.write(f"{map_j}\n")
                        print(map_j)
            except Exception as e:
                print(f"Error writing stack list {sl_file_path}: {e}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy macro file and data files
    os.makedirs("test_data/stack1", exist_ok=True)
    os.makedirs("test_data/stack2", exist_ok=True)
    
    macro_file = "test_macro.lst"
    with open(macro_file, "w") as f:
        f.write("; Macro parameters\n")
        f.write("coeff dummy_coeffs.par\n")
        f.write("map_name test_map\n")
        f.write("map_copy test_output/\n")
        f.write("end\n")
        f.write("; Stack files\n")
        f.write("test_data/stack1/stack1.sdf\n")
        f.write("test_data/stack2/stack2.sdf\n")
        
    print("--- Testing ax_chemi_movie ---")
    
    # Mock file dialog to return our macro file
    pickfile2 = lambda **kwargs: macro_file
    
    ax_chemi_movie(file=macro_file, verbose=True)
    
    # Cleanup
    import shutil
    if os.path.exists("test_data"): shutil.rmtree("test_data")
    if os.path.exists("test_output"): shutil.rmtree("test_output")
    if os.path.exists(macro_file): os.remove(macro_file)
    
    print("\nTest complete.")
