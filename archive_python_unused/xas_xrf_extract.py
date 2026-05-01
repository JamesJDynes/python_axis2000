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
    nx, ny, nz = 50, 50, 100
    AXIS_STATE['image_stack'] = np.random.rand(nx, ny, nz)
    AXIS_STATE['ev'] = np.linspace(7000, 8000, nz)
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0.0, 10.0
    AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0.0, 10.0
    return

def axb_save(s, file=None, **kwargs):
    """Placeholder for saving in AXB format."""
    print(f"Saving AXB file: {file}")
    return file

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def buffer(prompt, **kwargs):
    """Placeholder for buffer selection dialog."""
    root = Tk()
    root.withdraw()
    res = simpledialog.askinteger(prompt, prompt, initialvalue=1)
    return [res] if res is not None else -1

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

def find_idx(x_array, x_val):
    """Finds the index of the closest value in an array."""
    if x_array is None: return None
    return np.abs(x_array - x_val).argmin()

def xas_xrf_extract():
    """
    Extracts a 2D map from a 3D XRF stack by summing over a user-defined
    energy range.
    """
    # --- Select File ---
    defpath = AXIS_STATE.get('DefPath', '')
    file1 = filedialog.askopenfilename(
        title="Select XRF stack to extract map from",
        initialdir=defpath,
        filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")]
    )
    if not file1:
        return

    # --- Read Stack ---
    stack_rb(file1)
    
    image_stack = AXIS_STATE.get('image_stack')
    ev = AXIS_STATE.get('ev')
    
    if image_stack is None or ev is None:
        messagebox.showerror("Error", "Failed to load stack data.")
        return

    # --- Get Energy ROI ---
    e_start = get_num(prompt='Start Energy of ROI', val=np.min(ev))
    e_stop = get_num(prompt='Stop Energy of ROI', val=np.max(ev))
    
    if e_start is None or e_stop is None:
        return

    # Find indices for the energy range
    idx_start = find_idx(ev, e_start)
    idx_stop = find_idx(ev, e_stop)
    
    if idx_start > idx_stop:
        idx_start, idx_stop = idx_stop, idx_start

    # --- Generate Map ---
    # Sum the data over the energy axis (axis=2) within the ROI
    xrf_map = np.sum(image_stack[:, :, idx_start:idx_stop+1], axis=2)

    # --- Create aXis 2D Structure ---
    nx, ny, _ = image_stack.shape
    x_axis = np.linspace(AXIS_STATE.get('x_start', 0), AXIS_STATE.get('x_stop', nx-1), nx)
    y_axis = np.linspace(AXIS_STATE.get('y_start', 0), AXIS_STATE.get('y_stop', ny-1), ny)
    
    dl = f"XRF map from {os.path.basename(file1)} ({e_start:.2f}-{e_stop:.2f} eV)"
    
    s_map = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': xrf_map,
        'e': (e_start + e_stop) / 2.0,
        'xl': 'X', 'yl': 'Y', 'dl': dl
    }

    # --- Save and Display ---
    # Save to AXB file
    out_file = axb_save(s_map, file=f"{os.path.splitext(file1)[0]}_map.axb")
    print(f"Map saved to {out_file}")

    # Store in buffer
    bt = buffer(prompt='Store XRF map in buffer #')
    if bt != -1:
        cur_buf = bt[0]
        HANDLE_VALUE(cur_buf, s_map, set_val=True)
        PlotBuf(cur_buf)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing xas_xrf_extract ---")

    # Setup dummy data in global state via stack_rb
    # The mock stack_rb creates a 100-energy point stack from 7000-8000 eV
    # Let's add a peak in a specific region to test the sum
    
    def mock_stack_rb(file, **kwargs):
        """Custom mock to create a predictable stack."""
        nx, ny, nz = 20, 20, 100
        stack = np.ones((nx, ny, nz))
        # Add a peak between 7500-7600 eV in a spatial region
        stack[5:15, 5:15, 50:60] = 10.0 
        AXIS_STATE['image_stack'] = stack
        AXIS_STATE['ev'] = np.linspace(7000, 8000, nz)
        AXIS_STATE['n_cols'], AXIS_STATE['n_rows'] = nx, ny
        AXIS_STATE['x_start'], AXIS_STATE['x_stop'] = 0, nx-1
        AXIS_STATE['y_start'], AXIS_STATE['y_stop'] = 0, ny-1
    
    original_stack_rb = stack_rb
    stack_rb = mock_stack_rb

    # Mock dialogs
    filedialog.askopenfilename = lambda **kwargs: "test_xrf_stack.ncb"
    # Simulate user entering energy range 7500-7600 and buffer 1
    user_inputs = iter([7500.0, 7600.0, 1])
    simpledialog.askfloat = lambda *args, **kwargs: next(user_inputs)
    simpledialog.askinteger = lambda *args, **kwargs: next(user_inputs)

    # Run the function
    xas_xrf_extract()

    # Verification
    print("\nVerifying results...")
    result_map = AXIS_STATE.get('Data', [None]*2)[1]
    if result_map:
        print(f"  Result map shape: {result_map['d'].shape}")
        assert result_map['t'] == '2d'
        assert result_map['d'].shape == (20, 20)
        
        # Check the summed value in the peak region
        # 10 energy points * value of 10 = 100
        # Background is 10 energy points * value of 1 = 10
        peak_val = result_map['d'][10, 10]
        bg_val = result_map['d'][0, 0]
        print(f"  Value in peak region: {peak_val}")
        print(f"  Value in background region: {bg_val}")
        assert np.isclose(peak_val, 100)
        assert np.isclose(bg_val, 10)
        
        print("Test passed.")
    else:
        print("Test failed: No map generated.")

    # Restore original function
    stack_rb = original_stack_rb

    print("\nTest complete.")
