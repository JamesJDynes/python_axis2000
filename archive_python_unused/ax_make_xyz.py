import numpy as np
import tkinter as tk
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def axis_log(message):
    print(f"LOG: {message}")

def ax_wait(off=False):
    pass

def stack_rb(file):
    """Placeholder for reading a binary stack."""
    print(f"Reading binary stack from {file}")
    # Return dummy data: (cols, rows, energies)
    n_cols, n_rows, n_energies = 10, 10, 5
    ev = np.linspace(280, 300, n_energies)
    stack = np.random.rand(n_cols, n_rows, n_energies)
    
    # Simulate loading metadata into global state
    AXIS_STATE['image_stack'] = stack
    AXIS_STATE['ev'] = ev
    AXIS_STATE['n_cols'] = n_cols
    AXIS_STATE['n_rows'] = n_rows
    AXIS_STATE['x_start'] = 0.0
    AXIS_STATE['x_stop'] = 1.0
    AXIS_STATE['y_start'] = 0.0
    AXIS_STATE['y_stop'] = 1.0

def ax_make_xyz(file=None, nof=False, silent=False):
    """
    Reads an AXIS stack and writes it as a set of (x, y, z, value)
    triplet data which can be imported into various 3D visualization programs.
    """
    
    if not file:
        fltr = "*.ncb"
        if nof: fltr = "*.*"
        file = pickfile2(title="Select stack file", filetypes=[("NCB files", fltr), ("All files", "*.*")])
        
    if not file:
        return None # Bail-out if no filename

    # Get stack data
    stack_rb(file)
    
    # Retrieve data from global state
    image_stack = AXIS_STATE.get('image_stack')
    ev = AXIS_STATE.get('ev')
    
    if image_stack is None or ev is None:
        axis_log("Failed to load stack data.")
        return None

    # Ask to reverse z-axis
    if messagebox.askyesno("Question", "Reverse z-axis (energy) values?"):
        ev = ev[::-1]
        # Also need to reverse the stack data along the energy axis
        image_stack = image_stack[:, :, ::-1]

    # Get dimensions and create coordinate arrays
    ncols, nrows, n_energies = image_stack.shape
    
    x_start = AXIS_STATE.get('x_start', 0)
    x_stop = AXIS_STATE.get('x_stop', ncols)
    y_start = AXIS_STATE.get('y_start', 0)
    y_stop = AXIS_STATE.get('y_stop', nrows)
    
    x = np.linspace(x_start, x_stop, ncols)
    y = np.linspace(y_start, y_stop, nrows)
    
    # Open output file
    file_xyz = filedialog.asksaveasfilename(
        title="Text output file for (X,Y,Z,Value) data",
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    
    if not file_xyz:
        return None

    ax_wait() # Simulate hourglass on
    
    try:
        with open(file_xyz, 'w') as f:
            # Write header
            f.write(f"%stack file {file} converted to (x,y,z,value) triplets\n")
            f.write(f"%image size {ncols} * {nrows}\n")
            f.write(f"%number of energy (control) values) {n_energies}\n")
            
            # Write the triplets
            # Using loops to match the IDL code's output format exactly.
            # A vectorized approach would be faster but might interleave differently.
            print("Writing data... (this may take a while)")
            for k in range(n_energies):
                for i in range(ncols):
                    for j in range(nrows):
                        f.write(f"{x[i]} {y[j]} {ev[k]} {image_stack[i, j, k]}\n")
                        
    except Exception as e:
        print(f"Error writing file: {e}")
    finally:
        ax_wait(off=True) # Simulate hourglass off

    print(f"Data written to {file_xyz}")
    return file_xyz

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing ax_make_xyz ---")
    
    # Mock file dialogs for automated test
    class MockDialog:
        def askopenfilename(self, **kwargs):
            return "dummy_stack.ncb"
        def asksaveasfilename(self, **kwargs):
            return "output_xyz.txt"
            
    filedialog.askopenfilename = MockDialog().askopenfilename
    filedialog.asksaveasfilename = MockDialog().asksaveasfilename
    messagebox.askyesno = lambda *args, **kwargs: False
    
    result_file = ax_make_xyz()
    
    if result_file:
        print(f"\nTest successful. Output written to {result_file}")
        # In a real test, you would read and verify the output file.
        import os
        if os.path.exists(result_file):
            os.remove(result_file)
    else:
        print("\nTest failed or was cancelled.")
