import numpy as np
import os
from tkinter import filedialog

def write_level(f, dictionary, level):
    """
    Recursive helper function to write a level of the dictionary.
    """
    indent = '  ' * level
    for key, value in dictionary.items():
        f.write(f"{indent}{key} = ")
        
        if isinstance(value, str):
            f.write(f'"{value}"')
        elif isinstance(value, (int, float)):
            f.write(str(value))
        elif isinstance(value, np.ndarray):
            # Convert numpy array to space-separated string
            val_str = ' '.join(map(str, value.flatten()))
            f.write(val_str)
        elif isinstance(value, (list, tuple)):
            # Convert list/tuple to comma-separated string
            val_str = ', '.join(map(str, value))
            f.write(val_str)
        elif isinstance(value, dict):
            # Recursive call for nested dictionary
            f.write("{\n")
            write_level(f, value, level + 1)
            f.write(f"{indent}}}")
        else:
            # Default to string representation
            f.write(str(value))
            
        f.write(";\n")

def write_sdf(filename=None, s=None):
    """
    Writes a Python dictionary to a file in Self-Defined Format (.sdf).

    This is a Python conversion of the IDL procedure WRITE_SDF.

    Args:
        filename (str, optional): The path to the output file. If not provided,
                                  a dialog is opened.
        s (dict, optional): The dictionary to write.
    """
    if not isinstance(s, dict):
        print("Error: Input 's' must be a dictionary.")
        return

    if not filename:
        filename = filedialog.asksaveasfilename(
            title="Save SDF file",
            defaultextension=".sdf",
            filetypes=[("SDF files", "*.sdf"), ("All files", "*.*")]
        )
    
    if not filename:
        print("Save cancelled.")
        return

    try:
        with open(filename, 'w') as f:
            f.write("{\n")
            write_level(f, s, 1)
            f.write("}\n")
        print(f"Successfully wrote SDF file to '{filename}'")

    except Exception as e:
        print(f"Error writing SDF file: {e}")

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    print("--- Testing write_sdf ---")

    # Create a complex dummy dictionary
    dummy_s = {
        'filename': 'test_data.dat',
        'scan_type': 'IMAGE',
        'points': 100,
        'x_axis': {
            'label': 'Energy',
            'units': 'eV',
            'values': np.array([1.0, 2.0, 3.0])
        },
        'gains': [1, 1, 2, 1]
    }
    
    dummy_file = "test_output.sdf"

    # Mock file dialog
    root = tk.Tk()
    root.withdraw()
    filedialog.asksaveasfilename = lambda **kwargs: dummy_file

    # Run the function
    write_sdf(s=dummy_s)

    # Verification
    print("\nVerifying output file...")
    if os.path.exists(dummy_file):
        with open(dummy_file, 'r') as f:
            content = f.read()
        
        print("--- File Content ---")
        print(content)
        print("--------------------")
        
        # Check for key elements
        assert 'filename = "test_data.dat";' in content
        assert 'points = 100;' in content
        assert 'x_axis = {' in content
        assert '  label = "Energy";' in content
        assert '  values = 1.0 2.0 3.0;' in content
        assert 'gains = 1, 1, 2, 1;' in content
        
        print("Test passed.")
        
        # Cleanup
        os.remove(dummy_file)
    else:
        print("Test failed: Output file not created.")

    print("\nTest complete.")
