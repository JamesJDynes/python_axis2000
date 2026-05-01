import os

def read_string_big(file_obj, slen):
    """
    Reads a string of a specified length from an open binary file object.

    This is a Python conversion of the IDL function READSTRINGBIG.

    Args:
        file_obj: An open file object (in binary mode) to read from.
        slen (int): The number of bytes to read.

    Returns:
        str: The string read from the file, or an empty string on failure.
    """
    try:
        # Read the specified number of bytes
        byte_data = file_obj.read(slen)
        
        # Decode the bytes into a string.
        # 'ascii' is a common default. 'ignore' prevents errors on non-ascii chars.
        # The .strip('\\x00') is often needed because C-style strings from other
        # languages might be null-padded.
        string_data = byte_data.decode('ascii', errors='ignore').strip('\\x00')
        
        return string_data
        
    except Exception as e:
        print(f"Error in read_string_big: {e}")
        return ""

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing read_string_big ---")

    dummy_file = "test_string_big.bin"
    test_string = "This is a test string for the function."
    # Pad with nulls to simulate fixed-length string fields
    string_len = 100
    
    with open(dummy_file, "wb") as f:
        # Write the string, encoded and padded to the specified length
        f.write(test_string.encode('ascii').ljust(string_len, b'\\x00'))

    # --- Test reading the string ---
    with open(dummy_file, "rb") as f:
        result = read_string_big(f, string_len)

    print(f"  Original string: '{test_string}'")
    print(f"  Read string:     '{result}'")

    assert result == test_string
    print("  Test passed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
