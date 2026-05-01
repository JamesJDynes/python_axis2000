def set_digits(input_string, ndigits):
    """
    Sets the number of decimal digits in a floating point number which is
    assumed to be the last word of a string.

    This is a Python conversion of the IDL procedure SET_DIGITS.

    Args:
        input_string (str): The string to be modified (e.g., 'Value = 1.23456').
        ndigits (int): The number of decimal digits to format the number to.

    Returns:
        str: The modified string, or the original string if the last word
             is not a valid number.
    """
    # Split the string into words. .split() handles multiple spaces.
    words = input_string.split()
    
    if not words:
        return "" # Return empty if input is empty

    try:
        # Assume the last word is the number
        last_word = words[-1]
        value = float(last_word)
        
        # Format the number to the specified number of decimal places
        formatted_value = f'{value:.{ndigits}f}'
        
        # Replace the last word and join the string back together
        words[-1] = formatted_value
        return ' '.join(words)
        
    except ValueError:
        # If the last word can't be converted to a float,
        # return the original string without modification.
        print(f"Warning: Last word '{words[-1]}' is not a number. Returning original string.")
        return input_string

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing set_digits ---")

    # --- Test 1: Original example ---
    print("\n1. Testing original example...")
    str1 = 'Value = 1.23456'
    result1 = set_digits(str1, 2)
    expected1 = 'Value = 1.23'
    print(f"  Input:  '{str1}', ndigits=2")
    print(f"  Result: '{result1}'")
    assert result1 == expected1
    print("  Test 1 passed.")

    # --- Test 2: More digits before decimal ---
    print("\n2. Testing with a larger number...")
    str2 = 'Another value is 123.456789'
    result2 = set_digits(str2, 3)
    expected2 = 'Another value is 123.457' # Note the rounding
    print(f"  Input:  '{str2}', ndigits=3")
    print(f"  Result: '{result2}'")
    assert result2 == expected2
    print("  Test 2 passed.")

    # --- Test 3: Last word is not a number ---
    print("\n3. Testing with non-numeric last word...")
    str3 = 'This string ends with text'
    result3 = set_digits(str3, 2)
    expected3 = str3
    print(f"  Input:  '{str3}', ndigits=2")
    print(f"  Result: '{result3}'")
    assert result3 == expected3
    print("  Test 3 passed.")

    # --- Test 4: Integer input ---
    print("\n4. Testing with an integer to be formatted...")
    str4 = 'Integer value: 50'
    result4 = set_digits(str4, 4)
    expected4 = 'Integer value: 50.0000'
    print(f"  Input:  '{str4}', ndigits=4")
    print(f"  Result: '{result4}'")
    assert result4 == expected4
    print("  Test 4 passed.")

    print("\nTest complete.")
