# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

# Import the refresh function
try:
    from refresh import refresh
except ImportError:
    print("Warning: This script requires 'refresh.py'. Using a placeholder.")
    def refresh():
        print("Called refresh placeholder.")

def resetplots():
    """
    Resets all plot buffers and refreshes the display.

    This is a Python conversion of the IDL procedure RESETPLOTS.
    """
    print("Resetting all plot buffers...")
    
    # Get the number of buffers from the state, default to 10
    n_buf = AXIS_STATE.get('N_Buf', 10)
    
    # Clear the Data and Label lists in the global state
    AXIS_STATE['Data'] = [None] * n_buf
    AXIS_STATE['Label'] = [''] * n_buf
    
    # Set the current buffer to 0
    AXIS_STATE['CurBuf'] = 0
    
    # Refresh the display to show the cleared state
    refresh()
    
    print("Plots reset.")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing resetplots ---")

    # Set up a dummy state with some data
    AXIS_STATE['N_Buf'] = 3
    AXIS_STATE['Data'] = [{'t': '1d'}, {'t': '2d'}, None]
    AXIS_STATE['Label'] = ['Spectrum 1', 'Image 1', '']
    AXIS_STATE['CurBuf'] = 1
    
    print("\nInitial State:")
    print(f"  Data: {[d is not None for d in AXIS_STATE['Data']]}")
    print(f"  Labels: {AXIS_STATE['Label']}")
    print(f"  Current Buffer: {AXIS_STATE['CurBuf']}")

    # Run the function
    resetplots()

    # Verification
    print("\nFinal State:")
    print(f"  Data: {[d is not None for d in AXIS_STATE['Data']]}")
    print(f"  Labels: {AXIS_STATE['Label']}")
    print(f"  Current Buffer: {AXIS_STATE['CurBuf']}")
    
    assert AXIS_STATE['Data'] == [None, None, None]
    assert AXIS_STATE['Label'] == ['', '', '']
    assert AXIS_STATE['CurBuf'] == 0
    
    print("\nTest passed.")
    print("\nTest complete.")
