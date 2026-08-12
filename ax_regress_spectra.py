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
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os

from axis_com import AXIS_STATE
from axis_log import log
from plotbuf import PlotBuf
from spc_load import spc_load
from ax_par_load import ax_par_load
from ax_par_save import ax_par_save
from ax_sort_mono import ax_sort_mono
from pickfile2 import pickfile2

def set_digits(value, n):
    """Formats a float to n significant figures or decimal places."""
    return f"{value:.{n}g}"

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def get_text(prompt='', val='', group=None):
    res = simpledialog.askstring("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def ax_regress_spectra(spc=None, axis=False, help=False, coeff_file=None):
    """
    Fits a spectrum to a set of reference spectra using linear regression.
    """
    if help:
        print('AX_regress_spectra: Fits a spectrum to a set of reference spectra using linear regression.')
        return

    log('\nCurve fit analysis by linear regression')
    log('-------------------------------------------')

    # --- Get spectrum to fit ---
    if spc is None:
        spc = spc_load()
        if not spc or 'x' not in spc:
            return

    # --- Get reference components ---
    ncomp = 0
    comp_names = []
    comp_files = []

    if not coeff_file:
        if messagebox.askyesno("Question", "Use a fit parameter (.par) file?"):
            coeff_file = pickfile2(read=True, title='Select fit parameter file', filter='*.par', filetypes=[("PAR files", "*.par")])
            if not coeff_file: # Cancelled .par selection
                if not messagebox.askyesno("Question", "No file selected. Enter parameters manually?"):
                    return
        
    if coeff_file:
        pars = ax_par_load(coeff_file)
        if pars:
            ncomp = pars.get('n', 0)
            comp_names = pars.get('names', [])
            comp_files = pars.get('files', [])
        else:
            log(f"Error loading parameter file: {coeff_file}")
            return
    else:
        # MANUAL MODE
        ncomp = int(get_num(prompt='Number of components', val=2))
        if ncomp <= 0: return
        comp_names = [''] * ncomp
        comp_files = [''] * ncomp
        for i in range(ncomp):
            comp_files[i] = pickfile2(read=True, title=f'Spectrum for component {i+1}', filter='*.txt', filetypes=[("TXT files", "*.txt")])
            if not comp_files[i]: return
            # Default component name from the spectrum label
            tmp = spc_load(filename=comp_files[i])
            comp_names[i] = tmp.get('dl', f'Comp {i+1}')
        
        # Only ask to save as .par at the end of manual selection
        if messagebox.askyesno("Save Parameters", f"Save these {ncomp} components to a .par file for future use?"):
            par_file = pickfile2(write=True, title='Save fit parameter file', defaultextension=".par", filetypes=[("PAR files", "*.par")])
            if par_file:
                ax_par_save(par_file, ncomp, comp_names, comp_files)

    # --- Prepare data for regression ---
    spc = ax_sort_mono(spc)
    
    # A is the matrix of reference spectra, interpolated to the target spectrum's x-axis
    A = np.zeros((len(spc['x']), ncomp))
    
    for i in range(ncomp):
        log(f"Attempting to load component {i+1}: {comp_files[i]}")
        tmp = spc_load(filename=comp_files[i])
        
        if not tmp or 'x' not in tmp:
            log(f"Warning: Reference component {i+1} NOT found at: {comp_files[i]}")
            
            # Use Parent if possible to ensure dialog visibility
            parent = AXIS_STATE.get('master') # Master window if available
            msg = f"Reference component {i+1} ({comp_names[i]}) not found.\n\nPath tried:\n{comp_files[i]}\n\nWould you like to select the file manually?"
            
            if messagebox.askyesno("File Not Found", msg, parent=parent):
                 # Try to use the same directory as the missing file as starting point
                 initial_dir = os.path.dirname(comp_files[i]) if os.path.exists(os.path.dirname(comp_files[i])) else None
                 new_file = pickfile2(read=True, title=f"Select Spectrum for {comp_names[i]}", initialdir=initial_dir)
                 
                 if new_file:
                     log(f"User selected alternative file: {new_file}")
                     comp_files[i] = new_file
                     tmp = spc_load(filename=comp_files[i])
                 else:
                     log("User cancelled manual file selection.")
            else:
                 log("User declined manual file selection.")
            
            if not tmp or 'x' not in tmp:
                msg_err = f"Failed to load reference component {i+1}: {comp_names[i]}\n\nFitting aborted."
                messagebox.showerror("Fit Error", msg_err, parent=parent)
                log(f"Error: Fit aborted due to missing component {i+1}")
                return
        
        log(f"Successfully loaded component {i+1}: {comp_names[i]}")
        tmp = ax_sort_mono(tmp)
        # Interpolate to the energies of the spectrum being fit
        A[:, i] = np.interp(spc['x'], tmp['x'], tmp['d'])

    # --- Execute linear regression ---
    # Add a constant term to the matrix (IDL REGRESS includes this by default)
    A_with_const = np.hstack([A, np.ones((A.shape[0], 1))])
    y_vals = spc['d']
    
    # Solve A*x = b for x
    fit_coeffs, residuals, rank, s = np.linalg.lstsq(A_with_const, y_vals, rcond=None)
    
    coeffs = fit_coeffs[:-1]
    const = fit_coeffs[-1]
    
    # Calculate fitted curve
    fity = A_with_const @ fit_coeffs
    
    # Stats
    d_free = len(y_vals) - (ncomp + 1)
    if d_free > 0:
        chisquare = np.sum((y_vals - fity)**2) / d_free
    else:
        chisquare = 0.0
    
    # --- Report results ---
    log('--------------------------------------')
    log(f'Curve fit by linear regression: HEADER = {spc.get("dl", "")}')
    log('--------------------------------------')
    log(f'chi square = {set_digits(chisquare, 3)}')
    log('Fit components (coefficients):')
    for i in range(ncomp):
        log(f'  {comp_names[i]}: {set_digits(coeffs[i], 3)}')
    log(f'  const: {set_digits(const, 3)}')
    
    # --- Output to buffers ---
    if axis:
        spec_buf = AXIS_STATE.get('CurBuf', 1)
        # We do NOT overwrite spec_buf (Buffer 1) now.
        
        # 1. Components start at Buffer 2
        cur_buf = 2
        all_bufs = []
        
        for i in range(ncomp):
            if cur_buf > 9: break 
            if cur_buf == spec_buf: cur_buf += 1 # Skip original buffer
            if cur_buf > 9: break

            s = spc.copy()
            s['d'] = coeffs[i] * A[:, i]
            s['dl'] = f"{set_digits(coeffs[i], 2)} * {comp_names[i]}"
            AXIS_STATE['Data'][cur_buf] = s
            AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {s['dl']}"
            PlotBuf(cur_buf)
            all_bufs.append(cur_buf)
            cur_buf += 1
            
        # 2. Store constant component
        if cur_buf <= 9:
            if cur_buf == spec_buf: cur_buf += 1
            if cur_buf <= 9:
                s_const = spc.copy()
                s_const['d'] = np.full_like(spc['d'], const)
                s_const['dl'] = f"{set_digits(const, 3)} constant"
                AXIS_STATE['Data'][cur_buf] = s_const
                AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {s_const['dl']}"
                PlotBuf(cur_buf)
                all_bufs.append(cur_buf)
                cur_buf += 1

        # 3. Store residuals 
        final_res_buf = 0
        if cur_buf <= 9:
            if cur_buf == spec_buf: cur_buf += 1
            if cur_buf <= 9:
                res_spec = spc.copy()
                res_spec['d'] = y_vals - fity
                res_spec['dl'] = 'residual of fit'
                AXIS_STATE['Data'][cur_buf] = res_spec
                AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {res_spec['dl']}"
                PlotBuf(cur_buf)
                final_res_buf = cur_buf
                all_bufs.append(cur_buf)
                cur_buf += 1

        # 4. Store Total Fit at the end
        final_fit_buf = 0
        if cur_buf <= 9:
            if cur_buf == spec_buf: cur_buf += 1
            if cur_buf <= 9:
                fit_spec = spc.copy()
                fit_spec['d'] = fity
                fit_spec['dl'] = 'FIT of ' + spc.get('dl', '')
                AXIS_STATE['Data'][cur_buf] = fit_spec
                AXIS_STATE['Label'][cur_buf] = f" {cur_buf}  {fit_spec['dl']}"
                PlotBuf(cur_buf)
                final_fit_buf = cur_buf
                all_bufs.append(cur_buf)
        
        log(f"Results stored in buffers. Original in Buffer {spec_buf}, Fit in Buffer {final_fit_buf}, Residual in Buffer {final_res_buf}.")
        
        # --- Automatic Saving to Disk ---
        base_save_name = get_text("Base name for saving results (empty to skip):", "")
        if base_save_name:
            from ax_spc_save import ax_spc_save
            target_dir = os.path.dirname(spc.get('path', ''))
            if not target_dir or not os.path.isdir(target_dir):
                target_dir = AXIS_STATE.get('WritePath', os.getcwd())
            
            # 1. Save Total Fit
            if final_fit_buf > 0:
                fit_f = os.path.join(target_dir, f"{base_save_name}_fit.txt")
                ax_spc_save(AXIS_STATE['Data'][final_fit_buf], fit_f)
            
            # 2. Save Components
            for i in range(ncomp):
                # Search for the component buffer we just saved
                expected_label = f"{set_digits(coeffs[i], 2)} * {comp_names[i]}"
                for b in all_bufs:
                    s = AXIS_STATE['Data'][b]
                    if s and s.get('dl') == expected_label:
                        safe_name = comp_names[i].replace(' ', '_').replace('/', '_').replace('\\', '_')
                        comp_f = os.path.join(target_dir, f"{base_save_name}_{safe_name}.txt")
                        ax_spc_save(s, comp_f)
                        break
            
            # 3. Save Constant
            if final_fit_buf > 0: # just checking we actually did a fit
                for b in all_bufs:
                    s = AXIS_STATE['Data'][b]
                    if s and "constant" in s.get('dl', ''):
                        const_f = os.path.join(target_dir, f"{base_save_name}_const.txt")
                        ax_spc_save(s, const_f)
                        break
            
            # 4. Save Residuals
            if final_res_buf > 0:
                resid_f = os.path.join(target_dir, f"{base_save_name}_resid.txt")
                ax_spc_save(AXIS_STATE['Data'][final_res_buf], resid_f)
            
            log(f"Results saved to directory: {target_dir}")

        # Return list including original (spec_buf) for overlay
        return [spec_buf] + all_bufs
    return []

if __name__ == "__main__":
    # If run standalone, it will use its own tkinter instance or might fail if AXIS_STATE not init
    pass
