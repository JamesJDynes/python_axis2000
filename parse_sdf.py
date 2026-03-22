import re

def parse_sdf(dummy, verbose=False):
    """
    Parses a string representation of a structure into a Python dictionary.
    
    This is a simplified Python conversion of the IDL function PARSE_SDF.
    It handles nested structures, strings, numbers, and simple arrays.
    
    Args:
        dummy (str): A string containing the structure definition.
        verbose (bool): If True, prints parsing progress.
        
    Returns:
        tuple: (result_dict, remaining_string)
    """
    
    s = dummy.strip()
    if not s.startswith('{'):
        print("parse_sdf: Not a structure string")
        return {}, s

    if verbose:
        print(f"parse_sdf is analysing .... {s[:50]}...")

    # Find the matching closing brace for the current structure
    brace_level = 0
    end_idx = -1
    for i, char in enumerate(s):
        if char == '{':
            brace_level += 1
        elif char == '}':
            brace_level -= 1
            if brace_level == 0:
                end_idx = i
                break
    
    if end_idx == -1:
        print("parse_sdf: Unmatched braces.")
        return {}, s

    # Content is between the first { and its matching }
    content = s[1:end_idx].strip()
    # The rest of the string to be returned
    remaining_string = s[end_idx+1:].strip().lstrip(';')
    
    result_dict = {}
    
    # Use regex to split by ';' but not inside nested structures or arrays
    # This is a complex parsing task. A simple split by ';' is a good first step.
    # A more robust parser would be needed for complex nested cases.
    # Let's try a simplified regex approach.
    
    # This regex is a simplification and might fail on complex nesting.
    # It splits on semicolons that are not inside parentheses or braces.
    parts = re.split(r';(?![^{}]*\})', content)

    for part in parts:
        part = part.strip()
        if not part: continue
        
        if '=' not in part: continue
        
        name, value_str = [p.strip() for p in part.split('=', 1)]
        
        if verbose:
            print(f"  Name: {name}, Value Str: {value_str}")
            
        # --- Determine Value Type ---
        if value_str.startswith('{'):
            # Nested structure
            sub_dict, _ = parse_sdf(value_str)
            result_dict[name] = sub_dict
            
        elif value_str.startswith('"'):
            # String
            result_dict[name] = value_str.strip('"')
            
        elif value_str.startswith('('):
            # Array
            # (size, val1, val2, ...)
            arr_content = value_str.strip('()')
            arr_parts = [p.strip() for p in arr_content.split(',')]
            # First element is size, rest are values
            # For simplicity, we'll just parse the values
            try:
                # Try converting to numbers
                arr_values = [float(p) for p in arr_parts[1:]]
                result_dict[name] = arr_values
            except ValueError:
                # It's an array of strings
                result_dict[name] = [p.strip('"') for p in arr_parts[1:]]
                
        else:
            # Number or Boolean
            val_lower = value_str.lower()
            if val_lower == 'true':
                result_dict[name] = True
            elif val_lower == 'false':
                result_dict[name] = False
            else:
                try:
                    # Try converting to float, then int if possible
                    f_val = float(value_str)
                    if f_val.is_integer():
                        result_dict[name] = int(f_val)
                    else:
                        result_dict[name] = f_val
                except ValueError:
                    # If all else fails, treat as a string
                    result_dict[name] = value_str
                    
    return result_dict, remaining_string

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing parse_sdf ---")
    
    test_string = '{ Name = "Energy"; Min = 285; Max = 322; Points = (3, 285, 286, 287); Nested = { Val = 1.5; Flag = true; }; };'
    
    parsed, remaining = parse_sdf(test_string, verbose=True)
    
    print("\n--- Parsed Dictionary ---")
    import json
    print(json.dumps(parsed, indent=2))
    
    print(f"\nRemaining string: '{remaining}'")
    
    # Verification
    assert parsed['Name'] == 'Energy'
    assert parsed['Max'] == 322
    assert parsed['Points'] == [285.0, 286.0, 287.0]
    assert parsed['Nested']['Val'] == 1.5
    assert parsed['Nested']['Flag'] is True
    
    print("\nTest passed.")
