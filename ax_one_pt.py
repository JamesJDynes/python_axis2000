# ax_one_pt.py
# Converted from ax_one_pt.pro

# This script is a simple wrapper for ax_img_avg, calling it with the 'whole' flag.

try:
    # Import the function this script is wrapping
    from ax_img_avg import ax_img_avg
except ImportError:
    # Define a dummy function if the import fails
    def ax_img_avg(nozeros=False, whole=False):
        print("Error: 'ax_img_avg' function not found.")
        print("Please ensure 'ax_img_avg.py' is in the same directory.")

def ax_one_pt():
    """
    Computes the mean and standard deviation of all pixels in the current image.
    
    This is a wrapper for ax_img_avg(whole=True).
    """
    
    print("ax_one_pt is a wrapper. Calling ax_img_avg(whole=True)...")
    
    # Call the main function with the whole flag set to True
    ax_img_avg(whole=True)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    
    # This test will run the wrapped function.
    print("--- Testing ax_one_pt wrapper ---")
    
    # Mock the functions and state that ax_img_avg calls for a test run
    try:
        import ax_img_avg as aia
        
        # Mock the state needed by ax_img_avg
        aia.AXIS_STATE['CurBuf'] = 0
        aia.AXIS_STATE['Data'] = [
            {
                't': '2d',
                'x': range(10),
                'y': range(10),
                'd': [[float(i+j) for i in range(10)] for j in range(10)]
            }
        ]
        
        # Mock the logging function
        log_messages = []
        def mock_log(message):
            log_messages.append(message)
            print(f"LOG: {message}")
        
        aia.axis_log = mock_log
        
        ax_one_pt()
        
        # Check if the log contains expected output
        assert any("Whole image" in msg for msg in log_messages)
        assert any("Mean=" in msg for msg in log_messages)
        print("\nTest verification passed: Log messages were generated as expected.")
        
    except (ImportError, AttributeError) as e:
        print(f"Could not run test due to missing dependencies: {e}")
        # If ax_img_avg is not available, the dummy function will be called.
        ax_one_pt()
        
    print("\nTest complete.")
