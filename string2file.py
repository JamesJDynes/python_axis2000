import os

def string2file(filename, string_data):
    """
    Writes a string to a file.

    This is a Python conversion of the IDL procedure STRING2FILE.

    Args:
        filename (str): The path to the output file.
        string_data (str): The string to write to the file.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    
    if string_data is None:
        print("Error: No string data provided.")
        return

    try:
        with open(filename, 'w') as f:
            f.write(str(string_data))
        # print(f"Successfully wrote string to '{filename}'") # Optional logging

    except Exception as e:
        print(f"Error writing to file '{filename}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing string2file ---")

    test_file = "test_string.txt"
    test_content = "Hello, this is a test string.\nLine 2."

    # Run the function
    string2file(test_file, test_content)

    # Verification
    if os.path.exists(test_file):
        with open(test_file, 'r') as f:
            content = f.read()
        
        print(f"  Original: '{test_content}'")
        print(f"  Read back: '{content}'")
        
        assert content == test_content
        print("Test passed.")
        
        # Cleanup
        os.remove(test_file)
    else:
        print("Test failed: File was not created.")

    print("\nTest complete.")
