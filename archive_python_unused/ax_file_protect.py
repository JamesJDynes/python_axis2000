import os
import tkinter as tk
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
AXIS_STATE = {
    'Axis_ID': None
}

# Placeholder for ax_name function
def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.lstrip('.')]

def file_overwrite(group=None, val=1):
    """
    Placeholder for file_overwrite widget.
    Returns:
        0: No (Change name)
        1: Yes (Overwrite this file)
        2: Yes to All (Overwrite all files)
    """
    # In a real app, this would be a custom dialog with "Yes", "No", "Yes to All"
    # For simplicity, we'll use standard messagebox which usually just has Yes/No
    # To support "Yes to All", we'd need a custom dialog.
    
    # Simulating a custom dialog result
    # Let's assume we just ask Yes/No for overwrite
    if messagebox.askyesno("File Exists", "File exists. Overwrite?", parent=group):
        return 1
    else:
        return 0

def ax_file_protect(file_path, overwrite=0):
    """
    Checks for existence of the indicated file.
    If the file exists, it uses a dialog box to allow user to confirm or change the file name.
    
    Args:
        file_path (str): Name of file (including path) to check.
        overwrite (int): Parameter to indicate permission status on overwriting.
                         0 - DO NOT overwrite (ask user)
                         1 - OK to overwrite (skip check)
                         
    Returns:
        str: The user-requested filename (which may be different from input).
    """
    
    # Check if file exists
    if os.path.exists(file_path):
        tn = ax_name(file_path)
        nfilter = f"*.{tn[2]}" if tn[2] else "*.*"
        
        # If overwrite is not explicitly allowed (1)
        if overwrite != 1:
            # Ask user
            # In IDL: t = file_overwrite(...)
            # If t=0 (No), pick new file. If t=1 (Yes), proceed. If t=2 (Yes All), set overwrite=1.
            
            # We need a root window for dialogs if one doesn't exist
            root = AXIS_STATE.get('Axis_ID')
            if not root:
                root = tk.Tk()
                root.withdraw()
            
            # Custom logic to match IDL's file_overwrite behavior
            # Since we don't have the exact implementation of file_overwrite, 
            # we'll implement the logic described:
            
            # "If the file exists it uses a dialog box to allow user to confirm or to change the file name"
            
            # Let's use a standard askyesno for "Overwrite?"
            # If No, open save dialog.
            
            should_overwrite = messagebox.askyesno(
                "File Exists", 
                f"File '{os.path.basename(file_path)}' exists.\nOverwrite?",
                parent=root
            )
            
            if not should_overwrite:
                # User chose NOT to overwrite, so ask for a new name
                new_file = filedialog.asksaveasfilename(
                    initialfile=os.path.basename(file_path),
                    initialdir=os.path.dirname(file_path),
                    defaultextension=f".{tn[2]}",
                    filetypes=[(f"{tn[2]} files", f"*.{tn[2]}"), ("All files", "*.*")],
                    title='FILE EXISTS! Confirm or change name',
                    parent=root
                )
                if new_file:
                    file_path = new_file
                else:
                    # User cancelled the file picker. 
                    # The original IDL function returns the input file if cancelled? 
                    # Or maybe it should return None/Empty string?
                    # The IDL code: file = dialog_pickfile(...) -> if cancel, file is empty string usually.
                    # But the function returns 'file'.
                    # Let's return empty string to indicate cancellation if that's the standard.
                    # However, the IDL code modifies the 'file' variable which is passed by reference.
                    # In Python, we return the new value.
                    return "" 
            
            # If should_overwrite is True, we keep file_path as is.
            
    return file_path

if __name__ == "__main__":
    # Test harness
    print("--- Testing ax_file_protect ---")
    
    # Create a dummy file
    dummy_file = "test_protect.txt"
    with open(dummy_file, "w") as f:
        f.write("test content")
        
    print(f"Created dummy file: {dummy_file}")
    
    # Test 1: File exists, overwrite=0 (should ask)
    print("\nTest 1: File exists, overwrite=0 (Expect dialog)")
    result = ax_file_protect(dummy_file, overwrite=0)
    print(f"Result 1: {result}")
    
    # Test 2: File exists, overwrite=1 (should NOT ask)
    print("\nTest 2: File exists, overwrite=1 (Expect NO dialog)")
    result = ax_file_protect(dummy_file, overwrite=1)
    print(f"Result 2: {result}")
    
    # Test 3: File does not exist
    print("\nTest 3: File does not exist (Expect NO dialog)")
    result = ax_file_protect("non_existent_file.txt", overwrite=0)
    print(f"Result 3: {result}")
    
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
