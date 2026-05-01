import numpy as np
from scipy.ndimage import zoom

def ax_mesh(struct1, struct2, mode, first=False):
    """
    Interpolates one or two datasets to a common grid.
    This is a Python conversion of the IDL procedure AX_MESH.
    
    Args:
        struct1 (dict): The first data structure (spectrum or image).
        struct2 (dict): The second data structure.
        mode (int): 1 for 1D (spectra), 2 for 2D (images).
        first (bool): If True, forces the grid to match struct1.
        
    Returns:
        int: 1 on success, 0 on failure. The input structures are modified in place.
    """
    
    if mode == 1:  # 1D Spectra
        try:
            # Determine overlap
            x1_min, x1_max = np.min(struct1['x']), np.max(struct1['x'])
            x2_min, x2_max = np.min(struct2['x']), np.max(struct2['x'])
            
            common_min = max(x1_min, x2_min)
            common_max = min(x1_max, x2_max)
            
            if common_min >= common_max:
                print("Error: No overlapping region found for meshing.")
                return 0
                
            # Determine the new grid
            if first:
                # Use the grid of the first spectrum within the common range
                new_x = struct1['x'][(struct1['x'] >= common_min) & (struct1['x'] <= common_max)]
            else:
                # Use the finer grid in the common range
                step1 = np.mean(np.diff(struct1['x']))
                step2 = np.mean(np.diff(struct2['x']))
                finer_step = min(abs(step1), abs(step2))
                new_x = np.arange(common_min, common_max, finer_step)

            if len(new_x) < 2:
                print("Error: Common grid has fewer than 2 points.")
                return 0

            # Interpolate both spectra onto the new grid
            struct1['d'] = np.interp(new_x, struct1['x'], struct1['d'])
            struct2['d'] = np.interp(new_x, struct2['x'], struct2['d'])
            
            # Update both structures to the new common grid
            struct1['x'] = new_x
            struct2['x'] = new_x
            
            return 1
            
        except Exception as e:
            print(f"Error during 1D meshing: {e}")
            return 0
            
    elif mode == 2:  # 2D Images
        try:
            shape1 = struct1['d'].shape
            shape2 = struct2['d'].shape
            
            if shape1 == shape2:
                return 1  # Already on the same grid
                
            print(f"Meshing 2D images from {shape2} to {shape1}")
            
            # Calculate zoom factors (for y and x axes)
            zoom_factors = np.array(shape1) / np.array(shape2)
            
            # Resample struct2 to match struct1's dimensions using cubic interpolation
            struct2['d'] = zoom(struct2['d'], zoom_factors, order=3)
            
            # Update axes of struct2 to match struct1
            struct2['x'] = struct1['x']
            struct2['y'] = struct1['y']
            
            return 1
            
        except Exception as e:
            print(f"Error during 2D meshing: {e}")
            return 0
            
    else:
        print(f"Error: Invalid mode {mode}. Use 1 for 1D or 2 for 2D.")
        return 0

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing ax_mesh ---")
    
    # Test 1: 1D Spectra
    print("\n1. Testing 1D Meshing...")
    spec1 = {'x': np.arange(10.0), 'd': np.arange(10.0)**2}
    spec2 = {'x': np.arange(0.5, 10.5, 1.0), 'd': np.sin(np.arange(0.5, 10.5, 1.0))}
    
    print(f"Original lengths: {len(spec1['x'])}, {len(spec2['x'])}")
    
    success = ax_mesh(spec1, spec2, 1)
    
    if success:
        print("1D Meshing successful.")
        print(f"New lengths: {len(spec1['x'])}, {len(spec2['x'])}")
        assert len(spec1['x']) == len(spec2['x'])
    else:
        print("1D Meshing failed.")
        
    # Test 2: 2D Images
    print("\n2. Testing 2D Meshing...")
    img1 = {'x': np.arange(100), 'y': np.arange(100), 'd': np.zeros((100, 100))}
    img2 = {'x': np.arange(50), 'y': np.arange(50), 'd': np.ones((50, 50))}
    
    print(f"Original shapes: {img1['d'].shape}, {img2['d'].shape}")
    
    success_2d = ax_mesh(img1, img2, 2)
    
    if success_2d:
        print("2D Meshing successful.")
        print(f"New shape of img2: {img2['d'].shape}")
        assert img1['d'].shape == img2['d'].shape
    else:
        print("2D Meshing failed.")
        
    print("\nAll tests complete.")
