import numpy as np

def histo_wrap(data, omin, omax, nbins):
    """
    A wrapper for the numpy.histogram function that returns the bin centers
    and bin edges in addition to the histogram itself.

    This is a Python conversion of the IDL procedure histo_wrap.

    Args:
        data (np.ndarray): The input data vector.
        omin (float): The lower end of the histogram range.
        omax (float): The upper end of the histogram range.
        nbins (int): The number of bins.

    Returns:
        tuple: (hx, bin_edges, bin_cntrs)
               - hx (np.ndarray): The values of the histogram.
               - bin_edges (np.ndarray): The nbins+1 edges of the bins.
               - bin_cntrs (np.ndarray): The nbins centers of the bins.
    """
    # Use numpy.histogram to do the core work.
    # It returns the histogram counts and the bin edges.
    hx, bin_edges = np.histogram(data, bins=int(nbins), range=(omin, omax))

    # Calculate the bin centers from the edges.
    # The center of each bin is the average of its two edges.
    bin_cntrs = (bin_edges[:-1] + bin_edges[1:]) / 2.0

    return hx, bin_edges, bin_cntrs

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing histo_wrap ---")

    # Create some sample data (e.g., a normal distribution)
    sample_data = np.random.randn(10000)

    # Define histogram parameters
    data_min = -4.0
    data_max = 4.0
    num_bins = 50

    # Run the function
    hist_counts, edges, centers = histo_wrap(sample_data, data_min, data_max, num_bins)

    # --- Verification ---
    print(f"Number of bins: {num_bins}")
    print(f"Histogram counts array shape: {hist_counts.shape}")
    print(f"Bin edges array shape: {edges.shape}")
    print(f"Bin centers array shape: {centers.shape}")

    # Check shapes
    assert hist_counts.shape == (num_bins,)
    assert edges.shape == (num_bins + 1,)
    assert centers.shape == (num_bins,)

    # Check ranges
    assert np.isclose(edges[0], data_min)
    assert np.isclose(edges[-1], data_max)

    # Check total counts
    # Should be <= total number of points because of the specified range
    assert np.sum(hist_counts) <= 10000

    print("\nTest passed.")

    # Optional: Visual test
    try:
        import matplotlib.pyplot as plt
        plt.figure(figsize=(8, 6))
        # Plot using the calculated centers and counts
        plt.bar(centers, hist_counts, width=(edges[1]-edges[0]), edgecolor='black')
        plt.title("Histogram from histo_wrap")
        plt.xlabel("Value")
        plt.ylabel("Frequency")
        plt.show()
    except ImportError:
        print("\nMatplotlib not found. Skipping visual test.")
