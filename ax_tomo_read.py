import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def read_sdf(file, channel=1, one_image=None, map=False, image_num=None, silent=False, no_interpolate=False):
    """Placeholder for reading an SDF file."""
    print(f"Reading SDF file: {file}")
    # Return dummy data
    nx, ny = 50, 50
    return {
        't': '2d',
        'x': np.arange(nx),
        'y': np.arange(ny),
        'd': np.random.rand(nx, ny),
        'e': 285.0
    }

def axb_load(file=None, silent=False):
    """Placeholder for loading an AXB file."""
    print(f"Reading AXB file: {file}")
    nx, ny = 50, 50
    return {
        't': '2d',
        'x': np.arange(nx),
        'y': np.arange(ny),
        'd': np.random.rand(nx, ny),
        'e': 285.0
    }

def stack_rb(file=None):
    """Placeholder for reading a binary stack."""
    print(f"Reading stack file: {file}")
    # Simulate loading stack data into global state
    AXIS_STATE['image_stack'] = np.random.rand(50, 50, 10)
    AXIS_STATE['filename_ev_msec_list'] = [f"Img_{i}" for i in range(10)]

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def axis_log(message):
    print(f"LOG: {message}")

def ax_sep():
    return os.sep

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.replace('.', '')]

def ax_tomo_read(file=None, one_image=None, map_flag=False, stack_flag=False, axb_flag=False, channel=None, group=None):
    """
    Processes a set of folders of files containing multi-images stacks for tomography read-in.
    """
    
    # --- Read list of folders and angles ---
    list_filename = filedialog.askopenfilename(
        title="List of tomography folders/files",
        filetypes=[("List files", "*.lst"), ("All files", "*.*")]
    )
    
    if not list_filename:
        return 'no file'
        
    sl_path = ''
    filename_list = []
    angle_list = []
    
    try:
        with open(list_filename, 'r') as f:
            lines = f.readlines()
            
        # Check if first line is a path
        first_line = lines[0].strip()
        if os.path.isdir(first_line) or (os.path.sep in first_line and not ',' in first_line):
             sl_path = first_line
             if not sl_path.endswith(os.sep): sl_path += os.sep
             start_idx = 1
        else:
             sl_path = os.path.dirname(list_filename) + os.sep
             start_idx = 0
             
        for line in lines[start_idx:]:
            parts = line.strip().split(',')
            if len(parts) >= 2:
                fname = parts[0].strip()
                # Remove extension if present to match IDL logic
                base, _ = os.path.splitext(fname)
                filename_list.append(base)
                angle_list.append(float(parts[1].strip()))
                
    except Exception as e:
        print(f"Error reading list file: {e}")
        return 'error'
        
    nfiles = len(filename_list)
    filename_ev_msec_list = [""] * nfiles
    
    # --- Determine what to read ---
    item = ''
    if one_image is not None: item = 'image'
    elif map_flag: item = 'map'
    elif axb_flag: item = 'axb'
    elif stack_flag: item = 'stack'
    else:
        if messagebox.askyesno("Question", "Single image? (Yes=image, No=map)"):
            item = 'image'
        else:
            item = 'map'
            
    # --- Define data channel ---
    if not axb_flag and channel is None:
        channel = get_num(prompt='channel', val=1, group=group)
        
    sep = ax_sep()
    print(f"Reading tomography data set as defined in {list_filename}")
    
    image_stack = None
    nx, ny = 0, 0
    x_start, x_stop, y_start, y_stop = 0, 0, 0, 0
    
    # --- Process based on item type ---
    if item == 'image':
        if one_image is None:
            one_image = int(get_num(prompt='image number', val=0, group=group))
            
        # Read first image to set dimensions
        first_file = os.path.join(sl_path, filename_list[0], filename_list[0] + '.hdr')
        tmp = read_sdf(first_file, channel=int(channel), one_image=one_image, silent=True, no_interpolate=True)
        
        nx = len(tmp['x'])
        ny = len(tmp['y'])
        image_stack = np.zeros((nx, ny, nfiles))
        
        x_start, x_stop = tmp['x'][0], tmp['x'][-1]
        y_start, y_stop = tmp['y'][0], tmp['y'][-1]
        
        for i in range(nfiles):
            file_path = os.path.join(sl_path, filename_list[i], filename_list[i] + '.hdr')
            print(file_path)
            tmp = read_sdf(file_path, channel=int(channel), one_image=one_image, silent=True, no_interpolate=True)
            
            filename_ev_msec_list[i] = f"{filename_list[i]} {angle_list[i]:.1f}"
            axis_log(f"{i}: angle: {angle_list[i]:.1f} file: {filename_list[i]}")
            image_stack[:, :, i] = tmp['d']

    elif item == 'map':
        img_bgnd = int(get_num(prompt='image number for BACKGROUND', val=0, group=group))
        img_signal = int(get_num(prompt='image number for SIGNAL', val=1, group=group))
        
        # Read first to set dimensions
        first_file = os.path.join(sl_path, filename_list[0], filename_list[0] + '.hdr')
        tmp = read_sdf(first_file, channel=int(channel), one_image=img_bgnd, silent=True, no_interpolate=True)
        
        nx = len(tmp['x'])
        ny = len(tmp['y'])
        image_stack = np.zeros((nx, ny, nfiles))
        
        x_start, x_stop = tmp['x'][0], tmp['x'][-1]
        y_start, y_stop = tmp['y'][0], tmp['y'][-1]
        
        image_num = [img_bgnd, img_signal]
        
        for i in range(nfiles):
            file_path = os.path.join(sl_path, filename_list[i], filename_list[i] + '.hdr')
            tmp = read_sdf(file_path, channel=1, map=True, image_num=image_num, silent=True, no_interpolate=True)
            
            filename_ev_msec_list[i] = f"{filename_list[i]} {angle_list[i]:.1f}"
            axis_log(f"{i}: angle: {angle_list[i]:.1f} file: {filename_list[i]}")
            image_stack[:, :, i] = tmp['d']

    elif item == 'axb':
        # Read first file
        first_file = os.path.join(sl_path, filename_list[0] + '.axb')
        print(f"Reading {first_file}")
        tmp = axb_load(file=first_file)
        
        nx = len(tmp['x'])
        ny = len(tmp['y'])
        # Pad by 10%
        nx_g = int(nx * 1.1)
        ny_g = int(ny * 1.1)
        
        image_stack = np.zeros((nx_g, ny_g, nfiles))
        
        x_start, x_stop = tmp['x'][0], tmp['x'][-1] # Approx
        y_start, y_stop = tmp['y'][0], tmp['y'][-1]
        
        for i in range(nfiles):
            file_path = os.path.join(sl_path, filename_list[i] + '.axb')
            print(f"Reading {file_path}")
            tmp = axb_load(file=file_path, silent=True)
            
            nxt = len(tmp['x'])
            nyt = len(tmp['y'])
            
            # Expand canvas if needed (simple logic from IDL)
            if nxt > nx_g: nx_g = nxt
            if nyt > ny_g: ny_g = nyt
            
            # Place image in stack (top-left alignment)
            # Note: IDL array slicing is inclusive, Python is exclusive
            # Also need to handle potential size mismatch if canvas grew
            # For simplicity, we'll just fill what fits or pad
            
            # Re-allocate if grown (inefficient but matches logic)
            if image_stack.shape[0] < nx_g or image_stack.shape[1] < ny_g:
                 new_stack = np.zeros((nx_g, ny_g, nfiles))
                 new_stack[:image_stack.shape[0], :image_stack.shape[1], :] = image_stack
                 image_stack = new_stack
            
            image_stack[:nxt, :nyt, i] = tmp['d']
            
            filename_ev_msec_list[i] = f"{filename_list[i]} {angle_list[i]:.1f}"
            axis_log(f"{i}: {angle_list[i]:.1f} - {filename_list[i]}")
            
        # Update final dimensions
        nx, ny = image_stack.shape[0], image_stack.shape[1]

    elif item == 'stack':
        print("Stack of stacks mode not fully implemented in this conversion.")
        return 'not implemented'

    # --- Write Stack ---
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = x_start
    AXIS_STATE['x_stop'] = x_stop
    AXIS_STATE['y_start'] = y_start
    AXIS_STATE['y_stop'] = y_stop
    AXIS_STATE['ev'] = np.array(angle_list)
    
    # Default filename
    base_list_name = os.path.splitext(os.path.basename(list_filename))[0]
    default_name = base_list_name + '.ncb'
    
    filename = filedialog.asksaveasfilename(
        title="Save Stack As",
        initialfile=default_name,
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if filename:
        stack_wb(filename)
        return filename
    else:
        return 'cancelled'

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_tomo_read ---")
    
    # Create dummy list file
    with open("test_tomo.lst", "w") as f:
        f.write("data_dir/\n")
        f.write("scan1, 0.0\n")
        f.write("scan2, 10.0\n")
        
    # Mock file dialogs
    filedialog.askopenfilename = lambda **kwargs: "test_tomo.lst"
    filedialog.asksaveasfilename = lambda **kwargs: "test_tomo.ncb"
    
    # Mock user input
    def mock_get_num(prompt, val, **kwargs): return val
    get_num = mock_get_num
    messagebox.askyesno = lambda *args, **kwargs: True # Select 'image' mode
    
    result = ax_tomo_read()
    
    print(f"\nResult: {result}")
    
    # Cleanup
    if os.path.exists("test_tomo.lst"):
        os.remove("test_tomo.lst")
        
    print("\nTest complete.")
