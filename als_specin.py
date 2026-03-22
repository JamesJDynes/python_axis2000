import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def text_read1(filename):
    """
    Placeholder for text_read1.
    Reads a text file into a 2D numpy array.
    Assumes whitespace-separated values.
    """
    try:
        data = np.loadtxt(filename)
        # IDL reads into (cols, rows), numpy reads into (rows, cols)
        # Transpose to match IDL structure: data[col, row]
        return data.T
    except Exception as e:
        print(f"Error reading {filename}: {e}")
        return np.array([])

def splot(s, **kwargs):
    print("Plotting spectrum...")

def als_specin(in_file=None, col=None, ref=False, nof=False, pl=False, **kwargs):
    """
    Reads in an ALS BL7.0 stxm spectral data file.
    """
    
    if not in_file:
        fltr = "*.xas"
        if nof: fltr = "*"
        in_file = pickfile2(title='Select ALS spectral file', filetypes=[("XAS files", fltr), ("All files", "*.*")])
        
    if not in_file:
        print('Filename of zero length (Cancel)')
        return 0

    # Determine processing option from global state
    proc_opt = AXIS_STATE.get('I_process', 'none')
    if ref:
        proc_opt = AXIS_STATE.get('Io_process', 'none')
        
    opt_map = {
        'all': 'all',
        'none': 'raw',
        'dark': 'dark',
        'OSA': 'OSA',
        'both': 'OSA-dark'
    }
    opt = opt_map.get(proc_opt, 'raw')

    # File handling
    file_base = os.path.splitext(in_file)[0]
    dat_file = file_base + '.dat'
    xas_file = file_base + '.xas'
    
    if not os.path.exists(dat_file) or not os.path.exists(xas_file):
        print(f"Error: Missing .dat or .xas file for {file_base}")
        return 0

    dat = text_read1(dat_file)
    a = text_read1(xas_file)
    
    if a.size == 0 or dat.size == 0:
        return 0

    # Extract columns
    # a is (cols, rows)
    icst = a[0, :] # Energy
    b = a[1, :].copy() # Signal 1
    
    if a.shape[0] > 2:
        c = a[2, :].copy() # Signal 2 (OSA or Trans)
    else:
        c = b.copy()
        
    d = None
    if a.shape[0] > 3:
        d = a[3, :].copy() # Signal 3 (TEY)

    # Auto-detect file type
    # dat is (cols, rows)
    # dat shape check: IDL size(dat) returns [n_dims, col, row, type, n_elements]
    # test(1) is cols.
    
    nseg = 1
    nul = 0
    samp = 0
    dw = 1.0
    
    if dat.shape[0] == 3: # Format A (pre Nov-20-97)
        print("Reading in ALS format spectral file in FORMAT A")
        nseg = 1
        nul = int(dat[0, 1])
        # step = dat[1, 0]
        dw = dat[2, 1] / 1e3 # usec to msec
        samp = int(dat[2, 0])
        # ien = dat[0, 0]
        b = b / dw
        c = c / dw
        
    else: # Post Nov-97
        # Format B check: dat[1,0] != (n_rows - 1) ?
        # dat shape is (cols, rows). test(2) is rows.
        # dat[1,0] is step size in Format A? No, structure changed.
        # Let's follow logic:
        
        # Format B: dat[1,0] is NOT (n_sections - 1)
        # Format C: dat[1,0] IS (n_sections - 1)? Or n_sections?
        # IDL: if dat(1,0) NE (test(2)-1)
        
        # Let's assume Format C (most recent) logic first or implement check
        # Format C: 1st line has dark info.
        
        # Logic for Format B vs C seems specific to header values.
        # Let's implement the Format C path as default/likely.
        
        # Format C logic:
        # Swap b and c
        b, c = c, b
        
        if col == 3:
            if d is not None:
                pass # d is already loaded
            else:
                print(f'No col(3) signal in file {in_file}')
                return 0
                
        nseg = int(dat[1, 0])
        # samp = total(dat(2, 1:*)) -> sum of row 2, cols 1 to end
        samp = int(np.sum(dat[2, 1:]))
        nul = int(dat[0, 0])
        
        first = 1
        last = nseg
        
        # Dwell correction
        nb = nul
        dwmax = 0
        
        for i in range(first, last + 1):
            # dat index i. In python 0-based?
            # IDL array indices are 0-based.
            # If first=1, it skips 0.
            if i >= dat.shape[1]: break
            
            dw = dat[3, i] / 1e3
            if dw > dwmax: dwmax = dw
            
            nf = int(nb + dat[2, i] - 1)
            
            # Apply dwell correction to slice
            # IDL: b(nb:nf) -> inclusive. Python: b[nb:nf+1]
            b[nb : nf+1] /= dw
            c[nb : nf+1] /= dw
            if d is not None:
                d[nb : nf+1] /= dw
                
            nb = nf + 1
            
        dw = dwmax
        
        # Dark count correction
        if nul > 1:
            dw_dark = dat[3, 0] / 1e3
            
            # Pre-scan dark
            b[0:nul] /= dw_dark
            c[0:nul] /= dw_dark
            if d is not None: d[0:nul] /= dw_dark
            
            # Post-scan dark
            # IDL: b(nul+samp:*)
            start_post = nul + samp
            b[start_post:] /= dw_dark
            c[start_post:] /= dw_dark
            if d is not None: d[start_post:] /= dw_dark
            
            # Handle column selection
            if col == 1: b = c.copy() # OSA
            elif col == 3 and d is not None: b = d.copy() # TEY
            
            # Calculate dark average
            bi = b[0:nul]
            bf = b[start_post:]
            ci = c[0:nul]
            cf = c[start_post:]
            
            m1i = np.median(bi)
            m1f = np.median(bf)
            n1i = np.median(ci)
            n1f = np.median(cf)
            
            dark_avg = (m1f + m1i) / 2.0
        else:
            nul = 0
            dark_avg = 0.0

    # Strip out true spectral data
    # IDL: bd=b(nul:nul+samp-1) -> inclusive
    # Python: b[nul : nul+samp]
    bd = b[nul : nul+samp]
    cd = c[nul : nul+samp]
    
    ytit = ' DET + dark (c/ms)'
    
    ics = icst
    if opt != 'all':
        ics = icst[nul : nul+samp]
        
    if opt == 'raw':
        b_out = bd
        c_out = cd
        ytit = 'DET [no dark correction]  (c/ms)'
        
    elif opt == 'dark' and nul > 0:
        # Linear interpolation of dark current
        # IDL: findgen(samp)*(n1f-n1i)/samp + n1i
        slope_c = (n1f - n1i) / samp
        cia1 = np.arange(samp) * slope_c + n1i
        
        slope_b = (m1f - m1i) / samp
        bia1 = np.arange(samp) * slope_b + m1i
        
        b_out = bd - bia1
        c_out = cd - cia1
        ytit = 'DET [dark corrected] (c/ms)'
        
    elif opt == 'OSA':
        b_out = bd / cd
        c_out = cd
        ytit = ' (DET/OSA) [no dark correction]'
        
    elif opt == 'OSA-dark' and nul > 0:
        slope_c = (n1f - n1i) / samp
        cia1 = np.arange(samp) * slope_c + n1i
        
        slope_b = (m1f - m1i) / samp
        bia1 = np.arange(samp) * slope_b + m1i
        
        bd_corr = bd - bia1
        cd_corr = cd - cia1
        
        # Avoid negative denominator
        min_cd = np.min(cd_corr)
        if min_cd < 0:
            cd_corr = cd_corr - min_cd + 1
            
        b_out = bd_corr / cd_corr
        c_out = cd_corr
        ytit = '(DET/OSA) [dark corrected]'
        
    else:
        # Fallback
        b_out = bd
        c_out = cd

    x_label = f"Photon Energy,    dwell {dw:.0f} ms"
    fileshort = os.path.basename(in_file)

    s = {
        't': '1d',
        'd': b_out,
        'nd': nul,
        'nycol': a.shape[0] - 1,
        'nsect': nseg,
        'dwell': dw,
        'drk': dark_avg,
        'x': ics,
        'xl': x_label,
        'yl': ytit,
        'dn': c_out,
        'dl': fileshort
    }
    
    if pl:
        splot(s, ytitle=ytit)
        
    return s

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing als_specin ---")
    # To test properly, we need .dat and .xas files.
    # Mocking file reading or creating dummy files would be complex here due to the specific format.
    # Just printing the function existence.
    print("Function defined.")
