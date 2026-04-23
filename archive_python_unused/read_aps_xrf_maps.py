import numpy as np
import h5py
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_aps_xrf_maps(file=None, map_name=None, nof=False, **kwargs):
    """
    Reads APS XRF maps from HDF5 files.

    Can return either the full 3D data cube or a single 2D elemental map.
    """
    if not file:
        fltr = "*.h5"
        if nof: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select APS XRF HDF5 file",
            filetypes=[("HDF5 files", fltr)]
        )
    if not file:
        return 0

    try:
        with h5py.File(file, 'r') as hf:
            # --- Read common datasets ---
            x_axis = hf['/MAPS/x_axis'][:]
            y_axis = hf['/MAPS/y_axis'][:]
            channel_names_bytes = hf['/MAPS/channel_names'][:]
            
            # Decode channel names from bytes to strings
            channel_names = [name.decode('utf-8') for name in channel_names_bytes]

            # --- Read the main data ---
            xrf_data = hf['/MAPS/XRF_roi'][:] # Shape is likely (y, x, channels)

            # --- Determine output type ---
            if map_name:
                # --- Extract a single 2D map ---
                try:
                    map_index = channel_names.index(map_name)
                except ValueError:
                    print(f"Error: Map name '{map_name}' not found in channels.")
                    print(f"Available channels: {channel_names}")
                    return 0
                
                # Extract the 2D slice for the specified element
                # Data shape is (y, x, channels), so we slice the last dimension
                d_slice = xrf_data[:, :, map_index]
                
                # Transpose to match aXis convention (x, y)
                d_transposed = d_slice.T

                s = {
                    't': '2d',
                    'x': x_axis,
                    'y': y_axis,
                    'd': d_transposed.astype(float),
                    'dl': f"{os.path.basename(file)} - {map_name} map"
                }

            else:
                # --- Return the full 3D stack ---
                # Transpose from (y, x, channels) to (x, y, channels) for aXis
                d_transposed = xrf_data.transpose(1, 0, 2)

                s = {
                    't': '3d',
                    'x': x_axis,
                    'y': y_axis,
                    'z': np.arange(len(channel_names)), # Use index for z-axis
                    'd': d_transposed.astype(float),
                    'zl': 'Channel',
                    'z_names': channel_names, # Custom field for channel names
                    'dl': f"{os.path.basename(file)} - Full XRF Stack"
                }
        
        return s

    except Exception as e:
        print(f"Error reading APS HDF5 file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_aps_xrf_maps ---")

    # Create a dummy HDF5 file
    dummy_file = "test_aps.h5"
    with h5py.File(dummy_file, 'w') as hf:
        maps_grp = hf.create_group('MAPS')
        maps_grp.create_dataset('x_axis', data=np.linspace(0, 10, 50))
        maps_grp.create_dataset('y_axis', data=np.linspace(0, 5, 25))
        
        channels = [b'Ca', b'Fe', b'Zn']
        maps_grp.create_dataset('channel_names', data=channels)
        
        # Create dummy data with shape (y, x, channels)
        maps_grp.create_dataset('XRF_roi', data=np.random.rand(25, 50, 3))

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # --- Test 1: Read full 3D stack ---
    print("\n1. Reading full 3D stack...")
    result_3d = read_aps_xrf_maps()
    if result_3d:
        print(f"  Result type: {result_3d['t']}")
        print(f"  Data shape: {result_3d['d'].shape}")
        print(f"  Channel names: {result_3d['z_names']}")
        assert result_3d['t'] == '3d'
        assert result_3d['d'].shape == (50, 25, 3) # (nx, ny, nz)
        assert result_3d['z_names'] == ['Ca', 'Fe', 'Zn']
        print("  Test 1 passed.")

    # --- Test 2: Read single 2D map ---
    print("\n2. Reading single 'Fe' map...")
    result_2d = read_aps_xrf_maps(map_name='Fe')
    if result_2d:
        print(f"  Result type: {result_2d['t']}")
        print(f"  Data shape: {result_2d['d'].shape}")
        assert result_2d['t'] == '2d'
        assert result_2d['d'].shape == (50, 25) # (nx, ny)
        print("  Test 2 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
