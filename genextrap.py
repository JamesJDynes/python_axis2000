import numpy as np

def average_val(arr, val):
    """
    A placeholder/interpretation of the IDL averageval function.
    
    The name suggests it might find an average value around a certain point.
    However, without the source code for averageval, a standard interpolation
    is the most likely and useful interpretation in this context.
    
    This function will perform linear interpolation and clamp the edges for
    extrapolation.
    
    Args:
        arr (np.ndarray): A 2D array where arr[0,:] is X and arr[1,:] is Y.
        val (float): The X-value at which to interpolate/extrapolate.
        
    Returns:
        float: The interpolated or extrapolated Y-value.
    """
    
    x_coords = arr[0, :]
    y_coords = arr[1, :]
    
    # np.interp handles interpolation and clamps to edge values for extrapolation
    return np.interp(val, x_coords, y_coords)

def gen_extrap(en=None, spec_data=None):
    """
    Extrapolates/interpolates a spectrum from known points to a new energy scale.
    
    This is a Python conversion of the IDL function GENEXTRAP.
    
    Args:
        en (np.ndarray): 1D array of the new energy scale.
        spec_data (np.ndarray): 2D array where spec_data[0,:] is the original
                                energy axis and spec_data[1,:] is the original
                                spectral data.
                                
    Returns:
        np.ndarray: The spectral data on the new energy scale.
    """
    
    if en is None or spec_data is None:
        print("Error: Both 'en' (new energy axis) and 'spec_data' must be provided.")
        return None
        
    if spec_data.shape[0] != 2:
        print("Error: 'spec_data' must be a 2xN array.")
        return None
        
    # The original IDL code iterates and calls `averageval` for each point.
    # This is inefficient. A single call to np.interp will do this for the
    # entire array, which is much more Pythonic and faster.
    
    ans = np.interp(en, spec_data[0, :], spec_data[1, :])
    
    return ans

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing gen_extrap ---")
    
    # 1. Define original spectral data
    # A simple peak
    original_energies = np.array([10, 20, 30, 40, 50])
    original_data = np.array([1, 5, 10, 5, 1])
    spec_data_arr = np.vstack([original_energies, original_data])
    
    # 2. Define new energy axis that requires interpolation and extrapolation
    new_energies = np.array([5, 15, 25, 35, 45, 55])
    
    # 3. Run the function
    result_data = gen_extrap(en=new_energies, spec_data=spec_data_arr)
    
    print(f"Original Energies: {spec_data_arr[0, :]}")
    print(f"Original Data:     {spec_data_arr[1, :]}")
    print(f"New Energies:      {new_energies}")
    print(f"Result Data:       {np.round(result_data, 2)}")
    
    # 4. Verify results
    # Extrapolation (low): en=5 should be clamped to the value at 10, which is 1.
    assert np.isclose(result_data[0], 1.0)
    
    # Interpolation: en=15 should be halfway between 1 and 5, which is 3.
    assert np.isclose(result_data[1], 3.0)
    
    # Interpolation: en=25 should be halfway between 5 and 10, which is 7.5.
    assert np.isclose(result_data[2], 7.5)
    
    # Extrapolation (high): en=55 should be clamped to the value at 50, which is 1.
    assert np.isclose(result_data[5], 1.0)
    
    print("\nAll tests passed.")
