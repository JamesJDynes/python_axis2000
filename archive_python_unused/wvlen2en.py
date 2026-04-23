import numpy as np

def wvlen2en(wavelength, hc=1239.852):
    """
    Converts wavelength (in nm) to energy (in eV).

    This is a Python conversion of the IDL function WAVLEN2EN.

    Args:
        wavelength (float or np.ndarray): Wavelength in nm.
        hc (float, optional): The value of hc to use (in eV*nm). 
                              Defaults to 1239.852.

    Returns:
        float or np.ndarray: The energy in eV. Returns 0 for a wavelength of 0.
    """
    # Use np.divide for safe division, returning 0 where the denominator is 0
    return np.divide(hc, wavelength, out=np.zeros_like(wavelength, dtype=float), where=wavelength!=0)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing wvlen2en ---")

    # Test 1: Scalar value from IDL example
    print("\n1. Testing scalar value (4.4 nm)...")
    energy1 = wvlen2en(4.4)
    print(f"  Result: {energy1:.3f} eV")
    assert np.isclose(energy1, 281.785, atol=0.001)
    print("  Test 1 passed.")

    # Test 2: NumPy array
    print("\n2. Testing NumPy array...")
    wavelengths = np.array([2.0, 4.4, 10.0])
    energies2 = wvlen2en(wavelengths)
    expected_energies = np.array([619.926, 281.7845, 123.9852])
    print(f"  Input: {wavelengths} nm")
    print(f"  Result: {np.round(energies2, 3)} eV")
    assert np.allclose(energies2, expected_energies, atol=0.001)
    print("  Test 2 passed.")

    # Test 3: Custom hc value
    print("\n3. Testing with custom hc value...")
    energy3 = wvlen2en(4.4, hc=1240.0)
    print(f"  Result: {energy3:.3f} eV")
    assert np.isclose(energy3, 281.818, atol=0.001)
    print("  Test 3 passed.")
    
    # Test 4: Division by zero
    print("\n4. Testing division by zero...")
    energy4 = wvlen2en(0)
    print(f"  Result for scalar 0: {energy4}")
    assert energy4 == 0
    
    wavelengths_with_zero = np.array([2.0, 0.0, 10.0])
    energy5 = wvlen2en(wavelengths_with_zero)
    print(f"  Result for array with 0: {energy5}")
    assert np.allclose(energy5, [619.926, 0, 123.9852], atol=0.001)
    print("  Test 4 passed.")

    print("\nTest complete.")
