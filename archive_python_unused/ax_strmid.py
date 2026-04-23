def strmid(expression, first_character, length=None):
    """
    Extracts a substring from a string expression.
    
    This function mimics the behavior of the IDL STRMID function using
    Python's string slicing.
    
    Args:
        expression (str): The string from which to extract the substring.
        first_character (int): The starting position of the substring.
                               This is a 0-indexed position.
        length (int, optional): The number of characters to extract. If not
                                provided, all characters from the start
                                position to the end of the string are returned.
                                
    Returns:
        str: The extracted substring.
    """
    
    if not isinstance(expression, str):
        return '' # Return empty string for non-string input
        
    start_index = first_character
    
    if length is None:
        # If length is not specified, go to the end of the string
        return expression[start_index:]
    else:
        # If length is specified, calculate the end index
        end_index = start_index + length
        return expression[start_index:end_index]

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing strmid (Python equivalent of STRMID) ---")
    
    test_string = "abcdefghij"
    
    # Test 1: Extract from the middle
    result1 = strmid(test_string, 2, 4)
    print(f"strmid('{test_string}', 2, 4) -> '{result1}'")
    assert result1 == "cdef"
    
    # Test 2: Extract from the beginning
    result2 = strmid(test_string, 0, 3)
    print(f"strmid('{test_string}', 0, 3) -> '{result2}'")
    assert result2 == "abc"
    
    # Test 3: Extract to the end (length not specified)
    result3 = strmid(test_string, 5)
    print(f"strmid('{test_string}', 5)    -> '{result3}'")
    assert result3 == "fghij"
    
    # Test 4: Extract a single character
    result4 = strmid(test_string, 7, 1)
    print(f"strmid('{test_string}', 7, 1) -> '{result4}'")
    assert result4 == "h"
    
    # Test 5: Edge case with length going past the end
    result5 = strmid(test_string, 8, 5)
    print(f"strmid('{test_string}', 8, 5) -> '{result5}' (handles overflow)")
    assert result5 == "ij"
    
    print("\nAll tests passed.")
