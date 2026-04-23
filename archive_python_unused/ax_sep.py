import os

def ax_sep():
    """
    Returns the valid directory separator for the current operating system.
    
    This is a Python conversion of the IDL function AX_SEP.
    
    Returns:
        str: The OS-specific path separator ('/' for Unix/macOS, '\\' for Windows).
    """
    # os.sep provides the correct path separator for the current OS.
    return os.sep

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_sep ---")
    
    # Call the function
    separator = ax_sep()
    
    print(f"The path separator for this operating system is: '{separator}'")
    
    # Verify the result against os.sep
    assert separator == os.sep
    
    # Demonstrate its use
    path_parts = ["home", "user", "documents"]
    constructed_path = separator.join(path_parts)
    
    print(f"Example constructed path: {constructed_path}")
    
    # Compare with os.path.join for best practice
    best_practice_path = os.path.join("home", "user", "documents")
    print(f"Best practice path using os.path.join: {best_practice_path}")
    
    print("\nTest passed.")
