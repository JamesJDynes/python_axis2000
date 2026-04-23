import tkinter as tk
from tkinter import colorchooser

def ax_pickcolor(title="Select Color"):
    """
    Opens a color selection dialog and returns the chosen color.
    
    This is a Python conversion of the IDL function AX_PICKCOLOR.
    
    Args:
        title (str, optional): The title for the color chooser dialog window.
        
    Returns:
        tuple: A tuple containing the (R, G, B) values of the selected color,
               each ranging from 0 to 255. Returns None if the dialog is
               cancelled.
    """
    
    # askcolor returns a tuple: ((r, g, b), '#rrggbb')
    # The first element is a tuple of RGB values (0-255).
    # The second is the hex color string.
    color_info = colorchooser.askcolor(title=title)
    
    if color_info and color_info[0] is not None:
        # Return just the RGB tuple
        rgb_tuple = tuple(int(c) for c in color_info[0])
        return rgb_tuple
    else:
        # User cancelled the dialog
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    # To run this test, a Tkinter root window is needed for the dialog.
    root = tk.Tk()
    root.withdraw() # Hide the main window
    
    print("--- Testing ax_pickcolor ---")
    print("A color chooser dialog will now open.")
    
    # Call the function
    selected_color = ax_pickcolor()
    
    if selected_color:
        print(f"\nYou selected color (R, G, B): {selected_color}")
        assert isinstance(selected_color, tuple) and len(selected_color) == 3
    else:
        print("\nColor selection was cancelled.")
        
    print("\nTest complete.")
    
    # The script will exit after the dialog is closed.
    # No need for root.mainloop() if we just want the dialog result.
