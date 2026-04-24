import numpy as np
from scipy.signal import find_peaks

def test_sensitivity_mapping(sens):
    # This matches the calculation in the app
    prom_factor = 0.5 * (101 - sens) / 1000.0 
    return prom_factor

def mock_find_peaks_sens():
    print("--- Testing SGM Peak Finder Sensitivity ---")
    
    # 1. Generate mock XRF spectrum with many small peaks
    x = np.arange(256)
    y = 50 + 2 * np.random.randn(256) # Noise
    
    # Major peak
    y += 1000 * np.exp(-((x-112.5)**2)/(2*3**2))
    # Medium peak
    y += 400 * np.exp(-((x-150)**2)/(2*2**2))
    # Tiny peaks (simulating weak emission lines)
    y += 40 * np.exp(-((x-200)**2)/(2*1**2))
    y += 30 * np.exp(-((x-220)**2)/(2*1**2))
    y += 20 * np.exp(-((x-80)**2)/(2*1**2))
    
    max_h = np.max(y)
    
    # 2. Test Low Sensitivity (10)
    pf10 = test_sensitivity_mapping(10)
    peaks10, _ = find_peaks(y, prominence=max_h * pf10)
    print(f"Sens 10 (Prom={pf10:.4f}): Detected {len(peaks10)} peaks.")
    
    # 3. Test Default Sensitivity (50)
    pf50 = test_sensitivity_mapping(50)
    peaks50, _ = find_peaks(y, prominence=max_h * pf50)
    print(f"Sens 50 (Prom={pf50:.4f}): Detected {len(peaks50)} peaks.")
    
    # 4. Test High Sensitivity (95)
    pf95 = test_sensitivity_mapping(95)
    peaks95, _ = find_peaks(y, prominence=max_h * pf95)
    print(f"Sens 95 (Prom={pf95:.4f}): Detected {len(peaks95)} peaks.")
    
    # Verification
    assert len(peaks95) > len(peaks50) >= len(peaks10)
    print("Verification Successful: Sensitivity correctly affects peak discovery count.")

if __name__ == "__main__":
    mock_find_peaks_sens()
