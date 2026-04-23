import numpy as np
import os
from tkinter import filedialog, simpledialog, messagebox, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions for missing modules ---
def stack_rb(file, **kwargs):
    """Placeholder for reading a binary stack."""
    print(f"Reading stack from: {file}")
    # Simulate reading a stack
    nx, ny, nz = 50, 50, 10
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(280, 290, nz)
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0.0, 10.0
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0.0, 10.0
    return

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def ax_interp(s, mesh=None):
    """Placeholder for interpolation function."""
    print("Interpolating image...")
    # In a real implementation, this would use scipy.ndimage.zoom or similar
    if mesh is None:
        # Simulate asking for new mesh size
        new_nx = simpledialog.askinteger("New Mesh", "Enter new X size:", initialvalue=s['x'].size)
        new_ny = simpledialog.askinteger("New Mesh", "Enter new Y size:", initialvalue=s['y'].size)
        mesh = [new_nx, new_ny]
    
    # Simple resizing simulation
    import scipy.ndimage
    zoom_x = mesh[0] / s['x'].size
    zoom_y = mesh[1] / s['y'].size
    new_d = scipy.ndimage.zoom(s['d'], (zoom_y, zoom_x), order=1)
    
    new_x = np.linspace(s['x'][0], s['x'][-1], mesh[0])
    new_y = np.linspace(s['y'][0], s['y'][-1], mesh[1])
    
    return {'t': '2d', 'x': new_x, 'y': new_y, 'd': new_d}

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"Data updated in buffer {handle}.")

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting buffer {buf_num}")

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def stack_mesh():
    """
    Changes the mesh (resamples) or size (crops/expands) of a 3D data stack.
    """
    # --- Select File ---
    file1 = filedialog.askopenfilename(
        title="Select stack to re-mesh or re-size",
        filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
    )
    if not file1:
        return

    t = ax_name(file1)
    fileshort = t[1]
    
    # Read the stack into global state
    stack_rb(file1)
    
    image_stack = AXIS_STATE.get('image_stack')
    ev = AXIS_STATE.get('ev')
    n_cols = AXIS_STATE.get('n_cols')
    n_rows = AXIS_STATE.get('n_rows')
    x_start = AXIS_STATE.get('x_start')
    x_stop = AXIS_STATE.get('x_stop')
    y_start = AXIS_STATE.get('y_start')
    y_stop = AXIS_STATE.get('y_stop')
    
    if image_stack is None:
        print("Error: Failed to load stack.")
        return

    # --- Compute and display average image ---
    avg_img = np.mean(image_stack, axis=2)
    
    xstep = (x_stop - x_start) / n_cols if n_cols > 0 else 1.0
    ystep = (y_stop - y_start) / n_rows if n_rows > 0 else 1.0
    
    x = x_start + xstep * np.arange(n_cols)
    y = y_start + ystep * np.arange(n_rows)
    
    dl = f'avg stack {fileshort}'
    tmp = {'t': '2d', 'x': x, 'y': y, 'd': avg_img, 'e': 1.0, 'xl': 'x', 'yl': 'y', 'dl': dl}

    # Display average
    cur_buf = 0
    AXIS_STATE['CurBuf'] = cur_buf
    HANDLE_VALUE(cur_buf, tmp, set_val=True)
    if 'Label' not in AXIS_STATE: AXIS_STATE['Label'] = [''] * 10
    AXIS_STATE['Label'][cur_buf] = dl
    PlotBuf(cur_buf)

    # --- Ask User for Action ---
    root = Tk()
    root.withdraw()
    choice = messagebox.askyesnocancel(
        "Stack Mesh",
        "Change MESH (and keep same image size) (Yes)\nOR\nChange IMAGE SIZE (and keep same pixel size) (No)?"
    )
    
    if choice is None: # Cancel
        return
    
    if choice: # Yes -> Change Mesh
        # --- Change Mesh ---
        # Use ax_interp to get new mesh dimensions
        tmp1 = ax_interp(tmp) # This will prompt user inside the placeholder
        new_nx = len(tmp1['x'])
        new_ny = len(tmp1['y'])
        
        image_stack2 = np.zeros((new_nx, new_ny, len(ev)))
        
        print(f"Re-meshing stack to {new_nx}x{new_ny}...")
        for i in range(len(ev)):
            slice_data = image_stack[:, :, i]
            # Create a temporary structure for interpolation
            slice_struct = {'t': '2d', 'x': x, 'y': y, 'd': slice_data}
            # Interpolate to new mesh
            interp_res = ax_interp(slice_struct, mesh=[new_nx, new_ny])
            image_stack2[:, :, i] = interp_res['d']
            
        n_cols = new_nx
        n_rows = new_ny
        
    else: # No -> Change Image Size
        # --- Change Image Size (Crop/Expand) ---
        xmin = get_num("x_min", x_start)
        xmax = get_num("x_max", x_stop)
        ymin = get_num("y_min", y_start)
        ymax = get_num("y_max", y_stop)
        
        if any(v is None for v in [xmin, xmax, ymin, ymax]):
            return

        nxn = int((xmax - xmin) / xstep) + 1
        nyn = int((ymax - ymin) / ystep) + 1
        
        image_stack2 = np.zeros((nxn, nyn, len(ev)))
        
        print(f"Resizing stack to {nxn}x{nyn}...")
        
        # Calculate indices
        # Note: Python uses 0-based indexing and exclusive upper bounds
        nxmin = int(round((xmin - x_start) / xstep))
        nxmax = int(round((xmax - x_start) / xstep)) + 1 # +1 to include the last pixel
        nymin = int(round((ymin - y_start) / ystep))
        nymax = int(round((ymax - y_start) / ystep)) + 1
        
        # Indices in the new stack (relative to 0,0)
        nxmin2, nymin2 = 0, 0
        nxmax2, nymax2 = nxn, nyn
        
        # Handle out-of-bounds (padding) logic
        # This is a simplified version of the IDL logic.
        # We'll iterate and copy valid regions.
        
        for i in range(len(ev)):
            # Fill with mean value
            fill_val = np.mean(image_stack[:, :, i])
            image_stack2[:, :, i] = fill_val
            
            # Calculate intersection of old and new regions
            # Source indices (clamped to valid range)
            src_x_start = max(0, nxmin)
            src_x_end = min(n_cols, nxmax)
            src_y_start = max(0, nymin)
            src_y_end = min(n_rows, nymax)
            
            # Destination indices
            dst_x_start = max(0, src_x_start - nxmin)
            dst_y_start = max(0, src_y_start - nymin)
            
            # Width and height of the copy region
            w = src_x_end - src_x_start
            h = src_y_end - src_y_start
            
            if w > 0 and h > 0:
                image_stack2[dst_x_start:dst_x_start+w, dst_y_start:dst_y_start+h, i] = \
                    image_stack[src_x_start:src_x_end, src_y_start:src_y_end, i]

        n_cols = nxn
        n_rows = nyn
        x_start, x_stop = xmin, xmax
        y_start, y_stop = ymin, ymax

    # --- Update Global State ---
    AXIS_STATE['image_stack'] = image_stack2
    AXIS_STATE['n_cols'] = n_cols
    AXIS_STATE['n_rows'] = n_rows
    AXIS_STATE['x_start'] = x_start
    AXIS_STATE['x_stop'] = x_stop
    AXIS_STATE['y_start'] = y_start
    AXIS_STATE['y_stop'] = y_stop
    
    print("Stack processing complete.")
    print(f"New shape: {image_stack2.shape}")

    # --- Save Result ---
    file_out = filedialog.asksaveasfilename(
        title="Save Re-meshed stack",
        initialfile=f"{fileshort}_mesh.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if file_out:
        stack_wb(file_out)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack_mesh ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: "test_stack.ncb"
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack_mesh.ncb"
    
    # Mock user input for resizing (No -> Change Image Size)
    # We'll crop the center: x[2.5:7.5], y[2.5:7.5]
    messagebox.askyesnocancel = lambda *args, **kwargs: False
    
    user_inputs = iter([2.5, 7.5, 2.5, 7.5])
    simpledialog.askfloat = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    stack_mesh()
    
    # Verify results in global state
    final_stack = AXIS_STATE.get('image_stack')
    print(f"\nFinal stack shape: {final_stack.shape}")
    
    # Original was 50x50 (0-10 range). Crop is 5 units wide (half size).
    # Expected size approx 25x25.
    # xstep = 10/50 = 0.2. Width = 5.0. Pixels = 5.0/0.2 = 25. +1 = 26.
    assert final_stack.shape[0] == 26
    assert final_stack.shape[1] == 26
    
    print("Test passed.")
