import os

def writetags(filename, tags_dict):
    """
    Writes a dictionary of tags to a file in key = value format.

    This is a Python conversion of the IDL procedure writetags.

    Args:
        filename (str): The path to the output file.
        tags_dict (dict): A dictionary of key-value pairs to write.
    """
    if not filename:
        print("Error: No filename provided.")
        return
    if not isinstance(tags_dict, dict):
        print("Error: Input data must be a dictionary.")
        return

    try:
        with open(filename, 'w') as f:
            for key, value in tags_dict.items():
                f.write(f"{key} = {value}\n")
        print(f"Successfully wrote tags to '{filename}'")

    except Exception as e:
        print(f"Error writing tags file '{filename}': {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing writetags ---")

    # Create a dummy dictionary
    dummy_tags = {
        'PEEMVersion': '2.1.1',
        'ImageWidth': 512,
        'ImageHeight': 512,
        'ExposureTime': 1000.5
    }
    dummy_file = "test_write.tags"

    # Run the function
    writetags(dummy_file, dummy_tags)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(dummy_file):
        with open(dummy_file, 'r') as f:
            content = f.read()
        
        # Check if all key-value pairs are present
        assert 'PEEMVersion = 2.1.1' in content
        assert 'ImageWidth = 512' in content
        assert 'ImageHeight = 512' in content
        assert 'ExposureTime = 1000.5' in content
        
        print("Test passed: File content is correct.")
        
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
