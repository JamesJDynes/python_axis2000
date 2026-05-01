import numpy as np
from pca_ca_logic import PCACALogic

def verify_xrf_pca():
    print("--- Verifying XRF/Fluorescence PCA Refinements ---")
    
    # Generate synthetic 3-cluster speckled data
    # 0: Background
    # 1: Region A (Circle)
    # 2: Region B (Square)
    nx, ny, nz = 50, 50, 10
    energies = np.linspace(280, 290, nz)
    data = np.zeros((nx, ny, nz))
    
    # Region A: Sharp peak at 283 eV
    y, x = np.ogrid[:nx, :ny]
    mask_a = (x-25)**2 + (y-25)**2 < 10**2
    data[mask_a, :] = 5.0 * np.exp(-((energies - 283)**2) / 1.0)
    
    # Region B: Flat shelf
    mask_b = (x > 35) & (y < 15)
    data[mask_b, :] = 2.0
    
    # Add Poisson-like noise (Variance = Mean)
    # Higher counts -> Higher absolute noise
    np.random.seed(42)
    noise = np.random.normal(0, np.sqrt(np.maximum(data, 1e-5)), data.shape)
    data_noisy = data + noise
    data_noisy = np.maximum(data_noisy, 0) # No negative counts
    
    logic = PCACALogic(data_noisy, energies)
    
    # CASE A: Standard Settings (No XRF preprocessing)
    print("\n[Case A] Testing Standard settings (No scaling, No smooth)...")
    logic.calculate_pca(use_normalization=True, mean_center=True, use_sqrt=False, smooth_spatial=False)
    clmap_std, _ = logic.calculate_clusters(n_clusters=3)
    
    # Measure 'Speckle' - Fraction of pixels different from neighbors
    def calc_speckle(m):
        m_pad = np.pad(m, 1, mode='edge')
        diff = ((m != m_pad[2:, 1:-1]).astype(int) + 
                (m != m_pad[:-2, 1:-1]).astype(int) + 
                (m != m_pad[1:-1, 2:]).astype(int) + 
                (m != m_pad[1:-1, :-2]).astype(int))
        return np.mean(diff > 0)

    speckle_std = calc_speckle(clmap_std)
    print(f"Standard speckle factor: {speckle_std:.4f}")
    
    # CASE B: XRF Settings (Poisson Scaling + Spatial Denoising)
    print("\n[Case B] Testing XRF settings (Sqrt=ON, Smooth=ON)...")
    logic.calculate_pca(use_normalization=True, mean_center=True, use_sqrt=True, smooth_spatial=True)
    clmap_xrf, _ = logic.calculate_clusters(n_clusters=3, smooth_spatial=True)
    
    speckle_xrf = calc_speckle(clmap_xrf)
    print(f"XRF speckle factor: {speckle_xrf:.4f}")
    
    # Verification:
    # 1. Speckle should be significantly reduced
    # 2. XRF scaling should correctly find the 3 regions
    
    print(f"\nReduction in speckle: {(speckle_std / speckle_xrf):.1f}x")
    
    assert speckle_xrf < speckle_std
    assert speckle_xrf < 0.2 # Expect very smooth clusters
    
    print("\nSUCCESS: XRF refinements correctly reduced speckling and improved spatial coherence.")

if __name__ == "__main__":
    verify_xrf_pca()
