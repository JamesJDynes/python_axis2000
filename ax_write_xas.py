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
from datetime import datetime

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_text(prompt='', val='', group=None):
    res = simpledialog.askstring("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axis_log(message):
    print(f"LOG: {message}")

def ax_deltamin(x):
    """Calculates the minimum difference between adjacent elements in x."""
    if len(x) < 2: return 0.0
    return np.min(np.diff(x))

class XasHeaderDialog(tk.Toplevel):
    """A combined dialog for all 23 XAS header fields."""
    def __init__(self, parent, initial_vals=None):
        super().__init__(parent)
        self.title("XAS Header Settings")
        self.geometry("500x650")
        self.result = None

        # Main containing frame
        main_frame = tk.Frame(self)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Scrollable canvas for many fields
        canvas = tk.Canvas(main_frame)
        scrollbar = tk.Scrollbar(main_frame, orient="vertical", command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # All 23 fields
        self.field_names = [
            "Formula", "Common name", "Edge", "Acquisition mode", 
            "Source and purity", "Comments", "Delta eV", "Min eV", 
            "Max eV", "Y axis", "Contact person", "Write date", 
            "Journal", "Authors", "Title", "Volume", "Issue number", 
            "Year", "Pages", "Booktitle", "Editors", "Publisher", "Address"
        ]
        
        self.entries = {}
        for i, field in enumerate(self.field_names):
            tk.Label(self.scrollable_frame, text=field + ":").grid(row=i, column=0, sticky="e", pady=4, padx=5)
            ent = tk.Entry(self.scrollable_frame, width=40)
            ent.grid(row=i, column=1, sticky="w", padx=5, pady=4)
            
            # Pre-fill if value provided
            if initial_vals and field in initial_vals:
                ent.insert(0, initial_vals[field])
            
            self.entries[field] = ent

        # Action Buttons
        btn_frame = tk.Frame(self)
        btn_frame.pack(fill=tk.X, pady=10)
        
        ok_btn = tk.Button(btn_frame, text="OK", command=self.on_ok, width=12, bg="#c8e6c9")
        ok_btn.pack(side=tk.LEFT, padx=60)
        
        cancel_btn = tk.Button(btn_frame, text="Cancel", command=self.on_cancel, width=12)
        cancel_btn.pack(side=tk.RIGHT, padx=60)

        # Keyboard support: Enter key clicks OK
        self.bind("<Return>", lambda e: self.on_ok())
        self.bind("<Escape>", lambda e: self.on_cancel())

        # Auto-focus the first field
        self.entries["Formula"].focus_set()
        
        self.transient(parent)
        self.grab_set()
        self.wait_window()

    def on_ok(self):
        self.result = {f: self.entries[f].get() for f in self.field_names}
        self.destroy()

    def on_cancel(self):
        self.result = None
        self.destroy()

def write_xas(file, e, d, header=None, formula=None):
    """
    Writes data to an XAS format file.
    This version uses the exact header format requested by the user.
    """
    try:
        with open(file, 'w') as f:
            # Write Top Banner
            f.write("*********************  X-ray Absorption Data  ********************\n")
            f.write("*\n")
            
            # Write Header Fields
            if header:
                for key, value in header.items():
                    f.write(f"* {key}: {value if value else ''}\n")
            elif formula:
                f.write(f"* Formula: {formula}\n")
                # Write empty lines for standard fields even if header not set
                fields = ["Common name", "Edge", "Acquisition mode", "Source and purity", "Comments"]
                for field in fields:
                    f.write(f"* {field}: \n")
            
            # Data Divider
            f.write("*--------------------------------------------------------------\n")
            
            # Write data (Energy intensity, space-separated with specific indentation)
            if d.ndim == 1:
                for i in range(len(e)):
                    f.write(f"        {e[i]:.2f}	        {d[i]:.2f}\n")
            else:
                # Multi-column
                n_cols = d.shape[0]
                for i in range(len(e)):
                    line = f"        {e[i]:.2f}"
                    for j in range(n_cols):
                        line += f"	        {d[j, i]:.2f}"
                    f.write(line + "\n")
                    
        print(f"Successfully wrote to {file}")
        
    except Exception as err:
        print(f"Error writing XAS file: {err}")

def ax_write_xas(tmp=None, file=None, multi=False, nof=False):
    """
    Writes a 1D data structure (spectrum) as an NSLS X1A *.xas format,
    annotated ascii file.
    """
    
    # --- Get filename ---
    if not file:
        file_types = [("XAS files", "*.xas"), ("All files", "*.*")] if not nof else [("All files", "*.*")]
        file = filedialog.asksaveasfilename(
            title="Save XAS file",
            defaultextension=".xas",
            initialdir=AXIS_STATE.get('DefPath'),
            filetypes=file_types
        )
        if not file: return

    fileshort = os.path.basename(file)

    e = None
    d = None
    
    # --- Multi-spectrum write ---
    if multi:
        # In a real app, we'd get the plot range and buffers from AXIS_STATE
        # For this conversion, we'll simulate it or use the provided tmp as a list
        
        # Mocking the retrieval of plotted buffers
        # Assuming AXIS_STATE['pBufs'] contains indices of plotted buffers
        p_bufs = AXIS_STATE.get('pBufs', [])
        if not p_bufs and tmp: p_bufs = [0] # Fallback
        
        # Mocking X-range
        x_rng = AXIS_STATE.get('Xrng', [0, 1000])
        xmin, xmax = x_rng
        
        print(f"Extracting data from {xmin} to {xmax}")
        
        # Find minimum spacing
        dx_min = float('inf')
        valid_bufs = []
        
        for buf_idx in p_bufs:
            data = AXIS_STATE['Data'][buf_idx]
            if not data or 'x' not in data: continue
            
            mask = (data['x'] >= xmin) & (data['x'] <= xmax)
            if np.any(mask):
                valid_bufs.append(buf_idx)
                current_dx = ax_deltamin(data['x'][mask])
                if current_dx < dx_min: dx_min = current_dx
        
        if not valid_bufs:
            axis_log('No data in current x-range. Cannot write.')
            return

        axis_log(f'Minimum x-spacing {dx_min:.4g}')
        
        # Allow user to override spacing
        new_dx = get_num(prompt='X-axis spacing', val=dx_min)
        if new_dx > 0: dx_min = new_dx
        
        # Generate new mesh
        npts = int((xmax - xmin) / dx_min) + 1
        axis_log(f'#-points {npts}')
        
        e = np.linspace(xmin, xmax, npts) # This might slightly overshoot xmax due to float math, similar to IDL
        # Better to use: e = xmin + np.arange(npts) * dx_min
        e = xmin + np.arange(npts) * dx_min
        
        print(f"E-axis: {npts} points from {e[0]} to {e[-1]}")
        
        d = np.zeros((len(valid_bufs), npts))
        
        for i, buf_idx in enumerate(valid_bufs):
            data = AXIS_STATE['Data'][buf_idx]
            mask = (data['x'] >= xmin) & (data['x'] <= xmax)
            
            e_tmp = data['x'][mask]
            d_tmp = data['d'][mask]
            
            # Pad if necessary (simple linear extrapolation/clamping)
            if e_tmp[0] > xmin:
                e_tmp = np.insert(e_tmp, 0, xmin)
                d_tmp = np.insert(d_tmp, 0, d_tmp[0])
            if e_tmp[-1] < xmax:
                e_tmp = np.append(e_tmp, xmax)
                d_tmp = np.append(d_tmp, d_tmp[-1])
                
            # Interpolate onto new mesh
            d[i, :] = np.interp(e, e_tmp, d_tmp)

    else:
        # --- Single spectrum write ---
        if tmp is None:
            # Fallback to current buffer
            cur_buf = AXIS_STATE.get('CurBuf', 0)
            tmp = AXIS_STATE.get('Data', {}).get(cur_buf)
            
        if not tmp: return

        # Allow user to change label
        new_label = get_text(prompt='Label', val=tmp.get('dl', ''))
        tmp['dl'] = new_label
        # Update global state if active (omitted for simplicity)
        
        e = tmp['x']
        d = tmp['d']

    # --- Header handling ---
    header = None
    
    if messagebox.askyesno("Question", "Set header(Y/N)?"):
        axis_log("Starting XAS Header Input...")
        root = AXIS_STATE.get('master')
        current_date = datetime.now().strftime("%d-%b-%Y").upper()
        
        # Prepare auto-filled values
        initial_vals = {
            'Formula': tmp.get('dl', '') if tmp else '',
            'Comments': tmp.get('dl', '') if tmp else '',
            'Min eV': f"{np.min(e):.3f}",
            'Max eV': f"{np.max(e):.3f}",
            'Write date': current_date
        }
        
        # Launch the single-window dialog
        dialog = XasHeaderDialog(root, initial_vals)
        if dialog.result:
            header = dialog.result
            axis_log("Header data captured.")
        else:
            axis_log("Header entry cancelled.")

    # --- Write the file ---
    formula_val = tmp.get('dl', '') if tmp and not header else ''
    write_xas(file, e, d, header=header, formula=formula_val)
    
    axis_log(f'Spectrum written to XAS file: {fileshort}')

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_write_xas ---")
    
    # Setup dummy state
    root = tk.Tk()
    root.withdraw()
    
    AXIS_STATE['Data'] = [None] * 10
    AXIS_STATE['pBufs'] = [1, 2]
    AXIS_STATE['Xrng'] = [280, 290]
    
    # Create dummy spectra
    x1 = np.linspace(280, 290, 11)
    d1 = np.sin(x1)
    AXIS_STATE['Data'][1] = {'t': '1d', 'x': x1, 'd': d1, 'dl': 'Spec 1'}
    
    x2 = np.linspace(280, 290, 21) # Higher resolution
    d2 = np.cos(x2)
    AXIS_STATE['Data'][2] = {'t': '1d', 'x': x2, 'd': d2, 'dl': 'Spec 2'}
    
    # Mock dialogs
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.xas"
    messagebox.askyesno = lambda *args, **kwargs: False # No header
    simpledialog.askfloat = lambda *args, **kwargs: 0.5 # Force 0.5 spacing
    simpledialog.askstring = lambda *args, **kwargs: "Test Label"
    
    # Test 1: Single write
    print("\n1. Testing Single Write...")
    ax_write_xas(tmp=AXIS_STATE['Data'][1])
    
    # Test 2: Multi write
    print("\n2. Testing Multi Write...")
    ax_write_xas(multi=True)
    
    # Cleanup
    if os.path.exists("test_output.xas"):
        os.remove("test_output.xas")
        
    print("\nTest complete.")
