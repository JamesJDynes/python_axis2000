import numpy as np

def stag(s, tags):
    """
    Checks for the existence of one or more specified structure fields (keys).

    This is a Python conversion of the IDL function STAG.

    Args:
        s (dict): The dictionary (structure) to check.
        tags (str or list of str): The tag(s) or key(s) to check for.

    Returns:
        bool or np.ndarray: True/False if a single tag is provided, or a boolean
                            array if multiple tags are provided.
                            Returns False/None if input is not a dict.
    """
    if not isinstance(s, dict):
        print("Error: Input is not a dictionary (structure).")
        return False

    # Get all keys from the dictionary and convert to lowercase for case-insensitive check
    # IDL structures are case-insensitive regarding tag names.
    s_keys = {k.lower() for k in s.keys()}

    # Handle single tag input
    if isinstance(tags, str):
        return tags.lower() in s_keys

    # Handle list/array of tags
    if isinstance(tags, (list, tuple, np.ndarray)):
        results = np.array([t.lower() in s_keys for t in tags], dtype=bool)
        return results

    return False

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stag ---")

    # Create a dummy structure (dictionary)
    dummy_struct = {
        'Name': 'Test',
        'Value': 100,
        'Data': [1, 2, 3]
    }

    # Test 1: Single existing tag (case insensitive)
    print("\n1. Testing single existing tag ('name')...")
    res1 = stag(dummy_struct, 'name')
    print(f"  Result: {res1}")
    assert res1 is True
    print("  Test 1 passed.")

    # Test 2: Single non-existing tag
    print("\n2. Testing single non-existing tag ('missing')...")
    res2 = stag(dummy_struct, 'missing')
    print(f"  Result: {res2}")
    assert res2 is False
    print("  Test 2 passed.")

    # Test 3: Multiple tags
    print("\n3. Testing multiple tags (['value', 'missing', 'DATA'])...")
    tags_to_check = ['value', 'missing', 'DATA']
    res3 = stag(dummy_struct, tags_to_check)
    print(f"  Result: {res3}")
    expected = np.array([True, False, True])
    assert np.array_equal(res3, expected)
    print("  Test 3 passed.")

    # Test 4: Invalid input
    print("\n4. Testing invalid input (not a dict)...")
    res4 = stag("not a dict", 'name')
    assert res4 is False
    print("  Test 4 passed.")

    print("\nTest complete.")
