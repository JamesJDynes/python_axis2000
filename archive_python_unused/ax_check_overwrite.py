import os
import tkinter as tk
from tkinter import filedialog, messagebox

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def pickfile2(**kwargs):
    return filedialog.asksaveasfilename(**kwargs)

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname, filename_no_ext, ext.lstrip('.')]

def file_overwrite(group=None, val=1):
    """
    Placeholder for file_overwrite widget.
    Returns:
        0: No (Change name)
        1: Yes (Overwrite this file)
        2: Yes to All (Overwrite all files)
    """
    # Using a standard messagebox for this simulation
    if messagebox.askyesno("File Exists", "File exists. Overwrite?", parent=group):
        return 1
    else:
        return 0

def ax_check_overwrite(testname, ext=None):
    """
    Checks if a file exists. If it does, asks the user to overwrite or change the name.
    
    Args:
        testname (str): The filename (including path) to check.
        ext (str, optional): The file extension to enforce.
        
    Returns:
        str: The user-approved filename, which may be different from the input.
             Returns an empty string if the user cancels.
    """
    
    file_path = testname
    
    # Check if path is included; if not, prompt user
    t = ax_name(file_path)
    if not t[0]: # No directory part
        file_path = pickfile2(title='Navigate to folder and select or type filename')
        if not file_path:
            return "" # User cancelled

    # Check if the file exists
    if not os.path.exists(file_path):
        return file_path

    # File exists, so we need to ask the user
    
    # Determine extension
    t = ax_name(file_path)
    if ext:
        exten = ext
    else:
        exten = t[2]

    # Get parent window for modal dialog
    root = AXIS_STATE.get('Axis_ID')
    if not root:
        root = tk.Tk()
        root.withdraw()
        
    # Ask user what to do
    # The original code calls a custom 'file_overwrite' widget.
    # We'll simulate its logic with a standard messagebox.
    
    # t=0 -> No, t=1 -> Yes, t=2 -> Yes to All
    # Let's assume a simple Yes/No for now.
    user_choice = file_overwrite(group=root, val=1)
    
    if user_choice == 0: # User chose "No" (don't overwrite)
        new_file = pickfile2(
            defaultextension=f".{exten}",
            initialfile=os.path.basename(file_path),
            initialdir=os.path.dirname(file_path),
            title='Alternate filename',
            filetypes=[(f"{exten} files", f"*.{exten}"), ("All files", "*.*")]
        )
        if not new_file:
            return "" # User cancelled the second dialog
        file_path = new_file
    
    # If user_choice is 1 (Yes), we just keep the original file_path.
    
    # Enforce extension
    t = ax_name(file_path)
    final_file = os.path.join(t[0], f"{t[1]}.{exten}")
    
    return final_file

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw()
    
    # Create a dummy file
    dummy_file = "test_overwrite.txt"
    with open(dummy_file, "w") as f:
        f.write("test")
        
    print(f"--- Testing ax_check_overwrite with existing file: {dummy_file} ---")
    # This will pop up a dialog asking to overwrite.
    # If you click "No", it will open a "Save As" dialog.
    # If you click "Yes", it will return the original name.
    
    result = ax_check_overwrite(dummy_file)
    
    print(f"Final filename: {result}")
    
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
    
    # If a new file was created by the dialog, clean it up too
    if result and os.path.exists(result) and result != dummy_file:
        os.remove(result)
