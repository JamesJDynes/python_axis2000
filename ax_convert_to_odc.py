import numpy as np
import os
import struct
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def stack_rb(file, silent=False):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data: (cols, rows, energies)
    n_cols, n_rows, n_energies = 100, 100, 20
    ev = np.linspace(280, 300, n_energies)
    stack = np.random.rand(n_cols, n_rows, n_energies) + 0.1 # Avoid log(0)
    
    # Simulate metadata
    AXIS_STATE['image_stack'] = stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'] = n_cols
    AXIS_STATE['n_rows'] = n_rows
    AXIS_STATE['filename_list'] = [f"file_{i}" for i in range(n_energies)]
    AXIS_STATE['filename_ev_msec_list'] = [f"file_{i} {e:.2f} eV" for i, e in enumerate(ev)]
    
def stack_wb(file, silent=False, overwrite=False):
    """Placeholder for writing a binary stack."""
    print(f"Writing stack to {file}")
    # In a real app, this would use AXIS_STATE['image_stack'], etc.

def spc_save(data, file=None, noLbl=False, silent=False):
    """Placeholder for saving spectral data."""
    print(f"Saving spectrum to {file}")
    return file

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext]

def ax_convert_to_odc(stack=None, roi_io=None, ecal=None, verbose=False):
    """
    Auto-processes a STXM transmission stack.
    (i) reads stack, (ii) extracts Io from ROI, (iii) converts to OD, (iv) applies energy calibration.
    """
    
    if not stack or not os.path.exists(stack):
        print(f"{stack or 'No stack file'} not found. AX_CONVERT_TO_ODC terminated")
        return 0

    t = ax_name(stack)
    file_path = t[0]
    fileshort = t[1]
    
    # Read stack
    stack_rb(stack, silent=True)
    
    # Get data from global state (simulating common blocks)
    image_stack = AXIS_STATE['image_stack']
    ev = AXIS_STATE['ev']
    
    if verbose:
        print(f"{stack} stack read")
        print(f"{image_stack.shape[2]} images. {image_stack.shape[0]} x {image_stack.shape[1]}")

    # --- Extract ROI and calculate Io spectrum ---
    if not roi_io or not os.path.exists(roi_io):
        print(f"ROI file {roi_io} not found.")
        return 0
        
    if verbose: print(f'roi_io file is {roi_io}')
    
    try:
        with open(roi_io, 'rb') as f:
            # Read header: n_i_roi, n_i0_roi (2 long integers)
            n_i_roi, n_i0_roi = struct.unpack('<2i', f.read(8))
            
            if verbose: print(f'n_i_roi={n_i_roi}, n_i0_roi={n_i0_roi}')
            
            i_roi_indices = None
            i0_roi_indices = None
            
            if n_i_roi > 0:
                i_roi_indices = np.fromfile(f, dtype=np.int32, count=n_i_roi)
                # Use i_roi as i0_roi if i0_roi is empty
                if n_i0_roi == 0:
                    i0_roi_indices = i_roi_indices
            
            if n_i0_roi > 0:
                i0_roi_indices = np.fromfile(f, dtype=np.int32, count=n_i0_roi)
                
    except Exception as e:
        print(f"Error reading ROI file: {e}")
        return 0
        
    if i0_roi_indices is None:
        print("No valid ROI indices found in file.")
        return 0
        
    # Calculate Io signal
    # Unravel indices to 2D coordinates
    # IDL uses flat indices. NumPy needs coordinates.
    # Assuming image_stack is (cols, rows, energies)
    n_cols, n_rows, _ = image_stack.shape
    row_coords, col_coords = np.unravel_index(i0_roi_indices, (n_rows, n_cols), order='F')
    
    # Extract ROI from stack
    # roi_data has shape (n_roi_pixels, n_energies)
    roi_data = image_stack[col_coords, row_coords, :]
    
    # Average over pixels to get Io spectrum
    i0_signal = np.mean(roi_data, axis=0)
    
    if verbose:
        print('Io spectrum calculated.')
        
    # Save Io spectrum
    t_roi = ax_name(roi_io)
    tmps = {'t': '1d', 'x': ev, 'd': i0_signal, 'dn': i0_signal, 'dl': f'Io for {fileshort}'}
    io_file = os.path.join(file_path, f"{fileshort}_io.txt")
    t_io = spc_save(tmps, file=io_file, noLbl=True, silent=True)
    
    if verbose: print(f'Io saved as {os.path.basename(t_io)}')

    # --- Convert transmission stack to OD stack ---
    # OD = -log(I / I0) = log(I0 / I)
    # i0_signal is (n_energies). image_stack is (cols, rows, energies).
    # Need to broadcast i0_signal for division.
    
    with np.errstate(divide='ignore', invalid='ignore'):
        # Add new axes to i0_signal to make it (1, 1, n_energies)
        i0_broadcast = i0_signal.reshape(1, 1, -1)
        
        # Avoid log(0) or division by zero
        image_stack[image_stack <= 0] = 1e-9
        i0_broadcast[i0_broadcast <= 0] = 1e-9
        
        image_stack = -np.log(image_stack / i0_broadcast)
        
    # Update global state
    AXIS_STATE['image_stack'] = image_stack
    
    # --- Apply energy calibration ---
    if ecal is not None:
        ev = ev + ecal
        AXIS_STATE['ev'] = ev
        
        # Update filename_ev_msec_list
        # This part is complex without the full state. We'll just print a message.
        if verbose: print(f'Energy scale shifted by {ecal} eV')

    # --- Write out ODC stack ---
    odc_stack_file = os.path.join(file_path, f"{fileshort}odc.ncb")
    stack_wb(odc_stack_file, silent=True, overwrite=True)
    
    if verbose: print(f'{fileshort} converted to {fileshort}odc')
    
    return odc_stack_file

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    # Create dummy stack file and ROI file
    dummy_stack_file = "test_stack.ncb"
    dummy_roi_file = "test_roi.roi"
    
    # Create a dummy stack file (using our placeholder)
    stack_data, ev_data = stack_rb(dummy_stack_file)
    
    # Create a dummy ROI file
    try:
        with open(dummy_roi_file, 'wb') as f:
            n_i_roi = 0
            n_i0_roi = 10
            # Write header
            f.write(struct.pack('<2i', n_i_roi, n_i0_roi))
            # Write some indices
            indices = np.arange(10, dtype=np.int32)
            f.write(indices.tobytes())
            
        print("--- Testing ax_convert_to_odc ---")
        
        # Mock file dialogs
        def mock_pickfile(**kwargs): return dummy_stack_file
        
        # Run the conversion
        result_file = ax_convert_to_odc(stack=dummy_stack_file, roi_io=dummy_roi_file, ecal=0.5, verbose=True)
        
        if result_file:
            print(f"\nSuccessfully created: {result_file}")
        else:
            print("\nConversion failed.")
            
    finally:
        # Cleanup
        for f in [dummy_stack_file, dummy_roi_file, "test_stack_io.txt", "test_stackodc.ncb"]:
            if os.path.exists(f):
                os.remove(f)
