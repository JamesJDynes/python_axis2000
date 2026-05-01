# ax_img_line.py
# Converted from ax_img_line.pro

# This script is a simple wrapper for ax_img_avg, calling it with the 'nozeros' flag.

try:
    # Import the function this script is wrapping
    from ax_img_avg import ax_img_avg
except ImportError:
    # Define a dummy function if the import fails
    def ax_img_avg(nozeros=False, whole=False):
        print("Error: 'ax_img_avg' function not found.")
        print("Please ensure 'ax_img_avg.py' is in the same directory.")

def ax_img_line():
    """
    Computes the mean and standard deviation of all non-zero pixels
    in a user-selected region.
    
    This is a wrapper for ax_img_avg(nozeros=True).
    """
    
    print("ax_img_line is a wrapper. Calling ax_img_avg(nozeros=True)...")
    
    # Call the main function with the nozeros flag set to True
    ax_img_avg(nozeros=True)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    
    # This test will run the wrapped function, which is interactive.
    print("--- Testing ax_img_line wrapper ---")
    
    # We need a root window for the dialogs inside ax_img_avg
    root = tk.Tk()
    root.withdraw()
    
    # Mock the functions that ax_img_avg calls for a test run
    try:
        import ax_img_avg as aia
        
        # Mock the state and helpers needed by ax_img_avg
        aia.AXIS_STATE['CurBuf'] = 0
        aia.AXIS_STATE['Data'] = [
            {
                't': '2d',
                'x': range(10),
                'y': range(10),
                'd': [[i+j for i in range(10)] for j in range(10)]
            }
        ]
        
        # Mock the interactive parts
        aia.cw_defroi = lambda *args, **kwargs: [1, 2, 11, 12] # Simulate selecting a few pixels
        aia.get_num = lambda **kwargs: 50.0 # Simulate user entering a value
        
        ax_img_line()
        
    except (ImportError, AttributeError) as e:
        print(f"Could not run test due to missing dependencies: {e}")
        # If ax_img_avg is not available, the dummy function will be called.
        ax_img_line()
    finally:
        root.destroy()
        
    print("\nTest complete.")
