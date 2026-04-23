import numpy as np
import os
from tkinter import filedialog
from scipy.interpolate import interp1d

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def text_read1(filename):
    """Placeholder for reading a text data file."""
    print(f"Reading data from: {filename}")
    # Simulate reading a file with a certain number of columns (energies)
    # and rows (spatial points)
    return np.random.rand(101, 51) # (n_energies, n_points)

def splot2d(data, **kwargs):
    """Placeholder for plotting a 2D structure."""
    print("Plotting 2D data (placeholder)...")

def ln_load(file=None, filter_str='*.xa*', plot=False, **kwargs):
    """
    Loads a Beamline 7 STXM Line scan array from a text file.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title="Select Linescan file",
            filetypes=[("Linescan files", filter_str), ("All files", "*.*")]
        )
    if not file: return 0
    
    name_bits = ax_name(file)
    fileshort = name_bits[1]
    ext = name_bits[2]
    base_file = os.path.join(name_bits[0], fileshort)
    
    # --- Read .dat file for metadata ---
    dat_file = base_file + '.dat'
    try:
        with open(dat_file, 'r') as f:
            # Line 1: ndark, nsect, ptdelay, drk_dwell, dwell
            line1 = f.readline().split()
            nsect = int(line1[1])
            dwell = float(line1[4]) * 0.001 # convert to ms
            
            # Line 2: x1, xstep, y1, ystep, npts
            line2 = f.readline().split()
            x1, xstep, y1, ystep, npts = map(float, line2)
            
            # Convert to um
            x1, xstep, y1, ystep = [v * 1e3 for v in [x1, xstep, y1, ystep]]
            
            # Energy definitions
            energy_parts = []
            for i in range(nsect):
                line_e = f.readline().split()
                a0, a1, a2, a3 = map(float, line_e)
                # Esect = findgen(Edef(i,2))*Edef(i,1) + Edef(i,0)
                esect = np.arange(a2) * a1 + a0
                energy_parts.append(esect)
                
            energy = np.concatenate(energy_parts)
            
    except Exception as e:
        print(f"Error reading metadata file {dat_file}: {e}")
        return 0
        
    # --- Read data file ---
    data_file = base_file + '.' + ext
    a = text_read1(data_file) # Returns (n_energies, n_points)
    
    # IDL: a = rotate(a, 4) -> Transposes the array
    a = a.T # Now (n_points, n_energies)
    
    # --- Interpolate to a linear energy scale ---
    # This part of the IDL code is complex. It seems to resample each
    # energy section to a new grid to create a linearized final spectrum.
    # A simpler Python approach is to use the non-linear energy axis
    # and interpolate the whole dataset onto a new linear axis.
    
    min_e, max_e = np.min(energy), np.max(energy)
    # Create a new linear energy axis
    num_interp_points = len(energy) # Or some other desired resolution
    enrgy_int = np.linspace(min_e, max_e, num_interp_points)
    
    # Interpolate each spatial point's spectrum
    ai = np.zeros((int(npts), num_interp_points))
    for i in range(int(npts)):
        f = interp1d(energy, a[i, :], bounds_error=False, fill_value=0)
        ai[i, :] = f(enrgy_int)
        
    # Transpose to match aXis convention (energy, position) -> (x, y)
    ai = ai.T
    
    # --- Create aXis structure ---
    step = np.sqrt(xstep**2 + ystep**2)
    line_axis = np.arange(npts) * step
    
    x_lbl = f"E (eV)    dwell {dwell:.3f} ms"
    
    s = {
        't': '2d',
        'd': ai,
        'x': enrgy_int,
        'y': line_axis,
        'xl': x_lbl,
        'yl': f'als ({ext}) r (um)',
        'e': 0.0,
        'dl': f'LS {fileshort}'
    }
    
    if plot:
        splot2d(s)
        
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ln_load ---")
    
    # Create dummy files
    base = "test_linescan"
    dat_file = base + ".dat"
    xa_file = base + ".xa1"
    
    with open(dat_file, "w") as f:
        f.write("0 2 0 0 1000\n") # nsect=2, dwell=1ms
        f.write("0 0.1 0 0.1 51\n") # npts=51
        f.write("280 0.5 10 0\n") # Region 1
        f.write("285 0.1 91 0\n") # Region 2
        
    # text_read1 is mocked, so we don't need to create the .xa1 file
    
    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: xa_file
    
    # Run the function
    result = ln_load()
    
    if result != 0:
        print("\nSuccessfully loaded linescan.")
        print(f"Data shape: {result['d'].shape}")
        print(f"Energy axis length: {len(result['x'])}")
        print(f"Position axis length: {len(result['y'])}")
        
        # Verification
        assert result['d'].shape == (101, 51)
        assert len(result['x']) == 101
        assert len(result['y']) == 51
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    if os.path.exists(dat_file): os.remove(dat_file)
    
    print("\nTest complete.")
