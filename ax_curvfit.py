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

def spc_load(file=None):
    """Placeholder for loading spectral data."""
    print(f"Loading spectrum from {file if file else 'user selection'}")
    # Return dummy data
    x = np.linspace(0, 10, 100)
    return {'t': '1d', 'x': x, 'd': np.sin(x) + 0.5*np.cos(x), 'dl': 'Test Spectrum', 'dn': np.sin(x)}

def ax_par_load(file):
    """Placeholder for loading parameter file."""
    print(f"Loading parameters from {file}")
    return {}

def ax_par_save(file, ncomp, names, files):
    """Placeholder for saving parameter file."""
    print(f"Saving parameters to {file}")

def ax_sort_mono(spc, axis=False):
    """Ensures spectrum x-axis is monotonic."""
    if np.any(np.diff(spc['x']) <= 0):
        sort_idx = np.argsort(spc['x'])
        spc['x'] = spc['x'][sort_idx]
        spc['d'] = spc['d'][sort_idx]
    return spc

def PlotBuf(buf_num):
    print(f"Plotting buffer {buf_num}")

def HANDLE_VALUE(handle, value, set_val=False):
    if set_val:
        AXIS_STATE['Data'][handle] = value

# --- Optimization Functions ---
def objective_function(x, A, b):
    """
    Objective function for minimization: sum of squared residuals.
    A: Matrix of reference spectra (n_components x n_points)
    b: Target spectrum (n_points)
    x: Coefficients (n_components)
    """
    fit = np.dot(x, A)
    residuals = fit - b
    return np.sum(residuals**2)

def ax_curvfit(spc=None, axis=False, help_flag=False, coeff=None, set_start=False, pos_only=False, limits=None):
    """
    Fits a spectrum to a set of reference spectra using optimization.
    """
    
    if help_flag:
        print('AX_CURVFIT')
        print('Fits a spectrum to a set of reference spectra using optimization.')
        return

    axis_on = axis or (AXIS_STATE.get('Axis_ID') is not None)
    print(' \n Curve fit analysis by CG_Optimize')
    print(' -------------------------------------------')

    # Get the spectrum to be fit
    if spc is None:
        if axis_on:
            # In a real app, update UI prompt
            pass
        spc = spc_load()
        if not spc: return

    # Define coefficients/components
    ncomp = 0
    comp_names = []
    comp_files = []

    if not coeff:
        if messagebox.askyesno("Question", "Read fit parameter file ?"):
            par_file = pickfile2(title='Select fit parameter file', filetypes=[("Parameter files", "*.par")])
            if par_file: coeff = par_file

    if coeff:
        pars = ax_par_load(coeff)
        if pars:
            ncomp = pars.get('n', 0)
            comp_names = pars.get('names', [])
            comp_files = pars.get('files', [])
        else:
            coeff = None 

    if not coeff:
        ncomp = int(get_num(prompt='Number of components', val=ncomp))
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

    # Check for monotonic data
    spc = ax_sort_mono(spc)

    # Read reference spectra and interpolate
    # A will hold the reference spectra interpolated to spc.x
    # Shape: (ncomp, n_points)
    n_points = len(spc['x'])
    A = np.zeros((ncomp, n_points))
    
    for i in range(ncomp):
        tmp = spc_load(file=comp_files[i])
        tmp = ax_sort_mono(tmp)
        
        # Interpolate
        A[i, :] = np.interp(spc['x'], tmp['x'], tmp['d'])
        
        if axis_on:
            cur_buf = i + 1
            stmp = {'t': '1d', 'x': spc['x'], 'd': A[i, :], 'dl': comp_names[i]}
            HANDLE_VALUE(cur_buf, stmp, set_val=True)
            PlotBuf(cur_buf)

    # Define starting coefficients
    xp = np.zeros(ncomp)
    if set_start:
        for i in range(ncomp):
            xp[i] = get_num(prompt=f"{comp_names[i]} start value", val=0)

    # Optimization parameters
    tol = 1e-20
    # tol = get_num(prompt='tolerance', val=tol) # Optional user input

    if not pos_only:
        if messagebox.askyesno("Question", "Force only positive values ?"):
            pos_only = True

    bounds = None
    if not limits and not pos_only:
        if messagebox.askyesno("Question", "Set limits ?"):
            lower = get_num(prompt='lower limit')
            upper = get_num(prompt='upper limit')
            if lower > upper: lower, upper = upper, lower
            bounds = [(lower, upper)] * ncomp
    elif pos_only:
        bounds = [(0, None)] * ncomp

    # Perform Optimization
    print("Optimizing...")
    res = minimize(objective_function, xp, args=(A, spc['d']), 
                   method='L-BFGS-B', bounds=bounds, tol=tol)
    
    xp_fit = res.x
    
    # Compute fit and residuals
    fit_d = np.dot(xp_fit, A)
    res_d = spc['d'] - fit_d
    
    print(f"Optimization success: {res.success}")
    print(f"Message: {res.message}")
    print(f"Fit components: {xp_fit}")
    
    # Output results
    if axis_on:
        # Store fit components
        offset = 1
        total_fit = np.zeros(n_points)
        
        for i in range(ncomp):
            cur_buf = i + offset
            comp_d = xp_fit[i] * A[i, :]
            total_fit += comp_d
            
            s = spc.copy()
            s['d'] = comp_d
            s['dl'] = f"{xp_fit[i]:.3g} * {comp_names[i]}"
            
            HANDLE_VALUE(cur_buf, s, set_val=True)
            PlotBuf(cur_buf)
            
        # Output total fit
        cur_buf += 1
        s_fit = spc.copy()
        s_fit['d'] = total_fit
        s_fit['dl'] = f"FIT of {spc.get('dl', 'data')}"
        HANDLE_VALUE(cur_buf, s_fit, set_val=True)
        PlotBuf(cur_buf)
        
        # Output residuals to buffer 0
        cur_buf = 0
        s_res = spc.copy()
        s_res['d'] = res_d
        s_res['dl'] = 'residual of fit'
        HANDLE_VALUE(cur_buf, s_res, set_val=True)
        PlotBuf(cur_buf)
        
    else:
        # Standalone plotting (using matplotlib if available)
        try:
            import matplotlib.pyplot as plt
            plt.figure()
            plt.plot(spc['x'], spc['d'], label='Data')
            plt.plot(spc['x'], fit_d, label='Fit')
            plt.plot(spc['x'], res_d, label='Residual')
            plt.legend()
            plt.show()
        except ImportError:
            print("Matplotlib not available for standalone plotting.")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_curvfit ---")
    # This function is highly interactive. Running it will open dialogs.
    # ax_curvfit()
    print("Run ax_curvfit() to start the interactive fitting process.")
