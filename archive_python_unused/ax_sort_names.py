import re

def natural_sort_key(s):
    """
    A key function for sorting strings in a 'natural' order.
    It splits the string into text and number parts, so that
    'file10' comes after 'file2'.
    
    Args:
        s (str): The string to generate a key for.
        
    Returns:
        list: A list of strings and integers.
    """
    return [int(text) if text.isdigit() else text.lower() for text in re.split('([0-9]+)', s)]

def ax_sort_names(filename_list, numbers=False):
    """
    Sorts a list of filenames by sequence number in a natural order.
    
    This is a Python conversion of the IDL function AX_SORT_NAMES.
    The original had complex logic for different filename conventions.
    This version uses a more general "natural sort" approach which is
    more robust and handles many conventions automatically.
    
    Args:
        filename_list (list): A list of strings (filenames).
        numbers (bool): If True, returns the extracted numbers instead of
                        the sorted filenames.
                        
    Returns:
        list: The sorted list of filenames, or a list of the extracted numbers.
    """
    
    if not isinstance(filename_list, (list, tuple)):
        return filename_list # Return as-is if not a list
        
    if numbers:
        # Extract the last number from each filename for the return value
        numbs = []
        for name in filename_list:
            # Find all numbers in the string and take the last one
            found_numbers = re.findall(r'\d+', name)
            if found_numbers:
                numbs.append(int(found_numbers[-1]))
            else:
                numbs.append(0) # Default if no number is found
        return numbs
    else:
        # Sort the list using the natural sort key
        return sorted(filename_list, key=natural_sort_key)

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_sort_names ---")
    
    # Create a list of filenames in a jumbled order
    test_list = [
        "file_img10.txt",
        "file_img2.txt",
        "file_img1.txt",
        "scan#005.dat",
        "scan#100.dat",
        "a090306033_a000.xim",
        "a090306033_a010.xim",
        "a090306033_a002.xim",
    ]
    
    print("\nOriginal list:")
    for item in test_list:
        print(f"  {item}")
        
    # --- Test 1: Sort the filenames ---
    sorted_list = ax_sort_names(test_list)
    
    print("\nSorted list (natural order):")
    for item in sorted_list:
        print(f"  {item}")
        
    # Verify the order
    assert sorted_list[0] == "a090306033_a000.xim"
    assert sorted_list[1] == "a090306033_a002.xim"
    assert sorted_list[2] == "a090306033_a010.xim"
    assert sorted_list[3] == "file_img1.txt"
    assert sorted_list[4] == "file_img2.txt"
    assert sorted_list[5] == "file_img10.txt"
    assert sorted_list[6] == "scan#005.dat"
    assert sorted_list[7] == "scan#100.dat"
    
    print("\nFilename sort test PASSED.")
    
    # --- Test 2: Return the numbers ---
    extracted_numbers = ax_sort_names(test_list, numbers=True)
    
    print(f"\nExtracted numbers (from original list order): {extracted_numbers}")
    
    # Verify the extracted numbers
    assert extracted_numbers == [10, 2, 1, 5, 100, 0, 10, 2]
    
    print("Number extraction test PASSED.")
    
    print("\nAll tests passed.")
