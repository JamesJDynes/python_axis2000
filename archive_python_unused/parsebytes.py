import numpy as np

def parsebytes(btarr, num):
    """
    Parses a byte array into an array of floating point numbers.
    Assumes tab or space delimited numbers.

    This is a Python conversion of the IDL function parsebytes.

    Args:
        btarr (bytes or bytearray): The input byte array.
        num (int): The number of floats to parse.

    Returns:
        np.ndarray: An array of floating point numbers.
    """
    try:
        # Decode the byte array into a string, assuming ASCII or compatible encoding.
        s = btarr.decode('ascii').strip()
        
        # Split the string by any whitespace and convert each part to a float.
        numbers = [float(p) for p in s.split()]
        
        # Return the first 'num' numbers, as specified by the input argument.
        # If fewer numbers are found in the string, this will return all of them.
        return np.array(numbers[:num])
        
    except (ValueError, UnicodeDecodeError) as e:
        print(f"Error parsing byte array: {e}")
        # Return an empty array in case of an error.
        return np.array([])

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing parsebytes ---")
    
    # Create a sample byte array with mixed spaces and tabs
    test_bytes = b"  1.0   2.5\t-3.14  4e2 \t5.5  "
    
    # --- Test 1: Parse 4 numbers ---
    num_to_parse = 4
    result = parsebytes(test_bytes, num_to_parse)
    expected = np.array([1.0, 2.5, -3.14, 400.0])
    
    print(f"\nParsing {num_to_parse} numbers...")
    print(f"Input bytes: {test_bytes}")
    print(f"Result:   {result}")
    print(f"Expected: {expected}")
    
    assert np.allclose(result, expected)
    print("Test 1 PASSED.")
    
    # --- Test 2: Parse more numbers than available ---
    num_to_parse = 10
    result2 = parsebytes(test_bytes, num_to_parse)
    expected2 = np.array([1.0, 2.5, -3.14, 400.0, 5.5])
    
    print(f"\nParsing {num_to_parse} numbers (more than available)...")
    print(f"Result:   {result2}")
    print(f"Expected: {expected2}")
    
    assert np.allclose(result2, expected2)
    print("Test 2 PASSED.")
    
    print("\nAll tests passed.")
