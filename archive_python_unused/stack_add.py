import numpy as np
import copy

def stack_add(s1, s2):
    """
    Adds two 3D data stacks together element-wise.

    This is a Python conversion of the IDL function STACK_ADD.

    Args:
        s1 (dict): The first aXis 3D data structure.
        s2 (dict): The second aXis 3D data structure.

    Returns:
        dict: A new aXis 3D data structure containing the sum, or None on failure.
    """
    # --- Input Validation ---
    if not isinstance(s1, dict) or s1.get('t') != '3d':
        print("Error: First input is not a valid 3D aXis structure.")
        return None
    if not isinstance(s2, dict) or s2.get('t') != '3d':
        print("Error: Second input is not a valid 3D aXis structure.")
        return None

    d1 = s1.get('d')
    d2 = s2.get('d')

    if d1 is None or d2 is None:
        print("Error: One or both data structures are missing the 'd' (data) key.")
        return None
        
    if d1.shape != d2.shape:
        print(f"Error: Data stacks have incompatible shapes: {d1.shape} and {d2.shape}")
        return None

    # --- Perform Addition ---
    print("Adding stacks...")
    
    # Create a deep copy of the first structure to inherit its axes and labels
    s_out = copy.deepcopy(s1)
    
    # Perform the element-wise addition
    s_out['d'] = d1 + d2
    
    # Create a new data label
    s_out['dl'] = f"{s1.get('dl', 'Stack1')} + {s2.get('dl', 'Stack2')}"
    
    return s_out

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing stack_add ---")

    # Create two dummy 3D aXis structures
    shape = (10, 10, 5)
    dummy_s1 = {
        't': '3d',
        'dl': 'Ones Stack',
        'x': np.arange(shape[0]),
        'y': np.arange(shape[1]),
        'z': np.arange(shape[2]),
        'd': np.ones(shape)
    }
    dummy_s2 = {
        't': '3d',
        'dl': 'Twos Stack',
        'x': np.arange(shape[0]),
        'y': np.arange(shape[1]),
        'z': np.arange(shape[2]),
        'd': np.full(shape, 2.0)
    }

    # Run the function
    result = stack_add(dummy_s1, dummy_s2)

    if result:
        print(f"\nSuccessfully added stacks.")
        print(f"  New data label: '{result['dl']}'")
        print(f"  Shape of new data: {result['d'].shape}")
        
        # Verification
        assert result['t'] == '3d'
        assert result['dl'] == 'Ones Stack + Twos Stack'
        # The sum of an array of 1s and an array of 2s should be an array of 3s
        assert np.all(result['d'] == 3.0)
        
        print("Test passed: Resulting data and label are correct.")
    else:
        print("Test failed.")

    # --- Test failure case with mismatched shapes ---
    print("\n--- Testing failure case (mismatched shapes) ---")
    dummy_s3 = copy.deepcopy(dummy_s2)
    dummy_s3['d'] = np.zeros((5, 5, 5)) # Different shape
    result_fail = stack_add(dummy_s1, dummy_s3)
    assert result_fail is None
    print("Test passed: Function correctly failed on mismatched shapes.")

    print("\nTest complete.")
