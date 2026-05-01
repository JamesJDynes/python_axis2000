import tkinter as tk
from tkinter import simpledialog

def get_text(prompt=' ', val='', group=None, title='get_text'):
    """
    Displays a pop-up widget that allows the user to input one string of text.
    
    This is a Python conversion of the IDL function GET_TEXT.
    It uses tkinter's simpledialog for a clean implementation.
    
    Args:
        prompt (str): The prompt to display to the user.
        val (str): The default value of the text string.
        group (tk.Widget, optional): The parent widget for the dialog.
        title (str): The title for the dialog window.
        
    Returns:
        str: The string entered by the user. If the user cancels, it returns
             the initial value `val`.
    """
    
    # The simpledialog.askstring function handles most of the required logic.
    result = simpledialog.askstring(
        title,
        prompt,
        parent=group,
        initialvalue=val
    )
    
    # The dialog returns None if the user cancels.
    # The IDL function seems to return the original value in this case.
    if result is None:
        return val
    else:
        # The IDL code has `strtrim(txt(0), 2)` which removes leading/trailing whitespace.
        return result.strip()

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing get_text ---")
    
    root = tk.Tk()
    root.title("Main Window")
    root.geometry("300x200")
    
    def run_test():
        print("Opening get_text dialog...")
        
        # Test with a default value
        current_value = "Default Label"
        new_value = get_text(
            prompt='Enter a new label:',
            val=current_value,
            title='Test Dialog',
            group=root
        )
        
        print(f"Dialog returned: '{new_value}'")
        
        if new_value is not None:
            lbl_result.config(text=f"Result: '{new_value}'")
        else:
            lbl_result.config(text="Result: Cancelled")
            
    btn = tk.Button(root, text="Get Text", command=run_test)
    btn.pack(pady=20)
    
    lbl_result = tk.Label(root, text="Result: None")
    lbl_result.pack()
    
    root.mainloop()
