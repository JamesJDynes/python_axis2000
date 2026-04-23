import numpy as np
import matplotlib.pyplot as plt

# Import the function to be tested
try:
    from ax_fix_rollover import ax_fix_rollover
except ImportError:
    print("Error: Could not import 'ax_fix_rollover'. Make sure ax_fix_rollover.py is in the same directory.")
    # Define a dummy function to avoid crashing the script
    def ax_fix_rollover(one=False, **kwargs):
        print("ax_fix_rollover is not available.")
        return None

# Mock the global state that the function might interact with
AXIS_STATE = {
    'Data': [None] * 10,
    'CurBuf': 0
}

def ax_fix_rollover_test():
    """
    Tests the ax_fix_rollover function by creating a synthetic phase-wrapped image.
    
    This is a Python conversion of the IDL procedure ax_fix_rollover_test.pro.
    """
    
    print("--- Running Rollover Fix Test ---")
    
    # Create a synthetic image with a phase wrap
    nx, ny = 200, 200
    x = np.linspace(0, 8 * np.pi, nx)
    y = np.linspace(0, 8 * np.pi, ny)
    xx, yy = np.meshgrid(x, y)
    
    # True, unwrapped phase
    true_phase = xx + yy
    
    # Wrapped phase (values between -pi and +pi)
    wrapped_phase = (true_phase + np.pi) % (2 * np.pi) - np.pi
    
    # Create an AXIS-style data structure
    img_struct = {
        't': '2d',
        'x': np.arange(nx),
        'y': np.arange(ny),
        'd': wrapped_phase,
        'dl': 'Wrapped Phase Test Image'
    }
    
    # Put the structure into the mocked global state
    AXIS_STATE['Data'][0] = img_struct
    AXIS_STATE['CurBuf'] = 0
    
    # --- Call the function to be tested ---
    # We need to inject our mocked state into the imported module if it uses it directly.
    # This is a common challenge when converting from IDL common blocks.
    # Let's assume ax_fix_rollover.py imports AXIS_STATE from axis_com.
    # We can patch it for the test.
    
    try:
        import ax_fix_rollover as ax_fix_rollover_module
        ax_fix_rollover_module.AXIS_STATE = AXIS_STATE
    except (ImportError, AttributeError):
        print("Could not patch AXIS_STATE in ax_fix_rollover module.")
        # The test will likely fail if the function can't find its data.

    # Run the unwrapping function on the data in the current buffer
    unwrapped_struct = ax_fix_rollover(one=True, phase=True)
    
    if unwrapped_struct:
        print("Unwrapping function executed.")
        
        # --- Display the results for visual verification ---
        try:
            fig, axes = plt.subplots(1, 3, figsize=(15, 5))
            
            # Original Wrapped Image
            im1 = axes[0].imshow(wrapped_phase, cmap='gray')
            axes[0].set_title("Original Wrapped Phase")
            fig.colorbar(im1, ax=axes[0], orientation='horizontal')
            
            # Unwrapped Image
            im2 = axes[1].imshow(unwrapped_struct['d'], cmap='gray')
            axes[1].set_title("Unwrapped by ax_fix_rollover")
            fig.colorbar(im2, ax=axes[1], orientation='horizontal')
            
            # True Unwrapped Image
            im3 = axes[2].imshow(true_phase, cmap='gray')
            axes[2].set_title("Ground Truth Phase")
            fig.colorbar(im3, ax=axes[2], orientation='horizontal')
            
            plt.tight_layout()
            plt.show()
            
        except ImportError:
            print("\nMatplotlib not found. Cannot display images for verification.")
            print("Please install it using: pip install matplotlib")
            
    else:
        print("Unwrapping function failed to return a result.")

if __name__ == "__main__":
    ax_fix_rollover_test()
