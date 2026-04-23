import numpy as np
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def gen_read(file):
    """Placeholder for the gen_read function."""
    print(f"Reading generic ALS file: {file}")
    # Simulate the output structure of gen_read for a multi-spectrum file
    n_spectra = 5
    n_points = 101
    x_data = np.array([np.linspace(280, 300, n_points) for _ in range(n_spectra)])
    y_data = np.random.rand(n_spectra, n_points)
    return {
        'x': x_data,
        'y': y_data,
        'fname': file
    }

def get_num(prompt, val, **kwargs):
    """Placeholder for get_num dialog."""
    return simpledialog.askinteger("Input", prompt, initialvalue=val)

def load_spm(file=None, nofilter=False, **kwargs):
    """
    Loads an ALS SPEM file, which may contain multiple spectra.
    
    Args:
        file (str, optional): Name of the file (*.spc).
        nofilter (bool): If True, no filter is applied in the file dialog.
        
    Returns:
        dict: An aXis 1d data structure, or 0 on failure.
    """
    
    if not file:
        fltr = "*.spc"
        if nofilter: fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select ALS SPEM file",
            filetypes=[("SPEM files", fltr), ("All files", "*.*")]
        )
    
    if not file:
        return 0
        
    # Read the generic file format
    a = gen_read(file)
    if not a:
        return 0
        
    # --- Extract data from the structure returned by gen_read ---
    x_data = np.asarray(a['x'])
    y_data = np.asarray(a['y'])
    
    dl = a['fname']
    xl = 'Binding Energy (eV)'
    yl = 'ALS SPEM XPS'
    
    # Check if the data is 1D or 2D (multiple spectra)
    if x_data.ndim == 1:
        # Single spectrum
        x = -1.0 * x_data
        d = y_data
        # Reverse both arrays to match IDL behavior
        x = x[::-1]
        d = d[::-1]
    else:
        # Multiple spectra
        n_spectra = x_data.shape[0]
        pmt = f'Ch# (1-{n_spectra})'
        
        nc = get_num(prompt=pmt, val=1)
        if nc is None or not (1 <= nc <= n_spectra):
            print("Invalid channel selection.")
            return 0
            
        # Convert to 0-based index
        nc_idx = nc - 1
        
        x = -1.0 * x_data[nc_idx, :]
        d = y_data[nc_idx, :]
        # Reverse both arrays
        x = x[::-1]
        d = d[::-1]
        
    # --- Create final aXis structure ---
    s = {
        't': '1d',
        'x': x,
        'd': d,
        'xl': xl,
        'dn': d.copy(),
        'dl': dl
    }
    
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    
    print("--- Testing load_spm ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: "dummy.spc"
    simpledialog.askinteger = lambda *args, **kwargs: 3 # Choose channel 3
    
    # Run the function
    result = load_spm()
    
    if result != 0:
        print("\nSuccessfully loaded SPEM spectrum.")
        print(f"  Label: {result['dl']}")
        print(f"  Data points: {len(result['d'])}")
        
        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 101
        # Check if x-axis is inverted
        assert result['x'][0] > result['x'][-1]
        print("Test passed.")
    else:
        print("Test failed.")
        
    print("\nTest complete.")
