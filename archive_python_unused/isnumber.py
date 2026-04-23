def is_number(s):
    """
    Checks if a string can be interpreted as a number (integer or float).
    
    This is a Python conversion of the IDL function ISNUMBER.
    
    Args:
        s (str): The string to check.
        
    Returns:
        bool: True if the string is a number, False otherwise.
    """
    if not isinstance(s, str):
        return False
        
    # An empty string is not a number
    if not s.strip():
        return False
        
    # The most Pythonic way to check if a string can be a number is to
    # try converting it and catch the exception if it fails.
    try:
        float(s)
        return True
    except ValueError:
        return False

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing is_number ---")
    
    test_cases = {
        "123": True,
        "-45.6": True,
        "1.2e3": True,
        "-.5E-2": True,
        "abc": False,
        "12a": False,
        "  ": False,
        "": False,
        "1,000": False, # Commas are not handled by float()
        "+100": True
    }
    
    all_passed = True
    for test_string, expected_result in test_cases.items():
        result = is_number(test_string)
        status = "PASSED" if result == expected_result else "FAILED"
        if result != expected_result:
            all_passed = False
        print(f"'{test_string}': {result} (Expected: {expected_result}) -> {status}")
        
    if all_passed:
        print("\nAll tests passed.")
    else:
        print("\nSome tests failed.")
