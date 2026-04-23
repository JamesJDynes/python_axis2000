import tkinter as tk
from tkinter import messagebox

def print_(message, title="Message"):
    """
    Displays a message in a simple dialog box.

    This is a Python conversion of the IDL procedure PRINT, which appears
    to be a wrapper for DIALOG_MESSAGE.

    Args:
        message (str): The message to display.
        title (str): The title of the dialog box.
    """
    # Ensure a root window exists for the dialog, but keep it hidden.
    root = tk.Tk()
    root.withdraw()

    # Display the info message box.
    messagebox.showinfo(title, message)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing print_ (dialog message) ---")

    # This is an interactive test. It will pop up dialog boxes.

    print("\n1. Displaying a simple message...")
    try:
        print_("This is a test message.")
        print("  Dialog 1 shown.")
    except tk.TclError:
        print("  Skipping test in non-GUI environment.")


    print("\n2. Displaying a message with a custom title...")
    try:
        print_("This message has a custom title.", title="Custom Title")
        print("  Dialog 2 shown.")
    except tk.TclError:
        print("  Skipping test in non-GUI environment.")


    print("\nTest complete.")
