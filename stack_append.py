import numpy as np
import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.askopenfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def axis_log(message):
    print(f"LOG: {message}")

def ax_wait(off=False):
    pass

def stack_rb(file):
    """
    Placeholder for reading a binary stack.
    Simulates reading data into global state variables.
    """
    print(f"Reading binary stack from {file}")
    # Simulate loading data into global state
    # In a real app, this would update AXIS_STATE or a dedicated stack state
    # For this script, we'll return the data directly to mimic the flow
    
    # Create dummy data
    # Shape: (cols, rows, energies)
    n_cols, n_rows, n_energies = 100, 100, 10
    stack_data = np.random.rand(n_cols, n_rows, n_energies)
    
    ev = np.linspace(280, 300, n_energies)
    filename_list = [f"file_{i}.nc" for i in range(n_energies)]
    filename_ev_msec_list = [f"file_{i}.nc: {e:.2f} eV" for i, e in enumerate(ev)]
    
    return stack_data, ev, filename_list, filename_ev_msec_list

def stack_wb(file, image_stack, ev, filename_list, filename_ev_msec_list):
    """Placeholder for writing a binary stack."""
    print(f"Writing appended stack to {file}")
    print(f"Stack shape: {image_stack.shape}")
    print(f"Number of energies: {len(ev)}")

def stack_append():
    """
    Appends two stacks if they have the same pixel dimensions.
    """
    
    fltr = "*.ncb"
    
    # Read Stack 1
    file1 = pickfile2(title='STACK 1', filetypes=[("NCB files", fltr), ("All files", "*.*")])
    if not file1: return

    stack1, ev1, filename_list1, filename_ev_msec_list1 = stack_rb(file1)
    t1 = stack1.shape
    print(f'dimensions of stack-1: {t1}') # (cols, rows, energies)

    # Read Stack 2
    file2 = pickfile2(title='STACK 2', filetypes=[("NCB files", fltr), ("All files", "*.*")])
    if not file2: return

    stack2, ev2, filename_list2, filename_ev_msec_list2 = stack_rb(file2)
    t2 = stack2.shape
    print(f'dimensions of stack-2: {t2}')

    # Check dimensions (cols and rows must match)
    if t1[0] == t2[0] and t1[1] == t2[1]:
        
        # Append image stacks along the energy axis (axis 2)
        image_stack = np.concatenate((stack1, stack2), axis=2)
        ta = image_stack.shape
        print(f'dimensions of appended stacks: {ta}')
        
        # Append metadata
        ev = np.concatenate((ev1, ev2))
        filename_list = filename_list1 + filename_list2
        filename_ev_msec_list = filename_ev_msec_list1 + filename_ev_msec_list2
        
        # Write out appended stack data
        file = filedialog.asksaveasfilename(title='Appended stack filename', 
                                            defaultextension=".ncb",
                                            filetypes=[("NCB files", "*.ncb")])
        
        if file:
            # Ensure extension is .ncb
            base, ext = os.path.splitext(file)
            if ext.lower() != '.ncb':
                file = base + '.ncb'
                
            stack_wb(file, image_stack, ev, filename_list, filename_ev_msec_list)
            
    else:
        axis_log('Stacks have different dimensions.')
        ax_wait(off=True)
        return

    ax_wait(off=True)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing stack_append ---")
    # To test, we need to mock stack_rb to return compatible/incompatible stacks
    # The current mock returns fixed size (100, 100, 10), so they will match.
    
    stack_append()
