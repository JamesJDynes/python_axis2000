import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
from scipy.optimize import minimize

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def get_text(prompt='', val='', group=None):
    res = simpledialog.askstring("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_name(path):
    import os
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def stack_readlist(list_file):
    """Placeholder for reading a stack list."""
    print(f"Reading stack list from {list_file}")
    return ["file1.axb", "file2.axb"]

def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data: (cols, rows, energies)
    n_cols, n_rows, n_energies = 50, 50, 10
    ev = np.linspace(280, 300, n_energies)
    stack = np.random.rand(n_cols, n_rows, n_energies)
    return stack, ev

def axis_read_image(file=None):
    """Placeholder for reading an image."""
    print(f"Reading image {file}")
    nx, ny = 50, 50
    return {'t': '2d', 'x': np.arange(nx), 'y': np.arange(ny), 'd': np.random.rand(nx, ny)}

def ax_par_load(file):
    """Placeholder for loading parameter file."""
    print(f"Loading parameters from {file}")
    return {}

def ax_par_save(file, ncomp, names, files):
    """Placeholder for saving parameter file."""
    print(f"Saving parameters to {file}")

def spc_load(file=None):
    """Placeholder for loading spectral data."""
    print(f"Loading spectrum from {file}")
    # Return dummy data
    x = np.linspace(280, 300, 10)
    return {'t': '1d', 'x': x, 'd': np.random.rand(10), 'dl': 'Test Spectrum'}

def ax_sort_mono(spc, axis=False):
    """Ensures spectrum x-axis is monotonic."""
    if np.any(np.diff(spc['x']) <= 0):
        sort_idx = np.argsort(spc['x'])
        spc['x'] = spc['x'][sort_idx]
        spc['d'] = spc['d'][sort_idx]
    return spc

def axb_save(data, file=None):
    print(f"Saving AXB to {file}")
    return file

def stack_wb(file, data):
    print(f"Writing binary stack to {file}")

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def ax_order(data):
    return data

# --- Optimization Functions ---

def objective_function(x, A, b):
    """
    Objective function for minimization: sum of squared residuals.
    A: Matrix of reference spectra (n_components x n_energies)
    b: Target spectrum at a pixel (n_energies)
    x: Coefficients (n_components)
    """
    # fit = sum(x[i] * A[i]) -> x @ A
    fit = np.dot(x, A)
    residuals = fit - b
    return np.sum(residuals**2)

def ax_cgo(axis=False, comp_images=None, coeff=None, help_flag=False, images=None, stack=None, verbose=False):
    """
    Generates component maps by using pixel-by-pixel conjugate gradient optimization curve fitting.
    """
    
    if help_flag:
        print('AX_CGO')
        print('Executes conjugate gradient optimization procedure to generate component thickness maps')
        return

    axis_on = axis or (AXIS_STATE.get('Axis_ID') is not None)
    print(' ')
    print(' Image sequence analysis by conjugate gradient optimization (CGO) fits')
    print(' --------------------------------------------------------------------------------')
    print(' Input data - images')

    image_list = []
    svd_e = []
    nimg = 0
    nx, ny = 0, 0
    od = None # Optical Density stack (nimg, nx, ny)
    xd, yd = None, None
    data_path = ""
    stackname_short = ""

    # --- Load Images ---
    if images:
        # Read image list
        if not os.path.exists(images):
            images = pickfile2(title='File with list of images', filetypes=[("Stack List", "*.sl"), ("All files", "*.*")])
        
        if images:
            image_list = stack_readlist(images)
            nimg = len(image_list)
            svd_e = np.zeros(nimg)

    if stack:
        # Read binary stack
        if not os.path.exists(stack):
            stack = pickfile2(title='Select stack file', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
            
        if stack:
            image_stack, ev = stack_rb(stack)
            # image_stack shape: (cols, rows, energies) -> (nx, ny, nimg)
            # IDL code transposes to (nimg, nx, ny) for 'od'
            nx, ny, nimg = image_stack.shape
            od = np.transpose(image_stack, (2, 0, 1)) # (nimg, nx, ny)
            svd_e = ev
            
            t = ax_name(stack)
            data_path = t[0]
            stackname_short = t[1]
            
            # Dummy xd, yd
            xd = np.arange(nx)
            yd = np.arange(ny)

    if od is None:
        # Image-by-image read in
        if nimg == 0:
            nimg = int(get_num(prompt='Number of images', val=0))
            if nimg <= 0: return
            
        svd_e = np.zeros(nimg)
        image_list = [""] * nimg
        
        # Read first image
        file = pickfile2(title='OD image 1', filetypes=[("AXB files", "*.axb"), ("All files", "*.*")])
        if not file: return
        image_list[0] = file
        
        t = ax_name(file)
        data_path = t[0]
        
        s = axis_read_image(file=file)
        # svd_e[0] = ... (energy from metadata)
        
        nx = len(s['x'])
        ny = len(s['y'])
        xd = s['x']
        yd = s['y']
        
        od = np.zeros((nimg, nx, ny))
        od[0, :, :] = s['d']
        
        for i in range(1, nimg):
            # In a real loop, prompt for each file or use list
            # For simplicity in conversion, assuming list or prompt
            pass # Placeholder loop

    # --- Load Coefficients (Reference Spectra) ---
    print(' Input data - intensity coefficients')
    
    ncomp = 0
    comp_names = []
    comp_files = []
    
    if not coeff:
        if messagebox.askyesno("Question", "Read fit parameter file ?"):
            coeff = pickfile2(title='Select fit parameter file', filetypes=[("Parameter files", "*.par")])

    if coeff:
        pars = ax_par_load(coeff)
        if pars:
            ncomp = pars.get('n', 0)
            comp_names = pars.get('names', [])
            comp_files = pars.get('files', [])
        else:
            coeff = None

    if not coeff:
        ncomp = int(get_num(prompt='Number of components', val=0))
        if ncomp <= 0: return
        
        comp_names = [''] * ncomp
        comp_files = [''] * ncomp
        
        for i in range(ncomp):
            comp_files[i] = pickfile2(title=f'Spectrum of component {i}', filetypes=[("Text files", "*.txt")])
            if not comp_files[i]: return
            
            tmp = spc_load(file=comp_files[i])
            default_name = tmp.get('dl', f'Comp {i}')
            comp_names[i] = get_text(prompt=f'short name of component {i+1}', val=default_name)

        # Save parameters?
        if messagebox.askyesno("Question", "Save fit parameter file?"):
             par_file = filedialog.asksaveasfilename(defaultextension=".par", filetypes=[("Parameter files", "*.par")])
             if par_file:
                 ax_par_save(par_file, ncomp, comp_names, comp_files)

    # Interpolate reference spectra to stack energy scale
    # A will hold the reference spectra interpolated to svd_e
    # Shape: (ncomp, nimg)
    A = np.zeros((ncomp, nimg))
    
    for i in range(ncomp):
        tmp = spc_load(file=comp_files[i])
        tmp = ax_sort_mono(tmp)
        
        # Interpolate
        # Note: svd_e must be monotonic for simple interp, usually is
        A[i, :] = np.interp(svd_e, tmp['x'], tmp['d'])
        
        if axis_on:
            cur_buf = i + 1
            stmp = {'t': '1d', 'x': svd_e, 'd': A[i, :], 'dl': f"interp {comp_names[i]}"}
            AXIS_STATE['Data'][cur_buf] = stmp
            PlotBuf(cur_buf)

    # --- Optimization Setup ---
    xp_start = np.zeros(ncomp)
    
    pos_only = False
    if messagebox.askyesno("Question", "Force only positive values ?"):
        pos_only = True
        
    bounds = None
    if not pos_only:
        if messagebox.askyesno("Question", "Set limits ?"):
            lower = get_num(prompt='lower limit')
            upper = get_num(prompt='upper limit')
            bounds = [(lower, upper)] * ncomp
    elif pos_only:
        bounds = [(0, None)] * ncomp
        
    tol = 1e-10
    # tol = get_num(prompt='Tolerance', val=tol)

    # --- Pixel-by-Pixel Optimization ---
    print("Starting pixel-by-pixel CGO...")
    # In a real app, set hourglass cursor
    
    comp_map = np.zeros((ncomp, nx, ny))
    
    # This loop can be slow in Python. 
    # For performance, one might use vectorized operations if possible (e.g. linear least squares)
    # But CGO implies non-linear or constrained optimization which is harder to vectorize fully with scipy.optimize.
    # We'll stick to the loop structure for fidelity to the algorithm.
    
    for x in range(nx):
        if x % 10 == 0: print(f"Line {x} of {nx}")
        for y in range(ny):
            # Extract spectrum at this pixel
            pixel_spectrum = od[:, x, y]
            
            # Optimize
            # Using L-BFGS-B for bounds support
            res = minimize(objective_function, xp_start, args=(A, pixel_spectrum), 
                           method='L-BFGS-B', bounds=bounds, tol=tol)
            
            comp_map[:, x, y] = res.x

    # --- Output ---
    print(' Output - component maps')
    
    rootname = stackname_short
    if not rootname:
        rootname = get_text(prompt='Root name for maps', val='map')
        
    # Save component maps
    for i in range(ncomp):
        tmp_map = comp_map[i, :, :]
        s = {'t': '2d', 'x': xd, 'y': yd, 'd': tmp_map, 'dl': f"{comp_names[i]} CGO {stackname_short}"}
        filename = f"{rootname}_{comp_names[i]}.axb"
        axb_save(s, file=filename)
        
        if axis_on:
            offset = 5 if ncomp == 4 else 4
            if ncomp > 4: offset = 1
            cur_buf = i + offset
            AXIS_STATE['Data'][cur_buf] = s
            PlotBuf(cur_buf)

    # --- Residuals ---
    # Calculate fit stack: fit = sum(coeff * ref_spectrum)
    # fit_stack shape: (nx, ny, nimg)
    # A shape: (ncomp, nimg)
    # comp_map shape: (ncomp, nx, ny)
    
    # We want fit[x, y, :] = sum_i (comp_map[i, x, y] * A[i, :])
    # This is a tensor contraction.
    # 'ijk, jl -> kli' ?
    # i=ncomp, j=nx, k=ny, l=nimg? No.
    # comp_map: (i, x, y)
    # A: (i, e)
    # fit: (x, y, e)
    # fit[x, y, e] = sum_i (comp_map[i, x, y] * A[i, e])
    # Einstein summation: 'ixy, ie -> xye'
    
    fit_stack = np.einsum('ixy, ie -> xye', comp_map, A)
    
    # od was (nimg, nx, ny) -> transpose to (nx, ny, nimg) for subtraction
    od_transposed = np.transpose(od, (1, 2, 0))
    
    residual_stack = od_transposed - fit_stack
    
    if messagebox.askyesno("Question", "save residuals stack?"):
        filename = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")])
        if filename:
            stack_wb(filename, residual_stack)

    # Chi-square map (RMS residual)
    # sum over energy (axis 2)
    chisq = np.sqrt(np.sum(residual_stack**2, axis=2)) / (nimg - 1)
    
    s_chi = {'t': '2d', 'x': xd, 'y': yd, 'd': chisq, 'dl': f"residuals CGO {stackname_short}"}
    filename_chi = f"{rootname}_chi.axb"
    axb_save(s_chi, file=filename_chi)
    
    if axis_on:
        cur_buf = 9
        AXIS_STATE['Data'][cur_buf] = s_chi
        PlotBuf(cur_buf)

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_cgo ---")
    # ax_cgo(stack="test.ncb")
    print("Run ax_cgo() to start.")
