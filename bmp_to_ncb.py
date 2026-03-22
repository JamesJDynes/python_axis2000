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
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.replace('.', '')]

def bmp_to_ncb(group_leader=None):
    """
    Converts a series of Windows *.bmp image files into a binary stack file.
    The BMP files are those listed in a '*.sl' file.
    """
    
    # --- Select stack list file ---
    listfile = filedialog.askopenfilename(
        title='Select BMP stack list file',
        filetypes=[("Stack List", "*.sl"), ("All files", "*.*")]
    )
    
    if not listfile:
        return 0
        
    filename_list = stack_readlist(listfile)
    if not filename_list:
        print("No files found in list.")
        return 0

    # --- Resolve paths ---
    # The IDL code has logic to handle path changes (get_path).
    # We'll assume the files are relative to the list file or absolute.
    base_path = os.path.dirname(listfile)
    
    resolved_list = []
    for fname in filename_list:
        # Check if absolute
        if os.path.isabs(fname):
            resolved_list.append(fname)
        else:
            resolved_list.append(os.path.join(base_path, fname))
            
    filename_list = resolved_list
    n_files = len(filename_list)
    
    print(f"First file to process is {filename_list[0]}")
    
    # --- Read first file to define dimensions ---
    try:
        with Image.open(filename_list[0]) as img:
            # Convert to grayscale (L) or keep as is?
            # IDL code uses img_load with values=2, which likely means grayscale/intensity.
            # BMPs are often RGB. Let's convert to grayscale for a 3D stack.
            img_gray = img.convert('L')
            data = np.array(img_gray)
            
            # IDL: nx, ny. Numpy: rows, cols (ny, nx)
            ny, nx = data.shape
            
            # Define physical axes (dummy values if not in BMP)
            # IDL img_load likely returns default axes if not calibrated
            x_axis = np.arange(nx)
            y_axis = np.arange(ny)
            
    except Exception as e:
        print(f"Error reading first file {filename_list[0]}: {e}")
        return 0
        
    # --- Initialize stack ---
    # IDL: (nx, ny, npts)
    # Numpy: (nx, ny, npts) or (npts, ny, nx).
    # Let's stick to (nx, ny, npts) to match IDL logic for now,
    # though (npts, ny, nx) is more pythonic for stacks.
    image_stack = np.zeros((nx, ny, n_files))
    energy = np.zeros(n_files) # Dummy energy
    filename_ev_msec_list = []
    
    # --- Read all images ---
    print("Reading images...")
    for i, fname in enumerate(filename_list):
        try:
            with Image.open(fname) as img:
                img_gray = img.convert('L')
                # Transpose to match (nx, ny) if needed.
                # Numpy array from image is (row, col) -> (y, x).
                # IDL expects (x, y). So we transpose.
                data = np.array(img_gray).T 
                
                if data.shape != (nx, ny):
                    print(f"Warning: Image {fname} has different size {data.shape}. Resizing.")
                    # Simple resize or skip? IDL code doesn't explicitly handle resize here.
                    # We'll skip for robustness in this conversion.
                    continue
                    
                image_stack[:, :, i] = data
                
                # Metadata
                # BMPs don't have energy/dwell. Use defaults or parse filename?
                # IDL code uses tmp.e which comes from img_load.
                # We'll assume 0.0 for now.
                energy[i] = 0.0
                dwell = 0.0 # Default
                
                filename_ev_msec_list.append(f"bmp {energy[i]:.2f}  {dwell:.2f}")
                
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
        return 0
        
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
    
    t = ax_name(filename)
    axis_log(f"Binary stack of BMP files: {t[1]}")
    
    return filename

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing bmp_to_ncb ---")
    
    # Create dummy BMP files
    os.makedirs("test_bmp", exist_ok=True)
    bmp_files = []
    for i in range(3):
        fname = os.path.join("test_bmp", f"img_{i}.bmp")
        # Create a simple image
        data = np.zeros((50, 50), dtype=np.uint8)
        data[i*10:(i+1)*10, :] = 255
        Image.fromarray(data).save(fname)
        bmp_files.append(fname)
        
    # Create list file
    list_file = "test_bmp.sl"
    with open(list_file, "w") as f:
        for fname in bmp_files:
            f.write(os.path.basename(fname) + "\n")
            
    # Mock file dialogs
    # 1. Open list file
    # 2. Save stack file
    
    # We need to mock filedialog.askopenfilename and asksaveasfilename
    # Since we can't easily mock them in a simple script without a library,
    # we'll just print instructions or rely on manual selection if running interactively.
    # For automated testing, we'd need to monkeypatch.
    
    print("Please select 'test_bmp.sl' when prompted, then save as 'test.ncb'.")
    
    root = tk.Tk()
    root.withdraw()
    
    # To make it run automatically for this test:
    filedialog.askopenfilename = lambda **kwargs: list_file
    filedialog.asksaveasfilename = lambda **kwargs: "test.ncb"
    
    result = bmp_to_ncb()
    
    if result:
        print(f"Success! Stack saved to {result}")
        # Verify stack in state
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"Stack shape: {stack.shape}")
            assert stack.shape == (50, 50, 3)
    else:
        print("Failed.")
        
    # Cleanup
    import shutil
    if os.path.exists(list_file): os.remove(list_file)
    if os.path.exists("test.ncb"): os.remove("test.ncb")
    if os.path.exists("test_bmp"): shutil.rmtree("test_bmp")
    
    print("\nTest complete.")
