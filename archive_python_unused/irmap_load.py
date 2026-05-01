import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def read_csv(filename):
    """Placeholder for reading a CSV file into a 2D array."""
    print(f"Reading CSV: {filename}")
    # Simulate reading a 2-column CSV (wavenumber, intensity)
    wavenumber = np.linspace(1000, 2000, 101)
    intensity = np.exp(-((wavenumber - 1500)**2) / 100**2) + np.random.rand(101) * 0.1
    return np.vstack([wavenumber, intensity])

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    return [dirname, basename, ''] # Simplified for this case

def irmap_load(file=None, filter_str='*.map', **kwargs):
    """
    Reads an FTIR map from a set of CSV files and converts it to an aXis binary stack.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title="Select FTIR map file",
            filetypes=[("Map files", filter_str), ("All files", "*.*")]
        )
    if not file: return 0
    
    # --- Read the .map file ---
    try:
        with open(file, 'r') as f:
            lines = f.readlines()
            root = lines[0].strip()
            title = lines[1].strip()
            nimg = int(lines[2].strip())
            ncols, nrows = map(int, lines[3].strip().split())
    except Exception as e:
        print(f"Error reading map file {file}: {e}")
        return 0
        
    path = os.path.dirname(file)
    print(f"Name of spectral files: {root}")
    print(f"TITLE: {title}")
    print(f"Stack dimensions: {ncols} columns by {nrows} rows")
    
    # --- Read the first spectrum to get dimensions ---
    # Filename format: root + 4-digit number + .csv
    first_spec_file = os.path.join(path, f"{root}0001.csv")
    
    try:
        first_ftir = read_csv(first_spec_file)
        n_energies = first_ftir.shape[1]
        ev = first_ftir[0, :] # Wavenumber axis
    except Exception as e:
        print(f"Error reading first spectrum file {first_spec_file}: {e}")
        return 0
        
    # --- Initialize stack and read all spectra ---
    # IDL: image_stack = fltarr(ncols, nrows, n_energies)
    # Numpy: (n_energies, nrows, ncols) is more standard, but let's match IDL
    image_stack = np.zeros((ncols, nrows, n_energies))
    
    # Temporary array to hold all spectra before reshaping
    ftir_data = np.zeros((nimg, n_energies))
    
    for i in range(nimg):
        # Construct filename, e.g., root0001.csv, root0002.csv, ...
        filenum_str = str(i + 1).zfill(4)
        fn = os.path.join(path, f"{root}{filenum_str}.csv")
        
        print(f"Reading spectrum {i+1}/{nimg}")
        try:
            ftir = read_csv(fn)
            ftir_data[i, :] = ftir[1, :] # Intensity data
        except Exception as e:
            print(f"Warning: Could not read {fn}. Skipping. Error: {e}")
            continue
            
    # Reshape the data into the image stack
    # IDL's REFORM fills column by column.
    # Numpy's reshape fills row by row. We need to be careful.
    # If the data is scanned row-by-row, then we can reshape directly
    # and transpose to match the (ncols, nrows, n_energies) layout.
    # Assuming row-major scan order (scan across a row, move to next row).
    # Reshape to (nrows, ncols, n_energies) then transpose.
    try:
        reshaped_data = ftir_data.reshape(nrows, ncols, n_energies)
        image_stack = reshaped_data.transpose(1, 0, 2) # (ncols, nrows, n_energies)
    except ValueError:
        print("Error: Number of images does not match ncols * nrows.")
        return 0
        
    # --- Prepare for saving ---
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['filename_ev_msec_list'] = [f"{root} {e_val:.2f}" for e_val in ev]
    AXIS_STATE['n_cols'] = ncols
    AXIS_STATE['n_rows'] = nrows
    AXIS_STATE['x_start'] = 0
    AXIS_STATE['x_stop'] = ncols
    AXIS_STATE['y_start'] = 0
    AXIS_STATE['y_stop'] = nrows
    
    # --- Save the stack ---
    sname = filedialog.asksaveasfilename(
        title='name of binary stack file',
        initialfile=f"{root}.ncb",
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")]
    )
    
    if sname:
        stack_wb(sname)
        return 1
    else:
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing irmap_load ---")
    
    # Create dummy files
    os.makedirs("test_irmap", exist_ok=True)
    
    # Create .map file
    map_file = "test.map"
    with open(map_file, "w") as f:
        f.write("ir_spec_\n") # root
        f.write("Test IR Map\n") # title
        f.write("4\n") # nimg
        f.write("2 2\n") # ncols, nrows
        
    # Create .csv files
    for i in range(1, 5):
        csv_file = os.path.join("test_irmap", f"ir_spec_{str(i).zfill(4)}.csv")
        # Use the placeholder read_csv to generate dummy data
        dummy_data = read_csv(csv_file)
        # Save it so the test can read it back (though read_csv is mocked)
        # np.savetxt(csv_file, dummy_data.T, delimiter=',')
    
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: map_file
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack.ncb"
    
    # Run the function
    result = irmap_load()
    
    if result == 1:
        print("\nSuccessfully created stack (simulated).")
        stack = AXIS_STATE.get('image_stack')
        if stack is not None:
            print(f"Stack shape: {stack.shape}")
            assert stack.shape == (2, 2, 101)
        print("Test passed.")
    else:
        print("Test failed.")
        
    # Cleanup
    import shutil
    if os.path.exists("test_irmap"): shutil.rmtree("test_irmap")
    if os.path.exists(map_file): os.remove(map_file)
    if os.path.exists("test_stack.ncb"): os.remove("test_stack.ncb") # Placeholder
    
    print("\nTest complete.")
