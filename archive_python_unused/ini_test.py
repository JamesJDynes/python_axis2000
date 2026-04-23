import os

def ini_test():
    """
    Reads and prints the contents of an 'axis.ini' file.
    This is a conversion of the IDL procedure ini_test.pro.
    """
    filename = 'axis.ini'
    
    if not os.path.exists(filename):
        # In Python, we check for file existence explicitly.
        # The original IDL code used ON_IOERROR, which is like a try/except block.
        print(f"Error: '{filename}' not found.")
        return

    try:
        with open(filename, 'r') as f:
            # Read all lines from the file
            lines = f.readlines()
            
            # Define the expected order of variables
            var_names = [
                'CodePath', 'Gr_Dev', 'Print_Dev', 'DefPath', 'gr_scale',
                'ColTbl', 'location', 'Print_file', 'BufLblFont',
                'Pr_Command', 'Help_cmd', 'Net_command'
            ]
            
            config = {}
            
            print(f"Initialization info taken from {filename}")
            
            for i, name in enumerate(var_names):
                if i < len(lines):
                    # Read the line and strip whitespace
                    value = lines[i].strip()
                    config[name] = value
                    
                    # Print raw value and its type
                    print(f"{name} :'{value}'* type: {type(value)}")
                else:
                    print(f"Warning: Not enough lines in file to read '{name}'")

            print("\n--- Values after stripping whitespace ---\n")
            
            # The original code re-trims, but Python's .strip() already does this.
            # We'll just print the cleaned values.
            for name, value in config.items():
                print(f"{name} :'{value}'")

    except IOError as e:
        print(f"An error occurred while reading the file: {e}")
    
    print('end')

if __name__ == "__main__":
    # To run this test, you need an 'axis.ini' file in the same directory.
    # You can create a dummy one for testing purposes.
    
    # Example dummy axis.ini content:
    dummy_content = """c:\\aXis2000\\
WIN
PS
D:\\data\\
1.0
0
mac
idl.ps
Arial*14
copy idl.win lpt1:
acroread.exe axis.pdf
chrome.exe
"""
    try:
        with open('axis.ini', 'w') as f:
            f.write(dummy_content)
        print("Created a dummy 'axis.ini' for testing.")
        
        ini_test()
        
    finally:
        # Clean up the dummy file
        if os.path.exists('axis.ini'):
            os.remove('axis.ini')
            print("Removed dummy 'axis.ini'.")
