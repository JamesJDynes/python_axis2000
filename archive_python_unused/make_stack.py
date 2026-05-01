import numpy as np
import os
from tkinter import filedialog
from scipy.ndimage import zoom

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def img_load(file, **kwargs):
    """Placeholder for loading an image file."""
    print(f"Loading image: {file}")
    # Simulate loading a tif and returning an aXis structure
    # The original code uses CONGRID, so the size might not match the xy.txt file
    d = np.random.rand(100, 100) 
    return {'t': '2d', 'd': d}

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def make_stack():
    """
    Assembles a stack from a set of TIFF files and a separate xy coordinate file.
    Special for pySTXM data which has no *.hdr file.
    """
    
    # --- Get x,y coordinates ---
    print("Select the xy.txt file for the stack.")
    xy_file = filedialog.askopenfilename(
        title="Select xy.txt file",
        filetypes=[("Text files", "*.txt")]
    )
    if not xy_file: return ''
    
    try:
        coords = np.loadtxt(xy_file)
        x = coords[:, 0]
        y = coords[:, 1]
    except Exception as e:
        print(f"Error reading coordinate file: {e}")
        return ''
        
    # --- Get TIF files ---
    print("Select the TIF files for the stack.")
    tif_files = filedialog.askopenfilenames(
        title="Select TIF files in the stack",
        filetypes=[("TIFF files", "*.tif")]
    )
    if not tif_files: return ''
    
    # Sort files to ensure correct order
    tif_files = sorted(list(tif_files))
    n_files = len(tif_files)
    
    # --- Extract energy from filenames ---
    # Assumes format like: ..._energy.tif
    ev = np.zeros(n_files)
    for i, f in enumerate(tif_files):
        try:
            base = os.path.basename(f)
            name_no_ext = os.path.splitext(base)[0]
            # Find the last underscore
            last_underscore_idx = name_no_ext.rfind('_')
            # Find the second to last underscore
            second_last_idx = name_no_ext.rfind('_', 0, last_underscore_idx)
            
            energy_str = name_no_ext[second_last_idx + 1 : last_underscore_idx]
            ev[i] = float(energy_str)
        except (ValueError, IndexError):
            print(f"Warning: Could not parse energy from filename: {f}")
            ev[i] = 0.0
            
    # --- Construct Image Stack ---
    nx, ny = len(x), len(y)
    # IDL: image_stack = findgen(nx,ny,n_files)
    # Numpy: (n_files, ny, nx) is more standard, but let's match IDL logic
    # for compatibility with stack_wb if needed.
    image_stack = np.zeros((nx, ny, n_files))
    
    filename_ev_msec_list = []
    
    for i, f in enumerate(tif_files):
        print(f"Processing file {i+1}/{n_files}: {os.path.basename(f)}")
        tmp = img_load(file=f, TIF=True, VALUES=True)
        
        # CONGRID in IDL is used for resampling.
        # Scipy.ndimage.zoom is a good equivalent.
        orig_ny, orig_nx = tmp['d'].shape
        zoom_y = ny / orig_ny
        zoom_x = nx / orig_nx
        
        # Note: IDL congrid is (x,y), zoom is (y,x)
        td = zoom(tmp['d'], (zoom_y, zoom_x), order=1) # order=1 is bilinear
        
        # IDL is (nx, ny), numpy is (ny, nx). img_load returns numpy shape.
        # The final stack is (nx, ny, i).
        image_stack[:, :, i] = td.T # Transpose to match
        
        t = ax_name(f)
        filename_ev_msec_list.append(f"{t[1]}  {ev[i]:.2f}   1.00 ms")
        
    # --- Write Stack ---
    # Populate global state for stack_wb
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = x[0]
    AXIS_STATE['x_stop'] = x[-1]
    AXIS_STATE['y_start'] = y[0]
    AXIS_STATE['y_stop'] = y[-1]
    
    filename = filedialog.asksaveasfilename(
        title='binary stack file',
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if filename:
        stack_wb(filename)
        return filename
    else:
        print("Did not write stack.")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing make_stack ---")
    
    # This is a highly interactive function.
    # A full test requires creating dummy files and mocking all dialogs.
    # This will serve as a basic execution check.
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy files
    os.makedirs("test_stack_data", exist_ok=True)
    xy_file = os.path.join("test_stack_data", "xy.txt")
    np.savetxt(xy_file, np.random.rand(50, 2))
    
    tif_files = []
    for i in range(3):
        fname = os.path.join("test_stack_data", f"scan_28{i}.0_img.tif")
        tif_files.append(fname)
        # img_load is mocked, so we don't need to create real TIFs
    
    filedialog.askopenfilename = lambda **kwargs: xy_file
    filedialog.askopenfilenames = lambda **kwargs: tif_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.ncb"
    
    # Run the function
    result = make_stack()
    
    if result:
        print(f"\nStack creation successful (simulated). Output: {result}")
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"Final stack shape: {stack.shape}")
            # nx=50, ny=50, n_files=3
            assert stack.shape == (50, 50, 3)
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    import shutil
    if os.path.exists("test_stack_data"):
        shutil.rmtree("test_stack_data")
    
    print("\nTest complete.")
