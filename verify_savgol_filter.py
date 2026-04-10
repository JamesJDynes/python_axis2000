import numpy as np
from scipy.signal import savgol_filter

def verify_savgol():
    print("--- Verifying Savitzky-Golay Logic ---")
    
    # Create a noisy sine wave
    x = np.linspace(0, 10, 100)
    clean_y = np.sin(x)
    noisy_y = clean_y + np.random.normal(0, 0.1, 100)
    
    # Apply SavGol
    window_len = 11
    poly_order = 2
    smoothed_y = savgol_filter(noisy_y, window_length=window_len, polyorder=poly_order)
    
    # Calculate RMSE
    rmse_noisy = np.sqrt(np.mean((noisy_y - clean_y)**2))
    rmse_smoothed = np.sqrt(np.mean((smoothed_y - clean_y)**2))
    
    print(f"RMSE Noisy:    {rmse_noisy:.4f}")
    print(f"RMSE Smoothed: {rmse_smoothed:.4f}")
    
    # Smoothed should have lower RMSE than noisy
    assert rmse_smoothed < rmse_noisy
    print("\nSUCCESS: Savitzky-Golay effectively reduced noise.")

if __name__ == "__main__":
    verify_savgol()
