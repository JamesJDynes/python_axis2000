# ax_gen_stack.py
# Converted from ax_gen_stack.pro

# This script is a wrapper for ax_angle_stack.

try:
    # Import the function this script is wrapping
    from ax_angle_stack import ax_angle_stack
except ImportError:
    # Define a dummy function if the import fails, to avoid crashing
    def ax_angle_stack(**kwargs):
        print("Error: 'ax_angle_stack' function not found.")
        print("Please ensure 'ax_angle_stack.py' is in the same directory.")
        return None

def ax_gen_stack(group=None, channel=None, map_mode=False, image_num=None):
    """
    This function is a wrapper for ax_angle_stack.
    It processes a set of folders containing multi-image stacks to generate an angle stack.
    
    Args:
        group: ID of the calling program.
        channel: Number of the data channel.
        map_mode: If True, use 2 different images to generate a map.
        image_num: Number of the image to use.
        
    Returns:
        The result from ax_angle_stack (typically the filename of the created stack).
    """
    
    print("ax_gen_stack is a wrapper. Calling ax_angle_stack...")
    
    # Pass all arguments directly to ax_angle_stack
    return ax_angle_stack(
        group=group,
        map_mode=map_mode,
        channel=channel,
        image_num=image_num
    )

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    
    # This test will run the wrapped function, which is interactive.
    print("--- Testing ax_gen_stack wrapper ---")
    
    # We need a root window for the dialogs inside ax_angle_stack
    root = tk.Tk()
    root.withdraw()
    
    # Mock the functions that ax_angle_stack calls for a test run
    try:
        import ax_angle_stack as aas
        aas.pickfile2 = lambda **kwargs: "test.lst"
        aas.read_sdf = lambda *args, **kwargs: {'t': '2d', 'x': range(10), 'y': range(10), 'd': [[0]*10]*10}
        aas.stack_wb = lambda *args, **kwargs: print("stack_wb called with:", args)
        
        # Create dummy list file
        with open("test.lst", "w") as f:
            f.write("/dummy/path\n")
            f.write("folder1, 10.0\n")
            
        # Mock the get_num dialog
        aas.get_num = lambda **kwargs: 1
        
        result = ax_gen_stack(group=root)
        
        if result:
            print(f"ax_gen_stack test completed. Result: {result}")
        else:
            print("ax_gen_stack test failed or was cancelled.")
            
    except ImportError:
        # If ax_angle_stack is not available, the dummy function will be called.
        ax_gen_stack()
    finally:
        # Cleanup
        import os
        if os.path.exists("test.lst"):
            os.remove("test.lst")
        if os.path.exists("angle_stack.ncb"):
            os.remove("angle_stack.ncb")
        root.destroy()
