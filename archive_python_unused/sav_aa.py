import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

def sav_aa(s, file=None):
    """
    Saves the current 1D data set in AXIS ASCII format.

    This is a Python conversion of the IDL procedure SAV_AA.

    Args:
        s (dict): An aXis 1D data structure.
        file (str, optional): The path to the output file. If not provided,
                              a dialog is opened.
    """
    if not isinstance(s, dict) or s.get('t') != '1d':
        print("Error: Input must be a 1D aXis data structure.")
        return

    if not file:
        defpath = AXIS_STATE.get('DefPath', '')
        file = filedialog.asksaveasfilename(
            title="Save AXIS ASCII file",
            initialdir=defpath,
            defaultextension=".dat",
            filetypes=[("AXIS ASCII", "*.dat"), ("All files", "*.*")]
        )
    
    if not file:
        print("Save cancelled.")
        return

    try:
        with open(file, 'w') as f:
            # Write header strings
            f.write(f"{s.get('dl', '')}\n")
            f.write(f"{s.get('xl', '')}\n")
            f.write(f"{s.get('yl', '')}\n")
            
            # Write number of points
            num_points = len(s.get('x', []))
            f.write(f"{num_points}\n")
            
            # Write X and D arrays as space-separated strings
            x_str = ' '.join(map(str, s.get('x', [])))
            d_str = ' '.join(map(str, s.get('d', [])))
            
            f.write(f"{x_str}\n")
            f.write(f"{d_str}\n")
            
        print(f"Data successfully saved to '{file}'")

    except Exception as e:
        print(f"Error writing file '{file}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing sav_aa ---")

    # Create a dummy 1D aXis structure
    dummy_s = {
        't': '1d',
        'dl': 'Test Spectrum',
        'xl': 'Energy (eV)',
        'yl': 'Counts',
        'x': np.array([280.1, 280.2, 280.3]),
        'd': np.array([100, 150, 120])
    }
    dummy_file = "test_save.dat"

    # Mock the file dialog to avoid GUI interaction in test
    # This part is only for the test; in real use, the dialog would appear.
    original_asksaveasfilename = filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function without providing a file to test the dialog path
    sav_aa(dummy_s)
    
    # Restore the original function
    filedialog.asksaveasfilename = original_asksaveasfilename

    # Verification
    print("\nVerifying output file...")
    try:
        with open(dummy_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        assert lines[0] == 'Test Spectrum'
        assert lines[1] == 'Energy (eV)'
        assert lines[2] == 'Counts'
        assert int(lines[3]) == 3
        assert lines[4] == '280.1 280.2 280.3'
        assert lines[5] == '100 150 120'
        
        print("Output file content is correct.")
        print("Test passed.")

    except FileNotFoundError:
        print("Test failed: Output file was not created.")
    except (AssertionError, IndexError) as e:
        print(f"Test failed: Output file content is incorrect. Error: {e}")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
