import numpy as np

def ax_smooth(spc, k, silent=False):
    """
    Smoothes a 1D spectrum by binning (block averaging).
    Combines k points into 1 new point.
    
    Args:
        spc (dict): 1D aXis spectrum dictionary {'x': [], 'd': [], 't': '1d', ...}
        k (int): Number of points to combine.
        silent (bool): If True, suppresses output.
        
    Returns:
        dict: New 1D spectrum dictionary, or None on failure.
    """
    if not isinstance(spc, dict) or spc.get('t') != '1d':
        if not silent: print("Error: Input is not a valid 1D spectrum.")
        return None
        
    if k < 1:
        if not silent: print("Error: Smoothing factor must be at least 1.")
        return None
        
    if k == 1:
        return spc.copy()
        
    x = np.array(spc.get('x', []))
    y = np.array(spc.get('d', []))
    n = len(x)
    
    if n < k:
        if not silent: print("Error: Spectrum has fewer points than the smoothing factor.")
        return None
        
    # Number of new points
    new_n = n // k
    
    # Reshape and average
    # We take the first new_n * k points
    x_trunc = x[:new_n * k].reshape(-1, k)
    y_trunc = y[:new_n * k].reshape(-1, k)
    
    new_x = np.mean(x_trunc, axis=1)
    new_y = np.mean(y_trunc, axis=1)
    
    # Handle remainder (optional: IDL usually discards or averages the last few)
    # The user said "combining n points into 1", so discard remainder to be clean
    
    res = spc.copy()
    res['x'] = new_x
    res['d'] = new_y
    res['dl'] = f"{spc.get('dl', 'Data')} (Smooth {k})"
    res['path'] = "" # New derived spectrum
    
    if not silent:
        print(f"Smoothed spectrum from {n} points to {new_n} points (factor {k}).")
        
    return res
