import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axb_load(file):
    print(f"Loading AXB file: {file}")
    x = np.linspace(280, 300, 101)
    y = np.linspace(0, 10, 51)
    d = np.random.rand(101, 51)
    return {'t': '2d', 'x': x, 'y': y, 'd': d, 'dl': os.path.basename(file)}

def spc_load(file):
    print(f"Loading spectrum file: {file}")
    x = np.linspace(280, 300, 101)
    d = np.exp(-((x - 285)**2) / 5**2)
    return {'t': '1d', 'x': x, 'd': d, 'dl': os.path.basename(file)}

def ax_par_load(file):
    print(f"Loading parameter file: {file}")
    return {'n': 2, 'names': ['CompA', 'CompB'], 'files': ['a.txt', 'b.txt']}

def ax_par_save(file, n, names, files):
    print(f"Saving parameter file: {file}")

def get_num(prompt, val, **kwargs):
    return simpledialog.askfloat("Input", prompt, initialvalue=val)

def get_text(prompt, val, **kwargs):
    return simpledialog.askstring("Input", prompt, initialvalue=val)

def axis_log(message): print(f"LOG: {message}")
def PlotBuf(buf): print(f"Plotting buffer {buf}")
def HANDLE_VALUE(buf, data, **kwargs): AXIS_STATE['Data'][buf] = data
def spc_save(data, file, **kwargs): print(f"Saving spectrum: {file}")
def axb_save(data, file, **kwargs): print(f"Saving AXB: {file}")

def line_fit(axis=False, coeff=None, verbose=False):
    """
    Fits spectra at each point along a line scan to a sum of model spectra.
    """
    
    # --- Read Linescan Data ---
    file = filedialog.askopenfilename(title="Select Linescan file", filetypes=[("AXB files", "*.axb")])
    if not file: return
    
    tmp_ls = axb_load(file=file)
    base, _ = os.path.splitext(file)
    fileroot = get_text(prompt='Root name for output files', val=base)
    if not fileroot: return
    
    ev = tmp_ls['x'] # Energy axis
    
    # --- Define Component Spectra ---
    if not coeff:
        if messagebox.askyesno("Question", "Read fit parameter file?"):
            coeff = filedialog.askopenfilename(title="Select fit parameter file", filetypes=[("PAR files", "*.par")])
    
    if coeff:
        pars = ax_par_load(coeff)
        ncomp = pars.get('n', 0)
        comp_names = pars.get('names', [])
        comp_files = pars.get('files', [])
    else:
        # Manual input
        ncomp = get_num(prompt='Number of components', val=2)
        if not ncomp or ncomp < 1: return
        
        comp_names = []
        comp_files = []
        for i in range(int(ncomp)):
            cfile = filedialog.askopenfilename(title=f'Spectrum of component {i+1}', filetypes=[("Text files", "*.txt")])
            if not cfile: return
            comp_files.append(cfile)
            
            tmp_spc = spc_load(file=cfile)
            cname = get_text(prompt=f'Short name of component {i+1}', val=tmp_spc['dl'])
            comp_names.append(cname.strip())
            
        par_file = filedialog.asksaveasfilename(title="Name of fit parameter file", defaultextension=".par")
        if par_file:
            ax_par_save(par_file, ncomp, comp_names, comp_files)

    # --- Interpolate Models to Linescan Energy Axis ---
    model = np.zeros((ncomp, len(ev)))
    for i in range(ncomp):
        tmp = spc_load(file=comp_files[i])
        model[i, :] = np.interp(ev, tmp['x'], tmp['d'])
        
    # --- Perform Fitting ---
    print(f"Fitting spectrum at each pixel to {ncomp} components...")
    
    n_rows = len(tmp_ls['y']) # Number of points in the linescan
    
    # Prepare output arrays
    comp_coeffs = np.zeros((ncomp, n_rows))
    const = np.zeros(n_rows)
    chisq = np.zeros(n_rows)
    residual = np.zeros_like(tmp_ls['d'])
    
    # The model matrix 'x' for linear regression (shape: n_energies, n_components)
    # IDL REGRESS includes a constant term implicitly. Numpy's lstsq does not.
    # We add a column of ones to our model matrix to fit for a constant offset.
    X = np.vstack([model, np.ones(len(ev))]).T
    
    for i in range(n_rows):
        spectrum = tmp_ls['d'][:, i]
        
        # Solve the linear least squares problem: X * coeffs = spectrum
        # The result 'fit' will contain the coefficients for the models and the constant.
        fit, residuals_sum, rank, s = np.linalg.lstsq(X, spectrum, rcond=None)
        
        # Store results
        comp_coeffs[:, i] = fit[:-1] # Component coefficients
        const[i] = fit[-1] # Constant term
        
        # Chi-squared (sum of squared residuals)
        if residuals_sum.size > 0:
            chisq[i] = residuals_sum[0]
        else: # Perfect fit
            chisq[i] = 0
            
        # Calculate residual spectrum
        yfit = X @ fit
        residual[:, i] = spectrum - yfit
        
        if i % 10 == 0:
            axis_log(f"Line_fit: point {i} of {n_rows}")
            
    # --- Save and Display Results ---
    if axis:
        # Component maps (1D profiles)
        for i in range(ncomp):
            tmp = {'t': '1d', 'd': comp_coeffs[i, :], 'x': tmp_ls['y'], 'xl': 'position (um)', 'dl': comp_names[i]}
            spc_save(tmp, file=f"{fileroot}_{comp_names[i]}.txt")
            
        # Residual map (2D)
        tmp = {'t': '2d', 'd': residual, 'x': tmp_ls['x'], 'y': tmp_ls['y'], 'dl': 'residual'}
        axb_save(tmp, file=f"{fileroot}_res.axb")
        
        # Constant and Chi-square profiles
        tmp_const = {'t': '1d', 'd': const, 'x': tmp_ls['y'], 'xl': 'position (um)', 'dl': 'constant'}
        spc_save(tmp_const, file=f"{fileroot}_const.txt")
        
        tmp_chi = {'t': '1d', 'd': chisq, 'x': tmp_ls['y'], 'xl': 'position (um)', 'dl': 'chi-square'}
        spc_save(tmp_chi, file=f"{fileroot}_chi.txt")
        
        print("Results saved. In a real app, they would also be plotted to buffers.")

if __name__ == "__main__":
    # Test harness
    print("--- Testing line_fit ---")
    
    # This is a highly interactive function.
    # We will mock the dialogs to run a simulated test.
    
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: "dummy.axb" if "Linescan" in kwargs.get('title','') else "dummy_param.par"
    simpledialog.askstring = lambda *args, **kwargs: "test_output"
    
    # Run the function
    line_fit(axis=True)
    
    print("\nTest complete (flow check).")
