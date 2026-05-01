import numpy as np
import h5py
import tkinter as tk
from tkinter import filedialog, simpledialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def get_num(prompt, val, **kwargs):
    return simpledialog.askfloat("Input", prompt, initialvalue=val)

def axb_save(data):
    """Placeholder for saving an AXB file."""
    filename = filedialog.asksaveasfilename(
        title="Save as AXB",
        defaultextension=".axb",
        filetypes=[("AXB files", "*.axb")]
    )
    if filename:
        print(f"Saving data to AXB file: {filename}")
    return filename

def h5_read_ptycho(file=None, energy=None, dwell=None, pix_size=None):
    """
    Reads the content of a *.pt ptychography results file.
    
    Args:
        file (str, optional): Name of the file.
        energy (float, optional): Energy of the image in eV.
        dwell (float, optional): Dwell time of the measurement in ms.
        pix_size (float, optional): Pixel size of the ptychograph in nm.
        
    Returns:
        dict: An aXis format image structure, or an empty string on failure.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title="Select Ptychography HDF5 file",
            filetypes=[("Ptycho files", "*.pt"), ("HDF5 files", "*.h5"), ("All files", "*.*")]
        )
    if not file: return ''
    
    try:
        with h5py.File(file, 'r') as hf:
            # The IDL code uses h5_browser, which is interactive.
            # We need to make an assumption about the dataset path.
            # A common pattern is '/entry/data/data' or similar.
            # Let's try to find the first plausible dataset.
            
            dataset_path = None
            def find_dataset(name, obj):
                nonlocal dataset_path
                if isinstance(obj, h5py.Dataset) and dataset_path is None:
                    dataset_path = name
            
            hf.visititems(find_dataset)
            
            if dataset_path is None:
                print("Error: Could not find a dataset in the HDF5 file.")
                return ''
                
            print(f"Reading dataset: {dataset_path}")
            data = hf[dataset_path][:]
            
            # IDL: d=rotate(float(a._data),7)
            # rotate(..., 7) is equivalent to transpose and then flip.
            # Let's assume it's to get the orientation correct.
            # A standard Python approach would be np.rot90(..., k=3) or similar.
            # Let's use rot90(k=3) which is a 270-degree rotation.
            d = np.rot90(data.astype(float), k=3)
            
    except Exception as e:
        print(f"Error reading HDF5 file {file}: {e}")
        return ''
        
    # --- Get metadata ---
    # Use global state to remember last values
    ptycho_E = AXIS_STATE.get('ptycho_E', 708.2)
    ptycho_dwell = AXIS_STATE.get('ptycho_dwell', 1000.0)
    ptycho_pix = AXIS_STATE.get('ptycho_pix', 60.0)
    
    if energy is None:
        energy = get_num(prompt='Energy (eV)', val=ptycho_E)
    if dwell is None:
        dwell = get_num(prompt='dwell (ms)', val=ptycho_dwell)
    if pix_size is None:
        pix_size = get_num(prompt='pix_size (nm)', val=ptycho_pix)
        
    # Save values for next time
    AXIS_STATE['ptycho_E'] = energy
    AXIS_STATE['ptycho_dwell'] = dwell
    AXIS_STATE['ptycho_pix'] = pix_size
    
    # --- Create aXis structure ---
    ny, nx = d.shape
    x_axis = np.arange(nx) * pix_size
    y_axis = np.arange(ny) * pix_size
    
    xl = f"dwell = {dwell:.1f} ms.  E = {energy:.2f} eV"
    yl = f"ptychography from {os.path.basename(file)}"
    dl = os.path.basename(file)
    
    s = {
        't': '2d',
        'x': x_axis,
        'y': y_axis,
        'd': d,
        'e': energy,
        'xl': xl,
        'yl': yl,
        'dl': dl
    }
    
    # Save the result as an AXB file
    axb_save(s)
    
    return s

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing h5_read_ptycho ---")
    
    # Create a dummy HDF5 file
    dummy_file = "test.pt"
    with h5py.File(dummy_file, 'w') as hf:
        g = hf.create_group('entry1')
        g.create_dataset('data', data=np.random.rand(100, 100))
        
    # Mock dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    simpledialog.askfloat = lambda *args, **kwargs: kwargs.get('initialvalue', 1.0)
    filedialog.asksaveasfilename = lambda **kwargs: "test_output.axb"
    
    # Initialize global state
    AXIS_STATE['ptycho_E'] = 500.0
    
    # Run the function
    result = h5_read_ptycho()
    
    if result:
        print("\nSuccessfully read and processed file.")
        print(f"Image shape: {result['d'].shape}")
        print(f"Energy: {result['e']}")
        assert result['d'].shape == (100, 100)
        assert result['e'] == 500.0
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
    if os.path.exists("test_output.axb"):
        os.remove("test_output.axb")
        
    print("\nTest complete.")
