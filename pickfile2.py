# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import os
from tkinter import filedialog
import tkinter as tk

# Placeholder for common blocks or global state
# In a real application, this would be imported from a shared module.
try:
    from axis_com import AXIS_STATE
except ImportError:
    AXIS_STATE = {
        'DefPath': os.getcwd(),
        'WritePath': os.getcwd()
    }

def pickfile2(read=False, write=False, filter='*.*', lpath=False,
              defpath=None, get_path=None, title=None, **kwargs):
    """
    A wrapper for tkinter.filedialog that mimics the IDL pickfile2 function.
    It adds the ability to set a default path and use a logical path.

    Args:
        read (bool): If True, opens a "file open" dialog.
        write (bool): If True, opens a "file save" dialog.
        filter (str): File filter string (e.g., '*.txt').
        lpath (bool): If True, use logical paths from AXIS_STATE.
        defpath (str): Explicitly set the default path.
        get_path (str): Another way to set the default path.
        title (str): The title of the dialog box.

    Returns:
        str: The selected filename, or an empty string if cancelled.
    """
    # Ensure a root window exists for the dialogs, but keep it hidden.
    root = tk.Tk()
    root.withdraw()

    # Determine the mode (read or write). Default to read.
    is_write = write
    is_read = not is_write

    # Determine the initial path based on priority
    path = ''
    if lpath:
        path = AXIS_STATE.get('WritePath', '') if is_write else AXIS_STATE.get('DefPath', '')
    if defpath:
        path = defpath
    if get_path:
        path = get_path

    # Prepare arguments for the dialog
    dialog_options = {
        'initialdir': path,
        'title': title
    }
    # Convert filter string to tkinter format
    if filter and filter != '*.*':
        dialog_options['filetypes'] = [(f"Filtered files ({filter})", filter), ("All files", "*.*")]

    # Add any extra kwargs
    dialog_options.update(kwargs)

    # Call the appropriate dialog
    file = ''
    if is_read:
        file = filedialog.askopenfilename(**dialog_options)
    else:  # is_write
        file = filedialog.asksaveasfilename(**dialog_options)

    # Update the global path state if a file was selected
    if file:
        tpath = os.path.dirname(file)
        if is_write:
            AXIS_STATE['WritePath'] = tpath
        else:
            AXIS_STATE['DefPath'] = tpath

    return file

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing pickfile2 ---")

    # This is an interactive test. To run it, uncomment the lines below.
    # For automated environments, we will mock the dialogs.

    # --- Mocking for automated test ---
    original_askopen = filedialog.askopenfilename
    original_asksave = filedialog.asksaveasfilename

    print("\n1. Testing READ dialog...")
    filedialog.askopenfilename = lambda **kwargs: "/fake/path/to/read_file.txt"
    selected_file = pickfile2(read=True, title="Select a file to read")
    print(f"  Selected file: {selected_file}")
    print(f"  Updated DefPath: {AXIS_STATE['DefPath']}")
    assert AXIS_STATE['DefPath'] == "/fake/path/to"

    print("\n2. Testing WRITE dialog...")
    filedialog.asksaveasfilename = lambda **kwargs: "/another/fake/path/write_file.dat"
    selected_file_write = pickfile2(write=True, title="Select a file to write")
    print(f"  Selected file: {selected_file_write}")
    print(f"  Updated WritePath: {AXIS_STATE['WritePath']}")
    assert AXIS_STATE['WritePath'] == "/another/fake/path"

    # Restore original functions
    filedialog.askopenfilename = original_askopen
    filedialog.asksaveasfilename = original_asksave

    print("\nAutomated tests complete.")

    # --- Interactive Test (optional) ---
    # print("\n--- Interactive Test ---")
    # print("Opening READ dialog...")
    # file1 = pickfile2(read=True, title="Interactive Read Test", filter="*.py")
    # print(f"You selected: {file1}")
    #
    # print("\nOpening WRITE dialog...")
    # file2 = pickfile2(write=True, title="Interactive Write Test", defpath=AXIS_STATE['DefPath'])
    # print(f"You chose to save as: {file2}")
