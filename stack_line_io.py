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
    print(f"Writing OD stack to {file}")
    print(f"Data shape: {data.shape}")

def stack_line_io():
    """
    Normalizes a stack on a row by row basis.
    Returns the %-deviation of Io from <Io> on an energy-by-energy basis.
    """
    
    # Read Io stack
    stack_io_file = pickfile2(title='select Io stack', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
    if not stack_io_file: return 0
    
    io, ev_io = stack_rb(stack_io_file)
    io_ncols, io_nrows, io_npts = io.shape
    # print(f'Io: ncols, nrows, npts {io_ncols}, {io_nrows}, {io_npts}')

    # Read transmission stack
    stack_data_file = pickfile2(title='select transmission stack', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
    if not stack_data_file: return 0
    
    stack, ev = stack_rb(stack_data_file)
    stack_ncols, stack_nrows, stack_npts = stack.shape
    # print(f'STACK: ncols, nrows, npts {stack_ncols}, {stack_nrows}, {stack_npts}')

    # Check compatibility
    if io_nrows != stack_nrows or io_npts != stack_npts:
        axis_log('# of rows or # of energies of Io stack differ from those of the transmission stack')
        # The original code continues, but this is risky.
        # Assuming dimensions match for subsequent operations.

    # Generate Io image-spectrum by averaging each row of the Io stack
    # io is (cols, rows, energies) -> mean over cols (axis 0)
    # Result: (rows, energies)
    # IDL: Io_image(i,j) where i is energy, j is row. So (energies, rows).
    
    row_means = np.mean(io, axis=0) # (rows, energies)
    io_image = row_means.T # (energies, rows)

    # Generate axis format image of the Io signal
    y = np.arange(stack_nrows)
    nx = io_nrows # This seems to be used as x-dimension for display
    x = np.arange(nx)
    
    # Create a display image 'd' that visualizes Io_image
    # The IDL code stretches the energy axis to fill 'nx' pixels?
    # block = floor(nx/io_npts)
    # d = fltarr(nx, stack_nrows)
    # It seems to be creating a 2D image where x-axis is expanded energy?
    # Wait, nx = io_nrows. So x-axis length is number of rows?
    # And y-axis is also number of rows?
    # This creates a square-ish image where x-axis represents energy steps (expanded).
    
    block = int(np.floor(nx / io_npts))
    d = np.zeros((nx, stack_nrows))
    
    for i in range(io_npts):
        line1 = i * block
        # Fill block columns with the i-th energy's row profile
        # d[line1:line1+block, :] = io_image[i, :]
        # IDL: d(line1+j, *) = Io_image(i,*)
        # Python: d[line1:line1+block, :] = io_image[i, :] (broadcasting)
        if block > 0:
             d[line1 : line1 + block, :] = io_image[i, :]
             
    # Fill remaining columns
    start_rem = io_npts * block
    if start_rem < nx:
        d[start_rem:, :] = io_image[io_npts-1, :]

    # Convert to %-change over the line
    # a = total(d, 2, /double) / stack_nrows -> mean along rows (axis 1)
    # d is (nx, nrows). Axis 1 is rows.
    # So 'a' is mean profile along x (energy-ish axis).
    a = np.mean(d, axis=1)
    
    # Normalize d by a
    # d(*, i) = 100 * d(*, i) / a
    # d is (nx, nrows). a is (nx).
    # We want to divide each column by 'a'.
    # d / a[:, None] ? No, d[x, y] / a[x].
    # So d / a[:, np.newaxis]
    
    # Avoid division by zero
    with np.errstate(divide='ignore', invalid='ignore'):
        d = 100.0 * d / a[:, np.newaxis]
        d[~np.isfinite(d)] = 0 # Handle NaNs/Infs

    t = ax_name(stack_data_file)
    text = f"{t[1]}    %-devation from <Io>"
    
    tmp = {
        't': '2d',
        'x': x,
        'y': y,
        'xl': 'line-Io',
        'e': ev[0],
        'yl': 'rows',
        'd': d,
        'dl': text
    }

    # Convert to OD using line-by-line Io
    # image_stack(i,j,k) = alog(Io_image(k,j) / stack(i,j,k))
    # stack is (cols, rows, energies)
    # Io_image is (energies, rows)
    
    # We need to broadcast Io_image to (cols, rows, energies)
    # Io_image(k, j) corresponds to stack(all, j, k)
    # Transpose Io_image back to (rows, energies) -> (1, rows, energies)
    io_factor = io_image.T.reshape(1, stack_nrows, stack_npts)
    
    # Calculate OD: ln(Io / I)
    with np.errstate(divide='ignore', invalid='ignore'):
        image_stack = np.log(io_factor / stack)
        image_stack[~np.isfinite(image_stack)] = 0 # Handle bad pixels

    # Write out converted stack
    outfile = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")], title='OD stack filename')
    if outfile:
        stack_wb(outfile, image_stack)

    ax_wait(off=True)
    return tmp

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing stack_line_io ---")
    
    # Mock file dialogs
    class MockFileDialog:
        def askopenfilename(self, **kwargs):
            return "dummy.ncb"
        def asksaveasfilename(self, **kwargs):
            return "od_stack.ncb"
            
    filedialog.askopenfilename = MockFileDialog().askopenfilename
    filedialog.asksaveasfilename = MockFileDialog().asksaveasfilename
    
    result = stack_line_io()
    
    if result:
        print("Processing complete.")
        print(f"Deviation image shape: {result['d'].shape}")
    else:
        print("Processing failed or cancelled.")
