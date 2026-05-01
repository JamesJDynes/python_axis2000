import os

def remove_lines(in_file, out_file, rem_string):
    """
    Reads an input file, removes any lines containing a specified string,
    and writes the result to an output file.

    This is a Python conversion of the IDL procedure remove_lines.

    Args:
        in_file (str): The path to the input file.
        out_file (str): The path to the output file.
        rem_string (str): The string to search for. Any line containing this
                          string will be removed.
    """
    if not os.path.exists(in_file):
        print(f"Error: Input file not found at '{in_file}'")
        return

    try:
        with open(in_file, 'r') as f_in, open(out_file, 'w') as f_out:
            for line in f_in:
                # If the removal string is NOT in the line, write it to the output.
                if rem_string not in line:
                    f_out.write(line)
        print(f"Filtered content written to '{out_file}'")

    except Exception as e:
        print(f"An error occurred: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing remove_lines ---")

    # Create a dummy input file
    dummy_input = "test_input.txt"
    dummy_output = "test_output.txt"
    string_to_remove = "remove"

    with open(dummy_input, "w") as f:
        f.write("This is the first line.\n")
        f.write("This line should be removed.\n")
        f.write("This is the third line.\n")
        f.write("Another line to remove here.\n")
        f.write("This is the final line.\n")

    # Run the function
    remove_lines(dummy_input, dummy_output, string_to_remove)

    # Verification
    print("\nVerifying output file...")
    try:
        with open(dummy_output, 'r') as f:
            lines = f.readlines()
        
        assert len(lines) == 3
        assert "first" in lines[0]
        assert "third" in lines[1]
        assert "final" in lines[2]
        
        print("Output file is correct.")
        print("Test passed.")

    except FileNotFoundError:
        print("Test failed: Output file was not created.")
    except AssertionError:
        print("Test failed: Output file content is incorrect.")

    # Cleanup
    for f in [dummy_input, dummy_output]:
        if os.path.exists(f):
            os.remove(f)

    print("\nTest complete.")
