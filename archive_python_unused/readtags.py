import os
from tkinter import filedialog

def readtags(file=None, nof=False, **kwargs):
    """
    Reads a PEEM .tags file and returns the key-value pairs as a dictionary.

    This is a Python conversion of the IDL procedure readtags.

    Args:
        file (str, optional): The path to the .tags file. If not provided,
                              a dialog is opened.
        nof (bool): If True, the file dialog filter is set to '*.*'.

    Returns:
        dict: A dictionary containing the tags, or an empty dictionary on failure.
    """
    if not file:
        fltr = "*.tags"
        if nof:
            fltr = "*.*"
        file = filedialog.askopenfilename(
            title="Select PEEM Tags file",
            filetypes=[("Tags files", fltr), ("All files", "*.*")]
        )
    if not file:
        return {}

    tags = {}
    try:
        with open(file, 'r') as f:
            for line in f:
                line = line.strip()
                if '=' in line:
                    key, value = line.split('=', 1)
                    key = key.strip().lower()  # Normalize key
                    value = value.strip()
                    
                    # Attempt to convert value to a number
                    try:
                        if '.' in value:
                            tags[key] = float(value)
                        else:
                            tags[key] = int(value)
                    except ValueError:
                        # If conversion fails, keep it as a string
                        tags[key] = value
        return tags

    except Exception as e:
        print(f"Error reading tags file {file}: {e}")
        return {}

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing readtags ---")

    # Create a dummy .tags file
    dummy_file = "test.tags"
    with open(dummy_file, "w") as f:
        f.write("PEEMVersion = 2.1.1\n")
        f.write("  ImageWidth = 512\n")
        f.write("ImageHeight = 512  \n")
        f.write("ExposureTime = 1000.5\n")
        f.write("FileName = test_image.tif\n")

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.askopenfilename = lambda **kwargs: dummy_file

    # Run the function
    result = readtags()

    if result:
        print("\nSuccessfully read tags file.")
        print(f"  Resulting dictionary: {result}")

        # Verification
        assert isinstance(result, dict)
        assert result.get('peemversion') == '2.1.1' # Stays a string
        assert result.get('imagewidth') == 512
        assert result.get('exposuretime') == 1000.5
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
