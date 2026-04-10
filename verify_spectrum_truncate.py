import numpy as np

def verify_truncate_logic():
    print("--- Verifying Spectrum Truncate Logic ---")
    
    # Original data 10 points
    x = np.linspace(280, 300, 11) # [280, 282, ..., 300]
    d = np.arange(11)
    
    x_min, x_max = 283.5, 292.1
    
    # Logic: Keep points between 283.5 and 292.1
    # Points are:
    # 280 (no), 282 (no), 284 (yes), 286 (yes), 288 (yes), 290 (yes), 292 (yes), 294 (no)...
    
    mask = (x >= x_min) & (x <= x_max)
    x_trunc = x[mask]
    d_trunc = d[mask]
    
    print(f"Original X: {x}")
    print(f"Truncated X: {x_trunc}")
    
    expected_x = [284, 286, 288, 290, 292]
    assert np.array_equal(x_trunc, expected_x)
    assert len(d_trunc) == 5
    
    print("\nSUCCESS: Truncate logic verified.")

if __name__ == "__main__":
    verify_truncate_logic()
