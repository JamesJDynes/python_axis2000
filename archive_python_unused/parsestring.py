import numpy as np

def parse_string(input_string):
    """
    Splits a text string into its constituent numbers.

    Given a string which is a tab, comma, or space-delimited list of numbers,
    this function returns a NumPy array of those numbers.

    This is a Python conversion of the IDL function parseString.

    Args:
        input_string (str): The string to parse.

    Returns:
        np.ndarray or int: A NumPy array of floats if successful, or a scalar 0
                           if no numbers are found or an error occurs.
    """
    if not isinstance(input_string, str):
        return 0

    # Pre-process the string: strip whitespace, replace commas with spaces.
    s = input_string.strip().replace(',', ' ')

    # Split by any whitespace. This handles spaces, tabs, and multiple spaces.
    parts = s.split()

    # If there are no parts after splitting, return 0.
    if not parts:
        return 0

    try:
        # Use a list comprehension for a concise and efficient conversion.
        numbers = [float(p) for p in parts]
        return np.array(numbers)
    except ValueError:
        # If any part cannot be converted to a float, the whole operation fails.
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing parse_string ---")

    test_cases = {
        "1.0 2.5 -3.0": np.array([1.0, 2.5, -3.0]),
        "1,2,3,4": np.array([1., 2., 3., 4.]),
        " 1.1\t2.2, 3.3  4.4 ": np.array([1.1, 2.2, 3.3, 4.4]),
        "42.5": np.array([42.5]),
        "0": np.array([0.]),
        "1 two 3": 0,
        "": 0,
        "   ": 0,
        " , ": 0
    }

    all_passed = True
    for test_str, expected in test_cases.items():
        result = parse_string(test_str)
        
        # Custom comparison because numpy arrays need special handling
        is_correct = False
        if isinstance(expected, np.ndarray):
            if isinstance(result, np.ndarray) and np.allclose(result, expected):
                is_correct = True
        elif result == expected:
            is_correct = True
            
        status = "PASSED" if is_correct else "FAILED"
        if not is_correct:
            all_passed = False
            
        print(f"'{test_str}' -> Result: {result} (Expected: {expected}) -> {status}")

    if all_passed:
        print("\nAll tests passed.")
    else:
        print("\nSome tests failed.")
