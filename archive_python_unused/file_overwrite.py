import tkinter as tk
from tkinter import simpledialog, messagebox

def file_overwrite(group=None, val=1, prompt=None):
    """
    Warns the user about file overwriting and gets their choice.
    
    This function creates a dialog to ask the user whether to change the name,
    overwrite the file, or overwrite all subsequent files.
    
    Args:
        group (tk.Widget, optional): The parent widget for the dialog.
        val (int): The default value (not directly used in this implementation).
        prompt (str, optional): A custom prompt message.
        
    Returns:
        int: 0 to change name, 1 to overwrite, 2 to overwrite all.
             Returns 0 if the dialog is cancelled.
    """
    
    # --- Create a custom dialog window ---
    # Using a simple messagebox with custom buttons is cleaner than a full Toplevel
    # for this specific choice.
    
    if prompt is None:
        prompt = "File exists. What would you like to do?"
        
    # We can't directly create a dialog with three custom return values easily
    # with standard messagebox. A custom Toplevel is better.
    
    # Create a Toplevel window for the dialog
    if group:
        top = tk.Toplevel(group)
    else:
        try:
            top = tk.Toplevel()
        except RuntimeError:
            root = tk.Tk()
            root.withdraw()
            top = tk.Toplevel(root)

    top.title("File Exists!")
    top.transient(group)
    top.grab_set()
    
    result = [0] # Default to "change name" if closed
    
    def set_result(value):
        result[0] = value
        top.destroy()
        
    # Layout
    lbl = tk.Label(top, text=prompt, wraplength=250)
    lbl.pack(padx=20, pady=10)
    
    btn_frame = tk.Frame(top)
    btn_frame.pack(pady=10)
    
    btn_change = tk.Button(btn_frame, text="Change Name", command=lambda: set_result(0))
    btn_change.pack(side=tk.LEFT, padx=5)
    
    btn_overwrite = tk.Button(btn_frame, text="Overwrite", command=lambda: set_result(1))
    btn_overwrite.pack(side=tk.LEFT, padx=5)
    
    btn_all = tk.Button(btn_frame, text="Overwrite All", command=lambda: set_result(2))
    btn_all.pack(side=tk.LEFT, padx=5)
    
    # Center the dialog
    top.update_idletasks()
    if group:
        x = group.winfo_rootx() + (group.winfo_width() // 2) - (top.winfo_width() // 2)
        y = group.winfo_rooty() + (group.winfo_height() // 2) - (top.winfo_height() // 2)
        top.geometry(f"+{x}+{y}")
        
    top.wait_window()
    
    return result[0]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing file_overwrite ---")
    
    root = tk.Tk()
    root.title("Main Window")
    root.geometry("300x200")
    
    def run_test():
        print("Opening file overwrite dialog...")
        choice = file_overwrite(group=root)
        
        result_text = "Unknown"
        if choice == 0:
            result_text = "Change Name"
        elif choice == 1:
            result_text = "Overwrite"
        elif choice == 2:
            result_text = "Overwrite All"
            
        print(f"User chose: {result_text} ({choice})")
        lbl_result.config(text=f"Result: {result_text}")
        
    btn = tk.Button(root, text="Simulate Overwrite", command=run_test)
    btn.pack(pady=20)
    
    lbl_result = tk.Label(root, text="Result: None")
    lbl_result.pack()
    
    root.mainloop()
