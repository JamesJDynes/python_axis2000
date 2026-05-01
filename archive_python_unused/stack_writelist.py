import os

def stack_writelist(list_filename, filename_list):
    """
    Writes a list of filenames to a text file.

    This is a Python conversion of the IDL procedure STACK_WRITELIST.

    Args:
        list_filename (str): The path to the output file.
        filename_list (list): A list of strings (filenames) to write.
    """
    if not filename_list:
        print("No files in list!")
        return

    if not list_filename:
        print("No filename to write list to!")
        return

    try:
        with open(list_filename, 'w') as f:
            for filename in filename_list:
                f.write(f"{filename}\n")
        print(f"Successfully wrote {len(filename_list)} filenames to '{list_filename}'")

    except Exception as e:
        print(f"Error writing file list: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack_writelist ---")

    test_file = "test_filelist.sl"
    test_list = ["image_001.tif", "image_002.tif", "image_003.tif"]

    # Run the function
    stack_writelist(test_file, test_list)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(test_file):
        with open(test_file, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
        
        print(f"  Read back: {lines}")
        assert lines == test_list
        print("Test passed.")
        
        # Cleanup
        os.remove(test_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
