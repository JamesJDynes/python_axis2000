import numpy as np
import os
from tkinter import filedialog

# Hyperspy is a powerful library for reading .dm3/.dm4 files
# It needs to be installed: pip install hyperspy
try:
    import hyperspy.api as hs
except ImportError:
    print("This script requires Hyperspy: 'pip install hyperspy'")
    hs = None

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

def read_dm_datacube(file=None, nof=False, **kwargs):
    """
    Reads a DigitalMicrograph (.dm3, .dm4) data cube.
    """
    if hs is None:
        print("Hyperspy library not found. Cannot read .dm files.")
        return 0
        
    if not file:
        fltr = "*.dm3 *.dm4"
        file = filedialog.askopenfilename(
            title="Select DigitalMicrograph Data Cube",
            filetypes=[("DM files", fltr), ("All files", "*.*")]
        )
    if not file:
        return 0

    try:
        # --- Load file using Hyperspy ---
        s_hyper = hs.load(file)

        # --- Extract Data and Metadata ---
        # Hyperspy loads data with axes in (z, y, x) order typically.
        # We need to conform to the aXis convention of (x, y, z).
        data = s_hyper.data
        
        # Get axes information from the axes manager
        ax_info = s_hyper.axes_manager
        
        # Find which Hyperspy axis corresponds to which physical axis
        # This can be complex. Let's assume a standard order for now.
        # e.g., ax_info[0] is Z, ax_info[1] is Y, ax_info[2] is X
        
        z_axis_info = ax_info[0]
        y_axis_info = ax_info[1]
        x_axis_info = ax_info[2]
        
        # Construct axes
        x_axis = x_axis_info.offset + np.arange(x_axis_info.size) * x_axis_info.scale
        y_axis = y_axis_info.offset + np.arange(y_axis_info.size) * y_axis_info.scale
        z_axis = z_axis_info.offset + np.arange(z_axis_info.size) * z_axis_info.scale
        
        # Transpose data from (z, y, x) to aXis (x, y, z)
        d_transposed = data.transpose(2, 1, 0)

        # --- Create aXis Structure ---
        s = {
            't': '3d',
            'x': x_axis,
            'y': y_axis,
            'z': z_axis,
            'd': d_transposed.astype(float),
            'xl': f"{x_axis_info.name} ({x_axis_info.units})",
            'yl': f"{y_axis_info.name} ({y_axis_info.units})",
            'zl': f"{z_axis_info.name} ({z_axis_info.units})",
            'dl': s_hyper.metadata.get('General', {}).get('title', os.path.basename(file))
        }
        
        return s

    except Exception as e:
        print(f"Error reading DM file {file}: {e}")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing read_dm_datacube ---")

    # Creating a dummy .dm3 file is complex.
    # This test will check the flow by mocking the file dialog.
    # To run a real test, you would need a sample .dm3 file.
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    
    # To run a real test, replace "dummy.dm3" with a path to a real file
    # and comment out the mocking line.
    filedialog.askopenfilename = lambda **kwargs: "dummy.dm3" 
    
    # Mock the hyperspy load function for automated testing
    class MockAxis:
        def __init__(self, name, units, size, scale, offset):
            self.name, self.units, self.size, self.scale, self.offset = name, units, size, scale, offset
    class MockSignal:
        def __init__(self):
            self.data = np.random.rand(10, 25, 50) # z, y, x
            self.axes_manager = [
                MockAxis('Energy loss', 'eV', 10, 0.5, 100),
                MockAxis('Y', 'nm', 25, 2, 0),
                MockAxis('X', 'nm', 50, 2, 0)
            ]
            self.metadata = {'General': {'title': 'Test DM Cube'}}
    
    if hs:
        original_hs_load = hs.load
        hs.load = lambda file: MockSignal()

    # Run the function
    result = read_dm_datacube()

    if hs:
        hs.load = original_hs_load

    if result:
        print("\nSuccessfully processed DM file (mocked).")
        print(f"  Result type: {result['t']}")
        print(f"  Data shape: {result['d'].shape}")
        print(f"  X-axis label: {result['xl']}")

        # Verification
        assert result['t'] == '3d'
        assert result['d'].shape == (50, 25, 10) # (nx, ny, nz)
        assert result['xl'] == "X (nm)"
        assert np.isclose(result['z'][0], 100.0) # Check z-axis offset
        print("Test passed.")
    else:
        print("Test failed (or Hyperspy is not installed).")

    print("\nTest complete.")
