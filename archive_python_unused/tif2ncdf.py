import numpy as np
import os
from tkinter import filedialog, simpledialog, messagebox, Tk

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
    from bsif_com import BSIF_STATE
except ImportError:
    AXIS_STATE = {}
    BSIF_STATE = {'sd': {}}

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def stack_readlist(list_filename):
    """Placeholder for reading a list of filenames."""
    print(f"Reading file list from: {list_filename}")
    # Simulate a list of files
    return [f"image_{i:03d}.tif" for i in range(5)]

def get_path(file):
    """Placeholder for getting the correct path."""
    print(f"Checking path for: {file}")
    return os.path.dirname(os.path.abspath(file)) + os.sep

def spc_load(**kwargs):
    """Placeholder for loading spectrum."""
    print("Loading spectrum (placeholder)...")
    # Return dummy structure with x4 attribute (energy values)
    class DummyStruct:
        def __init__(self):
            self.x4 = np.linspace(280, 290, 5)
    return DummyStruct()

def pem_load(**kwargs):
    """Placeholder for loading PEEM spectrum."""
    print("Loading PEEM spectrum (placeholder)...")
    class DummyStruct:
        def __init__(self):
            self.x4 = np.linspace(280, 290, 5)
    return DummyStruct()

def get_num(prompt, val, **kwargs):
    """Gets a number from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askfloat(prompt, prompt, initialvalue=val)

def get_text(prompt, val, **kwargs):
    """Gets text from the user."""
    root = Tk()
    root.withdraw()
    return simpledialog.askstring(prompt, prompt, initialvalue=val)

def tifrd_im(file, **kwargs):
    """Placeholder for reading TIFF image."""
    print(f"Reading TIFF image: {file}")
    # Simulate updating global state
    # In IDL, this updates image_data in BSIF_COMMON
    BSIF_STATE['image_data'] = np.random.rand(100, 100, 1)
    return

def wrstx_ax(file):
    """Placeholder for writing STXM file."""
    print(f"Writing STXM file: {file}")
    return

def read_bnl(file):
    """Placeholder for reading BNL file."""
    print(f"Reading BNL file: {file}")
    return {'dl': 'Converted Image', 't': '2d'}

def HANDLE_VALUE(handle, value, set_val=False):
    """Placeholder for updating a data buffer."""
    if set_val:
        if 'Data' not in AXIS_STATE:
            AXIS_STATE['Data'] = [None] * 10
        if 0 <= handle < len(AXIS_STATE['Data']):
            AXIS_STATE['Data'][handle] = value

def PlotBuf(buf_num):
    """Placeholder for plotting a buffer."""
    print(f"Plotting buffer {buf_num}")

def tif2ncdf(file=None, list_file=None, bin_factor=1, outlist=None, 
             delE=0.0, fltr='*.tif', delC=0.0, dark=None, axis=False):
    """
    Converts TIFF images to netCDF format.
    """
    # --- Determine File List ---
    if list_file:
        filename_list = stack_readlist(list_file)
    else:
        if not file:
            defpath = AXIS_STATE.get('DefPath', '')
            file = filedialog.askopenfilename(
                title="Select TIFF file or list",
                initialdir=defpath,
                filetypes=[("TIFF/List", fltr), ("All files", "*.*")]
            )
        if not file:
            return
        filename_list = [file]

    # --- Sort Filenames (if PEEM2 format with #) ---
    # Simplified logic: check first file
    if '#' in filename_list[0]:
        # Sort based on number between # and .
        try:
            def extract_num(fname):
                base = os.path.basename(fname)
                start = base.find('#') + 1
                end = base.find('.', start)
                return int(base[start:end])
            filename_list.sort(key=extract_num)
        except ValueError:
            pass # Fallback to default sort if parsing fails
        data_from = 'PEEM2'
    else:
        data_from = 'Elmitech'

    print(f"First file to process is {filename_list[0]}")

    # --- Check Paths ---
    data_path = get_path(filename_list[0])
    if not data_path:
        print("Cannot find data files")
        return

    # Update filenames with full path
    # Note: stack_readlist might return full paths or relative.
    # The IDL code reconstructs them. We'll ensure they are absolute.
    filename_list = [os.path.join(data_path, os.path.basename(f)) for f in filename_list]
    n_files = len(filename_list)

    # --- Get Energy Values ---
    if n_files > 1:
        # Ask user for energy file
        # In a real app, this would open a dialog.
        # Here we simulate loading from a file.
        if data_from == 'Elmitech':
            e_tmp = spc_load()
        else:
            e_tmp = pem_load()
        E_vals = e_tmp.x4
    else:
        E_vals = get_num(prompt='Energy', val=0.0)
        E_vals = np.array([E_vals])

    E_vals = E_vals + delE

    # --- Calibrate Image Size ---
    pix_siz = get_num(prompt='Image size calibration (um / pixel)', val=1.0)
    if pix_siz is None: return

    # --- Determine Data Type ---
    bits12 = get_num(prompt='1 = 12-bit; 0 = 16-bit data', val=1)

    # --- Define Sub-region ---
    # Simplified: ask for min/max X/Y
    x_min = get_num(prompt='X_min(um)', val=0.0)
    x_max = get_num(prompt='X_max(um)', val=1024*pix_siz)
    y_min = get_num(prompt='Y_min(um)', val=0.0)
    y_max = get_num(prompt='Y_max(um)', val=1024*pix_siz)
    region = [x_min, x_max, y_min, y_max]

    # --- Background Correction (Dark Image) ---
    # Simplified: ask for value
    ccd_bgnd = get_num(prompt='background counts', val=0.0)

    # --- Gain Correction (White Image) ---
    # Simplified: skip file selection for now
    white = None 

    # --- Base Name ---
    # Extract base name from first file
    base_name = os.path.basename(filename_list[0])
    if '#' in base_name:
        base_name = base_name.split('#')[0]
    else:
        base_name = os.path.splitext(base_name)[0]
    
    filebase = get_text(prompt='Base name', val=base_name)
    if not filebase: return
    filebase = filebase.strip() + '_'
    print(f"NEW base name: {filebase}")

    # --- Smoothing ---
    smth = get_num(prompt='Median smooth ? (0=no, 1=yes)', val=1)

    # --- Execute Conversion ---
    for i, file in enumerate(filename_list):
        if os.path.exists(file):
            # Read TIFF
            tifrd_im(file, bin=bin_factor, bits12=bits12, scale=pix_siz, smth=smth,
                     CCD_bgnd=ccd_bgnd, energy=E_vals[i] if i < len(E_vals) else 0,
                     white=white, region=region)
            
            # Update BSIF state
            # In IDL: sd.wavelength = 12398.0/E_vals(i_file)
            # We assume BSIF_STATE['sd'] exists
            if 'sd' not in BSIF_STATE: BSIF_STATE['sd'] = {}
            if i < len(E_vals) and E_vals[i] != 0:
                BSIF_STATE['sd']['wavelength'] = 12398.0 / E_vals[i]
            
            # Construct output filename
            # Force 3-character numbering
            t_num = f"{i+1:03d}"
            outfile = f"{filebase.lower()}{t_num}.nc"
            outfile_path = os.path.join(data_path, outfile)
            
            # Write NetCDF
            wrstx_ax(outfile_path)
            print(f"wrote nsls NetCDF format file: {outfile_path}")

    # --- Write Output List ---
    if outlist:
        t = ax_name(outlist)
        outlist_path = os.path.join(t[0], t[1] + '.sl')
        try:
            with open(outlist_path, 'w') as f:
                f.write(f"{data_path}\n") # Write path at top
                for i in range(n_files):
                    t_num = f"{i+1:03d}"
                    outfile = f"{filebase.lower()}{t_num}.nc"
                    f.write(f"{outfile}\n")
            print(f"stack_list saved in {outlist_path}")
        except Exception as e:
            print(f"Error writing list file: {e}")

    # --- Display Result (if single file and axis running) ---
    if not list_file and axis:
        # Assuming the last processed file is the one to show
        # Reconstruct the last filename
        t_num = f"{n_files:03d}" # 1-based index
        last_file = os.path.join(data_path, f"{filebase.lower()}{t_num}.nc")
        
        tmp = read_bnl(last_file)
        cur_buf = AXIS_STATE.get('CurBuf', 0)
        HANDLE_VALUE(cur_buf, tmp, set_val=True)
        PlotBuf(cur_buf)

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing tif2ncdf ---")

    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    # Mock inputs
    # We'll simulate converting a single file
    filedialog.askopenfilename = lambda **kwargs: "test_image.tif"
    
    # Mock user inputs sequence:
    # Energy, Pixel Size, Bits, Xmin, Xmax, Ymin, Ymax, Bgnd, BaseName, Smooth
    user_floats = iter([285.0, 0.05, 1, 0, 10, 0, 10, 100.0, 0])
    simpledialog.askfloat = lambda *args, **kwargs: next(user_floats)
    simpledialog.askstring = lambda *args, **kwargs: "test_base"

    # Create dummy file
    with open("test_image.tif", "w") as f:
        f.write("dummy tiff content")

    # Run the function
    tif2ncdf(axis=True)
    
    # Cleanup
    if os.path.exists("test_image.tif"):
        os.remove("test_image.tif")

    print("\nTest complete.")
