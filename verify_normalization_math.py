import numpy as np

def verify_normalization():
    print("--- Verifying XANES Normalization Logic ---")
    
    # 1. Create dummy data
    # Energy: 280 to 290
    # Background: y = 0.1 * x (slope)
    # Edge: step of 10.0 at 285.0
    x = np.linspace(280.0, 290.0, 101)
    y_bg = 0.05 * x  # Background
    y_edge = np.where(x > 285.0, 10.0, 0.0) # Step
    y = y_bg + y_edge
    
    e0 = 285.0
    pre_range = [281.0, 283.0]
    post_range = [287.0, 289.0]
    
    # --- Logic under test ---
    
    # A. Pre-edge subtraction
    mask_pre = (x >= pre_range[0]) & (x <= pre_range[1])
    poly_pre = np.polyfit(x[mask_pre], y[mask_pre], 1)
    # Check if pre-edge slope is correct (~0.05)
    print(f"Pre-edge Fit Coeffs: {poly_pre}")
    assert np.isclose(poly_pre[0], 0.05, atol=1e-5)
    
    y_sub = y - np.polyval(poly_pre, x)
    
    # B. Post-edge leveling
    mask_post = (x >= post_range[0]) & (x <= post_range[1])
    poly_post = np.polyfit(x[mask_post], y_sub[mask_post], 1)
    # Post-edge in y_sub should be flat 10.0
    print(f"Post-edge Fit Coeffs (subtracted): {poly_post}")
    assert np.isclose(poly_post[0], 0.0, atol=1e-5)
    assert np.isclose(poly_post[1], 10.0, atol=1e-5)
    
    edge_jump = np.polyval(poly_post, e0)
    print(f"Calculated Edge Jump: {edge_jump:.3f}")
    assert np.isclose(edge_jump, 10.0, atol=1e-5)
    
    # C. Final Normalization
    y_norm = y_sub / edge_jump
    
    # Verification
    # Before edge (at 282.0) should be 0.0
    # After edge (at 288.0) should be 1.0
    val_pre = np.interp(282.0, x, y_norm)
    val_post = np.interp(288.0, x, y_norm)
    
    print(f"Normalized Value at 282.0: {val_pre:.3f}")
    print(f"Normalized Value at 288.0: {val_post:.3f}")
    
    assert np.isclose(val_pre, 0.0, atol=1e-5)
    assert np.isclose(val_post, 1.0, atol=1e-5)
    
    print("\nSUCCESS: Normalization math verified.")

if __name__ == "__main__":
    verify_normalization()
