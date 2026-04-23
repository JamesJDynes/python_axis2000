import numpy as np
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
from scipy.ndimage import uniform_filter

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

def ax_wait(off=False):
    pass

def get_num(prompt='', val=0, group=None):
    res = simpledialog.askfloat("Input", prompt, initialvalue=val, parent=group)
    return res if res is not None else val

def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data: (cols, rows, energies)
    # Create a stack where each pixel is a sine wave
    n_cols, n_rows, n_energies = 10, 10, 50
    ev = np.linspace(0, 10, n_energies)
    stack = np.zeros((n_cols, n_rows, n_energies))
    for i in range(n_cols):
        for j in range(n_rows):
            stack[i, j, :] = np.sin(ev) + (i+j)*0.1
            
    return stack, ev

def stack_wb(file, data):
    """Placeholder for writing a binary stack."""
    print(f"Writing differentiated stack to {file}")
    print(f"Data shape: {data.shape}")

def stack_diff(file=None):
    """
    Differentiates the spectrum at every pixel of a stack.
    """
    
    fltr = "*.ncb"
    
    if not file:
        file = pickfile2(title='STACK 1', filetypes=[("NCB files", fltr), ("All files", "*.*")])
        
    if not file: return

    # Read stack
    image_stack, ev = stack_rb(file)
    n_cols, n_rows, n_energies = image_stack.shape
    
    # Ask if want to smooth before differentiating
    # In a real app, use the parent window if available
    root = AXIS_STATE.get('Axis_ID')
    if not root:
        root = tk.Tk()
        root.withdraw()
        
    if messagebox.askyesno("Question", "Smooth before differentiating ?", parent=root):
        smth = int(get_num(prompt='n-point smooth. n= (3,5,..)', val=3, group=root))
        
        if smth >= 3:
            # Smooth only in energy dimension (axis 2)
            # scipy.ndimage.uniform_filter is equivalent to IDL's smooth boxcar
            # size=(1, 1, smth) means window of 1x1xsmth
            print(f"Smoothing with width {smth}...")
            image_stack = uniform_filter(image_stack, size=(1, 1, smth), mode='nearest')

    ax_wait() # Hourglass on

    print("Differentiating stack...")
    
    # Vectorized differentiation
    # Calculate dE (delta energy)
    # ev is 1D array of energies
    d_ev = np.diff(ev)
    
    # Handle dE = 0 to avoid division by zero (though diff shouldn't be 0 for valid energy scale)
    d_ev[d_ev == 0] = 1.0 # Prevent NaN, though this implies bad data
    
    # Calculate dy (delta y) along the energy axis (axis 2)
    d_stack = np.diff(image_stack, axis=2)
    
    # Divide dy by dE
    # d_stack is (cols, rows, n_energies-1)
    # d_ev is (n_energies-1)
    # We need to broadcast d_ev across cols and rows
    
    # Reshape d_ev to (1, 1, n_energies-1) for broadcasting
    d_ev_reshaped = d_ev.reshape(1, 1, -1)
    
    diff_stack = d_stack / d_ev_reshaped
    
    # The IDL code does:
    # y(n-1) = y(n-2)  (Repeat last valid derivative)
    # y = shift(y, 1)  (Shift right)
    # y(0) = y(1)      (Fill first point)
    
    # Let's replicate this logic on the 3D array
    
    # 1. Append the last derivative to maintain size
    # last_slice = diff_stack[:, :, -1:] # Shape (cols, rows, 1)
    # diff_stack = np.concatenate((diff_stack, last_slice), axis=2)
    
    # Actually, let's follow the IDL logic exactly:
    # IDL: y has size N. Loop goes to N-2. y(i) = (y(i+1)-y(i))/dx
    # So y[0] gets slope between 0 and 1.
    # y[N-2] gets slope between N-2 and N-1.
    # y[N-1] is set to y[N-2].
    # Then SHIFT(y, 1): y[1] becomes old y[0]. y[0] wraps around from end (y[N-1]).
    # Then y[0] = y[1].
    
    # Python equivalent:
    # diff_stack currently holds slopes [0->1, 1->2, ..., N-2->N-1]
    # Length is N-1.
    
    # Create result array of same size as original
    result_stack = np.zeros_like(image_stack)
    
    # Fill indices 0 to N-2 with the calculated slopes
    # But wait, the IDL shift(y, 1) moves everything to the right.
    # So the slope at index 0 moves to index 1.
    # This effectively centers the derivative?
    # Slope 0->1 is assigned to index 1.
    
    # Let's construct it:
    # 1. Slopes: S[0], S[1], ... S[N-2]
    # 2. Extend: S[0], S[1], ... S[N-2], S[N-2]
    # 3. Shift:  S[N-2], S[0], S[1], ... S[N-2]
    # 4. Fix 0:  S[0], S[0], S[1], ... S[N-2]
    
    # So result[1] = S[0] (slope between 0 and 1)
    # result[2] = S[1] (slope between 1 and 2)
    # ...
    # result[0] = result[1]
    
    # Implementation:
    # result_stack[:, :, 1:-1] = diff_stack[:, :, :-1] # S[0]...S[N-3] goes to 1...N-2?
    # No, let's just do it simply.
    
    # Slopes S has length N-1.
    # result[1:] = S
    # result[-1] = S[-1] (repeat last)
    # result[0] = result[1]
    
    result_stack[:, :, 1:] = diff_stack
    result_stack[:, :, 0] = result_stack[:, :, 1]
    
    # Note: The IDL code's "y(n-1) = y(n-2)" before shift means the last element of the *original* array
    # was overwritten. But here we are building a new array.
    # The IDL loop `for i = 0, n-2` calculates N-1 values.
    # So `y` (which was original data) is overwritten with derivatives up to N-2.
    # The last element `y(n-1)` is set to the last calculated derivative.
    # Then shift.
    
    # So my logic `result_stack[:, :, 1:] = diff_stack` puts S[0] at pos 1.
    # This matches the shift.
    # And `result_stack[:, :, 0] = result_stack[:, :, 1]` matches the fix.
    
    image_stack = result_stack

    ax_wait(off=True)

    # Write out result
    outfile = filedialog.asksaveasfilename(defaultextension=".ncb", filetypes=[("NCB files", "*.ncb")], title='Name of differentiated stack')
    if outfile:
        stack_wb(outfile, image_stack)

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing stack_diff ---")
    # stack_diff() # Uncomment to run interactively
    
    # Run with dummy file generation skipped, just testing logic flow
    # We need to mock pickfile2 to return something to proceed
    # But stack_rb is mocked to return data regardless of file content
    
    # Mock pickfile2 for test
    def mock_pickfile(**kwargs): return "dummy.ncb"
    pickfile2 = mock_pickfile
    
    # Mock messagebox to avoid interaction
    messagebox.askyesno = lambda *args, **kwargs: True
    
    # Mock simpledialog
    simpledialog.askfloat = lambda *args, **kwargs: 3.0
    
    # Mock filedialog.asksaveasfilename
    filedialog.asksaveasfilename = lambda *args, **kwargs: "diff_output.ncb"
    
    stack_diff(file="test.ncb")
