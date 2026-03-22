import tkinter as tk

def buffer(group=None, prompt="Choose Buffer"):
    """
    Selects an AXIS buffer for use in various processing steps.
    
    This function creates a modal dialog with buttons for buffers 1-9, 0, and Cancel.
    
    Args:
        group (tk.Widget, optional): The parent widget for the dialog.
        prompt (str, optional): The prompt to display at the top of the dialog.
        
    Returns:
        int: The number of the selected buffer (0-9), or -1 if cancelled.
    """
    
    # Create a Toplevel window for the dialog
    if group:
        top = tk.Toplevel(group)
    else:
        # If no parent is provided, create a hidden root if needed
        # In a real app, there should always be a root.
        # Here we assume a root exists or create a temporary one.
        try:
            top = tk.Toplevel()
        except RuntimeError:
            root = tk.Tk()
            root.withdraw()
            top = tk.Toplevel(root)

    top.title("Select Buffer")
    top.transient(group) # Set to be on top of the parent window
    top.grab_set() # Make modal
    
    # Variable to store the result
    # We use a list to allow modification from inner function
    result = [-1] 
    
    def on_button_click(buf_num):
        result[0] = buf_num
        top.destroy()
        
    def on_cancel():
        result[0] = -1
        top.destroy()

    # Layout
    # Prompt Label
    lbl = tk.Label(top, text=prompt, font=("Arial", 10, "bold"))
    lbl.pack(pady=10)
    
    # Button Grid
    btn_frame = tk.Frame(top)
    btn_frame.pack(padx=10, pady=5)
    
    # Buttons 1-9
    for i in range(1, 10):
        btn = tk.Button(btn_frame, text=str(i), width=5, 
                        command=lambda b=i: on_button_click(b))
        row = (i - 1) // 3
        col = (i - 1) % 3
        btn.grid(row=row, column=col, padx=2, pady=2)
        
    # Button 0
    btn0 = tk.Button(btn_frame, text="0", width=5, 
                     command=lambda: on_button_click(0))
    btn0.grid(row=3, column=1, padx=2, pady=2)
    
    # Cancel Button
    cancel_btn = tk.Button(top, text="Cancel", command=on_cancel)
    cancel_btn.pack(pady=10)
    
    # Handle window close button (X)
    top.protocol("WM_DELETE_WINDOW", on_cancel)
    
    # Center the dialog relative to parent
    top.update_idletasks()
    if group:
        x = group.winfo_rootx() + (group.winfo_width() // 2) - (top.winfo_width() // 2)
        y = group.winfo_rooty() + (group.winfo_height() // 2) - (top.winfo_height() // 2)
        top.geometry(f"+{x}+{y}")
    
    # Wait for the window to be destroyed
    top.wait_window()
    
    return result[0]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing buffer ---")
    
    root = tk.Tk()
    root.title("Main Window")
    root.geometry("300x200")
    
    def run_test():
        print("Opening buffer selection dialog...")
        selected_buf = buffer(group=root, prompt="Select a buffer for testing")
        print(f"Selected Buffer: {selected_buf}")
        lbl_result.config(text=f"Result: {selected_buf}")
        
    btn = tk.Button(root, text="Select Buffer", command=run_test)
    btn.pack(pady=20)
    
    lbl_result = tk.Label(root, text="Result: None")
    lbl_result.pack()
    
    root.mainloop()
