import numpy as np
import h5py
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def get_text(prompt, val, **kwargs):
    return simpledialog.askstring("Input", prompt, initialvalue=val)

def spc_save(data):
    print("Saving spectrum (placeholder)...")
    return "spectrum.txt"

def axb_save(data, file):
    print(f"Saving AXB file: {file}")
    return file

def h5_read_cls_sgm(file=None, tey=False, pfyr=False, struct=False, io=False, 
                    diode=False, dwell=False, sddavg=False, sddnum=None, 
                    ch_lo=None, ch_hi=None, silent=False, dsave=False):
    """
    Reads images/spectra from HDF5 files from the CLS SGM acquisition system.
    """
    
    if not file:
        file = filedialog.askopenfilename(title="Select SGM HDF5 file", filetypes=[("HDF5 files", "*.h5")])
    if not file: return ''
    
    try:
        with h5py.File(file, 'r') as hf:
            # Find the main entry group (e.g., 'entry1', 'entry19')
            entry_key = next(iter(hf.keys()))
            sgm_im = hf[entry_key]['data']
            
            if struct:
                # This is a simplification. Returning the raw h5py group is complex.
                # We'll return a dict of the datasets.
                return {key: dset[:] for key, dset in sgm_im.items()}

            # --- Extract common metadata ---
            energy = sgm_im['en'][()] if 'en' in sgm_im else -1.0
            x_pos = sgm_im['xp'][:]
            y_pos = sgm_im['yp'][:]
            nx, ny = len(x_pos), len(y_pos)
            
            # --- SDD Average Spectrum ---
            if sddavg:
                if sddnum is None:
                    sddnum = get_text(prompt='which SDD ? (1,2,3,4, A=all)', val='A')
                
                sdd_xrf = np.zeros(256)
                if sddnum.upper() == 'A':
                    print("Reading average XRF spectrum from all SDDs")
                    for i in range(1, 5):
                        sdd_img = sgm_im[f'sdd{i}'][:]
                        # Average over x and y (axes 2 and 1)
                        sdd_xrf += np.mean(sdd_img, axis=(1, 2))
                else:
                    print(f"Reading average XRF spectrum from SDD #{sddnum}")
                    sdd_img = sgm_im[f'sdd{sddnum}'][:]
                    sdd_xrf = np.mean(sdd_img, axis=(1, 2))
                    
                xrf_struct = {
                    't': '1d',
                    'd': sdd_xrf,
                    'x': np.arange(256) * 10.0, # 10 eV per channel
                    'xl': f'XRF energy (eV) @ {energy:.2f} eV',
                    'dl': f'{os.path.basename(file)} XRF from SDD{sddnum}'
                }
                if dsave: spc_save(xrf_struct)
                return xrf_struct

            # --- TEY Image ---
            if tey:
                img = sgm_im['tey'][:]
                tey_img = {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'e': energy,
                    'd': img, 'dl': f'{os.path.basename(file)} TEY'
                }
                if dsave: axb_save(tey_img, file=f"{os.path.splitext(file)[0]}_tey")
                return tey_img

            # --- Partial Fluorescence Yield (PFY) Image ---
            if pfyr:
                if ch_lo is None or ch_hi is None:
                    ch_lo = int(simpledialog.askfloat("Input", "Lower channel limit", initialvalue=45))
                    ch_hi = int(simpledialog.askfloat("Input", "Upper channel limit", initialvalue=60))
                
                if sddnum is None:
                    sddnum = get_text(prompt='which SDD ? (1,2,3,4, A=all)', val='A')
                
                pfy_img = np.zeros((ny, nx)) # Shape is (rows, cols)
                
                sdd_keys = [f'sdd{i}' for i in range(1, 5)] if sddnum.upper() == 'A' else [f'sdd{sddnum}']
                
                for key in sdd_keys:
                    print(f"Integrating PFY from {key}...")
                    sdd_img = sgm_im[key][:] # Shape (channels, rows, cols)
                    # Sum over the channel range
                    pfy_img += np.sum(sdd_img[ch_lo:ch_hi, :, :], axis=0)
                    
                pfy_struct = {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'e': energy,
                    'd': pfy_img.T, # Transpose to (nx, ny) for aXis convention
                    'dl': f'{os.path.basename(file)} PFY {sddnum} Ch[{ch_lo}-{ch_hi}]'
                }
                if dsave: axb_save(pfy_struct, file=f"{os.path.splitext(file)[0]}_pfy")
                return pfy_struct

            # --- Other channels (Io, Diode, Dwell) ---
            # Simplified logic for other channels
            channel_map = {
                'io': ('i0', 'Io'),
                'diode': ('pd', 'Transmission'),
                'dwell': ('clock', 'Dwell')
            }
            
            for key, (h5_key, label) in channel_map.items():
                if locals()[key]: # Check if the keyword was set (e.g., io=True)
                    data = sgm_im[h5_key][:]
                    img_struct = {
                        't': '2d', 'x': x_pos, 'y': y_pos, 'e': energy,
                        'd': data, 'dl': f'{os.path.basename(file)} {label}'
                    }
                    if dsave: axb_save(img_struct, file=f"{os.path.splitext(file)[0]}_{h5_key}")
                    return img_struct
                    
    except Exception as e:
        print(f"Error reading HDF5 file {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing h5_read_cls_sgm ---")
    
    # Create a dummy HDF5 file
    dummy_file = "test_sgm.h5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry1')
        data = entry.create_group('data')
        data.create_dataset('en', data=539.0)
        data.create_dataset('xp', data=np.linspace(0, 10, 50))
        data.create_dataset('yp', data=np.linspace(0, 10, 50))
        data.create_dataset('tey', data=np.random.rand(50, 50))
        data.create_dataset('sdd1', data=np.random.rand(256, 50, 50))
        data.create_dataset('sdd2', data=np.random.rand(256, 50, 50))
        data.create_dataset('sdd3', data=np.random.rand(256, 50, 50))
        data.create_dataset('sdd4', data=np.random.rand(256, 50, 50))
        
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askstring = lambda *args, **kwargs: 'A' # Select all SDDs
    
    # --- Test SDD Average ---
    print("\n1. Testing SDD Average...")
    result_sdd = h5_read_cls_sgm(sddavg=True)
    if result_sdd:
        print(f"  Result type: {result_sdd['t']}, shape: {result_sdd['d'].shape}")
        assert result_sdd['t'] == '1d'
        assert result_sdd['d'].shape == (256,)
        
    # --- Test TEY Image ---
    print("\n2. Testing TEY Image...")
    result_tey = h5_read_cls_sgm(tey=True)
    if result_tey:
        print(f"  Result type: {result_tey['t']}, shape: {result_tey['d'].shape}")
        assert result_tey['t'] == '2d'
        assert result_tey['d'].shape == (50, 50)
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
        
    print("\nTest complete.")
