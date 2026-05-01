import numpy as np
from pca_ca_logic import PCACALogic

def verify_pca_accuracy():
    print("--- Verifying PCA/CA Accuracy Fix ---")
    
    # 1. Generate synthetic OD data
    # Background (50%) has OD = 0 + noise
    # Signal (50%) has OD = 1.0 + noise
    nx, ny, nz = 20, 20, 10
    energies = np.linspace(280, 290, nz)
    data = np.zeros((nx, ny, nz))
    data[10:, :, :] = 1.0 # Signal region
    
    # Mix in a sharp spectral feature
    peak = np.exp(-((energies - 285)**2) / 0.5)
    data[10:, :, :] *= peak
    
    # Add noise that crosses zero (typical for OD baselines)
    np.random.seed(42)
    data += np.random.normal(0, 0.05, data.shape)
    
    logic = PCACALogic(data, energies)
    
    # CASE A: Old Settings (Normalization=ON, Centering=OFF)
    print("\n[Case A] Testing OLD settings (Norm=ON, Centering=OFF)...")
    logic.calculate_pca(use_normalization=True, mean_center=False)
    _, spectra_old = logic.calculate_clusters(n_clusters=2)
    
    # Check if any cluster spectrum is significantly negative or weirdly distorted
    # With normalization ON, the background noise is amplified.
    min_old = np.min(spectra_old)
    print(f"Old logic min spectral value: {min_old:.4f}")
    
    # CASE B: New Settings (Normalization=OFF, Centering=ON)
    print("\n[Case B] Testing NEW settings (Norm=OFF, Centering=ON)...")
    logic.calculate_pca(use_normalization=False, mean_center=True)
    _, spectra_new = logic.calculate_clusters(n_clusters=2)
    
    min_new = np.min(spectra_new)
    print(f"New logic min spectral value: {min_new:.4f}")
    
    # Verification:
    # 1. Background cluster should have mean near 0
    # 2. Minimum value should be consistent with noise floor (~ -0.15 for 3-sigma noise), 
    #    not a massive negative excursion.
    
    found_clean_background = False
    for i in range(2):
        mean_val = np.mean(spectra_new[i, :])
        print(f"Cluster {i+1} average: {mean_val:.4f}")
        if abs(mean_val) < 0.05:
            found_clean_background = True
            
    if found_clean_background:
        print("\nSUCCESS: New settings correctly identified a near-zero background cluster.")
    else:
        print("\nFAILURE: Background cluster not found.")
        
    assert found_clean_background
    assert min_new > -0.2 # Reasonable for noise level 0.05

if __name__ == "__main__":
    verify_pca_accuracy()
