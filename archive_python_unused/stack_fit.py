import numpy as np
import copy
from tkinter import simpledialog, messagebox, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {}

# --- Placeholder functions ---
def get_string(prompt, val, **kwargs):
    """Gets a string from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askstring(prompt, prompt, initialvalue=val)

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askinteger(prompt, prompt, initialvalue=val)

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value
            print(f"Data updated in buffer {handle}.")
        else:
            print(f"Error: Buffer {handle} is out of range.")

def stack_fit():
    """
    Performs a linear least-squares fit of reference spectra to each pixel
    spectrum in a 3D data stack.
    """
    root = Tk()
    root.withdraw()

    # --- Get User Input ---
    stack_buf = get_num("Buffer # of stack to be fitted?", 0)
    ref_bufs_str = get_string("Buffer #s of reference spectra (e.g., 1,2,3)?", "1,2")
    dest_buf = get_num("Buffer # for output maps?", 3)

    if stack_buf is None or ref_bufs_str is None or dest_buf is None:
        print("Cancelled.")
        return

    try:
        ref_buf_indices = [int(i) for i in ref_bufs_str.split(',')]
    except ValueError:
        messagebox.showerror("Error", "Invalid format for reference buffer numbers.")
        return

    # --- Get Data from State ---
    try:
        stack_s = AXIS_STATE['Data'][stack_buf]
        references = [AXIS_STATE['Data'][i] for i in ref_buf_indices]
    except (IndexError, KeyError):
        messagebox.showerror("Error", "Invalid buffer number selected.")
        return

    # --- Validate Data ---
    if not isinstance(stack_s, dict) or stack_s.get('t') != '3d':
        messagebox.showerror("Error", f"Buffer {stack_buf} is not a valid 3D stack.")
        return
    for i, ref in enumerate(references):
        if not isinstance(ref, dict) or ref.get('t') != '1d':
            messagebox.showerror("Error", f"Buffer {ref_buf_indices[i]} is not a valid 1D spectrum.")
            return
        if len(ref['x']) != len(stack_s['z']):
            messagebox.showerror("Error", "Reference spectra and stack must have the same length Z-axis.")
            return

    # --- Perform Fit ---
    print("Performing linear least-squares fit...")
    
    stack_data = stack_s['d']
    nx, ny, nz = stack_data.shape
    
    # Reshape stack from (nx, ny, nz) to (n_pixels, nz)
    pixel_spectra = stack_data.reshape((nx * ny, nz))
    
    # Create the matrix of reference spectra (n_pixels, n_references)
    ref_matrix = np.array([ref['d'] for ref in references]).T
    
    # Use numpy.linalg.lstsq to solve for all pixels at once
    # We want to solve Ax = B, where A is ref_matrix, B is pixel_spectra.T
    # lstsq returns x, which contains the coefficients.
    coeffs, residuals, rank, s = np.linalg.lstsq(ref_matrix, pixel_spectra.T, rcond=None)
    
    # Coeffs shape is (n_references, n_pixels). Reshape to (nx, ny, n_references)
    maps_data = coeffs.T.reshape((nx, ny, len(references)))

    print("Fit complete.")

    # --- Create Output Structure ---
    s_out = {
        't': '3d',
        'x': stack_s['x'],
        'y': stack_s['y'],
        'z': np.arange(len(references)), # Z-axis is now component number
        'd': maps_data,
        'xl': stack_s['xl'],
        'yl': stack_s['yl'],
        'zl': 'Component Map',
        'dl': f"Fit maps from '{stack_s.get('dl', '')}'"
    }
    
    # Store component labels
    s_out['z_labels'] = [ref.get('dl', f'Ref {i}') for i, ref in enumerate(references)]

    # Save to destination buffer
    HANDLE_VALUE(dest_buf, s_out, set_val=True)
    
    messagebox.showinfo("Success", f"Fit maps saved to buffer {dest_buf}.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack_fit ---")

    # --- Create dummy data ---
    nx, ny, nz = 20, 20, 100
    
    # Reference 1: A Gaussian peak
    z_axis = np.linspace(0, 10, nz)
    ref1_d = np.exp(-((z_axis - 3)**2) / 0.5)
    ref1 = {'t': '1d', 'x': z_axis, 'd': ref1_d, 'dl': 'Peak'}
    
    # Reference 2: A Gaussian dip
    ref2_d = -np.exp(-((z_axis - 7)**2) / 0.5)
    ref2 = {'t': '1d', 'x': z_axis, 'd': ref2_d, 'dl': 'Dip'}
    
    # Create a stack where different regions are composed of the references
    stack_data = np.zeros((nx, ny, nz))
    # Top-left quadrant: just the peak
    stack_data[0:10, 0:10, :] = ref1_d
    # Bottom-right quadrant: just the dip
    stack_data[10:20, 10:20, :] = ref2_d
    # Top-right quadrant: A mix (1*peak + 0.5*dip)
    stack_data[0:10, 10:20, :] = 1.0 * ref1_d + 0.5 * ref2_d
    
    stack_s = {
        't': '3d', 'd': stack_data, 'dl': 'Test Composite Stack',
        'x': np.arange(nx), 'y': np.arange(ny), 'z': z_axis,
        'xl': 'X', 'yl': 'Y', 'zl': 'Energy'
    }

    # --- Setup mock state and dialogs ---
    AXIS_STATE['Data'] = [stack_s, ref1, ref2, None] # Buffers 0, 1, 2, 3
    
    # Mock user choosing stack=0, refs=1,2, dest=3
    user_prompts = iter([0, "1,2", 3])
    def mock_dialog(*args, **kwargs):
        return next(user_prompts)
        
    simpledialog.askinteger = mock_dialog
    simpledialog.askstring = mock_dialog

    # --- Run the function ---
    stack_fit()

    # --- Verification ---
    print("\nVerifying results...")
    result_maps = AXIS_STATE['Data'][3]
    
    if result_maps:
        assert result_maps['t'] == '3d'
        assert result_maps['d'].shape == (nx, ny, 2) # 2 component maps
        
        map1 = result_maps['d'][:, :, 0] # Map for 'Peak'
        map2 = result_maps['d'][:, :, 1] # Map for 'Dip'
        
        # Check top-left (should be 1.0 in map1, 0.0 in map2)
        assert np.allclose(map1[0:10, 0:10], 1.0)
        assert np.allclose(map2[0:10, 0:10], 0.0)
        
        # Check bottom-right (should be 0.0 in map1, 1.0 in map2)
        assert np.allclose(map1[10:20, 10:20], 0.0)
        assert np.allclose(map2[10:20, 10:20], 1.0)
        
        # Check top-right (should be 1.0 in map1, 0.5 in map2)
        assert np.allclose(map1[0:10, 10:20], 1.0)
        assert np.allclose(map2[0:10, 10:20], 0.5)
        
        print("Test passed: Coefficient maps are correct.")
    else:
        print("Test failed: No result was generated.")

    print("\nTest complete.")
