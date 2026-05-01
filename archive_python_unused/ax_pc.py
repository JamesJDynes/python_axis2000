# ax_pc.py
# Converted from ax_pc.pro

# This script is a simple wrapper for ax_cgo, calling it with the 'axis' flag.

try:
    # Import the function this script is wrapping
    from ax_cgo import ax_cgo
except ImportError:
    # Define a dummy function if the import fails
    def ax_cgo(axis=False, **kwargs):
        print("Error: 'ax_cgo' function not found.")
        print("Please ensure 'ax_cgo.py' is in the same directory.")

def ax_pc():
    """
    This procedure is a wrapper for ax_cgo, which generates component maps
    by using pixel-by-pixel conjugate gradient optimization curve fitting.
    
    This wrapper calls it in the context of the aXis2000 application.
    """
    
    print("ax_pc is a wrapper. Calling ax_cgo(axis=True)...")
    
    # Call the main function with the axis flag set to True
    ax_cgo(axis=True)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    
    # This test will run the wrapped function.
    print("--- Testing ax_pc wrapper ---")
    
    # The wrapped function ax_cgo is highly interactive.
    # We will call this wrapper, which in turn will start the
    # interactive process from ax_cgo.
    
    # We need a root window for the dialogs inside ax_cgo
    root = tk.Tk()
    root.withdraw()
    
    # Mock the functions that ax_cgo calls for a test run
    try:
        import ax_cgo as cgo_module
        
        # Mock the interactive parts to allow a non-blocking test
        cgo_module.pickfile2 = lambda **kwargs: "dummy_stack.ncb"
        cgo_module.get_num = lambda **kwargs: 2
        cgo_module.get_text = lambda **kwargs: "Comp"
        cgo_module.messagebox.askyesno = lambda *args, **kwargs: False
        cgo_module.filedialog.asksaveasfilename = lambda **kwargs: "dummy_params.par"
        
        # Mock the processing parts
        cgo_module.stack_rb = lambda *args, **kwargs: (None, None) # Prevent full execution
        
        print("Calling ax_pc(), which will run a mocked version of ax_cgo.")
        ax_pc()
        
    except (ImportError, AttributeError) as e:
        print(f"Could not run test due to missing dependencies: {e}")
        # If ax_cgo is not available, the dummy function will be called.
        ax_pc()
    finally:
        root.destroy()
        
    print("\nTest complete.")
