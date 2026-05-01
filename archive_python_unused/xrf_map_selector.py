import tkinter as tk
from tkinter import messagebox

def xrf_map_selector(map_list, group_leader=None):
    """
    GUI to allow a user to assign XRF maps from a list to the 9 aXis2000 buffers.

    Args:
        map_list (list): A list of strings, where each string is the name of an XRF map.
        group_leader: The parent widget (for modal behavior).

    Returns:
        list: A list of 9 integers, where each integer is the index of the map
              selected for the corresponding buffer. Returns None if cancelled.
    """
    if not map_list:
        messagebox.showerror("Error", "Input map list is empty.")
        return None

    # --- GUI Setup ---
    # Use Toplevel for modal behavior if a parent is provided
    if group_leader:
        root = tk.Toplevel(group_leader)
        root.transient(group_leader)
        root.grab_set()
    else:
        root = tk.Tk()
        
    root.title("XRF Map Selector")

    main_frame = tk.Frame(root, padx=10, pady=10)
    main_frame.pack(fill=tk.BOTH, expand=True)

    # --- Create Dropdown Menus ---
    tk.Label(main_frame, text="Buffer    Map").grid(row=0, column=0, columnspan=2, sticky='w', pady=5)

    # Add a blank entry to the list to represent 'no selection'
    display_list = [' '] + map_list
    
    # Store the Tkinter variables for the dropdowns
    selected_vars = []

    for i in range(9):
        tk.Label(main_frame, text=f"{i+1}").grid(row=i+1, column=0, padx=5)
        
        var = tk.StringVar(root)
        var.set(display_list[0]) # Default to blank
        
        dropdown = tk.OptionMenu(main_frame, var, *display_list)
        dropdown.grid(row=i+1, column=1, sticky='ew', pady=2)
        
        selected_vars.append(var)

    # --- Result variable ---
    result = None

    # --- Button Functions ---
    def on_ok():
        nonlocal result
        selections = []
        for var in selected_vars:
            try:
                # Find the index in the original list
                # Subtract 1 because we added a blank at the beginning
                idx = display_list.index(var.get()) - 1
                if idx < 0: idx = 0 # Default to 0 if blank is selected
                selections.append(idx)
            except ValueError:
                selections.append(0) # Default to 0 if something goes wrong
        
        result = selections
        root.destroy()

    def on_cancel():
        nonlocal result
        result = None
        root.destroy()

    # --- Buttons ---
    button_frame = tk.Frame(main_frame)
    button_frame.grid(row=10, column=0, columnspan=2, pady=10)
    
    tk.Button(button_frame, text="OK", command=on_ok, width=10).pack(side=tk.LEFT, padx=10)
    tk.Button(button_frame, text="Cancel", command=on_cancel, width=10).pack(side=tk.LEFT, padx=10)

    # Make the window modal
    root.wait_window()
    
    return result

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing xrf_map_selector ---")

    # Create a dummy list of map names
    dummy_map_list = [
        "Fe-K_map",
        "Ni-K_map",
        "Cu-K_map",
        "Zn-K_map",
        "Ca-K_map"
    ]
    
    # Launch the GUI
    print("Launching GUI... Select maps for each buffer and click OK.")
    
    # Create a dummy root window to act as the parent
    test_root = tk.Tk()
    test_root.withdraw() # Hide the dummy root

    selected_indices = xrf_map_selector(dummy_map_list, group_leader=test_root)
    
    print("\n--- Results ---")
    if selected_indices:
        print("Selected map indices for buffers 1-9:")
        print(selected_indices)
        assert len(selected_indices) == 9
    else:
        print("Dialog was cancelled.")

    print("\nTest complete.")
    test_root.destroy()
