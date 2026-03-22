import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_read_txrm(filename=None, silent=False):
    """Placeholder for reading a single TXRM file."""
    print(f"Reading TXRM file: {filename}")
    # Return dummy data
    nx, ny = 50, 50
    return {
        't': '2d',
        'x': np.arange(nx) * 0.1,
        'y': np.arange(ny) * 0.1,
        'd': np.random.rand(nx, ny),
        'e': 285.0 + np.random.rand()
    }

def stack_wb(filename):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to file: {filename}")

def pickfile2(**kwargs):
    return filedialog.asksaveasfilename(**kwargs)

def axis_log(message):
    print(f"LOG: {message}")

def ax_read_txrm_stack(silent=False):
    """
    Reads a sequence of Zeiss TXRM images and assembles them into a stack.
    """
    
    # Get list of files from user
    listfile = filedialog.askopenfilenames(
        title='Select TXRM stack files',
        filetypes=[("TXRM files", "*.txrm"), ("All files", "*.*")]
    )
    
    if not listfile:
        print("File selection cancelled.")
        return '0'
        
    # Sort files alphabetically
    listfile = sorted(listfile)
    
    # Generate a short name for the stack
    first_file_basename = os.path.basename(listfile[0])
    fileshort = first_file_basename.split('_')[0] if '_' in first_file_basename else os.path.splitext(first_file_basename)[0]
    
    # --- Read files and assemble stack ---
    image_stack_list = []
    ev_list = []
    filename_ev_msec_list = []
    
    # Read first image to get dimensions
    first_img_data = ax_read_txrm(file=listfile[0], silent=True)
    if not first_img_data:
        print("Failed to read the first image.")
        return '0'
        
    nx, ny = len(first_img_data['x']), len(first_img_data['y'])
    n_img = len(listfile)
    
    # Add first image data
    image_stack_list.append(first_img_data['d'])
    ev_list.append(first_img_data['e'])
    # Assuming xrf_dwell is a global or comes from somewhere else
    xrf_dwell = AXIS_STATE.get('xrf_dwell', 100.0)
    filename_ev_msec_list.append(f"{fileshort}_0 {first_img_data['e']:.3f}  {xrf_dwell:.2f}")
    
    # Read remaining images
    for i in range(1, n_img):
        tmp = ax_read_txrm(file=listfile[i], silent=True)
        if not tmp:
            print(f"Warning: Failed to read {listfile[i]}, skipping.")
            continue
            
        image_stack_list.append(tmp['d'])
        ev_list.append(tmp['e'])
        filename_ev_msec_list.append(f"{fileshort}_{i} {tmp['e']:.3f}  {xrf_dwell:.2f}")
        
        if not silent:
            axis_log(f"{i+1}   {tmp['e']:.3f}")
            
    # Convert lists to numpy arrays
    image_stack = np.stack(image_stack_list, axis=-1) # Shape (nx, ny, n_img)
    ev = np.array(ev_list)
    
    # --- Update global state for stack_wb ---
    AXIS_STATE['image_stack'] = image_stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['filename_ev_msec_list'] = filename_ev_msec_list
    
    # Define parameters needed for stack write out
    AXIS_STATE['n_cols'] = nx
    AXIS_STATE['n_rows'] = ny
    AXIS_STATE['x_start'] = first_img_data['x'][0]
    AXIS_STATE['x_stop'] = first_img_data['x'][-1]
    AXIS_STATE['y_start'] = first_img_data['y'][0]
    AXIS_STATE['y_stop'] = first_img_data['y'][-1]
    
    axis_log(f"{len(image_stack_list)} of {n_img} files read.")
    
    # --- Write stack to binary file ---
    outfile = pickfile2(
        initialfile=fileshort,
        defaultextension=".ncb",
        filetypes=[("NCB files", "*.ncb")],
        title="Save stack as..."
    )
    
    if outfile:
        stack_wb(outfile)
        return outfile
    else:
        return '0'

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_read_txrm_stack ---")
    
    # This function is highly interactive. To test, you would need
    # a set of .txrm files to select.
    
    # We can mock the dialogs for a semi-automated test.
    
    # Create dummy files
    dummy_dir = "test_txrm_stack"
    os.makedirs(dummy_dir, exist_ok=True)
    dummy_files = [os.path.join(dummy_dir, f"test_{i}.txrm") for i in range(3)]
    for f in dummy_files:
        with open(f, "w") as file:
            file.write("dummy txrm")
            
    # Mock the file dialog to return our dummy files
    filedialog.askopenfilenames = lambda **kwargs: dummy_files
    filedialog.asksaveasfilename = lambda **kwargs: "test_stack.ncb"
    
    result = ax_read_txrm_stack()
    
    if result != '0':
        print(f"\nTest successful. Stack would be saved to: {result}")
    else:
        print("\nTest failed or was cancelled.")
        
    # Cleanup
    import shutil
    if os.path.exists(dummy_dir):
        shutil.rmtree(dummy_dir)
    if os.path.exists("test_stack.ncb"):
        os.remove("test_stack.ncb")
        
    print("\nTest complete.")
