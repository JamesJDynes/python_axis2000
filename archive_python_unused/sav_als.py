import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

def axis_log(message):
    """Placeholder for logging messages."""
    print(f"LOG: {message}")

def sav_als(s=None, file=None):
    """
    Saves the current 2D data set in ALS ASCII format (*.img).

    This is a Python conversion of the IDL procedure SAV_ALS.

    Args:
        s (dict, optional): An aXis 2D data structure. If not provided,
                            the current buffer is used.
        file (str, optional): The path to the output file. If not provided,
                              a dialog is opened.
    """
    if not isinstance(s, dict) or s.get('t') != '2d':
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        try:
            s = AXIS_STATE.get('Data', [])[cur_buf]
        except (IndexError, TypeError):
            s = None
        
        if not isinstance(s, dict) or s.get('t') != '2d':
            print("Error: No valid 2D data structure provided or in current buffer.")
            return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save ALS ASCII file",
            initialdir=defpath,
            defaultextension=".img",
            filetypes=[("ALS IMG", "*.img"), ("All files", "*.*")]
        )
    
    if not file:
        axis_log("file name of zero length. Save aborted")
        return

    try:
        with open(file, 'w') as f:
            # --- Calculate and write header ---
            nx = len(s.get('x', []))
            ny = len(s.get('y', []))
            x_start = s['x'][0] if nx > 0 else 0
            x_step = s['x'][1] - s['x'][0] if nx > 1 else 1.0
            y_start = s['y'][0] if ny > 0 else 0
            y_step = s['y'][1] - s['y'][0] if ny > 1 else 1.0
            
            f.write(f"title: {s.get('dl', '')}\n")
            f.write(f"x-pixels: {nx}\n")
            f.write(f"y-pixels: {ny}\n")
            f.write(f"x-start: {x_start}\n")
            f.write(f"x-step: {x_step}\n")
            f.write(f"y-start: {y_start}\n")
            f.write(f"y-step: {y_step}\n")
            f.write(f"energy: {s.get('e', 0.0)}\n")
            f.write("dwell: 0.0\n")
            f.write(f"x-label: {s.get('xl', '')}\n")
            f.write(f"y-label: {s.get('yl', '')}\n")
            f.write("end\n")
            
            # --- Write Data ---
            # The IDL printf command writes the array column by column.
            # To replicate this, we flatten the numpy array in column-major order ('F').
            data = s.get('d', np.array([]))
            flat_data_str = ' '.join(map(str, data.flatten(order='F')))
            f.write(flat_data_str)
            
        print(f"Data successfully saved to '{file}'")

    except Exception as e:
        print(f"Error writing file '{file}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sav_als ---")

    # Create a dummy 2D aXis structure (3x2 image)
    dummy_s = {
        't': '2d',
        'dl': 'Test Image',
        'xl': 'X-Axis', 'yl': 'Y-Axis', 'e': 500.0,
        'x': np.array([10.0, 11.0, 12.0]),
        'y': np.array([20.0, 22.0]),
        'd': np.array([[1, 4], [2, 5], [3, 6]]) # Shape is (nx, ny)
    }
    dummy_file = "test_save.img"

    # Mock the file dialog
    original_asksaveasfilename = filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    sav_als(dummy_s)
    
    # Restore the original function
    filedialog.asksaveasfilename = original_asksaveasfilename

    # Verification
    print("\nVerifying output file...")
    try:
        with open(dummy_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        assert lines[0] == 'title: Test Image'
        assert lines[1] == 'x-pixels: 3'
        assert lines[4] == 'x-step: 1.0'
        assert lines[10] == 'y-label: Y-Axis'
        assert lines[11] == 'end'
        # Data was [[1,4],[2,5],[3,6]]. Flattened column-major should be "1 2 3 4 5 6"
        assert lines[12] == '1 2 3 4 5 6'
        
        print("Output file content is correct.")
        print("Test passed.")

    except (FileNotFoundError, IndexError, AssertionError) as e:
        print(f"Test failed: Output file content is incorrect. Error: {e}")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
