# ax_rgb_widget.py
# Converted from ax_rgb_widget.pro

# This script is a simple wrapper for ax_rgb,
# which launches the RGB composite widget.

try:
    # Import the function this script is wrapping
    from ax_rgb import ax_rgb
except ImportError:
    # Define a dummy function if the import fails
    def ax_rgb(group_leader=None):
        print("Error: 'ax_rgb' function not found.")
        print("Please ensure 'ax_rgb.py' is in the same directory.")

def ax_rgb_widget(group_leader=None):
    """
    This procedure is a wrapper that launches the RGB composite widget.
    """
    print("ax_rgb_widget is a wrapper. Calling ax_rgb()...")
    
    # Call the main function, passing along the group_leader
    ax_rgb(group_leader=group_leader)

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    
    print("--- Testing ax_rgb_widget wrapper ---")
    
    # This will launch the GUI from the ax_rgb module.
    # We need to create dummy data for ax_rgb to use.
    try:
        import ax_rgb as rgb_module
        # Ensure the dummy state exists
        if not hasattr(rgb_module, 'AXIS_STATE'):
             # If ax_rgb doesn't import it, we can't set it.
             # This is a limitation of this test structure.
             pass
        else:
            rgb_module.AXIS_STATE['Data'] = [None] * 10
            rgb_module.AXIS_STATE['Data'][1] = {'t': '2d', 'd': [[1,2],[3,4]]}
            rgb_module.AXIS_STATE['Data'][2] = {'t': '2d', 'd': [[1,2],[3,4]]}
            rgb_module.AXIS_STATE['Data'][3] = {'t': '2d', 'd': [[1,2],[3,4]]}
        
        ax_rgb_widget()

    except (ImportError, AttributeError) as e:
        print(f"Could not run test due to missing dependencies: {e}")
        # If ax_rgb is not available, the dummy function will be called.
        ax_rgb_widget()
        
    print("\nTest complete.")
