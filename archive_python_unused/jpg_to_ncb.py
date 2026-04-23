import numpy as np
import tkinter as tk
from tkinter import filedialog
import os
from PIL import Image

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_readlist(list_file):
    """Reads a list of filenames from a file."""
    try:
        with open(list_file, 'r') as f:
            return [line.strip() for line in f if line.strip()]
    except Exception as e:
        print(f"Error reading list file: {e}")
        return []

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_path(file1):
    """Placeholder for finding the correct path."""
    return os.path.dirname(file1) + os.sep

def jpg_to_ncb(group_leader=None):
    """
    Converts a series of JPEG (*.jpg) image files into a binary stack file.
    The JPG files are those listed in a '*.sl' file.
    """
    
    # --- Select stack list file ---
    listfile = filedialog.askopenfilename(
        title='Select JPG stack list file',
        filetypes=[("Stack List", "*.sl"), ("All files", "*.*")]
    )
    
    if not listfile:
        return 0
        
    filename_list = stack_readlist(listfile)
    if not filename_list:
        print("No files found in list.")
        return 0

    # --- Resolve paths ---
    base_path = get_path(listfile)
    
    resolved_list = []
    for fname in filename_list:
        resolved_list.append(os.path.join(base_path, fname))
            
    filename_list = resolved_list
    n_files = len(filename_list)
    
    print(f"First file to process is {filename_list[0]}")
    
    # --- Read first file to define dimensions ---
    try:
        with Image.open(filename_list[0]) as img:
            # The IDL code calls img_load with /values, which implies grayscale.
            img_gray = img.convert('L')
            data = np.array(img_gray)
            ny, nx = data.shape
            x_axis = np.arange(nx)
            y_axis = np.arange(ny)
            
    except Exception as e:
        print(f"Error reading first file {filename_list[0]}: {e}")
        return 0
        
    # --- Initialize stack ---
    image_stack = np.zeros((nx, ny, n_files))
    energy = np.zeros(n_files)
    filename_ev_msec_list = []
    
    # --- Read all images ---
    print("Reading images...")
    for i, fname in enumerate(filename_list):
        try:
            with Image.open(fname) as img:
                img_gray = img.convert('L')
                data = np.array(img_gray).T # Transpose to (nx, ny)
                
                if data.shape != (nx, ny):
                    print(f"Warning: Image {fname} has different size. Skipping.")
                    continue
                    
                image_stack[:, :, i] = data
                
                energy[i] = 0.0 # JPGs don't have energy metadata
                dwell = 0.0
                
                filename_ev_msec_list.append(f"jpg {energy[i]:.2f}  {dwell:.2f}")
                
                t = ax_name(fname)
                axis_log(t[1])
                
        except Exception as e:
            print(f"Error reading {fname}: {e}")

    # --- Save Stack ---
    filename = filedialog.asksaveasfilename(
        title='binary stack file',
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if not filename:
        return ''
        
    # Update global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = energy
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = x_axis[0]
    AXIS_STATE['x_stop'] = x_axis[-1]
    AXIS_STATE['y_start'] = y_axis[0]
    AXIS_STATE['y_stop'] = y_axis[-1]
    
    stack_wb(filename)
    
    axis_log(f"Binary stack of JPG files written as {filename}")
    
    return filename

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing jpg_to_ncb ---")
    
    # Create dummy JPG files
    os.makedirs("test_jpg", exist_ok=True)
    jpg_files = []
    for i in range(3):
        fname = os.path.join("test_jpg", f"img_{i}.jpg")
        data = np.zeros((50, 50), dtype=np.uint8)
        data[i*10:(i+1)*10, :] = 255
        Image.fromarray(data).save(fname)
        jpg_files.append(os.path.basename(fname))
        
    # Create list file
    list_file = "test_jpg.sl"
    with open(list_file, "w") as f:
        f.write("\n".join(jpg_files))
            
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: list_file
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack.ncb"
    
    result = jpg_to_ncb()
    
    if result:
        print(f"\nSuccess! Stack saved to {result}")
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"Stack shape: {stack.shape}")
            assert stack.shape == (50, 50, 3)
    else:
        print("Failed.")
        
    # Cleanup
    import shutil
    if os.path.exists("test_jpg"): shutil.rmtree("test_jpg")
    if os.path.exists(list_file): os.remove(list_file)
    if os.path.exists("test_stack.ncb"): os.remove("test_stack.ncb")
    
    print("\nTest complete.")
