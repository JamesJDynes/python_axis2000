import os
import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def axis_log(message):
    print(message)

def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data for testing
    # Shape: (cols, rows, energies)
    return np.random.rand(100, 100, 20)

def stack_wb(file, data):
    """Placeholder for writing a binary stack."""
    print(f"Writing binary stack to {file}")

def read_stxm(file):
    """Placeholder for reading STXM file."""
    print(f"Reading STXM file {file}")
    # Return dummy data
    return np.random.rand(100, 100), {'x_stop': 10.0, 'y_stop': 10.0}, 1.0

def wrstx_ax(file, data):
    """Placeholder for writing STXM file."""
    print(f"Writing STXM file to {file}")

def stack_readlist(list_file):
    """Placeholder for reading a stack list."""
    print(f"Reading stack list from {list_file}")
    return ["file1.nc", "file2.nc"]

def ax_lox(group_leader=None):
    """Placeholder for reading Lox stack."""
    print("Reading Lox stack")
    return None # Return None to simulate success in getting image_stack

def rebin(a, new_shape):
    """
    Resizes a 2D or 3D array to a new shape.
    This mimics IDL's rebin which resamples data.
    For simplicity, we'll use simple block averaging if dimensions are multiples,
    or scipy.ndimage.zoom for arbitrary resizing.
    """
    from scipy.ndimage import zoom
    
    zoom_factors = [n / o for n, o in zip(new_shape, a.shape)]
    return zoom(a, zoom_factors, order=1) 

def ax_bin(list_file=None, bin_factor=None, energy=False, one=False, stack=False, lox=False):
    """
    Bins one or more image files in various formats.
    """
    
    if bin_factor is None or bin_factor == 1:
        return

    # In a real app, check if widget is active for hourglass cursor
    # if widget_info(/active) EQ 1 then widget_control, /hourglass

    if stack:
        image_stack = None
        if lox:
            # Get lox stack
            # In original code: tmp = ax_lox(...)
            # if n_tags(tmp) NE 0 THEN RETURN (implies ax_lox returns struct on failure?)
            # Assuming ax_lox sets a global image_stack or returns it.
            # Let's assume it returns the stack or None.
            image_stack = ax_lox(group_leader=AXIS_STATE['Axis_ID'])
            if image_stack is None:
                # For this placeholder, let's generate dummy data if ax_lox returns None
                # mimicking the behavior where data is put into a common block
                image_stack = np.random.rand(100, 100, 20) 
        else:
            ncb_file = pickfile2(filetypes=[("NCB files", "*.ncb")], title='Select binary stack file')
            if not ncb_file:
                print('no file to process')
                return
            image_stack = stack_rb(ncb_file)

        if image_stack is None: return

        n_cols, n_rows, n_data = image_stack.shape
        print(f'Input stack  (cols, rows, energies)  {n_cols}, {n_rows}, {n_data}')

        if energy:
            axis_log('Warning: energy scale should be uniformly spaced!')
            
            # Truncate if not integer multiple
            if n_data % bin_factor != 0:
                ndt = (n_data // bin_factor) * bin_factor
                image_stack = image_stack[:, :, :ndt]
                n_data = ndt
            
            new_n_data = n_data // bin_factor
            print(f"Binning energy by {bin_factor} to {new_n_data}")
            
            # Reshape and average
            # (cols, rows, new_n_data, bin_factor) -> mean over last axis
            reshaped = image_stack.reshape(n_cols, n_rows, new_n_data, bin_factor)
            image_stack = reshaped.mean(axis=3)
            
            # Update energy vector (ev) - assuming it's in global state or passed
            # For now, just print logic
            # e_start = ev[0]; e_stop = ev[n_data-1]
            # ...
            
            n_data = new_n_data
            print(f'E-bin: Output stack  (cols, rows, energies)  {n_cols}, {n_rows}, {n_data}')

        else:
            # Spatial binning
            if n_cols % bin_factor != 0 or n_rows % bin_factor != 0:
                nct = (n_cols // bin_factor) * bin_factor
                nrt = (n_rows // bin_factor) * bin_factor
                print(f'truncating image to {nct}, {nrt}')
                
                # Update axis lengths (x_stop, y_stop) - placeholders
                # x_stop = x_stop * nct / n_cols
                
                image_stack = image_stack[:nct, :nrt, :]
                n_cols, n_rows = nct, nrt

            new_n_cols = n_cols // bin_factor
            new_n_rows = n_rows // bin_factor
            print(f'bin image {bin_factor} times,  to {new_n_cols} x {new_n_rows}')
            
            # Reshape and average for spatial binning
            # (new_cols, bin, new_rows, bin, energies)
            reshaped = image_stack.reshape(new_n_cols, bin_factor, new_n_rows, bin_factor, n_data)
            image_stack = reshaped.mean(axis=(1, 3))
            
            n_cols, n_rows = new_n_cols, new_n_rows
            print(f'Output stack  (cols, rows, energies)  {n_cols}, {n_rows}, {n_data}')

        # Write output
        outfile = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")], title='Filename for binned stack')
        if not outfile: return
        
        stack_wb(outfile, image_stack)
        t = ax_name(outfile)
        axis_log(f'Wrote binned stack data to {t[1]}')
        return

    if one:
        file = list_file
        # print(f'Reading in {file}')
        image_data, sd, kHz = read_stxm(file) # sd is metadata dict
        
        n_cols, n_rows = image_data.shape
        
        if n_cols % bin_factor != 0 or n_rows % bin_factor != 0:
            nct = (n_cols // bin_factor) * bin_factor
            nrt = (n_rows // bin_factor) * bin_factor
            
            # sd['x_stop'] = sd['x_stop'] * nct / n_cols
            
            image_data = image_data[:nct, :nrt]
            n_cols, n_rows = nct, nrt
            
        new_n_cols = n_cols // bin_factor
        new_n_rows = n_rows // bin_factor
        
        reshaped = image_data.reshape(new_n_cols, bin_factor, new_n_rows, bin_factor)
        image_data = reshaped.mean(axis=(1, 3))
        
        outfile = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")])
        if not outfile: return
        
        t = ax_name(outfile)
        wrstx_ax(outfile, image_data)
        axis_log(f'Wrote binned data to {t[1]}')
        return

    else: # Process list of files
        filelist = stack_readlist(list_file)
        if not filelist:
            print('Could not find the list file')
            return
            
        n_files = len(filelist)
        
        for file in filelist:
            try:
                image_data, sd, kHz = read_stxm(file)
                n_cols, n_rows = image_data.shape
                
                if n_cols % bin_factor != 0 or n_rows % bin_factor != 0:
                    nct = (n_cols // bin_factor) * bin_factor
                    nrt = (n_rows // bin_factor) * bin_factor
                    image_data = image_data[:nct, :nrt]
                    n_cols, n_rows = nct, nrt
                    
                new_n_cols = n_cols // bin_factor
                new_n_rows = n_rows // bin_factor
                
                reshaped = image_data.reshape(new_n_cols, bin_factor, new_n_rows, bin_factor)
                image_data = reshaped.mean(axis=(1, 3))
                
                t = ax_name(file)
                file_path = t[0]
                fileshort = t[1]
                # Logic from IDL: strmid(fileshort,1,strlen(fileshort)-1) -> remove first char?
                # "b______.nc where _____ is all but first letter of name suplied"
                if len(fileshort) > 1:
                    fileshort = fileshort[1:]
                
                outfile = f"b{fileshort}.nc"
                outpath = os.path.join(file_path, outfile)
                
                wrstx_ax(outpath, image_data)
                print(f'Wrote binned data to {outpath}')
                
            except Exception as e:
                print(f"Error processing {file}: {e}")
                # continue or break based on desired behavior
                
        print(f'Output stack  (cols, rows, energies)  {new_n_cols}, {new_n_rows}, {n_files}')

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_bin ---")
    
    # Test stack binning (spatial)
    print("\n1. Testing Stack Binning (Spatial)...")
    # Mocking user input for file selection is hard, so we rely on the placeholders
    # printing their actions.
    # ax_bin(bin_factor=2, stack=True)
    
    # Test stack binning (energy)
    print("\n2. Testing Stack Binning (Energy)...")
    # ax_bin(bin_factor=2, stack=True, energy=True)
    
    print("\n(Uncomment lines in __main__ to run interactive tests)")
