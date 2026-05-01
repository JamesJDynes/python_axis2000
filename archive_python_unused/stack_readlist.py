import os
from tkinter import filedialog

# --- Placeholder functions for missing modules ---
def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_path(file):
    """
    Placeholder for get_path.
    In IDL, this likely prompts the user to find the file.
    Here we'll just return the directory of the input file or ask the user.
    """
    print(f"Path for '{file}' seems incorrect. Please locate the file.")
    new_file = filedialog.askopenfilename(title=f"Locate {os.path.basename(file)}")
    if new_file:
        return os.path.dirname(new_file) + os.sep
    return ""

def stack_buildlist(list_filename=None):
    """
    Placeholder for stack_buildlist.
    In IDL, this builds a list of files if one isn't provided.
    """
    print("Building file list (placeholder)...")
    # Simulate asking for files
    files = filedialog.askopenfilenames(title="Select files for stack")
    return list(files)

def stack_readlist(list_filename=None):
    """
    Reads a list of filenames from a stack list file (*.sl).
    Handles different formats (Zimba vs Jacobsen) and path corrections.

    Args:
        list_filename (str, optional): Path to the .sl file.

    Returns:
        list: A list of absolute file paths.
    """
    filename_list = []
    
    # Check if we have a valid list file
    have_a_list = False
    if list_filename and os.path.exists(list_filename):
        have_a_list = True

    if not have_a_list:
        # We don't have a list, so build it
        filename_list = stack_buildlist(list_filename)
        return filename_list

    # --------------- We have a list ----------------
    try:
        with open(list_filename, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
            
        if not lines:
            return []

        # Check format: Zimba (path on first line) vs Jacobsen (filenames only)
        first_line = lines[0]
        t = ax_name(first_line)
        
        # Heuristic: If the first line looks like a path (no extension or filename),
        # it's likely a Zimba-style path header.
        # ax_name returns [dir, name, ext]. If name or ext is empty, it might be a path.
        # However, ax_name on a directory "C:/Data/" might return dir="C:/Data", name="", ext="".
        
        is_zimba_format = False
        if not t[1] or not t[2]: # Empty filename or extension
             is_zimba_format = True
        
        if is_zimba_format:
            sl_path = first_line
            # Ensure path ends with separator
            if not sl_path.endswith(os.sep):
                sl_path += os.sep
                
            # Check if the path is valid by checking the first file
            if len(lines) > 1:
                first_file = lines[1]
                full_path = os.path.join(sl_path, first_file)
                
                if not os.path.exists(full_path):
                    print(f"Path in {list_filename} is incorrect. Finding correct file locations...")
                    # Try to find the correct path using the first file
                    # We pass the full path we tried so the user knows what we're looking for
                    new_path = get_path(full_path)
                    if new_path:
                        sl_path = new_path
                    else:
                        print("Could not locate files. Aborting.")
                        return []
            
            # Construct the list
            for filename in lines[1:]:
                if filename:
                    filename_list.append(os.path.join(sl_path, filename))
                    
        else:
            # Jacobsen format: Just a list of filenames (possibly with paths)
            # Or the first line was actually a file.
            # In the IDL code, if it wasn't Zimba, it closed and reopened the file.
            # Here we just iterate through all lines.
            for filename in lines:
                if filename:
                    filename_list.append(filename)

    except Exception as e:
        print(f"Error reading stack list file: {e}")
        return []

    return filename_list

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing stack_readlist ---")
    
    root = tk.Tk()
    root.withdraw()

    # 1. Test Zimba format (Path on first line)
    print("\n1. Testing Zimba format...")
    zimba_file = "test_zimba.sl"
    with open(zimba_file, "w") as f:
        f.write(os.getcwd() + "\n") # Current directory
        f.write("image1.tif\n")
        f.write("image2.tif\n")
    
    # Create dummy images so they are found
    open("image1.tif", "w").close()
    open("image2.tif", "w").close()
    
    files = stack_readlist(zimba_file)
    print(f"  Found {len(files)} files.")
    assert len(files) == 2
    assert files[0] == os.path.join(os.getcwd(), "image1.tif")
    print("  Zimba format test passed.")

    # 2. Test Jacobsen format (List of files)
    print("\n2. Testing Jacobsen format...")
    jacobsen_file = "test_jacobsen.sl"
    with open(jacobsen_file, "w") as f:
        f.write("image3.tif\n")
        f.write("image4.tif\n")
        
    files = stack_readlist(jacobsen_file)
    print(f"  Found {len(files)} files.")
    assert len(files) == 2
    assert files[0] == "image3.tif"
    print("  Jacobsen format test passed.")

    # Cleanup
    for f in [zimba_file, jacobsen_file, "image1.tif", "image2.tif"]:
        if os.path.exists(f): os.remove(f)

    print("\nTest complete.")
