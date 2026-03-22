import numpy as np
import tkinter as tk
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    import os
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    print(f"LOG: {message}")

def ax_wait(off=False):
    pass

def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data: (cols, rows, energies)
    # Create a stack where each pixel is a sine wave
    n_cols, n_rows, n_energies = 100, 100, 20
    ev = np.linspace(280, 300, n_energies)
    stack = np.random.rand(n_cols, n_rows, n_energies)
    return stack, ev

def stack_wb(file, data):
    """Placeholder for writing a binary stack."""
    print(f"Writing corrected stack to {file}")
    print(f"Data shape: {data.shape}")

def stack_illumination_correct():
    """
    Corrects for uneven vertical illumination on a line-by-line basis.
    The illumination along columns as f(energy) is returned as an image.
    """
    
    # Read illumination stack
    stack_ill_file = pickfile2(title='select illumination stack', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
    if not stack_ill_file: return 0
    
    ill, ev_ill = stack_rb(stack_ill_file)
    ill_ncols, ill_nrows, ill_npts = ill.shape
    print(f'Ill: ncols, nrows, npts {ill_ncols}, {ill_nrows}, {ill_npts}')

    # Read stack to be corrected
    stack_data_file = pickfile2(title='select stack to correct', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
    if not stack_data_file: return 0
    
    stack, ev = stack_rb(stack_data_file)
    stack_ncols, stack_nrows, stack_npts = stack.shape
    print(f'STACK: ncols, nrows, npts {stack_ncols}, {stack_nrows}, {stack_npts}')

    # Check compatibility
    if ill_nrows != stack_nrows or ill_npts != stack_npts:
        axis_log('# of rows or # of energies of Illumination stack differ from those of the transmission stack')
        # The original code continues anyway? It prints a log but doesn't return.
        # However, array operations will fail if dimensions mismatch.
        # Let's assume they must match for the logic to work.
        if ill_npts != stack_npts:
             print("Error: Energy points mismatch.")
             return 0
        # If rows mismatch, we might have issues with broadcasting or loop ranges.
        # The loop uses stack_nrows. If ill_nrows < stack_nrows, index out of bounds.
        if ill_nrows < stack_nrows:
             print("Error: Illumination stack has fewer rows than data stack.")
             return 0

    # Generate illumination image-spectrum
    # Averaging each row of the Io stack (mean along columns axis 0)
    # ill is (cols, rows, energies) -> mean(axis=0) -> (rows, energies)
    # IDL: Ill_image(i,j) where i is energy, j is row.
    # So shape (energies, rows).
    
    # Calculate mean along columns (axis 0)
    # Result shape: (rows, energies)
    row_means = np.mean(ill, axis=0) 
    
    # Transpose to get (energies, rows) to match IDL's Ill_image structure
    ill_image = row_means.T 
    
    # Normalize to center about 1.0 at each energy
    # Calculate mean of each energy slice (axis 1, which is rows)
    energy_means = np.mean(ill_image, axis=1, keepdims=True)
    
    # Avoid division by zero
    energy_means[energy_means == 0] = 1.0
    
    ill_image = ill_image / energy_means
    
    print(f'Ill_image size: (n_energies, nrows) {ill_image.shape}')

    # Generate axis format image of the Ill signal
    y = np.arange(stack_nrows)
    x = ev
    t = ax_name(stack_data_file)
    text = f"{t[1]} illumination vertical at each E"
    
    tmp = {
        't': '2d',
        'x': x,
        'y': y,
        'xl': 'Energy (eV)',
        'e': ev[0],
        'yl': 'rows',
        'd': ill_image,
        'dl': text
    }
    
    # Generate illumination corrected stack
    # image_stack(*,j,k) = stack(*,j,k) * Ill_image(k,j)
    # stack is (cols, rows, energies)
    # Ill_image is (energies, rows)
    
    # We need to broadcast Ill_image to (cols, rows, energies)
    # Ill_image(k, j) corresponds to stack(all, j, k)
    # Transpose Ill_image back to (rows, energies) -> (1, rows, energies)
    correction_factor = ill_image.T.reshape(1, stack_nrows, stack_npts)
    
    # Apply correction
    # Note: The IDL code multiplies: stack * Ill_image.
    # Usually correction implies division (I_corr = I_meas / Flat_field).
    # But the code says: image_stack(*,j,k)=stack(*,j,k)*Ill_image(k,j)
    # And Ill_image is normalized to 1.
    # If Ill_image represents "relative illumination intensity", then regions with
    # higher illumination (val > 1) should result in higher signal.
    # If we want to *correct* for it (flatten), we usually divide.
    # However, I will follow the IDL code's multiplication logic.
    # Perhaps Ill_image is actually a correction factor (1/Illumination)?
    # The code computes Ill_image from the illumination stack directly.
    # So it seems to be applying the illumination pattern, not removing it?
    # Or maybe the "stack" variable is something else?
    # "read in stack to be corrected" -> stack.
    # "generate illumination corrected stack" -> image_stack = stack * Ill_image.
    # This is mathematically applying the pattern.
    # Unless the "illumination stack" is inverted? No, it's just read in.
    # I will stick to the multiplication as per source.
    
    image_stack = stack * correction_factor

    # Write out converted stack
    outfile = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")], title='Filename for illumination corrected stack')
    if outfile:
        stack_wb(outfile, image_stack)

    ax_wait(off=True)
    return tmp

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing stack_illumination_correct ---")
    
    # Mock file dialogs to return dummy names for testing logic flow
    # We need to override the pickfile2 in the function scope or global
    # Since we imported it, we can just run it and let it open dialogs (cancel to skip)
    # Or mock it here.
    
    # Mocking for automated test run
    class MockFileDialog:
        def askopenfilename(self, **kwargs):
            return "dummy.ncb"
        def asksaveasfilename(self, **kwargs):
            return "corrected.ncb"
            
    # Inject mocks
    filedialog.askopenfilename = MockFileDialog().askopenfilename
    filedialog.asksaveasfilename = MockFileDialog().asksaveasfilename
    
    result = stack_illumination_correct()
    
    if result:
        print("Correction complete.")
        print(f"Illumination image shape: {result['d'].shape}")
    else:
        print("Correction failed or cancelled.")
