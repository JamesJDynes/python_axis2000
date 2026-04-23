import numpy as np
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def gen_read(file):
    """Placeholder for the gen_read function."""
    print(f"Reading generic ALS file: {file}")
    # Simulate the output structure of gen_read
    return {
        'indvars': np.linspace(280, 300, 101).reshape(1, -1),
        'singlenames': ['Energy', 'Sample TEY', 'Norm'],
        'singledata': np.random.rand(2, 101), # Sample TEY and Norm
        'fname': file
    }

def get_num(prompt, val, **kwargs):
    """Placeholder for get_num dialog."""
    return simpledialog.askinteger("Input", prompt, initialvalue=val)

def splot2d(data, **kwargs):
    """Placeholder for plotting a 2D structure."""
    print("Plotting data (placeholder)...")

def load_nex(file=None, nofilter=False, **kwargs):
    """
    Loads NEXAFS spectra recorded by ALS SPEM.
    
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
            title="Select ALS SPEM NEXAFS file",
            filetypes=[("SPEM files", fltr), ("All files", "*.*")]
        )
    
    if not file:
        return 0
        
    # Read the generic file format
    a = gen_read(file)
    if not a:
        return 0
        
    # Extract data from the structure returned by gen_read
    # x is the first independent variable (energy)
    x = a['indvars'][0, :]
    
    # d is sample TEY, dn is normalization signal
    # The IDL code assumes a specific order in singledata
    d = a['singledata'][1, :]  # Sample TEY
    dn = a['singledata'][0, :] # Norm
    
    dl = a['fname']
    xl = 'Photon Energy (eV)'
    
    # --- Ask user which channel to use ---
    print('ALS SPEM NEXAFS read in:')
    print('    Select: 0 = norm; 1 = sample TEY, 2 = ratio')
    
    nc = get_num(prompt='Select channel\n0=norm, 1=sample TEY, 2=ratio', val=2)
    
    if nc is None: # User cancelled
        return 0
        
    if nc == 0:
        final_d = dn
    elif nc == 1:
        final_d = d
    elif nc == 2:
        # Avoid division by zero
        final_d = np.divide(d, dn, out=np.zeros_like(d), where=dn!=0)
    else:
        print("Invalid selection.")
        return 0
        
    # --- Create final aXis structure ---
    s = {
        't': '1d',
        'x': x,
        'd': final_d,
        'xl': xl,
        'dn': final_d.copy(), # dn is often used for a copy of the final data
        'dl': dl
    }
    
    print(f"{dl}: SPEM TEY-NEXAFS from {s['x'][0]:.2f} to {s['x'][-1]:.2f}")
    
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    
    print("--- Testing load_nex ---")
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: "dummy.spc"
    simpledialog.askinteger = lambda *args, **kwargs: 2 # Choose ratio
    
    # Run the function
    result = load_nex()
    
    if result != 0:
        print("\nSuccessfully loaded NEXAFS spectrum.")
        print(f"  Label: {result['dl']}")
        print(f"  Data points: {len(result['d'])}")
        
        # Verification
        assert result['t'] == '1d'
        assert len(result['d']) == 101
        print("Test passed.")
    else:
        print("Test failed.")
        
    print("\nTest complete.")
