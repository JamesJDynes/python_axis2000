import numpy as np
from scipy.ndimage import median_filter

def histo_wrap(data, omin, omax, nbins):
    """
    A simplified placeholder for the IDL histo_wrap procedure.
    Generates a histogram of the data.
    """
    hist, bin_edges = np.histogram(data, bins=int(nbins), range=(omin, omax))
    bin_cntrs = (bin_edges[:-1] + bin_edges[1:]) / 2
    return hist, bin_cntrs

def despike_original(in_vec, fwidth=7, mult=1.0, inplace=False):
    """
    Removes spikes from an input vector without degrading resolution.
    
    This is a Python conversion of the IDL procedure despike-original.pro.
    
    Args:
        in_vec (np.ndarray): The input vector with spikey noise.
        fwidth (int): The width of the median filter used to find spikes.
                      Should be at least twice as wide as the widest spikes.
        mult (float): Multiplier for the RMS threshold.
        inplace (bool): If True, modifies the input vector in place.
        
    Returns:
        np.ndarray: The despiked vector. If inplace is True, returns None.
    """
    
    if not isinstance(in_vec, np.ndarray):
        print("Input must be a numpy array.")
        return None if inplace else in_vec
        
    # Work on a copy unless inplace is specified
    if inplace:
        tmp = in_vec
    else:
        tmp = np.copy(in_vec)
        
    # Subtract median filtered data to isolate spikes
    tmpmed = median_filter(tmp, size=fwidth, mode='reflect')
    ratio = tmp - tmpmed
    
    # --- Find RMS equivalent from cumulative histogram ---
    # This part estimates the standard deviation of the noise from the
    # central part of the distribution of (data - median).
    
    # p4 is the median of the absolute deviations
    p4 = np.median(np.abs(ratio))
    omin = -p4
    omax = p4
    
    if p4 == 0: # No deviation, no spikes
        return None if inplace else tmp
        
    nbins = (omax - omin) / 0.01 + 1
    
    hx, bin_cntrs = histo_wrap(ratio, omin, omax, nbins)
    
    # Cumulative histogram
    cum = np.cumsum(hx)
    cum = cum / np.max(cum)
    
    # Find indices for the central 68.3% (one standard deviation for Gaussian)
    cut = (1.0 - 0.683) / 2.0
    
    indxmin_w = np.where(cum >= cut)[0]
    indxmax_w = np.where(cum >= 1.0 - cut)[0]
    
    if len(indxmin_w) == 0 or len(indxmax_w) == 0:
        # Not enough data to determine rms
        return None if inplace else tmp
        
    # Calculate the robust RMS
    rms = 0.5 * (bin_cntrs[np.min(indxmax_w)] - bin_cntrs[np.min(indxmin_w)])
    
    # --- Find and Replace Spikes ---
    
    # Threshold multiplier
    five = mult * 11.0 / (fwidth / 7.0)**0.33
    
    # Find indices of spikes
    indx = np.where(np.abs(ratio) > five * rms)[0]
    count = len(indx)
    
    if count > 0:
        print(f"Found {count} spikes.")
        # Sequentially replace each bad point with its left-hand neighbor
        # This prevents replacing a bad point with another bad point
        for nri in range(count):
            idx = indx[nri]
            if idx > 0:
                tmp[idx] = tmp[idx - 1]
            elif count > 1 and indx[1] != 1:
                # Special case for the very first point if it's a spike
                # IDL code has a more complex logic here, this is a simplification
                tmp[0] = tmp[1]
                
    if not inplace:
        return tmp
    else:
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing despike_original ---")
    
    # Create a synthetic signal with spikes
    x = np.linspace(0, 100, 500)
    signal = 10 * np.sin(x / 10)
    
    # Add spikes
    spikes = np.zeros_like(signal)
    spikes[100] = 50
    spikes[300] = -40
    
    noisy_signal = signal + spikes
    
    # --- Test 1: Not in-place ---
    print("\n1. Testing not in-place...")
    despiked_signal = despike_original(noisy_signal, fwidth=15)
    
    print(f"Value at spike 1 (idx 100) before: {noisy_signal[100]:.2f}")
    print(f"Value at spike 1 (idx 100) after: {despiked_signal[100]:.2f}")
    print(f"Value of neighbor (idx 99): {noisy_signal[99]:.2f}")
    
    assert np.isclose(despiked_signal[100], noisy_signal[99])
    
    # --- Test 2: In-place ---
    print("\n2. Testing in-place...")
    inplace_signal = noisy_signal.copy()
    despike_original(inplace_signal, fwidth=15, inplace=True)
    
    print(f"Value at spike 2 (idx 300) before: {noisy_signal[300]:.2f}")
    print(f"Value at spike 2 (idx 300) after: {inplace_signal[300]:.2f}")
    print(f"Value of neighbor (idx 299): {noisy_signal[299]:.2f}")
    
    assert np.isclose(inplace_signal[300], noisy_signal[299])
    
    print("\nAll tests passed.")
    
    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6), sharex=True)
        ax1.plot(noisy_signal, label='Original with Spikes')
        ax1.legend()
        ax2.plot(despiked_signal, label='Despiked', color='r')
        ax2.legend()
        plt.show()
    except ImportError:
        pass
