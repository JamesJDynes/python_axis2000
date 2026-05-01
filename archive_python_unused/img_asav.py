import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def save_alignment_data(filename, data):
    """Helper function to save alignment data to a file."""
    if not data or 'x' not in data or 'd' not in data:
        print(f"Warning: No valid data to save for {filename}")
        return
        
    # The IDL code checks for a marker point and skips it.
    # if tmp.x(1) EQ tmp.x(0)+0.001 then low = 1
    low = 0
    if len(data['x']) > 1 and np.isclose(data['x'][1], data['x'][0] + 0.001):
        low = 1
        
    try:
        with open(filename, 'w') as f:
            for i in range(low, len(data['x'])):
                f.write(f"{data['x'][i]} {data['d'][i]}\n")
        print(f"Data written to: {filename}")
    except Exception as e:
        print(f"Error writing to {filename}: {e}")

def img_asav(one_pt=False):
    """
    Saves shift and stretch parameters from alignment buffers to files.
    """
    
    # Ask for a base filename
    base_file = filedialog.asksaveasfilename(
        title="Save Alignment Data As...",
        defaultextension=".a*",
        filetypes=[("Alignment files", "*.a*")]
    )
    
    if not base_file:
        return
        
    base, _ = os.path.splitext(base_file)
    
    # --- Save alignment data from buffers ---
    # Buffer 5: X1
    save_alignment_data(base + '.aX1', AXIS_STATE.get('Data', {}).get(5))
    
    # Buffer 6: Y1
    save_alignment_data(base + '.aY1', AXIS_STATE.get('Data', {}).get(6))
    
    if not one_pt:
        # Buffer 8: X2
        save_alignment_data(base + '.aX2', AXIS_STATE.get('Data', {}).get(8))
        # Buffer 9: Y2
        save_alignment_data(base + '.aY2', AXIS_STATE.get('Data', {}).get(9))
        # Buffer 7 (Stretch) is not saved in the original code, so we skip it.
        
    # --- Save list of filenames ---
    sl_filename = base + '.sl'
    f_store = AXIS_STATE.get('Data', {}).get(10)
    
    if f_store and 'f' in f_store:
        try:
            with open(sl_filename, 'w') as f:
                # Write path on the first line
                if f_store['f']:
                    first_file_path = os.path.dirname(f_store['f'][0])
                    f.write(first_file_path + '\n')
                
                # Write filenames
                for filepath in f_store['f']:
                    f.write(os.path.basename(filepath) + '\n')
            print(f"Stack list written to: {sl_filename}")
        except Exception as e:
            print(f"Error writing stack list file: {e}")
            
    print("Save alignment complete.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing img_asav ---")
    
    # Setup dummy state
    AXIS_STATE['Data'] = [None] * 11
    
    # Populate buffers with dummy alignment data
    # Buffer 5 (X1)
    AXIS_STATE['Data'][5] = {'x': np.array([1.0, 2.0, 3.0]), 'd': np.array([10, 11, 12])}
    # Buffer 6 (Y1)
    AXIS_STATE['Data'][6] = {'x': np.array([1.0, 2.0, 3.0]), 'd': np.array([100, 101, 102])}
    # Buffer 8 (X2)
    AXIS_STATE['Data'][8] = {'x': np.array([1.0, 2.0, 3.0]), 'd': np.array([50, 51, 52])}
    # Buffer 10 (File list)
    AXIS_STATE['Data'][10] = {'n': 2, 'f': ['/path/to/img1.axb', '/path/to/img2.axb']}
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.asksaveasfilename = lambda **kwargs: "test_alignment"
    
    # Run the function
    img_asav(one_pt=False)
    
    # Verify output files
    files_to_check = ['test_alignment.aX1', 'test_alignment.aY1', 'test_alignment.aX2', 'test_alignment.sl']
    
    all_found = True
    for f in files_to_check:
        if os.path.exists(f):
            print(f"Verified that '{f}' was created.")
            os.remove(f)
        else:
            print(f"Error: '{f}' was not created.")
            all_found = False
            
    if all_found:
        print("\nTest passed.")
    else:
        print("\nTest failed.")
