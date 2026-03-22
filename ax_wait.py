import tkinter as tk

def ax_wait(off=False, widget=None):
    """
    Turns the cursor into an hourglass (wait) or back to normal.
    
    This is a Python conversion of the IDL function AX_WAIT.
    
    Args:
        off (bool): If True, turns the wait cursor off (returns to normal).
                    If False (default), turns the wait cursor on.
        widget (tk.Widget, optional): The widget to apply the cursor change to.
                                      If None, it attempts to apply it to the root window.
    """
    
    # Determine the target widget
    target = widget
    if target is None:
        # Try to find the default root window
        try:
            target = tk._default_root
        except AttributeError:
            pass
            
    if target is None:
        # If no root exists yet, we can't change the cursor
        return

    if off:
        # Turn off wait cursor (return to standard arrow)
        try:
            target.config(cursor="")
            target.update_idletasks() # Force update
        except tk.TclError:
            pass
    else:
        # Turn on wait cursor (hourglass/watch)
        try:
            target.config(cursor="watch")
            target.update_idletasks() # Force update
        except tk.TclError:
            pass

if __name__ == "__main__":
    # --- Test Harness ---
    import time
    
    print("--- Testing ax_wait ---")
    
    root = tk.Tk()
    root.title("Wait Cursor Test")
    root.geometry("300x200")
    
    lbl = tk.Label(root, text="Testing Cursor...", font=("Arial", 14))
    lbl.pack(expand=True)
    
    def run_test():
        print("Setting cursor to WAIT (watch)...")
        lbl.config(text="Cursor: WAIT")
        ax_wait(off=False, widget=root)
        
        # Pause to let user see it
        root.after(2000, finish_test)
        
    def finish_test():
        print("Setting cursor to NORMAL...")
        lbl.config(text="Cursor: NORMAL")
        ax_wait(off=True, widget=root)
        
        # Close after a moment
        root.after(1000, root.destroy)
        print("Test complete.")

    # Start the test shortly after launch
    root.after(1000, run_test)
    root.mainloop()
