import os
import glob

def sxm_fileexists(filename, nofindfile=False):
    """
    Checks for the existence of a file.

    This is a Python conversion of the IDL function SXM_FILEEXISTS.

    Args:
        filename (str): The path to the file.
        nofindfile (bool): If True, uses a direct open check instead of glob/exists.
                           This mimics the IDL behavior where 'nofindfile' bypasses
                           the 'findfile' system routine.

    Returns:
        int: 1 if the file exists, 0 otherwise.
    """
    if not filename:
        return 0

    if nofindfile:
        # Mimic IDL's openr check
        try:
            with open(filename, 'r'):
                return 1
        except (IOError, OSError):
            return 0
    else:
        # Mimic IDL's findfile check
        # IDL findfile returns a list of files or an empty string/null if not found.
        # Python's os.path.exists or glob.glob is the equivalent.
        # Since findfile supports wildcards, glob is a closer match if wildcards are used,
        # but os.path.exists is safer for exact paths.
        # Given the context, os.path.exists is likely sufficient for exact filenames,
        # but let's use glob to be robust if wildcards are passed.
        
        # Check if it's a wildcard pattern
        if '*' in filename or '?' in filename:
            matches = glob.glob(filename)
            return 1 if matches else 0
        else:
            return 1 if os.path.exists(filename) else 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing sxm_fileexists ---")

    # Create a dummy file
    dummy_file = "test_exists.txt"
    with open(dummy_file, "w") as f:
        f.write("test")

    # Test 1: File exists (standard mode)
    print("\n1. Testing existing file (standard mode)...")
    res1 = sxm_fileexists(dummy_file)
    print(f"  Result: {res1}")
    assert res1 == 1
    print("  Test 1 passed.")

    # Test 2: File exists (nofindfile mode)
    print("\n2. Testing existing file (nofindfile mode)...")
    res2 = sxm_fileexists(dummy_file, nofindfile=True)
    print(f"  Result: {res2}")
    assert res2 == 1
    print("  Test 2 passed.")

    # Test 3: File does not exist
    print("\n3. Testing non-existent file...")
    res3 = sxm_fileexists("non_existent_file.txt")
    print(f"  Result: {res3}")
    assert res3 == 0
    print("  Test 3 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
