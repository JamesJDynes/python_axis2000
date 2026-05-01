import numpy as np
import h5py
import os
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def read_maxiv_h5(file=None, nof=False, stack=False, **kwargs):
    """
    Reads HDF5 files from the MAX IV BLOCH beamline.
    Can read a single image or a full stack.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select MAX IV HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Common paths ---
            base_path = '/entry1/measurement/'
            data_path = base_path + 'sdd_sum'
            x_axis_path = base_path + 'sdd_x'
            y_axis_path = base_path + 'sdd_y'
            
            if data_path not in hf:
                raise ValueError(f"Dataset '{data_path}' not found in HDF5 file.")

            # --- Read based on mode ---
            if stack:
                # --- STACK MODE ---
                print("Reading full stack...")
                data_cube = hf[data_path][:] # Expected shape (nE, nY, nX)
                ev = hf[base_path + 'energy'][:]
                x_axis = hf[x_axis_path][:]
                y_axis = hf[y_axis_path][:]
                
                nx, ny, n_files = len(x_axis), len(y_axis), len(ev)

                # Transpose from (nE, nY, nX) to aXis (nX, nY, nE)
                image_stack = data_cube.transpose(2, 1, 0)

                # Populate state for stack_wb
                AXIS_STATE['image_stack'] = image_stack
                AXIS_STATE['ev'] = ev
                AXIS_STATE['n_cols'] = nx
                AXIS_STATE['n_rows'] = ny
                AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = x_axis[0], x_axis[-1]
                AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = y_axis[0], y_axis[-1]
                AXIS_STATE['filename_ev_msec_list'] = [f"E={e:.2f}" for e in ev]

                output_filename = filedialog.asksaveasfilename(
                    title="Save Binary Stack As...",
                    initialfile=f"{os.path.splitext(os.path.basename(file))[0]}.ncb",
                    defaultextension=".ncb"
                )
                if output_filename:
                    stack_wb(output_filename)
                    return output_filename
                else:
                    return ''

            else:
                # --- SINGLE IMAGE MODE ---
                data = hf[data_path][:]
                
                if data.ndim == 3:
                    num_slices = data.shape[0]
                    img_num = simpledialog.askinteger(
                        "Select Slice",
                        f"Select image number (0 to {num_slices-1})",
                        minvalue=0, maxvalue=num_slices-1
                    )
                    if img_num is None: return 0
                    # Extract slice, shape is (nY, nX)
                    d_slice = data[img_num, :, :]
                elif data.ndim == 2:
                    d_slice = data # Shape is (nY, nX)
                else:
                    raise ValueError(f"Unsupported data dimension: {data.ndim}")

                # Transpose to aXis convention (nX, nY)
                d_transposed = d_slice.T
                
                x_axis = hf[x_axis_path][:]
                y_axis = hf[y_axis_path][:]
                
                s = {
                    't': '2d',
                    'x': x_axis,
                    'y': y_axis,
                    'd': d_transposed.astype(float),
                    'dl': f"{os.path.basename(file)} - Slice {img_num if data.ndim==3 else ''}"
                }
                return s

    except Exception as e:
        print(f"Error reading MAX IV HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_maxiv_h5 ---")

    # Create a dummy HDF5 file
    dummy_file = "test_maxiv.h5"
    with h5py.File(dummy_file, 'w') as hf:
        meas = hf.create_group('/entry1/measurement')
        # Create data with shape (nE, nY, nX)
        meas.create_dataset('sdd_sum', data=np.random.rand(10, 25, 50))
        meas.create_dataset('sdd_x', data=np.linspace(0, 10, 50))
        meas.create_dataset('sdd_y', data=np.linspace(0, 5, 25))
        meas.create_dataset('energy', data=np.linspace(280, 290, 10))

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # --- Test 1: Stack Mode ---
    print("\n1. Testing Stack Mode...")
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"
    result_stack = read_maxiv_h5(stack=True)
    if result_stack:
        final_stack = AXIS_STATE.get('image_stack')
        assert final_stack.shape == (50, 25, 10) # nx, ny, nE
        print("  Test 1 passed.")

    # --- Test 2: Single Image Mode ---
    print("\n2. Testing Single Image Mode...")
    simpledialog.askinteger = lambda *args, **kwargs: 3 # Select slice 3
    result_2d = read_maxiv_h5(stack=False)
    if result_2d:
        assert result_2d['t'] == '2d'
        assert result_2d['d'].shape == (50, 25) # nx, ny
        print("  Test 2 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
