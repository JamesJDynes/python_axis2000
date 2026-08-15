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
import copy
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
from scipy.optimize import nnls

def run_svd_stack_mapping(stack, ref_spectra, pos_only=False, swap_nx_ny=False):
    """
    Performs Singular Value Decomposition / Linear Component Mapping on a 3D image stack.
    
    Parameters:
        stack (dict): Stack object containing 'd' (nx, ny, nz), 'z', 'x', 'y'.
        ref_spectra (list): List of 1D spectrum dicts ('x', 'd', 'dl', etc.).
        pos_only (bool): If True, enforces non-negative component abundances (NNLS).
        swap_nx_ny (bool): If True, transposes spatial dimensions for fit.
        
    Returns:
        tuple: (maps, rms_map, ref_names)
            maps: numpy array of shape (n_refs, nx, ny)
            rms_map: numpy array of shape (nx, ny)
            ref_names: list of spectrum label strings
    """
    stack_d = stack['d'] # (nx, ny, nz)
    stack_z = stack['z']
    nx, ny, nz = stack_d.shape

    if swap_nx_ny:
        flat = stack_d.flatten(order='F')
        stack_d = flat.reshape((ny, nx, nz), order='F')
        nx, ny = ny, nx

    n_refs = len(ref_spectra)
    A = np.zeros((nz, n_refs))
    ref_names = []

    for i, spec in enumerate(ref_spectra):
        ref_x = spec['x']
        ref_y = spec['d']
        name = spec.get('dl', f'Ref {i+1}')
        ref_names.append(name)

        # Interpolate reference spectrum onto stack energy grid
        A[:, i] = np.interp(stack_z, ref_x, ref_y)

    S_flat = stack_d.reshape((nx * ny, nz), order='F')

    if pos_only:
        # Non-negative least squares per pixel
        c = np.zeros((n_refs, nx * ny))
        for p in range(nx * ny):
            sol, _ = nnls(A, S_flat[p, :])
            c[:, p] = sol
    else:
        # Standard SVD / linear least squares
        c, residuals, rank, s = np.linalg.lstsq(A, S_flat.T, rcond=None)

    maps = c.reshape((n_refs, nx, ny), order='F')

    # Calculate Residual Map (RMS error per pixel)
    recon = np.dot(A, c)
    diff = S_flat.T - recon
    rms = np.sqrt(np.mean(diff**2, axis=0))
    rms_map = rms.reshape((nx, ny), order='F')

    return maps, rms_map, ref_names


class SVDDialog(tk.Toplevel):
    """Dialog to configure SVD component mapping parameters."""
    def __init__(self, parent, stack, ref_spectra, callback):
        super().__init__(parent)
        self.title("Singular Value Decomposition (SVD) Mapping")
        self.stack = stack
        self.ref_spectra = ref_spectra
        self.callback = callback
        
        self.var_pos_only = tk.BooleanVar(value=False)
        self.var_swap = tk.BooleanVar(value=False)
        
        self.geometry("520x360")
        self.resizable(False, False)
        
        self.create_widgets()
        
    def create_widgets(self):
        main_frame = ttk.Frame(self, padding=15)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header Info
        nx, ny, nz = self.stack['d'].shape
        info_str = f"Stack Dimensions: {nx} x {ny} pixels, {nz} energy points\nReference Components: {len(self.ref_spectra)}"
        lbl_info = ttk.Label(main_frame, text=info_str, font=('TkDefaultFont', 9, 'bold'))
        lbl_info.pack(anchor='w', pady=(0, 10))
        
        # List of reference components
        lf_refs = ttk.LabelFrame(main_frame, text="Reference Spectra Components", padding=10)
        lf_refs.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        tree = ttk.Treeview(lf_refs, columns=('Num', 'Name', 'Points'), show='headings', height=4)
        tree.heading('Num', text='#')
        tree.heading('Name', text='Component Name')
        tree.heading('Points', text='Energy Points')
        tree.column('Num', width=40, anchor='center')
        tree.column('Name', width=300, anchor='w')
        tree.column('Points', width=90, anchor='center')
        
        for i, spec in enumerate(self.ref_spectra):
            name = spec.get('dl', f'Ref {i+1}')
            pts = len(spec.get('x', []))
            tree.insert('', tk.END, values=(i+1, name, pts))
            
        tree.pack(fill=tk.BOTH, expand=True)
        
        # Options
        lf_opts = ttk.LabelFrame(main_frame, text="SVD Analysis Options", padding=10)
        lf_opts.pack(fill=tk.X, pady=(0, 15))
        
        chk_pos = ttk.Checkbutton(
            lf_opts, 
            text="Force non-negative component abundances only (NNLS)", 
            variable=self.var_pos_only
        )
        chk_pos.pack(anchor='w', pady=2)
        
        chk_swap = ttk.Checkbutton(
            lf_opts, 
            text="Swap X and Y spatial dimensions", 
            variable=self.var_swap
        )
        chk_swap.pack(anchor='w', pady=2)
        
        # Action Buttons
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(fill=tk.X)
        
        btn_run = ttk.Button(btn_frame, text="Run SVD Mapping", command=self.on_run)
        btn_run.pack(side=tk.RIGHT, padx=5)
        
        btn_cancel = ttk.Button(btn_frame, text="Cancel", command=self.destroy)
        btn_cancel.pack(side=tk.RIGHT)

    def on_run(self):
        pos_only = self.var_pos_only.get()
        swap_nx_ny = self.var_swap.get()
        self.callback(pos_only, swap_nx_ny)
        self.destroy()
