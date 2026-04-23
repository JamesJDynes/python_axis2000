def capers_scale(p1, fl, hbin=1, vbin=1):
    """
    Sets the full size of a CaPeRS image read from a Lox file based on values
    of the Field Lens and Projective 1 Lens currents.
    
    This is a Python conversion of the IDL function CAPERS-SCALE.
    
    Args:
        p1 (float): Projective 1 lens current (mA).
        fl (float): Field Lens lens current (mA).
        hbin (int, optional): Integer binning in horizontal direction. Defaults to 1.
        vbin (int, optional): Integer binning in vertical direction. Defaults to 1.
        
    Returns:
        float: The Field of View (FoV) in microns.
    """
    
    # Thresholds for Coarse mode (P1 > 1000)
    # C40 = 1800 # Not used in logic, but present in comments
    C50 = 1900
    C75 = 2100
    C100 = 2400
    C150 = 2800
    
    # Thresholds for Fine mode (P1 < 1000)
    # F1p7 = 1500 # Not used in logic
    F4 = 1600
    F8 = 1750
    F10 = 1900
    F20 = 2200
    F30 = 2500
    
    # Field of View values
    FoV150 = 150.0
    FoV100 = 100.0
    FoV75 = 75.0
    FoV50 = 50.0
    FoV40 = 40.0
    
    FoV30 = 30.0
    FoV20 = 20.0
    FoV15 = 15.0 # Not used in logic
    FoV10 = 10.0
    FoV8 = 8.0
    FoV4 = 4.0
    FoV1p7 = 1.7
    
    if p1 > 1000:
        # Coarse mode
        fov = 40.0 # Default
        if fl > C50: fov = FoV50
        if fl > C75: fov = FoV75
        if fl > C100: fov = FoV100
        if fl > C150: fov = FoV150
    else:
        # Fine mode
        fov = 1.7 # Default
        if fl > F4: fov = FoV4
        if fl > F8: fov = FoV8
        if fl > F10: fov = FoV10
        if fl > F20: fov = FoV20
        if fl > F30: fov = FoV30
        
    # Note: The original IDL code has commented out sections regarding pixel size calculation
    # using hbin and vbin. The function returns the full FoV, not pixel size.
    # The binning parameters are accepted but not used in the final calculation,
    # matching the IDL implementation.
    
    return fov

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing capers_scale ---")
    
    # Test cases based on the table in the comments
    test_cases = [
        (1240, 2950, 150.0), # Coarse, > C150
        (1240, 2500, 100.0), # Coarse, > C100
        (1240, 2050, 50.0),  # Coarse, > C50
        (1240, 1850, 40.0),  # Coarse, default
        (0, 2775, 30.0),     # Fine, > F30
        (0, 1950, 10.0),     # Fine, > F10
        (0, 1550, 1.7),      # Fine, default
    ]
    
    for p1, fl, expected in test_cases:
        result = capers_scale(p1, fl)
        print(f"P1={p1}, FL={fl} -> FoV={result} (Expected: {expected})")
        assert result == expected
        
    print("\nAll tests passed.")
