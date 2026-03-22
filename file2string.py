def file2string(filename, comment_char=None):
    """
    Reads the contents of a text file into a list of strings,
    one line per element.
    
    This is a Python conversion of the IDL function FILE2STRING.
    
    Args:
        filename (str): The name of the text file from which to read.
        comment_char (str, optional): A single character used to identify
                                      comment lines. Lines starting with this
                                      character will be skipped.
                                      
    Returns:
        tuple: (out_string, count)
               - out_string (list or str): A list of strings containing the lines
                                           of the text file. If only one line is
                                           read, it's returned as a single string.
               - count (int): The number of lines read.
               Returns ([], 0) if the file cannot be read.
    """
    
    try:
        with open(filename, 'r') as f:
            lines = f.readlines()
    except IOError as e:
        print(f"Error reading file {filename}: {e}")
        return [], 0
        
    out_string = []
    
    for line in lines:
        # Strip trailing newline characters
        line = line.rstrip('\n\r')
        
        if comment_char:
            # If the line starts with the comment character, skip it
            if line.strip().startswith(comment_char):
                continue
                
        out_string.append(line)
        
    count = len(out_string)
    
    # If only one element, convert to scalar string (matching IDL behavior)
    if count == 1:
        return out_string[0], 1
    else:
        return out_string, count

if __name__ == "__main__":
    # --- Test Harness ---
    import os
    
    print("--- Testing file2string ---")
    
    # Create a dummy file
    dummy_file = "test_file.txt"
    with open(dummy_file, "w") as f:
        f.write("First line\n")
        f.write("Second line\n")
        f.write("# This is a comment\n")
        f.write("Third line\n")
        
    # Test 1: Read without comment character
    print("\n1. Reading all lines...")
    strings, count = file2string(dummy_file)
    print(f"  Read {count} lines.")
    print(f"  Content: {strings}")
    assert count == 4
    assert strings[1] == "Second line"
    
    # Test 2: Read with comment character
    print("\n2. Reading with '#' as comment character...")
    strings, count = file2string(dummy_file, comment_char='#')
    print(f"  Read {count} lines.")
    print(f"  Content: {strings}")
    assert count == 3
    assert "# This is a comment" not in strings
    
    # Test 3: Read a single-line file
    print("\n3. Reading a single-line file...")
    single_line_file = "single.txt"
    with open(single_line_file, "w") as f:
        f.write("Only one line")
        
    string, count = file2string(single_line_file)
    print(f"  Read {count} line.")
    print(f"  Content: '{string}' (is a string: {isinstance(string, str)})")
    assert count == 1
    assert isinstance(string, str)
    
    # Cleanup
    if os.path.exists(dummy_file): os.remove(dummy_file)
    if os.path.exists(single_line_file): os.remove(single_line_file)
    
    print("\nAll tests passed.")
