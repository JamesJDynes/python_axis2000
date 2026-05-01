# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# In Python, especially with GUI toolkits like Tkinter, the concept of
# a "current graphics window" (like IDL's WSET) doesn't directly exist.
# Instead, you operate on specific widget objects (e.g., a Canvas).
#
# This conversion will simulate the original's purpose:
# 1.  Keep track of which plot is "active".
# 2.  Store and restore plot-specific scaling parameters.

def set_graf(name, set_param=False):
    """
    Switches the 'active' graphics context between the Draw Windows in aXis2000.
    
    In this Python adaptation, it manages which plot's scaling parameters
    are considered 'current'.
    
    :param name: The name of the draw window ('MainImg', 'XZPlot', 'YZPlot').
    :param set_param: If True, saves the current plot parameters for the previously
                      active window before switching.
    """
    
    # Mapping of names to indices for storing scaling parameters
    window_map = {
        'MainImg': 0,
        'XZPlot': 1,
        'YZPlot': 2
    }
    
    if name not in window_map:
        print(f"Invalid graf name: {name}")
        return

    # In a real application with a plotting library like Matplotlib,
    # !X.S and !Y.S would correspond to the axis limits (e.g., ax.get_xlim()).
    # We will simulate this by storing them in our global state.
    
    # For demonstration, let's assume we have a place to store these:
    if 'Xold' not in AXIS_STATE:
        AXIS_STATE['Xold'] = [[0, 1], [0, 1], [0, 1]]
        AXIS_STATE['Yold'] = [[0, 1], [0, 1], [0, 1]]
        AXIS_STATE['current_plot_params'] = {'x': [0, 1], 'y': [0, 1]}
        AXIS_STATE['active_plot_index'] = 0

    if set_param:
        # Save the current parameters to the old slot before switching
        old_index = AXIS_STATE['active_plot_index']
        AXIS_STATE['Xold'][old_index] = AXIS_STATE['current_plot_params']['x']
        AXIS_STATE['Yold'][old_index] = AXIS_STATE['current_plot_params']['y']
        print(f"Saved params for plot index {old_index}")
    else:
        # Switch context
        new_index = window_map[name]
        
        # In Tkinter, this would be where you might raise a specific canvas
        # or set a flag indicating which canvas subsequent plot commands
        # should target.
        print(f"Setting active plot to: {name} (index {new_index})")
        
        # Restore the scaling parameters for the new window
        AXIS_STATE['current_plot_params']['x'] = AXIS_STATE['Xold'][new_index]
        AXIS_STATE['current_plot_params']['y'] = AXIS_STATE['Yold'][new_index]
        AXIS_STATE['active_plot_index'] = new_index
        
        print(f"Restored params: x={AXIS_STATE['current_plot_params']['x']}, y={AXIS_STATE['current_plot_params']['y']}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing set_graf ---")

    # Initial state
    print("Initial state:")
    set_graf('MainImg')
    
    # Simulate plotting and changing zoom on MainImg
    print("\nSimulating zoom on MainImg...")
    AXIS_STATE['current_plot_params']['x'] = [10, 20]
    AXIS_STATE['current_plot_params']['y'] = [50, 60]
    
    # Switch to XZPlot, saving the state of MainImg first
    print("\nSwitching to XZPlot (saving MainImg state)...")
    set_graf('MainImg', set_param=True) # Save current state
    set_graf('XZPlot')                  # Switch to XZPlot and restore its old state
    
    # Now, current_plot_params should be the default [0, 1] for XZPlot
    print(f"Current params after switching to XZPlot: {AXIS_STATE['current_plot_params']}")
    assert AXIS_STATE['current_plot_params']['x'] == [0, 1]
    
    # Switch back to MainImg
    print("\nSwitching back to MainImg...")
    set_graf('XZPlot', set_param=True) # Save XZPlot's state (which is default)
    set_graf('MainImg')               # Switch to MainImg and restore its state
    
    # Now, current_plot_params should be the zoomed [10, 20] values
    print(f"Current params after switching back to MainImg: {AXIS_STATE['current_plot_params']}")
    assert AXIS_STATE['current_plot_params']['x'] == [10, 20]
    
    print("\nTest complete.")
