def join_string(input_list, delimiter=' ', header='', footer=''):
    """
    Joins the elements of a list of strings into a single scalar string,
    with the original elements separated by a user-specified delimiter.
    
    This is a Python conversion of the IDL function JOIN_STRING.
    
    Args:
        input_list (list): The list of strings to be joined.
        delimiter (str): A string containing the delimiter between words.
                         Defaults to a single space.
        header (str): A string containing characters to precede the first element.
                      Defaults to an empty string.
        footer (str): A string containing characters to follow the last element.
                      Defaults to an empty string.
                      
    Returns:
        str: The scalar string containing the joined result.
    """
    
    # Ensure input is a list of strings
    if not isinstance(input_list, (list, tuple)):
        # If a single string is passed, treat it as a list with one item
        if isinstance(input_list, str):
            input_list = [input_list]
        else:
            raise TypeError("Input must be a list or tuple of strings.")
            
    # Python's str.join() method is the direct equivalent and is highly efficient.
    # It joins the elements of an iterable with the string it's called on.
    
    # 1. Join the main list of strings
    joined_body = delimiter.join(map(str, input_list))
    
    # 2. Add the header and footer
    result = f"{header}{joined_body}{footer}"
    
    return result

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing join_string ---")
    
    # Test case 1: Simple join with default delimiter
    test_list1 = ['Hello', 'world']
    result1 = join_string(test_list1)
    print(f"Input: {test_list1} -> Result: '{result1}'")
    assert result1 == "Hello world"
    
    # Test case 2: Join with a custom delimiter
    test_list2 = ['apple', 'banana', 'cherry']
    result2 = join_string(test_list2, delimiter=', ')
    print(f"Input: {test_list2}, Delimiter: ', ' -> Result: '{result2}'")
    assert result2 == "apple, banana, cherry"
    
    # Test case 3: Join with header and footer
    test_list3 = ['one', 'two', 'three']
    result3 = join_string(test_list3, delimiter='-', header='Start->', footer='<-End')
    print(f"Input: {test_list3} with header/footer -> Result: '{result3}'")
    assert result3 == "Start->one-two-three<-End"
    
    # Test case 4: Join with a single item list
    test_list4 = ['single']
    result4 = join_string(test_list4, delimiter=',')
    print(f"Input: {test_list4} -> Result: '{result4}'")
    assert result4 == "single"
    
    # Test case 5: Join with an empty list
    test_list5 = []
    result5 = join_string(test_list5)
    print(f"Input: {test_list5} -> Result: '{result5}'")
    assert result5 == ""
    
    print("\nAll tests passed.")
