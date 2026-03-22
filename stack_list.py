import os

# Placeholder for common blocks or global state
from axis_com import AXIS_STATE

# --- Placeholder functions for missing modules ---
def ax_sep():
    return os.sep

def stack_list(list_filename):
    """
    Reads a stack list file in Zimba format.
    The first line is the path, subsequent lines are filenames.
    
    Args:
        list_filename (str): Path to the stack list file (*.sl).
        
    Returns:
        int: 1 if successful, 0 otherwise.
        Also updates AXIS_STATE['filename_list'] (simulating stack_process_com).
    """
    
    if not os.path.exists(list_filename):
        print(f"Error: File {list_filename} not found.")
        return 0
        
    sep = ax_sep()
    
    try:
        with open(list_filename, 'r') as f:
            lines = [line.strip() for line in f.readlines()]
            
        if not lines:
            print("Error: Empty stack list file.")
            return 0
            
        # First line is the path
        sl_path = lines[0]
        
        # Ensure path ends with separator
        if not sl_path.endswith(sep):
            sl_path += sep
            
        # Subsequent lines are filenames
        # Filter out empty lines
        filenames = [line for line in lines[1:] if len(line) > 1]
        
        # Construct full paths
        full_paths = [os.path.join(sl_path, fname) for fname in filenames]
        
        # Update global state (simulating stack_process_com)
        # In a real app, this would likely be in a specific stack state dictionary
        # For now, we'll put it in AXIS_STATE or return it?
        # The IDL function returns 'check' (1/0) but modifies 'filename_list' in common block.
        # We'll store it in AXIS_STATE for now.
        AXIS_STATE['filename_list'] = full_paths
        
        # print('------------------------')
        # print(f'OUTPUT: Number of images in stack = {len(full_paths)}')
        # for f in full_paths: print(f)
        # print('------------------------')
        
        return 1
        
    except Exception as e:
        print(f"Error reading stack list: {e}")
        return 0

if __name__ == "__main__":
    # Test harness
    dummy_sl = "test_stack.sl"
    
    # Create a dummy stack list file
    with open(dummy_sl, "w") as f:
        f.write("/path/to/data\n")
        f.write("image1.nc\n")
        f.write("image2.nc\n")
        f.write("\n") # Empty line
        f.write("image3.nc\n")
        
    print(f"--- Testing stack_list with {dummy_sl} ---")
    result = stack_list(dummy_sl)
    
    if result == 1:
        print("Success!")
        file_list = AXIS_STATE.get('filename_list', [])
        print(f"Found {len(file_list)} files:")
        for f in file_list:
            print(f"  {f}")
            
        # Verify path joining
        expected_sep = os.sep
        if expected_sep in file_list[0]:
            print("Path separator check passed.")
        else:
            print(f"Warning: Path separator {expected_sep} not found in {file_list[0]}")
            
    else:
        print("Failed.")
        
    # Cleanup
    if os.path.exists(dummy_sl):
        os.remove(dummy_sl)
