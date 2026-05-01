import os

def read_until_string(file_obj, target_string):
    """
    Reads from an open file object until a line containing the target
    string is found.

    This is a Python conversion of the IDL function READ_UNTILSTRING.

    Args:
        file_obj: An open file object to read from.
        target_string (str): The string to search for in each line.

    Returns:
        str: The first line containing the target string, or an empty string
             if the end of the file is reached without a match.
    """
    for line in file_obj:
        if target_string in line:
            return line.strip()
    
    # Return an empty string if no matching line is found
    return ""

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing read_until_string ---")

    # Create a dummy file
    dummy_file = "test_read_until_string.txt"
    with open(dummy_file, "w") as f:
        f.write("Line 1: Some data\n")
        f.write("Line 2: More data\n")
        f.write("Line 3: Target is here\n")
        f.write("Line 4: Final line\n")

    # --- Test 1: Find a string that exists ---
    print("\n1. Testing with a string that exists...")
    with open(dummy_file, 'r') as f:
        result1 = read_until_string(f, "Target")
        print(f"  Result: '{result1}'")
        assert result1 == "Line 3: Target is here"
        print("  Test 1 passed.")

    # --- Test 2: Find a string at the beginning ---
    print("\n2. Testing with a string at the beginning of a line...")
    with open(dummy_file, 'r') as f:
        result2 = read_until_string(f, "Line 1")
        print(f"  Result: '{result2}'")
        assert result2 == "Line 1: Some data"
        print("  Test 2 passed.")

    # --- Test 3: String does not exist ---
    print("\n3. Testing with a string that does not exist...")
    with open(dummy_file, 'r') as f:
        result3 = read_until_string(f, "Missing")
        print(f"  Result: '{result3}'")
        assert result3 == ""
        print("  Test 3 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
