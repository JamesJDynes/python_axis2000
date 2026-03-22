import configparser
import os

# Placeholder for common blocks or global state
try:
    from axis_com import AXIS_STATE
except ImportError:
    print("Warning: Could not import AXIS_STATE. Using a fallback dictionary.")
    AXIS_STATE = {}

def readwin(file='axis_win.ini'):
    """
    Reads the axis_win.ini file to set up the initial state.

    This is a Python conversion of the IDL procedure readwin.

    Args:
        file (str): The path to the .ini file.
    """
    if not os.path.exists(file):
        print(f"Configuration file '{file}' not found. Using default state.")
        return

    config = configparser.ConfigParser()
    try:
        config.read(file)
    except configparser.Error as e:
        print(f"Error parsing configuration file '{file}': {e}")
        return

    print(f"Reading initial state from '{file}'...")

    # Iterate through sections and keys to populate AXIS_STATE
    for section in config.sections():
        for key, value in config.items(section):
            # In Python, we would typically store these in a nested dict,
            # but to mimic the flat structure of IDL common blocks,
            # we'll use the key directly.
            
            # Convert to number if possible, otherwise keep as string
            try:
                if '.' in value:
                    processed_value = float(value)
                else:
                    processed_value = int(value)
            except ValueError:
                processed_value = value # Keep as string if conversion fails

            # Store in the global state dictionary
            # Keys in configparser are case-insensitive, convert to lower for consistency
            AXIS_STATE[key.lower()] = processed_value
            print(f"  Set {key.lower()} = {processed_value}")

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing readwin ---")

    # Create a dummy axis_win.ini file
    dummy_ini_file = "test_axis_win.ini"
    with open(dummy_ini_file, "w") as f:
        f.write("[Paths]\n")
        f.write("DefPath = C:/Users/Test/Documents\n")
        f.write("WritePath = C:/Users/Test/Output\n")
        f.write("\n")
        f.write("[Settings]\n")
        f.write("norm_flag = 1\n")
        f.write("pix_siz = 0.05\n")
        f.write("CurBuf = 0\n")

    # Run the function
    readwin(file=dummy_ini_file)

    # Verification
    print("\nVerifying AXIS_STATE...")
    assert AXIS_STATE.get('defpath') == 'C:/Users/Test/Documents'
    assert AXIS_STATE.get('norm_flag') == 1
    assert isinstance(AXIS_STATE.get('norm_flag'), int)
    assert np.isclose(AXIS_STATE.get('pix_siz'), 0.05)
    assert isinstance(AXIS_STATE.get('pix_siz'), float)
    print("Test passed.")

    # Cleanup
    if os.path.exists(dummy_ini_file):
        os.remove(dummy_ini_file)

    print("\nTest complete.")
