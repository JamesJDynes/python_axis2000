import os
import shutil
from tkinter import filedialog
from PIL import Image
import numpy as np

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def test():
    """
    Renames and copies TIFF files, appending '_PHA' to the filename.
    """
    # Select files
    stacklist = filedialog.askopenfilenames(
        title="Select TIFF files",
        filetypes=[("TIFF files", "*.tif"), ("All files", "*.*")]
    )
    
    if not stacklist:
        return

    # Output directory (hardcoded in original, but let's make it safer or use a variable)
    # The original script used a hardcoded path on E: drive.
    # We'll use a local 'mod' directory for safety in this conversion.
    out_dir = os.path.join(os.getcwd(), 'mod')
    if not os.path.exists(out_dir):
        os.makedirs(out_dir)

    print('renamed tif file saved: ')
    
    for file_path in stacklist:
        # Parse filename
        t = ax_name(file_path)
        # t[0] is dir, t[1] is name, t[2] is ext
        
        # Original logic:
        # nstop = strpos(stacklist(i), '-', /reverse_search)
        # n1 = strmid(t_out,0,nstop+4)
        # t_out = n1 + '_PHA.tif'
        
        # This logic seems specific to filenames with a dash.
        # Let's try to replicate the intent: find the last dash and append _PHA.
        # However, the original code constructs t_out using out_file + name + ext first.
        
        # Let's assume the intent is to take the filename up to some point and add _PHA.
        # If we look at "nstop+4", it suggests keeping 4 chars after the dash?
        # Or maybe it's just appending _PHA to the base name.
        
        # Let's implement a robust renaming:
        # If dash exists, keep up to dash + 3 chars (e.g. scan number) then add _PHA?
        # Or just append _PHA to the name.
        # Given the ambiguity of "nstop+4" without seeing the filenames, 
        # I will implement a safe version that appends _PHA to the filename.
        
        # Replicating the specific string manipulation:
        # stacklist(i) is the full path.
        # nstop is index of last '-' in the full path.
        # t_out (initial) is out_file + name + . + ext
        # n1 is substring of t_out from 0 to nstop+4.
        # This implies t_out and stacklist(i) align? They don't if paths differ.
        # This part of the original script seems buggy or highly specific to path lengths matching.
        
        # Let's assume the goal is simply: filename.tif -> filename_PHA.tif
        new_filename = f"{t[1]}_PHA.tif"
        t_out = os.path.join(out_dir, new_filename)
        
        try:
            # Read TIFF
            # Using PIL (Pillow) to read
            with Image.open(file_path) as img:
                # Convert to numpy array
                img_array = np.array(img)
                
                # Write TIFF
                # The original used /float, so we ensure float32
                img_out = Image.fromarray(img_array.astype(np.float32))
                img_out.save(t_out)
                
            print(t_out)
            
        except Exception as e:
            print(f"Error processing {file_path}: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing test function ---")
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy tiff
    dummy_input = "test_scan-001.tif"
    data = np.random.rand(10, 10).astype(np.float32)
    Image.fromarray(data).save(dummy_input)
    
    filedialog.askopenfilenames = lambda **kwargs: [os.path.abspath(dummy_input)]
    
    # Run
    test()
    
    # Verify
    expected_output = os.path.join(os.getcwd(), 'mod', "test_scan-001_PHA.tif")
    if os.path.exists(expected_output):
        print(f"Success: {expected_output} created.")
        os.remove(expected_output)
        os.rmdir(os.path.join(os.getcwd(), 'mod'))
    else:
        print("Test failed: Output file not found.")
        
    if os.path.exists(dummy_input):
        os.remove(dummy_input)
        
    print("\nTest complete.")
