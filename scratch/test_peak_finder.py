import numpy as np
from scipy.signal import find_peaks
import matplotlib.pyplot as plt

def mock_find_peaks():
    print("--- Testing SGM Peak Finder Logic ---")
    
    # 1. Generate mock XRF spectrum
    x = np.arange(256)
    # Background
    y = 50 + 5 * np.random.randn(256)
    # Peaks (Ka, Kb etc)
    y += 1000 * np.exp(-((x-112.5)**2)/(2*3**2)) # Strong peak at 112.5
    y += 400 * np.exp(-((x-150)**2)/(2*2**2))   # Medium peak at 150
    y += 100 * np.exp(-((x-50)**2)/(2*4**2))    # Small peak at 50
    
    # 2. Peak Finder Logic
    max_h = np.max(y)
    peaks, props = find_peaks(y, prominence=max_h * 0.05, distance=10)
    
    print(f"Detected {len(peaks)} peaks.")
    
    # 3. Sort by intensity (decending)
    peak_intensities = y[peaks]
    sorted_indices = np.argsort(peak_intensities)[::-1]
    peaks = peaks[sorted_indices]
    
    for i, p in enumerate(peaks):
        print(f"  Peak {i+1}: Channel {p}, Intensity {y[p]:.1f}")
    
    # 4. Verify strongest peak is near 113 (rounding 112.5)
    assert abs(peaks[0] - 113) <= 2
    print("Verification Successful: Strongest peak correctly identified.")

if __name__ == "__main__":
    mock_find_peaks()
