import numpy as np
import os

def ax_spc_save(s, filename, silent=False):
    """
    Saves an aXis 1D data structure to a text file in standard format.
    Format:
    Line 1: Label
    Line 2: Number of points
    Line 3+: x y
    """
    if not isinstance(s, dict) or s.get('t') != '1d':
        if not silent: print("Error: Input is not a valid 1D aXis data structure.")
        return False

    try:
        x = s.get('x', np.array([]))
        y = s.get('d', np.array([]))
        label = s.get('dl', 'Spectrum')
        n = len(x)

        with open(filename, 'w') as f:
            f.write(f"{label}\n")
            f.write(f"{n}\n")
            for i in range(n):
                f.write(f"{x[i]:.6f} {y[i]:.6e}\n")
        
        if not silent:
            print(f"Successfully saved spectrum to {filename}")
        return True
    except Exception as e:
        if not silent:
            print(f"Error saving spectrum to {filename}: {e}")
        return False
