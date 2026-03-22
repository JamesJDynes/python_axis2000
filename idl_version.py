import sys

def idl_version():
    """
    Returns the Python version as a floating point number.
    
    This function mimics the behavior of the IDL idl_version function,
    which returns the IDL version (e.g., 5.2) as a float.
    
    This Python version returns the Python version (e.g., 3.9) as a float.
    
    Returns:
        float: The Python version number (e.g., 3.9).
    """
    
    # sys.version_info is a tuple: (major, minor, micro, releaselevel, serial)
    major = sys.version_info.major
    minor = sys.version_info.minor
    
    # Combine into a float, e.g., 3.9
    return float(f"{major}.{minor}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing idl_version (Python equivalent) ---")
    
    version_float = idl_version()
    
    print(f"Python version from sys.version_info: {sys.version_info.major}.{sys.version_info.minor}")
    print(f"Function returns: {version_float}")
    
    # Verify the type and value
    assert isinstance(version_float, float)
    assert version_float == float(f"{sys.version_info.major}.{sys.version_info.minor}")
    
    print("\nTest passed.")
