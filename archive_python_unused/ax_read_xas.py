import numpy as np
from tkinter import filedialog
import os

# --- Placeholder for a more complex XAS reader ---
def read_xas_placeholder(filename):
    """
    A placeholder to simulate reading an XAS file which might have a header.
    This simple version reads 2-column data and creates a dummy header.
    """
    data = np.loadtxt(filename, comments=';')
    x = data[:, 0]
    y = data[:, 1]
    header = {'formula': 'Unknown'} # Dummy header
    return x, y, header

def ax_read_xas(filename=None, nof=False, silent=False):
    """
    Reads data from an ASCII XAS format file and places the result
    into an aXis 1D structure.
    
    Args:
        filename (str, optional): The path to the ASCII file. If not provided,
                                  a file dialog is opened.
        nof (bool): If True, the file dialog filter is set to '*.*'.
        silent (bool): If True, suppress print statements.
        
    Returns:
        dict: An aXis-compatible 1D data structure, or None on failure.
    """
    
    if not filename:
        file_filter = "*.*" if nof else "*.xas"
        filename = filedialog.askopenfilename(
            title="Select XAS file",
            filetypes=[("XAS files", file_filter), ("All files", "*.*")]
        )
        
    if not filename:
        if not silent:
            print("File selection cancelled.")
        return None

    try:
        # The original IDL code calls a separate `read_xas` routine.
        # We'll use a placeholder for that, which could be replaced with a
        # more sophisticated parser if the XAS format is complex.
        x, y, header = read_xas_placeholder(filename)
        
        if x is None or y is None:
            raise ValueError("Failed to parse data from file.")
            
        # Get the base filename for the label
        base_filename = os.path.splitext(os.path.basename(filename))[0]
        
        # --- Create aXis Structure ---
        axis_struct = {
            't': '1d',
            'x': x,
            'd': y,
            'dn': y.copy(), # Duplicate for normalization reference
            'xl': 'E (eV)',
            'dl': f"{base_filename} {header.get('formula', '')}".strip()
        }
        
        if not silent:
            print(f"XAS spectrum read from {os.path.basename(filename)}")
            
        return axis_struct
        
    except Exception as e:
        if not silent:
            print(f"An error occurred while reading the XAS file: {e}")
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_read_xas ---")
    
    # 1. Create a dummy XAS file
    dummy_file = "test.xas"
    with open(dummy_file, "w") as f:
        f.write("; This is a test XAS file\n")
        f.write("280.0  100\n")
        f.write("281.0  150\n")
        f.write("282.0  200\n")
        f.write("283.0  120\n")
        
    print(f"Created dummy file '{dummy_file}' for testing.")
    
    # 2. Test the function
    # Mock the file dialog to return our dummy file
    filedialog.askopenfilename = lambda **kwargs: dummy_file
    
    loaded_data = ax_read_xas()
    
    # 3. Verify the results
    if loaded_data:
        print("\nSuccessfully loaded data:")
        print(f"  Type: {loaded_data['t']}")
        print(f"  Label: {loaded_data['dl']}")
        print(f"  X-axis (Energy): {loaded_data['x']}")
        print(f"  Y-axis (Intensity): {loaded_data['d']}")
        
        assert len(loaded_data['x']) == 4
        assert loaded_data['d'][2] == 200
        assert "Unknown" in loaded_data['dl'] # From dummy header
        
        print("\nTest passed.")
    else:
        print("\nTest failed.")
        
    # 4. Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
