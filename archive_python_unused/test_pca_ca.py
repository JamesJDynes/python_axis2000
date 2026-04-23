import numpy as np
import tkinter as tk
from stack_process import StackProcessDialog

def create_synthetic_stack():
    nx, ny, nz = 50, 50, 30
    energies = np.linspace(280, 290, nz)
    
    # Create two "chemical" components with different spectra
    # Component 1: Gaussian at 284 eV
    spec1 = np.exp(-((energies - 284)**2) / 0.5)
    # Component 2: Gaussian at 287 eV
    spec2 = np.exp(-((energies - 287)**2) / 0.5)
    
    # Create two regions
    mask1 = np.zeros((nx, ny))
    mask1[10:30, 10:30] = 1
    mask2 = np.zeros((nx, ny))
    mask2[25:45, 25:45] = 1
    
    # Assemble stack
    # Shape (nx, ny, nz)
    stack = np.zeros((nx, ny, nz))
    for i in range(nz):
        stack[:, :, i] = mask1 * spec1[i] + mask2 * spec2[i]
        
    # Add noise
    stack += np.random.normal(0, 0.05, stack.shape)
    
    return {
        'd': stack,
        'z': energies,
        'dl': 'Synthetic Test Stack',
        'xl': 'Energy (eV)',
        'yl': 'Intensity'
    }

if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    
    data = create_synthetic_stack()
    dialog = StackProcessDialog(root, data)
    
    print("Opening Stack Process with synthetic data...")
    print("Please click 'PCA / Cluster Analysis' to test the new feature.")
    
    # Start mainloop
    # Note: Human interaction needed for actual verification 
    # but we can run it to check for crashes.
    root.mainloop()
