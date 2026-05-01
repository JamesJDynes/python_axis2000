import numpy as np

# Placeholder for common blocks or global state
try:
    from sxm_common import SXM_COMMON_STATE
except ImportError:
    # Fallback if sxm_common.py is not available
    SXM_COMMON_STATE = {'sxm_strlen': 128}

def sxm_strclean(input_data, to_string=False, to_bytearray=False):
    """
    Interconverts strings (to read) and bytearrays (to store in netCDF).

    This is a Python conversion of the IDL function SXM_STRCLEAN.

    Args:
        input_data: The string or byte array to convert.
        to_string (bool): If True, convert byte array to string.
        to_bytearray (bool): If True, convert string to byte array.

    Returns:
        str or np.ndarray: The converted data.
    """
    sxm_strlen = SXM_COMMON_STATE.get('sxm_strlen', 128)

    if to_bytearray:
        # Convert string to fixed-length byte array (uint8)
        # Ensure input is a string
        if isinstance(input_data, bytes):
            s_val = input_data.decode('utf-8', errors='ignore')
        else:
            s_val = str(input_data)
            
        # Create byte array of zeros
        output = np.zeros(sxm_strlen, dtype=np.uint8)
        
        # Encode string to bytes
        b_val = s_val.encode('utf-8')
        
        # Copy bytes to output array, truncating if necessary
        length = min(len(b_val), sxm_strlen)
        output[:length] = np.frombuffer(b_val[:length], dtype=np.uint8)
        
        return output

    elif to_string:
        # Convert byte array or string to trimmed string
        if isinstance(input_data, np.ndarray):
            # Convert numpy array of bytes to bytes object
            b_val = input_data.tobytes()
            # Decode and strip nulls and whitespace
            output = b_val.decode('utf-8', errors='ignore').strip('\x00').strip()
        elif isinstance(input_data, bytes):
            output = input_data.decode('utf-8', errors='ignore').strip('\x00').strip()
        else:
            output = str(input_data).strip()
            
        if len(output) == 0:
            output = ' '
            
        return output
    
    # Default behavior if no keyword is set (IDL behavior seems to default to string conversion logic)
    # The IDL code does: input = string(input), then checks keywords.
    # If neither keyword is set, it returns 'input' converted to string but not trimmed?
    # Actually, the IDL code returns 'output', which is undefined if neither block runs!
    # Assuming standard IDL behavior where variables are initialized, it might return 0 or empty string.
    # However, looking at the logic:
    # input = string(input)
    # IF ... output = ...
    # ELSE IF ... output = ...
    # return, output
    # If neither is set, output is undefined. This would be an error in IDL unless output was defined before.
    # But wait, 'input' is redefined. Maybe it returns 'input'? No, it returns 'output'.
    # Let's assume the intention is to default to string conversion if ambiguous, or return None.
    # Given the usage in other files (e.g. sxm_readfile), it's usually called with a keyword.
    # Let's return the string representation as a safe default.
    return str(input_data)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing sxm_strclean ---")

    # Test 1: String to Byte Array
    print("\n1. Testing String -> Byte Array...")
    test_str = "Hello World"
    res1 = sxm_strclean(test_str, to_bytearray=True)
    print(f"  Input: '{test_str}'")
    print(f"  Result type: {type(res1)}")
    print(f"  Result shape: {res1.shape}")
    # Check first few bytes match ASCII values
    assert res1[0] == ord('H')
    assert res1[1] == ord('e')
    assert res1.shape[0] == 128
    print("  Test 1 passed.")

    # Test 2: Byte Array to String
    print("\n2. Testing Byte Array -> String...")
    # Create a byte array with "Test" and null padding
    test_bytes = np.zeros(128, dtype=np.uint8)
    test_bytes[0:4] = [ord('T'), ord('e'), ord('s'), ord('t')]
    
    res2 = sxm_strclean(test_bytes, to_string=True)
    print(f"  Input bytes: {test_bytes[:10]}...")
    print(f"  Result: '{res2}'")
    assert res2 == "Test"
    print("  Test 2 passed.")

    # Test 3: Empty/Null String
    print("\n3. Testing Empty String...")
    res3 = sxm_strclean("", to_string=True)
    print(f"  Result: '{res3}'")
    assert res3 == " "
    print("  Test 3 passed.")

    print("\nTest complete.")
