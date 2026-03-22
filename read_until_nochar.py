import os

def read_until_nochar(file_obj, nochar=';'):
    """
    Reads from an open file object until a line is found that is not
    empty and does not start with the specified comment character.

    This is a Python conversion of the IDL function READ_UNTIL_NOCHAR.

    Args:
        file_obj: An open file object to read from.
        nochar (str): The character that indicates a comment line.

    Returns:
        str: The first valid data line found, or an empty string if the
             end of the file is reached.
    """
    for line in file_obj:
        stripped_line = line.strip()
        # Skip blank lines or lines that start with the comment character
        if stripped_line and not stripped_line.startswith(nochar):
            return stripped_line
    
    # Return an empty string if no valid line is found by the end of the file
    return ""

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing read_until_nochar ---")

    # Create a dummy file with comments and blank lines
    dummy_file = "test_read_until.txt"
    with open(dummy_file, "w") as f:
        f.write("; This is a comment\n")
        f.write("\n")
        f.write("  \n")
        f.write("# This is another comment style\n")
        f.write("first_data_line\n")
        f.write("second_data_line\n")

    # --- Test 1: Default comment character ';' ---
    print("\n1. Testing with default comment char (';')...")
    with open(dummy_file, 'r') as f:
        # It should skip the first 3 lines and read the 4th, since '#' is not the default
        result1 = read_until_nochar(f)
        print(f"  Result: '{result1}'")
        assert result1 == "# This is another comment style"
        print("  Test 1 passed.")

    # --- Test 2: Custom comment character '#' ---
    print("\n2. Testing with custom comment char ('#')...")
    with open(dummy_file, 'r') as f:
        # It should skip the first 4 lines and read the 5th
        result2 = read_until_nochar(f, nochar='#')
        print(f"  Result: '{result2}'")
        assert result2 == "first_data_line"
        print("  Test 2 passed.")

    # --- Test 3: Reaching end of file ---
    print("\n3. Testing with no valid lines...")
    with open(dummy_file, 'r') as f:
        # Read all lines to exhaust the iterator
        for line in f: pass
        # Now call the function on the exhausted file object
        result3 = read_until_nochar(f)
        print(f"  Result: '{result3}'")
        assert result3 == ""
        print("  Test 3 passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
