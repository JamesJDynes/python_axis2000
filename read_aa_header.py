import os
from tkinter import filedialog

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
# This mimics the @XSpecSim_Com common block
XSPECSIM_STATE = {}

def pickfile2(**kwargs):
    """Placeholder for file dialog."""
    return filedialog.askopenfilename(**kwargs)

def read_aa_header(file=None):
    """
    Reads the header for a list of reference spectra datafiles.
    
    This function reads lines from a file until EOF and returns them as a list of strings.
    
    :param file: The path to the file to read. If not provided, a dialog is opened.
    :return: A list of strings containing the lines read from the file, or None if no file selected.
    """
    
    if not file:
        file = pickfile2(filetypes=[("AA Header files", "*.aah"), ("All files", "*.*")])
        
    if file and os.path.exists(file):
        try:
            with open(file, 'r') as f:
                # Read all lines
                lines = f.readlines()
                
            # Process lines: strip whitespace (like strtrim(test, 2))
            # The original code skips the first line? 
            # "readf, iunit, test" (reads first line)
            # "while not eof... readf... ans(j)=test" (reads subsequent lines)
            # So it seems to skip the first line. Let's replicate that.
            
            if len(lines) > 0:
                # Skip the first line
                content_lines = lines[1:]
                
                # Strip whitespace and filter empty lines if needed
                # IDL's strtrim(test, 2) removes leading and trailing spaces.
                ans = [line.strip() for line in content_lines]
                
                return ans
            else:
                return []
                
        except Exception as e:
            print(f"Error reading file: {e}")
            return None
    else:
        return None

if __name__ == "__main__":
    # Test harness
    import tkinter as tk
    root = tk.Tk()
    root.withdraw()
    
    # Create a dummy file
    dummy_file = "test.aah"
    with open(dummy_file, "w") as f:
        f.write("Header Line (Skipped)\n")
        f.write("  Data Line 1  \n")
        f.write("Data Line 2\n")
        f.write("\tData Line 3\t\n")
        
    print(f"--- Testing read_aa_header with {dummy_file} ---")
    result = read_aa_header(file=dummy_file)
    
    if result is not None:
        print("Read lines:")
        for i, line in enumerate(result):
            print(f"{i}: '{line}'")
            
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
