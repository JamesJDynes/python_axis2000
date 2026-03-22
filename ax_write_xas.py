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

def write_xas(file, e, d, header=None, formula=None, iseels=False):
    """
    Writes data to an XAS format file.
    This is a simplified version of the IDL write_xas procedure.
    """
    try:
        with open(file, 'w') as f:
            # Write header
            if header:
                for key, value in header.items():
                    f.write(f"{key}: {value}\n")
            elif formula:
                f.write(f"Formula: {formula}\n")
            
            f.write("-" * 20 + "\n")
            
            # Write data
            # Check if d is 1D or 2D (multi-column)
            if d.ndim == 1:
                for i in range(len(e)):
                    f.write(f"{e[i]:.6f}  {d[i]:.6f}\n")
            else:
                # Multi-column
                n_cols = d.shape[0]
                for i in range(len(e)):
                    line = f"{e[i]:.6f}"
                    for j in range(n_cols):
                        line += f"  {d[j, i]:.6f}"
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
    iseels = False
    
    if messagebox.askyesno("Question", "Set header(Y/N)?"):
        if messagebox.askyesno("Question", "Gas database format ? (No = NSLS format header)"):
            iseels = True
            base, ext = os.path.splitext(file)
            file = base + '.os'
            
            header = {
                'Formula': get_text(prompt='Formula'),
                'Name': get_text(prompt='Name'),
                'Edge': get_text(prompt='Edge'),
                'Alpha_Formula': get_text(prompt='Alpha_Formula'),
                'Data_Source': get_text(prompt='Data_Source'),
                'Filename': get_text(prompt='Filename', val=os.path.basename(file)),
                'Ref_Code': get_text(prompt='Ref_Code'),
                'Write_Date': get_text(prompt='Write_Date', val=datetime.now().strftime("%Y-%m-%d")),
                'Reference': get_text(prompt='Reference'),
                'Source_and_Purity': get_text(prompt='Source_&_Purity'),
                'Acquisition_mode': get_text(prompt='Acquisition_mode'),
                'File_names': get_text(prompt='File_names')
            }
        else:
            # NSLS format
            header = {
                'formula': get_text(prompt='formula', val=tmp.get('dl', '') if tmp else ''),
                'common_name': get_text(prompt='common_name'),
                'edge': get_text(prompt='edge'),
                'acquisition_mode': get_text(prompt='acquisition_mode'),
                'source_purity': get_text(prompt='source_purity'),
                'comments': get_text(prompt='comments', val=tmp.get('dl', '') if tmp else ''),
                'delta_ev': get_text(prompt='delta_ev'),
                'min_ev': f"{np.min(e):.2f}",
                'max_ev': f"{np.max(e):.2f}",
                'yaxis': get_text(prompt='yaxis'),
                'contact_person': get_text(prompt='contact_person'),
                'write_date': datetime.now().strftime("%Y-%m-%d"),
                'journal': get_text(prompt='journal'),
                'authors': get_text(prompt='authors'),
                'title': get_text(prompt='title'),
                'volume': get_text(prompt='volume'),
                'issue_number': get_text(prompt='issue_number'),
                'year': get_text(prompt='year'),
                'pages': get_text(prompt='pages'),
                'booktitle': get_text(prompt='booktitle'),
                'editors': get_text(prompt='editors'),
                'publisher': get_text(prompt='publisher'),
                'address': get_text(prompt='address')
            }

    # --- Write the file ---
    formula_val = tmp.get('dl', '') if tmp else ''
    write_xas(file, e, d, header=header, formula=formula_val, iseels=iseels)
    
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
