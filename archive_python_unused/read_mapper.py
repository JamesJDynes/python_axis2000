import os
import numpy as np

def read_mapper_firstnum(input_string):
    """
    Strips out the first stuff before a comma.
    Returns a tuple (firstnum_string, remaining_string).
    """
    if not input_string:
        return '', ''
    
    comma_pos = input_string.find(',')
    if comma_pos == -1:
        firstnum_string = input_string
        remaining_string = ''
    else:
        firstnum_string = input_string[:comma_pos]
        remaining_string = input_string[comma_pos+1:]
        
    return firstnum_string, remaining_string

def read_mapper(filename, help_flag=False, quiet=False):
    """
    Extracts data from Mapper files (files written by CJJJ's stack alignment).
    
    Args:
        filename (str): Name of the file.
        help_flag (bool): If True, print help message.
        quiet (bool): If True, suppress print comments.
        
    Returns:
        tuple: (x, y) where x is a 1D array and y is a 1D or 2D array.
               Returns (None, None) on failure.
    """
    
    if help_flag or not filename:
        print('read_mapper(filename, help_flag=False, quiet=False)')
        print('  Returns x, y arrays.')
        return None, None

    if not os.path.exists(filename):
        print(f'Could not open file "{filename}"')
        return None, None

    x = []
    temp_y = []
    n_points = 0
    n_y_data = 0
    got_plotit = False
    
    try:
        with open(filename, 'r') as f:
            for line in f:
                input_string = line.strip()
                if not input_string: continue
                
                if not got_plotit:
                    if 'PLOTIT' in input_string.upper():
                        got_plotit = True
                else:
                    # We've had a PLOTIT command, so now we're reading data.
                    # The format seems to be: filename value1 value2,value3,value4...
                    # The IDL code uses read_mapper_firstnum which splits by comma.
                    # But the example data shows spaces too:
                    # 532_110326020_a000.xim  278.00   0.80,0.0000,0.0000
                    
                    # Let's adapt the logic. The IDL code reads a number from 'numstr'.
                    # It seems to expect the line to be comma-separated values after some point?
                    # Or maybe the whole line is treated as a string and parsed.
                    
                    # The IDL code:
                    # IF (read_mapper_firstnum(input_string,numstr) EQ 0) THEN goto,bailout
                    # reads,numstr,this_num
                    
                    # If the line starts with a filename (string), 'reads' might fail if it expects a number.
                    # However, the example shows a filename first.
                    # Maybe the IDL code assumes the filename is skipped or handled?
                    # "532_110326020_a000.xim" is not a number.
                    
                    # Let's look at the example data again:
                    # 532_110326020_a000.xim  278.00   0.80,0.0000,0.0000
                    
                    # If we split by comma:
                    # Part 1: "532_110326020_a000.xim  278.00   0.80"
                    # Part 2: "0.0000"
                    # Part 3: "0.0000"
                    
                    # The IDL code calls `reads, numstr, this_num`.
                    # If numstr is "532_...xim 278.00 0.80", `reads` might try to parse the first number it finds?
                    # Or maybe it fails.
                    
                    # Let's try a more robust parsing strategy for Python.
                    # We want to extract all numbers from the line.
                    # The example suggests the first number (278.00) might be X?
                    # And the rest are Y?
                    
                    # Let's try to parse the line by replacing commas with spaces and splitting.
                    parts = input_string.replace(',', ' ').split()
                    
                    # Filter out the filename (first part usually)
                    numbers = []
                    for part in parts:
                        try:
                            val = float(part)
                            numbers.append(val)
                        except ValueError:
                            pass # Skip non-numeric parts like filename
                            
                    if not numbers:
                        continue

                    if n_points == 0:
                        x.append(numbers[0])
                        n_y_data = len(numbers) - 1
                        temp_y.extend(numbers[1:])
                        n_points = 1
                    else:
                        x.append(numbers[0])
                        if n_y_data != (len(numbers) - 1):
                            print('Inconsistent number of Y points')
                            return None, None
                        temp_y.extend(numbers[1:])
                        n_points += 1

    except Exception as e:
        print(f"Error reading file: {e}")
        return None, None

    # Now rearrange the data
    x = np.array(x)
    temp_y = np.array(temp_y)
    
    if n_y_data == 1:
        y = temp_y
    else:
        # Reshape logic from IDL:
        # y = fltarr(n_y_data,n_points)
        # FOR i_data = 0, (n_y_data-1) DO BEGIN
        #     index_list = long(i_data) + long(n_y_data) * lindgen_list
        #     y(i_data,0:(n_points-1)) = temp_y(index_list)
        
        # This implies temp_y is interleaved: y1_0, y2_0, y3_0, y1_1, y2_1, y3_1...
        # So we reshape to (n_points, n_y_data) then transpose?
        # Let's trace:
        # i_data=0: indices 0, n_y, 2*n_y... -> y[0, :]
        # i_data=1: indices 1, n_y+1, 2*n_y+1... -> y[1, :]
        
        # In Python/NumPy:
        # temp_y has shape (n_points * n_y_data)
        # reshape((n_points, n_y_data)) -> row 0 is [y1_0, y2_0...], row 1 is [y1_1, y2_1...]
        # This matches the interleaved structure.
        # Then transpose to get (n_y_data, n_points) if we want to match IDL's y(m,n) output.
        
        y = temp_y.reshape((n_points, n_y_data)).T

    return x, y

if __name__ == "__main__":
    # Test harness
    dummy_file = "test_mapper.txt"
    with open(dummy_file, "w") as f:
        f.write("! Header stuff\n")
        f.write("PLOTIT(4\n")
        f.write("file1.xim 10.0 1.0, 2.0, 3.0\n")
        f.write("file2.xim 20.0 4.0, 5.0, 6.0\n")
        f.write("file3.xim 30.0 7.0, 8.0, 9.0\n")
        
    print(f"--- Testing read_mapper with {dummy_file} ---")
    x_val, y_val = read_mapper(dummy_file)
    
    if x_val is not None:
        print("X values:", x_val)
        print("Y values:\n", y_val)
        
    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)
