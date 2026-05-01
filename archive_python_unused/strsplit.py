def strsplit(string, pattern=None, count=False):
    """
    Splits a string into substrings based on a delimiter.

    This is a Python conversion of the IDL function STRSPLIT.
    Python's native split() method handles this efficiently.

    Args:
        string (str): The input string to split.
        pattern (str, optional): The delimiter string. If None, splits by whitespace.
        count (bool): If True, returns a tuple (substrings, count).

    Returns:
        list or tuple: A list of substrings, or (list, count) if count=True.
    """
    if not string:
        result = []
    else:
        # Python's split() with no arguments splits by any whitespace
        # and removes empty strings from the result, which is usually desired.
        # If a pattern is provided, it splits by that specific pattern.
        if pattern is None:
            result = string.split()
        else:
            result = string.split(pattern)
            # IDL's STRSPLIT with /EXTRACT usually removes empty strings.
            # Python's split(char) keeps them (e.g. "a,,b".split(",") -> ['a', '', 'b']).
            # To match IDL's typical usage, we might want to filter empty strings,
            # but standard split is safer to return all parts.
            # Let's stick to standard python behavior for predictability.

    if count:
        return result, len(result)
    else:
        return result

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing strsplit ---")

    # Test 1: Default whitespace split
    s1 = "Hello world   this is  a test"
    res1 = strsplit(s1)
    print(f"1. Input: '{s1}'")
    print(f"   Result: {res1}")
    assert res1 == ['Hello', 'world', 'this', 'is', 'a', 'test']

    # Test 2: Comma delimiter
    s2 = "apple,banana,orange"
    res2 = strsplit(s2, pattern=",")
    print(f"2. Input: '{s2}', pattern=','")
    print(f"   Result: {res2}")
    assert res2 == ['apple', 'banana', 'orange']

    # Test 3: Count return
    res3, cnt = strsplit(s1, count=True)
    print(f"3. Count check: {cnt}")
    assert cnt == 6

    print("\nTest complete.")
