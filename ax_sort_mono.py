# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

import numpy as np

def ax_sort_mono(d, no_dup=False):
    """
    Sorts a 1D data structure by its X-axis and ensures it is monotonic
    by either removing or slightly shifting duplicate X-values.
    
    Args:
        d (dict): An aXis-compatible 1D data structure with 'x' and 'd' keys.
        no_dup (bool): If True, duplicate x-points are removed by averaging their
                       y-values. If False, duplicate x-points are shifted slightly.
                       
    Returns:
        dict: The sorted, monotonic data structure.
    """
    
    if not isinstance(d, dict) or 'x' not in d or 'd' not in d:
        print("ax_sort_mono: Input must be a structure with 'x' and 'd' keys.")
        return d
        
    x = d['x']
    y = d['d']
    
    # --- 1. Sort the data by the x-axis ---
    sort_indices = np.argsort(x)
    x_sorted = x[sort_indices]
    y_sorted = y[sort_indices]
    
    # --- 2. Find and handle duplicate x-values ---
    # Find where adjacent x-values are the same
    diffs = np.diff(x_sorted)
    duplicates = np.where(diffs == 0)[0]
    
    if len(duplicates) == 0:
        # If already sorted and monotonic, just update and return
        if np.array_equal(x, x_sorted):
            return d
        else:
            d['x'] = x_sorted
            d['d'] = y_sorted
            return d
            
    print(f"ax_sort_mono: Found {len(duplicates)} duplicate x-values.")

    if no_dup:
        # --- Remove duplicates by averaging ---
        # This is a more complex operation. We can iterate through the unique
        # values and average the corresponding y-values.
        unique_x, unique_indices = np.unique(x_sorted, return_index=True)
        
        # Use a loop for clarity, though more advanced numpy could be used
        new_y = np.zeros_like(unique_x)
        for i, ux in enumerate(unique_x):
            mask = (x_sorted == ux)
            new_y[i] = np.mean(y_sorted[mask])
            
        x_final, y_final = unique_x, new_y
        print(f"  -> Duplicates removed by averaging.")
        
    else:
        # --- Shift duplicates slightly ---
        # Calculate a small delta to shift by
        delta = 0.01 * (x_sorted[-1] - x_sorted[0]) / len(x_sorted)
        if delta == 0: delta = 1e-9 # Handle case of flat x-axis
        
        x_final = x_sorted.copy()
        # Shift the second of each pair of duplicates
        for idx in duplicates:
            x_final[idx + 1] += delta
            
        y_final = y_sorted
        print(f"  -> Duplicates shifted by a small delta.")
        
    # Update the data structure
    d_out = d.copy()
    d_out['x'] = x_final
    d_out['d'] = y_final
    
    return d_out

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_sort_mono ---")
    
    # Create a test spectrum with out-of-order and duplicate x-values
    x_test = np.array([3.0, 1.0, 5.0, 3.0, 2.0])
    y_test = np.array([30,  10,  50,  35,  20])
    test_spec = {'t': '1d', 'x': x_test, 'd': y_test}
    
    # --- Test 1: Shifting duplicates ---
    print("\n1. Testing with shifting duplicates (no_dup=False)...")
    result_shift = ax_sort_mono(test_spec.copy())
    
    print(f"Original X: {test_spec['x']}")
    print(f"Final X:    {result_shift['x']}")
    print(f"Final Y:    {result_shift['d']}")
    
    # Verify sorting and that the second '3.0' was shifted
    assert np.all(np.diff(result_shift['x']) > 0) # Should be strictly increasing
    assert len(result_shift['x']) == 5
    
    # --- Test 2: Removing duplicates ---
    print("\n2. Testing with removing duplicates (no_dup=True)...")
    result_remove = ax_sort_mono(test_spec.copy(), no_dup=True)
    
    print(f"Original X: {test_spec['x']}")
    print(f"Final X:    {result_remove['x']}")
    print(f"Final Y:    {result_remove['d']}")
    
    # Verify sorting and that the duplicate '3.0' was removed and its y-values averaged
    assert np.all(np.diff(result_remove['x']) > 0)
    assert len(result_remove['x']) == 4
    # The y-value for x=3.0 should be the average of 30 and 35
    assert result_remove['d'][2] == 32.5
    
    print("\nAll tests passed.")
