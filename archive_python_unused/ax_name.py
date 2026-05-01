import os

def ax_name(filepath):
    """
    Parses a full file path into its three main components:
    1. The directory path (with a trailing separator).
    2. The filename without the extension.
    3. The extension (without the leading dot).
    
    This is a Python conversion of the IDL function AX_NAME.
    
    Args:
        filepath (str): The full path to the file.
        
    Returns:
        list: A list containing [directory_path, filename_base, extension].
    """
    
    if not isinstance(filepath, str):
        return ['', '', '']
        
    # os.path.split separates the directory from the filename
    directory, filename = os.path.split(filepath)
    
    # os.path.splitext separates the filename from the extension
    filename_base, extension = os.path.splitext(filename)
    
    # Add a trailing separator to the directory path if it's not empty
    if directory:
        directory += os.sep
        
    # Remove the leading dot from the extension
    extension = extension.lstrip('.')
    
    return [directory, filename_base, extension]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_name ---")
    
    # Test 1: Unix-style path
    path1 = "/home/user/documents/report.txt"
    dir1, base1, ext1 = ax_name(path1)
    print(f"\nInput: {path1}")
    print(f"  -> Dir: '{dir1}'")
    print(f"  -> Base: '{base1}'")
    print(f"  -> Ext: '{ext1}'")
    assert dir1 == "/home/user/documents/"
    assert base1 == "report"
    assert ext1 == "txt"
    
    # Test 2: Windows-style path
    path2 = "C:\\Users\\Test\\data.csv"
    dir2, base2, ext2 = ax_name(path2)
    print(f"\nInput: {path2}")
    print(f"  -> Dir: '{dir2}'")
    print(f"  -> Base: '{base2}'")
    print(f"  -> Ext: '{ext2}'")
    assert dir2 == "C:\\Users\\Test\\"
    assert base2 == "data"
    assert ext2 == "csv"
    
    # Test 3: Filename only
    path3 = "myfile.log"
    dir3, base3, ext3 = ax_name(path3)
    print(f"\nInput: {path3}")
    print(f"  -> Dir: '{dir3}'")
    print(f"  -> Base: '{base3}'")
    print(f"  -> Ext: '{ext3}'")
    assert dir3 == ""
    assert base3 == "myfile"
    assert ext3 == "log"
    
    # Test 4: File with no extension
    path4 = "/path/to/archive"
    dir4, base4, ext4 = ax_name(path4)
    print(f"\nInput: {path4}")
    print(f"  -> Dir: '{dir4}'")
    print(f"  -> Base: '{base4}'")
    print(f"  -> Ext: '{ext4}'")
    assert dir4 == "/path/to/"
    assert base4 == "archive"
    assert ext4 == ""
    
    # Test 5: File with multiple dots
    path5 = "archive.tar.gz"
    dir5, base5, ext5 = ax_name(path5)
    print(f"\nInput: {path5}")
    print(f"  -> Dir: '{dir5}'")
    print(f"  -> Base: '{base5}'")
    print(f"  -> Ext: '{ext5}'")
    assert dir5 == ""
    assert base5 == "archive.tar"
    assert ext5 == "gz"
    
    print("\nAll tests passed.")
