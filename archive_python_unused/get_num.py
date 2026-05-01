import tkinter as tk
from tkinter import simpledialog

def get_num(prompt='input a number', val=None, title='get_num', group=None):
    """
    Displays a dialog that allows the user to input a numerical value.
    
    This is a Python conversion of the IDL function GET_NUM.
    It uses tkinter's simpledialog for a clean implementation.
    
    Args:
        prompt (str): The prompt to display to the user.
        val (float, optional): The current (default) value to display.
        title (str): The title for the dialog window.
        group (tk.Widget, optional): The parent widget for the dialog.
                                     This makes the dialog modal to the parent.
                                     
    Returns:
        float: The numerical value entered by the user. If the user cancels,
               it returns the initial value `val` if provided, otherwise None.
    """
    
    # The simpledialog.askfloat function handles most of the required logic.
    # It's modal by default when a parent is specified.
    
    result = simpledialog.askfloat(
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
        return result

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing get_num ---")
    
    root = tk.Tk()
    root.title("Main Window")
    root.geometry("300x200")
    
    def run_test():
        print("Opening get_num dialog...")
        
        # Test with a default value
        current_value = 123.45
        new_value = get_num(
            prompt='Enter a new value:',
            val=current_value,
            title='Test Dialog',
            group=root
        )
        
        print(f"Dialog returned: {new_value}")
        
        if new_value is not None:
            lbl_result.config(text=f"Result: {new_value}")
        else:
            lbl_result.config(text="Result: Cancelled")
            
    btn = tk.Button(root, text="Get Number", command=run_test)
    btn.pack(pady=20)
    
    lbl_result = tk.Label(root, text="Result: None")
    lbl_result.pack()
    
    root.mainloop()
