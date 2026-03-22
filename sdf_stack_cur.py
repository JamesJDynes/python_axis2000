import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

# --- Placeholder/Imported functions ---
try:
    from read_sdf import read_sdf
except ImportError:
    print("Warning: This script requires 'read_sdf.py'. Using a placeholder.")
    def read_sdf(file, **kwargs):
        # Placeholder returns a dummy structure
        return None

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def sdf_stack_cur(file=None, silent=False):
    """
    Reads a stack of images in SDF format and converts it to an
    aXis 3D data structure.
    """
    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.askopenfilename(
            title="Select SDF Stack file",
            initialdir=defpath,
            filetypes=[("SDF files", "*.sdf"), ("All files", "*.*")]
        )
    if not file:
        return None

    # --- Read from SDF format using the dedicated reader ---
    s = read_sdf(file=file)

    if not s or not isinstance(s, dict):
        print(f"Failed to parse SDF file: {file}")
        return None

    try:
        # --- Generate AXIS format structure from the parsed dictionary ---
        filename = s.get('filename', file)
        dl = ax_name(filename)[1]

        # Extract axis parameters
        x_params = s.get('x', {})
        y_params = s.get('y', {})
        z_params = s.get('z', {})
        
        nx = x_params.get('max', 0) - x_params.get('min', 0) + 1
        ny = y_params.get('max', 0) - y_params.get('min', 0) + 1
        nz = z_params.get('max', 0) - z_params.get('min', 0) + 1

        # Generate axes
        x = np.arange(nx) * x_params.get('step', 1.0) + x_params.get('min', 0)
        y = np.arange(ny) * y_params.get('step', 1.0) + y_params.get('min', 0)
        z = np.arange(nz) * z_params.get('step', 1.0) + z_params.get('min', 0)
        
        # Get data and labels
        d = s.get('data')
        xl = x_params.get('name', 'X')
        yl = y_params.get('name', 'Y')
        zl = z_params.get('name', 'Z')

        if d.shape != (nx, ny, nz):
            print(f"Warning: Data shape {d.shape} does not match dimensions from header ({nx},{ny},{nz}).")

        # Assemble the final aXis structure
        s_out = {
            't': '3d', 'x': x, 'y': y, 'z': z, 'd': d,
            'xl': xl, 'yl': yl, 'zl': zl, 'dl': dl
        }
        
        return s_out

    except (KeyError, TypeError, AttributeError) as e:
        print(f"Error processing parsed SDF structure: {e}")
        print("The SDF file may not be a valid stack file.")
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sdf_stack_cur ---")

    # Mock the read_sdf function to return a pre-defined dictionary
    def mock_read_sdf(file, **kwargs):
        print(f"Mocking read_sdf for file: {file}")
        nx, ny, nz = 10, 8, 5
        return {
            'filename': file,
            'x': {'min': 0, 'max': nx - 1, 'step': 0.1, 'name': 'X-Axis'},
            'y': {'min': 0, 'max': ny - 1, 'step': 0.2, 'name': 'Y-Axis'},
            'z': {'min': 280, 'max': 284, 'step': 1.0, 'name': 'Energy'},
            'data': np.random.rand(nx, ny, nz)
        }
    
    # Replace the actual read_sdf with our mock
    original_read_sdf = read_sdf
    read_sdf = mock_read_sdf
    
    # Mock the file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "dummy_stack.sdf"

    # Run the function
    result = sdf_stack_cur()

    # Restore the original function
    read_sdf = original_read_sdf

    if result:
        print("\nSuccessfully processed SDF stack structure.")
        print(f"  Result type: {result['t']}")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  Z-axis label: {result['zl']}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (10, 8, 5)
        assert result['zl'] == 'Energy'
        assert len(result['z']) == 5
        assert np.isclose(result['z'][0], 280.0)
        assert np.isclose(result['z'][-1], 284.0)
        print("Test passed.")
    else:
        print("Test failed.")

    print("\nTest complete.")
