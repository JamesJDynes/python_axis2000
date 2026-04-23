import re

def parse_composition(strdat):
    """
    Parses a string containing chemical composition data and returns the
    number of H, C, N, O, S, and P atoms.
    
    This is a Python conversion of the IDL function ParseComposition.
    
    Args:
        strdat (str): A string with the composition in standard periodic
                      table notation (e.g., "C6H12O6").
                      
    Returns:
        dict: A dictionary with the counts for each element.
    """
    
    # The IDL code manually iterates through the string.
    # A more robust and Pythonic way is to use regular expressions.
    
    # This regex finds an element symbol (C, N, O, H, S, P)
    # followed by an optional number.
    # [A-Z][a-z]? matches an element symbol (e.g., C, Na)
    # (\d*) matches zero or more digits that follow.
    pattern = r'([A-Z][a-z]?)(\d*)'
    
    # Find all matches in the input string
    matches = re.findall(pattern, strdat)
    
    # Initialize composition dictionary
    comp = {
        'carbon': 0,
        'nitrogen': 0,
        'oxygen': 0,
        'hydrogen': 0,
        'sulphur': 0,
        'phosphorus': 0
    }
    
    element_map = {
        'C': 'carbon',
        'N': 'nitrogen',
        'O': 'oxygen',
        'H': 'hydrogen',
        'S': 'sulphur',
        'P': 'phosphorus'
    }
    
    for element, count_str in matches:
        # If count is not specified, it's 1
        count = int(count_str) if count_str else 1
        
        if element in element_map:
            comp[element_map[element]] += count
            
    return comp

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing parse_composition ---")
    
    # Test case 1: Glucose
    formula1 = "C6H12O6"
    result1 = parse_composition(formula1)
    print(f"Formula: {formula1} -> Result: {result1}")
    assert result1['carbon'] == 6
    assert result1['hydrogen'] == 12
    assert result1['oxygen'] == 6
    
    # Test case 2: Alanine (with implicit counts)
    formula2 = "C3H7NO2"
    result2 = parse_composition(formula2)
    print(f"Formula: {formula2} -> Result: {result2}")
    assert result2['carbon'] == 3
    assert result2['hydrogen'] == 7
    assert result2['nitrogen'] == 1
    assert result2['oxygen'] == 2
    
    # Test case 3: A mix including S and P
    formula3 = "H2SO4P"
    result3 = parse_composition(formula3)
    print(f"Formula: {formula3} -> Result: {result3}")
    assert result3['hydrogen'] == 2
    assert result3['sulphur'] == 1
    assert result3['oxygen'] == 4
    assert result3['phosphorus'] == 1
    
    print("\nAll tests passed.")
