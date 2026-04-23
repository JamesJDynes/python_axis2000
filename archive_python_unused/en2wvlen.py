import scipy.constants as const

def en2wvlen(energy, m=False, nm=False, angstrom=False, j=False, kev=False, ev=False):
    """
    Converts photon energy to wavelength.
    
    This is a Python conversion of the IDL function EN2WVLEN.
    
    Args:
        energy (float or np.ndarray): The photon energy to convert.
        m (bool): If True, wavelength is in meters (default).
        nm (bool): If True, wavelength is in nanometers.
        angstrom (bool): If True, wavelength is in Angstroms.
        j (bool): If True, photon energy is in Joules (default).
        kev (bool): If True, photon energy is in kiloelectron Volts.
        ev (bool): If True, photon energy is in electron Volts.
        
    Returns:
        float or np.ndarray: The converted wavelength.
    """
    
    # --- Convert input energy to Joules ---
    # Default is Joules, so no conversion needed if no unit is specified.
    if kev:
        # scipy.constants.electron_volt is J/eV
        en_joules = energy * 1000 * const.electron_volt
    elif ev:
        en_joules = energy * const.electron_volt
    else: # j or default
        en_joules = energy
        
    # --- Calculate wavelength in meters ---
    # E = hc/lambda  =>  lambda = hc/E
    # Using scipy.constants for precision
    # Avoid division by zero
    with np.errstate(divide='ignore', invalid='ignore'):
        wavelength_m = (const.h * const.c) / en_joules
    
    # --- Convert output wavelength to desired units ---
    if nm:
        return wavelength_m * 1e9
    elif angstrom:
        return wavelength_m * 1e10
    else: # m or default
        return wavelength_m

if __name__ == "__main__":
    # --- Test Harness ---
    import numpy as np
    
    print("--- Testing en2wvlen ---")
    
    # Test 1: eV to nm (a common conversion)
    # E(eV) = 1239.8 / lambda(nm)  => lambda(nm) = 1239.8 / E(eV)
    energy_ev = 100.0
    wavelength_nm = en2wvlen(energy_ev, ev=True, nm=True)
    expected_nm = 1239.84198 / energy_ev # More precise calculation
    
    print(f"{energy_ev} eV -> {wavelength_nm:.4f} nm (Expected: ~{expected_nm:.4f} nm)")
    assert np.isclose(wavelength_nm, expected_nm, rtol=1e-6)
    print("Test 1 passed.")
    
    # Test 2: keV to Angstroms
    energy_kev = 8.047 # Approx. Cu K-alpha
    wavelength_a = en2wvlen(energy_kev, kev=True, angstrom=True)
    # Expected: ~1.54 Angstroms
    expected_a = 12.3984 / energy_kev
    
    print(f"{energy_kev} keV -> {wavelength_a:.4f} A (Expected: ~{expected_a:.4f} A)")
    assert np.isclose(wavelength_a, expected_a, rtol=1e-4)
    print("Test 2 passed.")
    
    # Test 3: Joules to meters (base units)
    energy_j = 1e-18
    wavelength_m = en2wvlen(energy_j, j=True, m=True)
    expected_m = (const.h * const.c) / energy_j
    
    print(f"{energy_j:.1e} J -> {wavelength_m:.4e} m (Expected: {expected_m:.4e} m)")
    assert np.isclose(wavelength_m, expected_m)
    print("Test 3 passed.")
    
    print("\nAll tests passed.")
