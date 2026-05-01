import numpy as np
import h5py
import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def reconstruct_image(x_pos, y_pos, signal):
    """Helper function to reconstruct a 2D image from 1D scan data."""
    x_axis = np.unique(x_pos)
    y_axis = np.unique(y_pos)
    nx, ny = len(x_axis), len(y_axis)

    if nx * ny != len(signal):
        print(f"Warning: Scan data size ({len(signal)}) does not match grid size ({nx}x{ny}).")
        return None, None, None

    image = np.zeros((nx, ny))
    x_map = {val: i for i, val in enumerate(x_axis)}
    y_map = {val: i for i, val in enumerate(y_axis)}

    for i in range(len(signal)):
        ix, iy = x_map.get(x_pos[i]), y_map.get(y_pos[i])
        if ix is not None and iy is not None:
            image[ix, iy] = signal[i]
            
    return image, x_axis, y_axis

def read_pystxm_coarse_pp_image(file=None, nof=False, **kwargs):
    """
    Reads a pySTXM "ping-pong" coarse image scan from an HDF5 file.
    Separates forward and backward scans and allows user to select.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select pySTXM Ping-Pong Scan HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            entry_key = next(iter(hf.keys()))
            base_path = f'/{entry_key}/measurement/'
            
            samx = hf[base_path + 'samx'][:]
            samy = hf[base_path + 'samy'][:]
            signal = hf[base_path + 'sdd_sum'][:]

        # --- Find turnaround point for ping-pong scan ---
        diff_x = np.diff(samx)
        # Find where the sign of the difference changes
        turnaround_idx = np.where(np.sign(diff_x[:-1]) != np.sign(diff_x[1:]))[0]
        
        if len(turnaround_idx) == 0:
            print("This does not appear to be a ping-pong scan. Reading as a single image.")
            img, x_ax, y_ax = reconstruct_image(samx, samy, signal)
            d_final, dl_suffix = img, " (Full)"
        else:
            split_idx = turnaround_idx[0] + 1
            
            # --- Reconstruct Forward and Backward Images ---
            img_fwd, x_ax, y_ax = reconstruct_image(samx[:split_idx], samy[:split_idx], signal[:split_idx])
            img_bwd, _, _ = reconstruct_image(samx[split_idx:], samy[split_idx:], signal[split_idx:])
            
            # --- Ask User for Choice ---
            prompt = "Select image to load:\n\n1. Forward\n2. Backward\n3. Average"
            choice = simpledialog.askinteger("Select Image", prompt, minvalue=1, maxvalue=3)
            
            if choice == 1:
                d_final, dl_suffix = img_fwd, " (Fwd)"
            elif choice == 2:
                d_final, dl_suffix = img_bwd, " (Bwd)"
            elif choice == 3:
                d_final, dl_suffix = (img_fwd + img_bwd) / 2.0, " (Avg)"
            else:
                return 0 # Cancelled

        if d_final is None:
            print("Image reconstruction failed.")
            return 0

        # --- Create aXis Structure ---
        s = {
            't': '2d',
            'x': x_ax,
            'y': y_ax,
            'd': d_final,
            'xl': 'X Position',
            'yl': 'Y Position',
            'dl': f"{ax_name(file)[1]}{dl_suffix}"
        }
        return s

    except Exception as e:
        print(f"Error reading pySTXM ping-pong scan file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_pystxm_coarse_pp_image ---")

    # Create a dummy HDF5 file for a 3x2 ping-pong scan
    dummy_file = "test_pystxm_pp.h5"
    # Forward scan
    x_fwd = np.array([10, 20, 30, 10, 20, 30])
    y_fwd = np.array([100, 100, 100, 200, 200, 200])
    s_fwd = np.array([1, 2, 3, 4, 5, 6])
    # Backward scan (note x direction is reversed)
    x_bwd = np.array([30, 20, 10, 30, 20, 10])
    y_bwd = np.array([300, 300, 300, 400, 400, 400])
    s_bwd = np.array([11, 12, 13, 14, 15, 16])
    
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        meas.create_dataset('samx', data=np.concatenate([x_fwd, x_bwd]))
        meas.create_dataset('samy', data=np.concatenate([y_fwd, y_bwd]))
        meas.create_dataset('sdd_sum', data=np.concatenate([s_fwd, s_bwd]))

    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askinteger = lambda *args, **kwargs: 3 # Choose 'Average'

    # Run the function
    result = read_pystxm_coarse_pp_image()

    if result:
        print("\nSuccessfully read and processed ping-pong scan.")
        print(f"  Data shape: {result['d'].shape}")
        
        # Verification
        # Fwd image: [[1,4],[2,5],[3,6]]
        # Bwd image: [[13,16],[12,15],[11,14]] (x is reversed)
        # Average at (ix=0, iy=0) is (1+13)/2 = 7
        # Average at (ix=2, iy=1) is (6+14)/2 = 10
        assert result['d'].shape == (3, 2)
        assert np.isclose(result['d'][0, 0], 7.0)
        assert np.isclose(result['d'][2, 1], 10.0)
        print("  Averaging verified.")
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
