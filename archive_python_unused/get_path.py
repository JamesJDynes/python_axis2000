import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    """Splits a path into directory, filename (no ext), and extension."""
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    # Add separator to dirname to match IDL behavior
    if dirname:
        dirname += os.sep
    return [dirname, filename_no_ext, ext.lstrip('.')]

def get_path(file1, list_file=None):
    """
    Finds the correct path for a file, searching in multiple plausible locations.
    
    Args:
        file1 (str): The full or partial path to the first file in a sequence.
        list_file (str, optional): The path to the list file that contains file1.
        
    Returns:
        str: The valid path to the file (with trailing separator), or an empty
             string if the file cannot be found.
    """
    
    # Get default path from global state
    def_path = AXIS_STATE.get('DefPath', os.getcwd())
    
    # Extract parts of the input file path
    t = ax_name(file1)
    data_path = t[0]
    fname = f"{t[1]}.{t[2]}"
    
    # 1. Check if the file exists at the path provided
    if os.path.exists(file1):
        print(f"Path is: {data_path}")
        return data_path
        
    print(f"Cannot find file: {fname} in path: {data_path}")
    
    # 2. Check the default path
    print(f"....checking the default path: {def_path}")
    file2 = os.path.join(def_path, fname)
    if os.path.exists(file2):
        print(f"Path is: {def_path}")
        return def_path
        
    # 3. Check the path of the list file, if provided
    if list_file:
        list_path = os.path.dirname(list_file)
        if list_path: list_path += os.sep
        
        print(f"....checking the list file path: {list_path}")
        file3 = os.path.join(list_path, fname)
        if os.path.exists(file3):
            print(f"Path is: {list_path}")
            return list_path
            
    # 4. If all else fails, ask the user
    print("....find location of datafiles")
    # The dialog should ask the user to find the specific file `fname`
    file4 = filedialog.askopenfilename(
        title=f"Please find the file: {fname}",
        initialdir=def_path
    )
    
    if not file4:
        print("Path not found (user cancelled).")
        return ""
        
    # Check if the selected file is the one we were looking for
    if os.path.basename(file4).lower() != fname.lower():
        print("Selected file does not match the target file.")
        print("Path not found.")
        return ""
        
    # Return the directory of the user-selected file
    final_path = os.path.dirname(file4)
    if final_path: final_path += os.sep
    
    print(f"Path is: {final_path}")
    return final_path

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing get_path ---")
    
    # Setup a dummy file structure
    os.makedirs("test_data/default", exist_ok=True)
    os.makedirs("test_data/list_dir", exist_ok=True)
    os.makedirs("test_data/actual_dir", exist_ok=True)
    
    target_filename = "my_data.txt"
    with open(os.path.join("test_data/actual_dir", target_filename), "w") as f:
        f.write("data")
        
    with open(os.path.join("test_data/list_dir", "my_list.sl"), "w") as f:
        f.write("my_data.txt\n")
        
    # Set global default path
    AXIS_STATE['DefPath'] = os.path.abspath("test_data/default") + os.sep
    
    # --- Test 1: File not found, user selects correct file ---
    print("\n1. Testing user selection...")
    
    # Mock the file dialog to return the correct path
    correct_path = os.path.abspath(os.path.join("test_data/actual_dir", target_filename))
    filedialog.askopenfilename = lambda **kwargs: correct_path
    
    # Initial guess is wrong
    initial_file_guess = os.path.join("wrong_dir", target_filename)
    list_file_path = os.path.abspath(os.path.join("test_data/list_dir", "my_list.sl"))
    
    found_path = get_path(initial_file_guess, list_file=list_file_path)
    
    expected_path = os.path.abspath("test_data/actual_dir") + os.sep
    print(f"Found path: {found_path}")
    print(f"Expected path: {expected_path}")
    assert found_path.lower() == expected_path.lower()
    print("Test 1 passed.")
    
    # --- Test 2: File found in default path ---
    print("\n2. Testing find in default path...")
    
    # Move the file to the default path
    os.rename(correct_path, os.path.join(AXIS_STATE['DefPath'], target_filename))
    
    found_path_2 = get_path(initial_file_guess, list_file=list_file_path)
    
    print(f"Found path: {found_path_2}")
    print(f"Expected path: {AXIS_STATE['DefPath']}")
    assert found_path_2.lower() == AXIS_STATE['DefPath'].lower()
    print("Test 2 passed.")
    
    # Cleanup
    import shutil
    if os.path.exists("test_data"):
        shutil.rmtree("test_data")
        
    print("\nAll tests passed.")
