import numpy as np
import h5py
import tkinter as tk
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def text_read1(filename):
    """Placeholder for reading a simple text file into an array."""
    return np.loadtxt(filename)

def axb_save(data):
    """Placeholder for saving an AXB file."""
    filename = filedialog.asksaveasfilename(
        title="Save as AXB",
        defaultextension=".axb",
        filetypes=[("AXB files", "*.axb")]
    )
    if filename:
        print(f"Saving data to AXB file: {filename}")
    return filename

def h5_read_sgm_image(file=None, silent=False, tey=False, struct=False, io=False, 
                      dwell=False, diode=False, norm=False, pfya=False, pfyr=False, sdd=False):
    """
    Reads images from HDF5 files from the SGM acquisition system (April 2018 version).
    """
    
    if not file:
        file = pickfile2(title="Select SGM HDF5 file", filetypes=[("HDF5 files", "*.hdf5")])
    if not file: return ''
    
    try:
        with h5py.File(file, 'r') as hf:
            # Path to data group
            sgm_im = hf['entry1/data']
            
            if struct:
                # Return a dictionary of the datasets for inspection
                return {key: dset[:] for key, dset in sgm_im.items()}

            # --- Extract common metadata ---
            energy = sgm_im['en_processed'][()]
            clock = sgm_im['clock_processed'][:]
            dwell_time_ms = np.mean(clock) / 1000.0
            
            x_pos = sgm_im['hex_XP_processed'][:]
            y_pos = sgm_im['hex_YP_processed'][:]
            nx, ny = len(x_pos), len(y_pos)
            
            xl = f"x (um)     E ={energy:.2f} eV     dwell (ms) = {dwell_time_ms:.1f}"
            fileshort = ax_name(file)[1]
            
            # --- Process requested channel ---
            
            # Load Io if needed for normalization
            im_io = None
            if norm:
                im_io = sgm_im['io_processed'][:]

            # --- TEY ---
            if tey:
                im_data = sgm_im['tey_processed'][:]
                label = 'TEY'
                if norm:
                    im_data = im_data / (im_io + 1e-9)
                    label = 'TEY/Io'
                
                return {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                    'yl': f'y (um) SGM image {label} channel',
                    'd': im_data, 'dl': f'{fileshort} {label}'
                }

            # --- Diode ---
            if diode:
                im_data = sgm_im['diode_processed'][:]
                label = 'transmission'
                if norm:
                    im_data = im_data / (im_io + 1e-9)
                    label = 'transmission/Io'
                
                return {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                    'yl': f'y (um) SGM image {label}',
                    'd': im_data, 'dl': f'{fileshort} {label}'
                }

            # --- Io ---
            if io:
                im_io_data = sgm_im['io_processed'][:]
                return {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                    'yl': 'y (um) SGM image Io channel',
                    'd': im_io_data, 'dl': f'{fileshort} Io'
                }

            # --- Dwell ---
            if dwell:
                return {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                    'yl': 'y (um) SGM image Dwell',
                    'd': clock, 'dl': f'{fileshort} dwell'
                }

            # --- Average Partial Fluorescence Yield Spectrum ---
            if pfya:
                im_pfy = sgm_im['sdd_processed'][:] # (4, 256, ny, nx)
                # Average over detectors, y, and x
                fys = np.mean(im_pfy, axis=(0, 2, 3))
                
                return {
                    't': '1d', 'x': np.arange(256), 'd': fys, 'dn': fys,
                    'xl': 'Channel', 'yl': 'Average X-ray fluorescence spectrum',
                    'dl': f'{fileshort} average XRF E={energy:.2f}'
                }

            # --- Regional Partial Fluorescence Yield Image ---
            if pfyr:
                im_pfy = sgm_im['sdd_processed'][:] # (4, 256, ny, nx)
                
                peak_file = pickfile2(title='Peak limit file', filetypes=[("Text files", "*.txt")])
                if not peak_file: return ''
                
                peaks = text_read1(peak_file) # Expects Nx2 array of [low, high]
                
                map_all = np.zeros((ny, nx))
                
                for i, (low, high) in enumerate(peaks):
                    low, high = int(low), int(high)
                    # Sum over detectors and energy channels
                    map_i = np.sum(im_pfy[:, low:high, :, :], axis=(0, 1))
                    
                    dl_tag = f'PFY channel {i}'
                    tmp = {
                        't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                        'yl': f'y (um) SGM image {dl_tag}',
                        'd': map_i.T, # Transpose to (nx, ny)
                        'dl': f'{fileshort} {dl_tag}'
                    }
                    axb_save(tmp)
                    map_all += map_i
                    
                # Return total FY map
                return {
                    't': '2d', 'x': x_pos, 'y': y_pos, 'xl': xl, 'e': energy,
                    'yl': 'y (um) SGM image total FY',
                    'd': map_all.T, # Transpose
                    'dl': f'{fileshort} total FY'
                }

    except Exception as e:
        print(f"Error reading HDF5 file {file}: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing h5_read_sgm_image ---")
    
    # Create a dummy HDF5 file
    dummy_file = "sgm_image_test.hdf5"
    with h5py.File(dummy_file, 'w') as hf:
        entry = hf.create_group('entry1')
        data = entry.create_group('data')
        data.create_dataset('en_processed', data=530.0)
        data.create_dataset('hex_XP_processed', data=np.linspace(0, 5, 50))
        data.create_dataset('hex_YP_processed', data=np.linspace(0, 5, 50))
        data.create_dataset('clock_processed', data=np.ones((50, 50)) * 10000)
        data.create_dataset('tey_processed', data=np.random.rand(50, 50))
        data.create_dataset('sdd_processed', data=np.random.rand(4, 256, 50, 50))
        
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    # Test TEY read
    print("\n1. Testing TEY read...")
    result_tey = h5_read_sgm_image(tey=True)
    if result_tey:
        print(f"  Result type: {result_tey['t']}, shape: {result_tey['d'].shape}")
        assert result_tey['t'] == '2d'
        assert result_tey['d'].shape == (50, 50)
        
    # Test PFYA read
    print("\n2. Testing PFYA read...")
    result_pfya = h5_read_sgm_image(pfya=True)
    if result_pfya:
        print(f"  Result type: {result_pfya['t']}, shape: {result_pfya['d'].shape}")
        assert result_pfya['t'] == '1d'
        assert result_pfya['d'].shape == (256,)
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
        
    print("\nTest complete.")
