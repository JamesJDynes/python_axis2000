import os
from tkinter import filedialog

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def axis_log(message):
    print(f"LOG: {message}")

def ax_name(path):
    dirname, basename = os.path.split(path)
    filename_no_ext, ext = os.path.splitext(basename)
    return [dirname + os.sep, filename_no_ext, ext.replace('.', '')]

def gen_aa_string(file=None):
    """
    Generates and saves to a file a text string derived from a file
    containing code letters and numbers.
    
    Args:
        file (str, optional): Filename to read. If not provided, a dialog is opened.
        
    Returns:
        str: The filename of the output file, or an empty string if cancelled.
    """
    
    if not file:
        file = filedialog.askopenfilename(
            title="Select input file",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
    
    if not file:
        return ''
        
    if not os.path.exists(file):
        axis_log(f'Cannot find {file}')
        return ''
        
    # --- Read input file and generate string ---
    output_string = ""
    try:
        with open(file, 'r') as f:
            for line in f:
                line = line.strip()
                if not line: continue
                
                # First character is the code, the rest is the number
                code = line[0]
                try:
                    num = int(line[1:])
                    # Append the code 'num' times
                    output_string += code * num
                except (ValueError, IndexError):
                    print(f"Warning: Skipping malformed line: '{line}'")
                    continue
                    
    except Exception as e:
        print(f"Error reading input file: {e}")
        return ''
        
    # --- Save the generated string to a new file ---
    file2 = filedialog.asksaveasfilename(
        title="Save AA String As...",
        defaultextension=".txt",
        filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
    )
    
    if not file2:
        return ''
        
    try:
        with open(file2, 'w') as f:
            f.write(output_string)
            
        t = ax_name(file2)
        axis_log(f'AA composition written to {t[1]}')
        
        return file2
        
    except Exception as e:
        print(f"Error writing output file: {e}")
        return ''

if __name__ == "__main__":
    # --- Test Harness ---
    import tkinter as tk
    
    print("--- Testing gen_aa_string ---")
    
    # Create a dummy input file
    dummy_input_file = "aa_input.txt"
    with open(dummy_input_file, "w") as f:
        f.write("A5\n")
        f.write("G10\n")
        f.write("C2\n")
        
    # Mock file dialogs
    root = tk.Tk()
    root.withdraw()
    
    filedialog.askopenfilename = lambda **kwargs: dummy_input_file
    filedialog.asksaveasfilename = lambda **kwargs: "aa_output.txt"
    
    # Run the function
    output_file = gen_aa_string()
    
    # Verify the output
    if output_file:
        print(f"Output written to: {output_file}")
        with open(output_file, "r") as f:
            content = f.read()
            
        expected_content = "A" * 5 + "G" * 10 + "C" * 2
        print(f"Expected content: {expected_content}")
        print(f"Actual content:   {content}")
        
        assert content == expected_content
        print("Test passed.")
    else:
        print("Test failed or was cancelled.")
        
    # Cleanup
    if os.path.exists(dummy_input_file): os.remove(dummy_input_file)
    if os.path.exists(output_file): os.remove(output_file)
