import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog
import os
import time

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def read_xrf_spectra(file=None, all=False, detector=0, old=False, silent=False, maxE=False, upperE=None, counts=False):
    """Placeholder for reading XRF spectra."""
    # print(f"Reading XRF file: {file}")
    # Return dummy data
    if maxE:
        return 2048 # Dummy max energy/channel
    
    n_channels = 2048
    if upperE:
        n_channels = int(upperE) # Simplified logic
        
    if counts:
        return np.random.randint(0, 100, n_channels)
    else:
        x = np.arange(n_channels) * 0.01 # Energy axis
        d = np.random.randint(0, 100, n_channels)
        return {'t': '1d', 'x': x, 'd': d, 'dl': os.path.basename(file)}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def spc_save(data, file=None, noLbl=False):
    """Placeholder for saving a spectrum."""
    print(f"Saving spectrum to file: {file}")
    return file

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def get_text(prompt='', val='', group=None):
    res = simpledialog.askstring("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axis_log(message, clear=False):
    print(f"LOG: {message}")

def ax_sep():
    return os.sep

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.replace('.', '')]

def ax_xrf_convert(group=None, verbose=False, multi_det=False, silent=False):
    """
    Converts a series of XRF fluorescence spectra written by XGLabs software
    into 1-channel fields, generates a sum spectrum, and creates a stack.
    """
    
    s = 0
    
    # --- Select first file ---
    filter_pattern = "*_All_*.dta" if multi_det else "*.dta" # Simplified filter logic
    file1uc = filedialog.askopenfilename(title='first file of sequence', filetypes=[("DTA files", "*.dta"), ("All files", "*.*")])
    
    if not file1uc: return s
    
    file1 = file1uc.lower()
    
    # Determine type (SUM or ALL)
    if '_all_' in file1:
        check_str = 'all_'
        is_all = True
    else:
        check_str = 'sum_' # Defaulting to sum if not explicit, or could check for _sum_
        is_all = False
        
    # Parse filename to find sequence number
    # This logic mimics the IDL string parsing
    try:
        spos1 = file1.find('.dta')
        spos2 = file1.find(check_str)
        if spos2 == -1: # Fallback if check_str not found exactly as expected
             # Try to find the last underscore before .dta
             spos2 = file1.rfind('_', 0, spos1) - 4 # Adjust offset to match logic
             
        num_dig1 = spos1 - spos2 - 4
        first_str = file1[spos2+4 : spos1]
        first = int(first_str)
        
        t = ax_name(file1uc)
        file_path = t[0]
        fileshort = t[1]
        # Adjust fileshort to be the root (remove sequence number)
        # The IDL logic for fileshort seems to include the sequence number in some contexts
        # but here we want the root. Let's assume the root ends before the sequence number.
        # Re-evaluating IDL: f1 = strmid(file1uc, 0, spos2+3) -> includes 'all_' or 'sum_'
        fileroot_base = file1uc[:spos2+4] # Includes the prefix part
        
    except ValueError:
        print("Error parsing filename sequence number.")
        return s

    print('\nAX_XRF_CONVERT - converting XGLabs XRF files to 1-column counts')
    print(f"Reading in {'a multi-detector' if is_all else 'the sum of detectors'} file")

    # --- Select last file ---
    file2uc = filedialog.askopenfilename(title='last file of sequence', filetypes=[("DTA files", "*.dta"), ("All files", "*.*")])
    if not file2uc: return s
    
    file2 = file2uc.lower()
    spos1 = file2.find('.dta')
    spos2 = file2.find(check_str)
    if spos2 == -1: spos2 = file2.rfind('_', 0, spos1) - 4
    
    num_dig2 = spos1 - spos2 - 4
    last_str = file2[spos2+4 : spos1]
    last = int(last_str)
    
    # Check if roots match (simplified check)
    if fileroot_base.lower() not in file2:
        axis_log('Root names of first & last filenames do not match')
        return s

    # --- Setup Output Directory ---
    # Extract the true short name (without sequence) for the directory
    # IDL: fileshort comes from f1 which includes sequence prefix.
    # Let's use the part before the sequence number as the base.
    base_name = os.path.basename(file1uc)[:spos2+3].rstrip('_') # e.g. "sample_Sum"
    
    out_dir = base_name + '_cts'
    out_dir = get_text(prompt='name of folder for output', val=out_dir, group=group)
    
    file_path_out = os.path.join(file_path, out_dir)
    if not os.path.exists(file_path_out):
        os.makedirs(file_path_out)
        
    if not silent:
        print(f'Output files (*.cts) stored in {file_path_out}')

    # --- Define Map Dimensions ---
    ncols = int(get_num(prompt='map: # columns (X)', val=10, group=group))
    nrows = int(get_num(prompt='map: # row (Y)', val=10, group=group))
    
    npixels = ncols * nrows
    nfiles = last - first + 1
    
    if npixels != nfiles:
        axis_log(f"{nfiles} files provided. Map requires {npixels}")
        return s

    # --- Detector Selection ---
    detector = 0
    if is_all:
        detector = int(get_num(prompt='detector (1-8)', val=1, group=group))
        if detector < 0 or detector > 8: detector = 1

    # --- Read Parameters ---
    # Read max energy from first file
    maxE = read_xrf_spectra(file=file1uc, all=is_all, detector=detector, silent=True, maxE=True)
    
    upperE = get_num(prompt='Upper cut-off energy (eV)', val=maxE, group=group)
    bin_fac = int(get_num(prompt='bin', val=1, group=group))

    # --- Processing Loop ---
    start_time = time.time()
    
    # Construct filename template logic
    # IDL handles variable digits and fixed digits.
    # We'll reconstruct the filename based on the input pattern.
    # Assuming the structure is prefix + number + .dta
    
    # Read first file to initialize arrays
    tmp = read_xrf_spectra(file=file1uc, all=is_all, detector=detector, silent=True, upperE=upperE, counts=True)
    npts = len(tmp)
    
    # Array to hold all data: (n_channels, n_pixels)
    # Note: IDL code does binning inside the loop.
    npts_binned = npts // bin_fac
    c = np.zeros((npts_binned, nfiles))
    xrf_sum = np.zeros(npts_binned) # Sum will be binned
    
    print("Starting conversion...")
    
    for i in range(nfiles):
        filenum = first + i
        # Reconstruct filename
        # This needs to match the zero-padding of the input files
        # We use the length of the 'first' string to determine padding
        current_num_str = str(filenum).zfill(len(first_str))
        
        # Reconstruct the full filename
        # This is an approximation of the IDL logic which is quite specific to their naming convention
        # We assume: path + prefix + number + .dta
        # prefix is everything up to the number in file1uc
        prefix = os.path.basename(file1uc)[:spos2+4]
        current_filename = prefix + current_num_str + '.dta'
        current_filepath = os.path.join(file_path, current_filename)
        
        # Read data
        tmp = read_xrf_spectra(file=current_filepath, silent=True, all=is_all, detector=detector, upperE=upperE, counts=True)
        
        # Binning
        if bin_fac > 1:
            # Reshape and sum
            # Truncate to multiple of bin_fac
            limit = (len(tmp) // bin_fac) * bin_fac
            tmp_trunc = tmp[:limit]
            tmp_binned = tmp_trunc.reshape(-1, bin_fac).sum(axis=1)
        else:
            tmp_binned = tmp

        c[:, i] = tmp_binned
        xrf_sum += tmp_binned
        
        # Write individual .cts file
        cts_filename = prefix + current_num_str + '.cts'
        cts_filepath = os.path.join(file_path_out, cts_filename)
        
        try:
            np.savetxt(cts_filepath, tmp_binned, fmt='%d')
        except Exception as e:
            print(f"Error writing {cts_filepath}: {e}")

        if i % 10 == 0:
            axis_log(f"{i+1} of {nfiles}", clear=True)
            
    axis_log(f"Conversion time {time.time() - start_time:.1f} sec")

    # --- Write Sum Spectrum ---
    sum_filename = f"{base_name}_sum_all.cts"
    if detector > 0:
        sum_filename = f"{base_name}_all_det-{detector}.cts"
        
    sum_filepath = os.path.join(file_path_out, sum_filename)
    np.savetxt(sum_filepath, xrf_sum, fmt='%.0f')
    axis_log(f'Sum of all XRF spectra written to file {sum_filepath}')

    # --- Create and Save Stack ---
    # Get energy axis from the last read file (as a template)
    s_template = read_xrf_spectra(file=current_filepath, all=is_all, detector=detector, silent=True, upperE=upperE)
    
    # Reshape c to (ncols, nrows, npts)
    # IDL: image_stack=reform(c, ncols, nrows, npts) -> (cols, rows, energy)
    # Python reshape is row-major by default, IDL is column-major.
    # c is (npts, nfiles). We want (ncols, nrows, npts).
    # nfiles = ncols * nrows.
    # Transpose c to (nfiles, npts) -> (ncols*nrows, npts)
    c_T = c.T
    # Reshape to (nrows, ncols, npts) then transpose to (ncols, nrows, npts) to match IDL layout
    # Or directly reshape if the filling order matches.
    # IDL fills first dimension first (cols).
    image_stack = c_T.reshape(ncols, nrows, npts_binned, order='F') 
    
    # Generate energy axis for stack
    ev_min = s_template['x'][0]
    ev_max = s_template['x'][-1]
    # Adjust for binning if needed
    if bin_fac > 1:
        # Re-calculate slope based on original range but fewer points
        # This is an approximation
        pass
        
    ev = np.linspace(ev_min, ev_max, npts_binned)
    
    # Update global state
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'] = ncols
    AXIS_STATE['n_rows'] = nrows
    AXIS_STATE['x_start'] = 0
    AXIS_STATE['x_stop'] = ncols
    AXIS_STATE['y_start'] = 0
    AXIS_STATE['y_stop'] = nrows
    
    # Save stack
    stack_filename = os.path.join(file_path_out, base_name + '.ncb')
    stack_filename = filedialog.asksaveasfilename(
        title='name of binary stack file',
        initialfile=stack_filename,
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if stack_filename:
        stack_wb(stack_filename)

    # --- Save Sum Spectrum as aXis text file ---
    txt_filename = os.path.join(file_path_out, base_name + '.txt')
    
    sum_struct = {
        't': '1d',
        'x': ev,
        'd': xrf_sum,
        'dn': xrf_sum,
        'xl': 'X-ray energy (eV)',
        'yl': f'sum of {nfiles} XRF spectra',
        'dl': base_name
    }
    
    spc_save(sum_struct, file=txt_filename, noLbl=True)
    
    return sum_struct

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    print("--- Testing ax_xrf_convert ---")
    
    # This is a complex interactive function.
    # We will mock the file dialogs to point to dummy files if they existed.
    # For this test run, we expect it to fail gracefully or print prompts.
    
    # To properly test, one would need to create a sequence of dummy .dta files.
    
    print("Test complete (dry run).")
