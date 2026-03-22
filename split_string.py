import re

def split_string(input_string, delimiter=None):
    """
    Splits a string into its delimited components.
    
    This is a Python conversion of the IDL function SPLIT_STRING.
    
    :param input_string: The string to be split.
    :param delimiter: A string containing the delimiter between words.
                      If None, splits by whitespace and handles multiple spaces.
    :return: A list of strings, where each element is a word from the input string.
    """
    
    if not isinstance(input_string, str):
        raise TypeError('Input must be a scalar string.')

    # If no delimiter is specified, use Python's default split()
    # which handles multiple spaces and leading/trailing whitespace.
    if delimiter is None:
        return input_string.split()
        
    if not isinstance(delimiter, str):
        raise TypeError('Delimiter must be a scalar string.')

    # Python's string.split() method is perfect for this.
    # The original IDL code was a manual implementation of what .split() does.
    result = input_string.split(delimiter)
    
    return result

if __name__ == "__main__":
    # --- Test Cases ---
    
    print("--- Test 1: Default delimiter (whitespace) ---")
    test_str1 = "   Hello    world this is a test  "
    print(f"Input: '{test_str1}'")
    print("Output:", split_string(test_str1))
    # Expected: ['Hello', 'world', 'this', 'is', 'a', 'test']
    
    print("\n--- Test 2: Custom delimiter ', ' ---")
    test_str2 = "Hello, world, this, is, a, test"
    print(f"Input: '{test_str2}'")
    print("Output:", split_string(test_str2, delimiter=', '))
    # Expected: ['Hello', 'world', 'this', 'is', 'a', 'test']
    
    print("\n--- Test 3: Delimiter at the start ---")
    test_str3 = ",Hello,world"
    print(f"Input: '{test_str3}'")
    print("Output:", split_string(test_str3, delimiter=','))
    # Expected: ['', 'Hello', 'world']
    
    print("\n--- Test 4: No delimiter found ---")
    test_str4 = "singleword"
    print(f"Input: '{test_str4}'")
    print("Output:", split_string(test_str4, delimiter=','))
    # Expected: ['singleword']
    
    print("\n--- Test 5: Multi-character delimiter ---")
    test_str5 = "one<->two<->three"
    print(f"Input: '{test_str5}'")
    print("Output:", split_string(test_str5, delimiter='<->'))
    # Expected: ['one', 'two', 'three']
