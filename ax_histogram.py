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

def ax_histogram(data, n_bins=None, min_val=None, max_val=None, binsize=None):
    """
    Computes the histogram of an array and returns it as a 2-row array.
    
    This is a Python conversion of the IDL function AX_HISTOGRAM, which was
    a wrapper around IDL's HISTOGRAM function.
    
    Args:
        data (np.ndarray): Input data array.
        n_bins (int, optional): The number of bins.
        min_val (float, optional): The lower range of the histogram.
        max_val (float, optional): The upper range of the histogram.
        binsize (float, optional): The size of each bin.
        
    Returns:
        np.ndarray: A 2D numpy array where [0,:] are bin centers and [1,:] are counts.
    """
    
    # If data is empty or all NaNs, return empty structure
    if data is None or np.all(np.isnan(data)):
        return np.array([[], []])

    # Determine histogram range
    if min_val is None:
        min_val = np.nanmin(data)
    if max_val is None:
        max_val = np.nanmax(data)
        
    # Determine number of bins if not specified
    if n_bins is None:
        if binsize is not None:
            n_bins = int(np.ceil((max_val - min_val) / binsize))
        else:
            n_bins = 100 # Default number of bins
            
    if n_bins == 0:
        return np.array([[], []])

    # Calculate histogram using numpy
    counts, bin_edges = np.histogram(data, bins=n_bins, range=(min_val, max_val))
    
    # Calculate bin centers
    # The original IDL code used the LOCATIONS keyword, which returns the starting
    # value of each bin. To get the center, we add half a binsize.
    actual_binsize = (bin_edges[1] - bin_edges[0])
    bin_centers = bin_edges[:-1] + actual_binsize / 2.0
    
    # Stack into a 2-row array to match the IDL function's output format
    return np.vstack([bin_centers, counts])

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_histogram ---")
    
    # Create some dummy data (e.g., a normal distribution)
    test_data = np.random.normal(loc=50, scale=10, size=1000)
    
    # Test 1: Basic usage
    hist_result = ax_histogram(test_data, n_bins=20)
    
    print("\nTest 1: Basic histogram with 20 bins")
    print(f"Output shape: {hist_result.shape}")
    print("Bin Centers:", hist_result[0, :5])
    print("Counts:     ", hist_result[1, :5])
    
    # Verify shape
    assert hist_result.shape == (2, 20)
    
    # Test 2: Using binsize
    hist_result_binsize = ax_histogram(test_data, binsize=5)
    
    print("\nTest 2: Histogram with binsize=5")
    print(f"Output shape: {hist_result_binsize.shape}")
    
    # Test 3: Display with matplotlib
    try:
        import matplotlib.pyplot as plt
        
        plt.figure(figsize=(8, 5))
        # Use the calculated bin centers and counts to plot a bar chart
        plt.bar(hist_result[0, :], hist_result[1, :], width=(hist_result[0, 1] - hist_result[0, 0]))
        plt.title("Histogram created by ax_histogram")
        plt.xlabel("Value")
        plt.ylabel("Frequency")
        plt.grid(axis='y', alpha=0.75)
        plt.show()
        
    except ImportError:
        print("\nMatplotlib not found. Cannot display plot.")
        
    print("\nAll tests complete.")
