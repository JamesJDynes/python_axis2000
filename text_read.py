import numpy as np
import os

# Import the chkfileblocks function (assuming it's available)
try:
    from chkfileblocks import chkfileblocks
except ImportError:
    print("Warning: 'chkfileblocks.py' not found. Using a placeholder.")
    def chkfileblocks(fname):
        # Placeholder: Assumes 1 block, 10 rows, 2 columns, starts at line 3
        # Format: [[nrow, ncol, start_line]]
        return np.array([[10, 2, 3]])

def text_read(fname, block=0, blkInfo=None):
    """
    Reads a specific block from a multi-block text file.

    This is a Python conversion of the IDL function TEXT_READ.

    Args:
        fname (str): The path to the text file.
        block (int, optional): The block number to read (0-based). Defaults to 0.
        blkInfo (np.ndarray, optional): Pre-calculated block information from chkfileblocks.
                                        If None, chkfileblocks is called.

    Returns:
        np.ndarray or float: The data from the block. Returns a scalar if 1x1,
                             a 1D array if single column, or a 2D array otherwise.
    """
    if not os.path.exists(fname):
        print(f"Error: File '{fname}' not found.")
        return None

    # Get block information
    if blkInfo is None:
        a = chkfileblocks(fname)
    else:
        a = blkInfo

    if a is None or len(a) <= block:
        print(f"Error: Invalid block number {block} or file structure.")
        return None

    # Extract parameters for the requested block
    # a is expected to be an array where each row is [nrow, ncol, start_line]
    nrow = int(a[block, 0])
    ncol = int(a[block, 1])
    start_line = int(a[block, 2])

    try:
        with open(fname, 'r') as f:
            # Skip lines until the start of the data
            for _ in range(start_line):
                f.readline()
            
            # Read the data
            # We read 'nrow' lines. Each line should have 'ncol' values.
            data_list = []
            for _ in range(nrow):
                line = f.readline()
                if not line: break
                vals = [float(x) for x in line.split()]
                data_list.append(vals)
            
            # Convert to numpy array
            # Note: IDL reads into (ncol, nrow) but Python/C is usually (nrow, ncol)
            # The IDL code: ans=fltarr(ncol, nrow); readf,unit,ans
            # IDL readf fills variables. For an array, it fills it sequentially.
            # If the file has rows of data, IDL fills the first dimension (columns) first.
            # So a file with:
            # 1 2
            # 3 4
            # read into fltarr(2, 2) results in [[1, 3], [2, 4]] in IDL memory (column-major).
            # Python numpy.loadtxt reads into [[1, 2], [3, 4]].
            # To match IDL's structure where ans(0,0)=1, ans(1,0)=2, ans(0,1)=3... wait.
            # IDL: readf reads elements sequentially into memory.
            # fltarr(2,2) in IDL is stored: (0,0), (1,0), (0,1), (1,1).
            # So reading "1 2 3 4" fills (0,0)=1, (1,0)=2, (0,1)=3, (1,1)=4.
            # This means ans[col, row].
            # Python reads "1 2" as row 0.
            # So we read into (nrow, ncol) and then transpose to get (ncol, nrow).
            
            # However, let's look at how we read it here.
            # data_list is a list of rows. data_list[0] is [1, 2].
            # np.array(data_list) gives shape (nrow, ncol).
            # If we want (ncol, nrow) to match IDL return shape, we transpose.
            
            ans = np.array(data_list)
            
            # Handle dimensions as per IDL code
            # if (as(0) eq 1) and (as(1) eq 1) then ans=ans(0,0) ;single #,convert to scalar 
            if ans.shape == (1, 1):
                return ans[0, 0]
            
            # if (as(0) eq 2) and (as(1) eq 1) then begin ... convert to 1-dim array
            # IDL size(ans) returns [n_dims, dim1, dim2, ..., type, n_elements]
            # as(0) is n_dims. as(1) is dim1 (cols), as(2) is dim2 (rows).
            # Wait, IDL size() returns [n_dims, d1, d2, ..., type, total].
            # So as(0) is dim count.
            # The IDL code checks: if (as(0) eq 1) ... wait, size() returns a vector.
            # If ans is 2D, size is [2, ncol, nrow, 4, n_elements].
            # So as(0)=2.
            # The IDL code: if (as(0) eq 1) and (as(1) eq 1) ...
            # This implies it thinks as(0) is a dimension size?
            # Ah, maybe 'as' is not from size()?
            # "as=size(ans)". Yes it is.
            # If ans is scalar, size is [0, 4, 1]. as(0)=0.
            # If ans is 1D array of 1 element, size is [1, 1, 4, 1]. as(0)=1, as(1)=1.
            # So "if (as(0) eq 1) and (as(1) eq 1)" checks for a 1-element 1D array.
            
            # "if (as(0) eq 2) and (as(1) eq 1)"
            # This checks for 2D array where first dim (cols) is 1. i.e. (1, nrow).
            # It converts it to a 1D array of size nrow.
            
            # Let's map this to our Python array 'ans' which is (nrow, ncol).
            # We want to return (ncol, nrow) to match IDL structure, or just be Pythonic?
            # Usually we want to match the data layout.
            # If the file has 1 column, we want a 1D array.
            
            if ans.shape[1] == 1: # Single column
                return ans.flatten()
            
            # If we want to strictly match IDL's (col, row) return format:
            return ans.T

    except Exception as e:
        print(f"Error reading file: {e}")
        return None

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing text_read ---")

    # Create a dummy file with the structure expected by the placeholder chkfileblocks
    # Placeholder expects: start at line 3, 10 rows, 2 cols
    dummy_file = "test_text_read.txt"
    with open(dummy_file, "w") as f:
        f.write("Header 1\n")
        f.write("Header 2\n")
        f.write("Header 3\n") # Line 2 (0-based index 2), so data starts after this?
        # The placeholder says start_line=3. So it skips 3 lines. Data starts at line 3 (4th line).
        for i in range(10):
            f.write(f"{i} {i*2}\n")

    # Run the function
    result = text_read(dummy_file)

    if result is not None:
        print("\nSuccessfully read data.")
        print(f"  Shape: {result.shape}")
        print(f"  First column (0-4): {result[0, :5]}") # Transposed, so row 0 is col 0
        
        # Verification
        # We expect shape (2, 10) because of transposition
        assert result.shape == (2, 10)
        assert result[0, 5] == 5.0
        assert result[1, 5] == 10.0
        print("Test passed.")
    else:
        print("Test failed.")

    # Cleanup
    if os.path.exists(dummy_file):
        os.remove(dummy_file)

    print("\nTest complete.")
