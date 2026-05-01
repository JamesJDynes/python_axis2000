import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    n_cols, n_rows, n_energies = 50, 60, 10
    stack = np.random.rand(n_cols, n_rows, n_energies)
    ev = np.linspace(280, 300, n_energies)
    AXIS_STATE['image_stack'] = stack
    AXIS_STATE['ev'] = ev
    # ... and other metadata ...

def spc_load(file=None, silent=False):
    """Placeholder for loading a spectrum file."""
    print(f"Loading spectrum from: {file}")
    x = np.linspace(280, 300, 100)
    d = np.exp(-(x - (285 + np.random.rand()*5))**2)
    return {'t': '1d', 'x': x, 'd': d, 'dl': os.path.basename(file)}

def ax_par_load(file, silent=False):
    """Placeholder for loading a parameter file."""
    return {'n': 2, 'names': ['CompA', 'CompB'], 'files': ['a.txt', 'b.txt']}

def ax_sort_mono(d, axis=False): return d
def get_num(prompt, val, **kwargs): return val
def get_text(prompt, val, **kwargs): return val
def axis_log(msg): print(f"LOG: {msg}")
def axb_save(data, file, **kwargs): print(f"Saving AXB: {file}")
def stack_wb(file): print(f"Writing stack: {file}")
def PlotBuf(buf): print(f"Plotting buffer {buf}")
def HANDLE_VALUE(buf, data, **kwargs): AXIS_STATE['Data'][buf] = data

def ax_svd(axis=False, coeff=None, images=None, stack=None, **kwargs):
    """
    Performs Singular Value Decomposition (SVD) on a stack of images.
    """
    
    print('\nSingular value decomposition image analysis')
    print('-------------------------------------------')
    
    # --- Load Image Data ---
    if stack:
        stack_rb(stack)
        image_stack = AXIS_STATE.get('image_stack')
        svd_e = AXIS_STATE.get('ev')
        nx, ny, nimg = image_stack.shape
        # Reshape for SVD: (n_images, n_pixels)
        od_flat = image_stack.reshape(nx * ny, nimg).T
    else:
        # Simplified logic for non-stack input
        print("Error: This version requires a pre-loaded stack file.")
        return

    # --- Load Component Reference Spectra ---
    if not coeff:
        coeff = filedialog.askopenfilename(title='Select fit parameter file', filetypes=[("PAR files", "*.par")])
    
    if not coeff:
        print("SVD requires a component reference file.")
        return
        
    pars = ax_par_load(coeff, silent=True)
    ncomp = pars.get('n', 0)
    comp_names = pars.get('names', [])
    comp_files = pars.get('files', [])
    
    # --- Interpolate reference spectra to the stack's energy axis ---
    A = np.zeros((ncomp, nimg))
    for i in range(ncomp):
        tmp = spc_load(file=comp_files[i], silent=True)
        tmp = ax_sort_mono(tmp, axis=True)
        # Interpolate component spectrum to the energies of the image stack
        A[i, :] = np.interp(svd_e, tmp['x'], tmp['d'])
        
    # --- Execute SVD ---
    # The core of the SVD analysis is solving A*x = B for x, where B is the
    # spectrum at a single pixel. This can be done for all pixels at once.
    # We want to solve A.T * C = OD_flat.T for C, where C are the component maps.
    
    print("Performing SVD...")
    # Use numpy's least-squares solver, which is robust and often uses SVD internally.
    # This finds the coefficients (component maps) that best reconstruct the data.
    comp_maps_flat, residuals, rank, s = np.linalg.lstsq(A.T, od_flat, rcond=None)
    
    # Reshape the flat component maps back into 2D images
    comp_maps = comp_maps_flat.reshape(ncomp, nx, ny)
    
    # --- Output Component Maps ---
    rootname = get_text(prompt="Root name for maps", val=os.path.splitext(stack)[0])
    
    for i in range(ncomp):
        map_data = comp_maps[i, :, :]
        
        s = {
            't': '2d', 
            'x': np.arange(nx), # Simplified axes
            'y': np.arange(ny), 
            'd': map_data, 
            'dl': f"{comp_names[i]} SVD {os.path.basename(stack)}"
        }
        
        filename = f"{rootname}_{comp_names[i]}.axb"
        axb_save(s, file=filename, overwrite=True)
        
        if axis:
            buf_num = i + 4 # Start plotting from buffer 4
            HANDLE_VALUE(buf_num, s, set_val=True)
            PlotBuf(buf_num)
            
    print("SVD analysis complete.")

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_svd ---")
    
    # Mock the state and dialogs
    AXIS_STATE['Data'] = [None] * 10
    filedialog.askopenfilename = lambda **kwargs: "dummy_stack.ncb"
    get_text = lambda **kwargs: "test_output"
    
    # Run the function
    ax_svd(axis=True, stack="dummy_stack.ncb", coeff="dummy_params.par")
    
    print("\nTest complete. Check log for saved files.")
