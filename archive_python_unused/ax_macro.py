import tkinter as tk
from tkinter import filedialog

def ax_macro():
    """
    Allows the user to select and execute a Python script as a macro.
    
    This is a Python conversion of the IDL procedure AX_MACRO, which
    executed an IDL procedure file.
    """
    
    # Open a file dialog to select a Python script
    macro_file = filedialog.askopenfilename(
        title="Select macro to run",
        filetypes=[("Python files", "*.py"), ("All files", "*.*")]
    )
    
    if not macro_file:
        print("Macro selection cancelled.")
        return

    print(f"Executing macro: {macro_file}")
    
    try:
        # Read the content of the selected Python file
        with open(macro_file, 'r') as f:
            macro_code = f.read()
            
        # Execute the code
        # Using exec() is powerful but can be risky if the source of the macro
        # is not trusted. This matches the behavior of the IDL code which
        # would execute any .pro file.
        # We can provide a global and local scope if needed.
        # For aXis2000, the macro might need access to the global state.
        
        # from axis_com import AXIS_STATE
        # script_globals = {'AXIS_STATE': AXIS_STATE}
        
        exec(macro_code, globals(), locals())
        
        print(f"Macro '{macro_file}' finished.")
        
    except Exception as e:
        print(f"An error occurred while executing the macro: {e}")

if __name__ == "__main__":
    # Test harness
    root = tk.Tk()
    root.withdraw() # Hide the main window
    
    # Create a dummy macro file for testing
    dummy_macro_filename = "test_macro.py"
    dummy_macro_code = """
print("--- Hello from the test macro! ---")
a = 5
b = 10
print(f"The sum of a and b is: {a + b}")
print("--- Test macro finished. ---")
"""
    with open(dummy_macro_filename, "w") as f:
        f.write(dummy_macro_code)
        
    print("--- Testing ax_macro ---")
    print("A file dialog will open. Please select 'test_macro.py'.")
    
    # To make the test non-interactive, we can mock the file dialog
    # For now, we'll keep it interactive to show the full functionality.
    
    ax_macro()
    
    # Cleanup
    import os
    if os.path.exists(dummy_macro_filename):
        os.remove(dummy_macro_filename)
        
    print("\nTest complete.")
