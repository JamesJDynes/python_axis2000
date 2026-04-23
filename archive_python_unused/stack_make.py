import numpy as np
import tkinter as tk
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.asksaveasfilename(**kwargs)

def ax_name(path):
    import os
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def stack_wb(file, image_stack, ev, filename_ev_msec_list):
    """Placeholder for writing a binary stack."""
    print(f"Writing generated stack to {file}")
    print(f"Stack shape: {image_stack.shape}")
    print(f"Energy range: {ev[0]} - {ev[-1]}")

def stack_make(spec, image):
    """
    Generates a stack from the product of an image times a spectrum.
    Typically used to strip out a component from a stack, or for simulations.
    
    Args:
        spec (dict): 1-d axis structure which has spectrum of the component.
        image (dict): 2-d axis structure which has image (typically component map).
    """
    
    if spec.get('t') != '1d' or image.get('t') != '2d':
        print("Error: Inputs must be a 1D spectrum and a 2D image.")
        return

    # Generate image_stack from spec * image
    # In a real app, set hourglass cursor
    
    nx = len(image['x'])
    ny = len(image['y'])
    nimg = len(spec['x'])
    
    # Create 3D stack (cols, rows, energies)
    # image_stack(*,*,i) = spec.d(i) * image.d(*,*)
    # We can use broadcasting: image.d is (nx, ny), spec.d is (nimg)
    # Result should be (nx, ny, nimg)
    
    # Reshape spec.d to (1, 1, nimg)
    spec_d_reshaped = spec['d'].reshape(1, 1, nimg)
    
    # Reshape image.d to (nx, ny, 1)
    image_d_reshaped = image['d'].reshape(nx, ny, 1)
    
    # Broadcast multiply
    image_stack = image_d_reshaped * spec_d_reshaped
    
    print(f"Generated stack of size {image_stack.shape}")

    # Save stack
    if AXIS_STATE.get('Uprompt'):
        # Update UI prompt if available
        pass
        
    file = pickfile2(title='save stack', filetypes=[("NCB files", "*.ncb"), ("All files", "*.*")])
    
    if file:
        # Prepare metadata for saving
        # n_cols = nx
        # n_rows = ny
        # xstep = image['x'][1] - image['x'][0]
        # x_start = image['x'][0]
        # x_stop = image['x'][-1]
        # ystep = image['y'][1] - image['y'][0]
        # y_start = image['y'][0]
        # y_stop = image['y'][-1]
        
        t = ax_name(file)
        fileshort = t[1]
        
        # Generate E array
        ev = spec['x']
        
        # Generate label array
        filename_ev_msec_list = []
        for i in range(nimg):
            # Format: "filename###   energy"
            # IDL: string(format='(a7,i3,a9)', fileshort, i,'') -> fixed width?
            # strput, str, energy, 11
            # Let's approximate a readable format
            label = f"{fileshort}{i:03d}   {ev[i]:10.2f}"
            filename_ev_msec_list.append(label)
            
        # Write to file
        # Note: stack_wb signature in IDL might rely on common blocks.
        # Here we pass data explicitly.
        stack_wb(file, image_stack, ev, filename_ev_msec_list)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    print("--- Testing stack_make ---")
    
    # Create dummy spectrum
    x_spec = np.linspace(280, 300, 20)
    d_spec = np.exp(-(x_spec - 290)**2 / 10) # Gaussian peak
    spec = {'t': '1d', 'x': x_spec, 'd': d_spec}
    
    # Create dummy image
    x_img = np.arange(50)
    y_img = np.arange(50)
    xx, yy = np.meshgrid(x_img, y_img)
    d_img = np.sin(xx/5) * np.cos(yy/5)
    image = {'t': '2d', 'x': x_img, 'y': y_img, 'd': d_img}
    
    # Run function
    # This will open a save dialog
    stack_make(spec, image)
