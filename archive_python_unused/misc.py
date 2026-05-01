import os
import time
import numpy as np
from scipy.ndimage import zoom

# Placeholder for common state and helper functions if needed
# from axis_com import AXIS_STATE
# def get_num(...): ...

def ax_sep():
    """
    Returns the OS-specific path separator ('/' or '\\').
    Equivalent to IDL's ax_sep.
    """
    return os.sep

def ax_name(filepath):
    """
    Splits a full file path into its three components: directory, name, and extension.
    Equivalent to IDL's ax_name.
    
    :param filepath: The full path to the file.
    :return: A list containing [directory, filename_without_ext, extension_without_dot].
    """
    directory, filename = os.path.split(filepath)
    name, ext = os.path.splitext(filename)
    return [directory, name, ext.lstrip('.')]

def ax_order(data_struct):
    """
    Reorders a 2D array (image) if the x or y axis is decreasing.
    Equivalent to IDL's ax_order.
    
    :param data_struct: A dictionary representing the data.
    :return: The modified data structure.
    """
    if 'd' not in data_struct or data_struct['d'].ndim != 2:
        return data_struct

    # Check and flip X-axis (columns)
    if data_struct['x'][1] < data_struct['x'][0]:
        print("Reversing X-axis order.")
        data_struct['x'] = data_struct['x'][::-1]
        data_struct['d'] = np.fliplr(data_struct['d'])

    # Check and flip Y-axis (rows)
    if data_struct['y'][1] < data_struct['y'][0]:
        print("Reversing Y-axis order.")
        data_struct['y'] = data_struct['y'][::-1]
        data_struct['d'] = np.flipud(data_struct['d'])
        
    return data_struct

def ax_wait(seconds=0.2):
    """
    Pauses execution for a specified duration.
    Equivalent to IDL's ax_wait.
    """
    time.sleep(seconds)

def ax_sort_mono(spc, axis=False):
    """
    Sorts a 1D spectrum to ensure the x-axis is monotonically increasing.
    Equivalent to IDL's ax_sort_mono.
    
    :param spc: A dictionary representing the 1D spectrum.
    :return: The sorted data structure.
    """
    if 'x' not in spc or 'd' not in spc:
        return spc
        
    # Check if sorting is needed
    if np.all(np.diff(spc['x']) >= 0):
        return spc
        
    print("Sorting spectrum to be monotonic...")
    sort_indices = np.argsort(spc['x'])
    
    spc['x'] = spc['x'][sort_indices]
    spc['d'] = spc['d'][sort_indices]
    
    if 'dn' in spc and spc['dn'] is not None:
        spc['dn'] = spc['dn'][sort_indices]
        
    return spc

def ax_histogram(data, n_bins=100):
    """
    Computes the histogram of an array.
    Wrapper for numpy.histogram, returning data in a format similar to the IDL version.
    
    :param data: Input data array.
    :param n_bins: Number of bins in the histogram.
    :return: A 2D numpy array where [0,:] are bin centers and [1,:] are counts.
    """
    counts, bin_edges = np.histogram(data, bins=n_bins)
    bin_centers = (bin_edges[:-1] + bin_edges[1:]) / 2
    return np.vstack([bin_centers, counts])

def ax_interp(data_struct):
    """
    Resamples a spectrum or image to a new grid defined by user input.
    Equivalent to IDL's ax_interp.
    """
    # This function requires user input, so it's mocked here.
    # In the full app, it would use get_num from a dialog helper.
    print("ax_interp requires user input and is complex to fully implement standalone.")
    print("It would resize the data based on new dimensions/step sizes.")
    return data_struct

def ax_mesh(struct1, struct2, mode, first=False):
    """
    Interpolates one or two datasets to a common grid.
    Equivalent to IDL's ax_mesh.
    
    :param struct1: The first data structure (spectrum or image).
    :param struct2: The second data structure.
    :param mode: 1 for 1D (spectra), 2 for 2D (images).
    :param first: If True, forces the grid to match struct1.
    :return: 1 on success, 0 on failure.
    """
    if mode == 1: # 1D Spectra
        # Determine overlap
        x1_min, x1_max = struct1['x'].min(), struct1['x'].max()
        x2_min, x2_max = struct2['x'].min(), struct2['x'].max()
        
        common_min = max(x1_min, x2_min)
        common_max = min(x1_max, x2_max)
        
        if common_min >= common_max:
            print("Error: No overlapping region found for meshing.")
            return 0
            
        # Determine grid
        if first:
            new_x = struct1['x']
        else:
            # Use the finer grid in the common range
            step1 = np.mean(np.diff(struct1['x']))
            step2 = np.mean(np.diff(struct2['x']))
            finer_step = min(step1, step2)
            new_x = np.arange(common_min, common_max, finer_step)

        # Interpolate both onto the new grid
        struct1['d'] = np.interp(new_x, struct1['x'], struct1['d'])
        struct2['d'] = np.interp(new_x, struct2['x'], struct2['d'])
        struct1['x'] = new_x
        struct2['x'] = new_x
        
        return 1
        
    elif mode == 2: # 2D Images
        # 2D meshing is more complex. CONGRID in IDL is powerful.
        # A simple approach is to resize one image to match the other's shape.
        shape1 = struct1['d'].shape
        shape2 = struct2['d'].shape
        
        if shape1 == shape2:
            return 1 # Already on the same grid
            
        print(f"Meshing 2D images from {shape2} to {shape1}")
        zoom_factors = np.array(shape1) / np.array(shape2)
        
        # Resample struct2 to match struct1's dimensions
        struct2['d'] = zoom(struct2['d'], zoom_factors, order=1) # order=1 for bilinear
        struct2['x'] = struct1['x']
        struct2['y'] = struct1['y']
        
        return 1
        
    return 0

if __name__ == "__main__":
    print("--- Testing misc.py functions ---")

    # Test ax_name
    path = "/path/to/some/file.txt"
    print(f"ax_name('{path}') -> {ax_name(path)}")

    # Test ax_order
    x_rev = np.array([3, 2, 1])
    y_rev = np.array([3, 2, 1])
    d_rev = np.array([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
    test_struct = {'t': '2d', 'x': x_rev, 'y': y_rev, 'd': d_rev}
    ordered_struct = ax_order(test_struct)
    print(f"ax_order original x: {x_rev}, ordered x: {ordered_struct['x']}")
    print(f"ax_order original d[0,0]: {d_rev[0,0]}, ordered d[0,0]: {ordered_struct['d'][0,0]}")

    # Test ax_sort_mono
    x_unsorted = np.array([3, 1, 2])
    d_unsorted = np.array([10, 20, 30])
    spec_unsorted = {'t': '1d', 'x': x_unsorted, 'd': d_unsorted}
    sorted_spec = ax_sort_mono(spec_unsorted)
    print(f"ax_sort_mono original x: {x_unsorted}, sorted x: {sorted_spec['x']}")
    print(f"ax_sort_mono original d: {d_unsorted}, sorted d: {sorted_spec['d']}")

    # Test ax_histogram
    data_for_hist = np.random.randn(1000)
    hist_result = ax_histogram(data_for_hist, n_bins=10)
    print(f"ax_histogram output shape: {hist_result.shape}")
    
    # Test ax_mesh (1D)
    spec1 = {'x': np.arange(10), 'd': np.arange(10)}
    spec2 = {'x': np.arange(0.5, 10.5, 1.0), 'd': np.arange(10)*2}
    success = ax_mesh(spec1, spec2, 1)
    print(f"ax_mesh 1D success: {success}, new length: {len(spec1['x'])}")
    
    print("\nAll tests complete.")
