import numpy as np

def make_square(s):
    """
    Replaces a rectangular image with a square image by padding it.
    
    This is a Python conversion of the IDL procedure MAKE_SQUARE.
    The input dictionary 's' is modified in-place.
    
    Args:
        s (dict): An aXis 2D data structure.
    """
    
    if not isinstance(s, dict) or s.get('t') != '2d':
        return
        
    nx = len(s.get('x', []))
    ny = len(s.get('y', []))
    
    if nx == ny:
        return
        
    if nx == 1 or ny == 1:
        print("MAKE_SQUARE: only 1 x or y value so cannot process image.")
        return
        
    dval = np.max(s['d'])
    
    if nx > ny:
        # Extend y-dimension
        new_size = nx
        
        # New y-axis
        y_new = np.zeros(new_size)
        y_new[:ny] = s['y']
        dy = s['y'][-1] - s['y'][-2]
        y_new[ny:] = s['y'][-1] + np.arange(1, new_size - ny + 1) * dy
        
        # New data array
        d_new = np.full((new_size, new_size), dval, dtype=s['d'].dtype)
        # IDL: d(*,0:ny-1) = s.d. aXis is (nx, ny). Numpy is (ny, nx).
        # Assuming s['d'] is (nx, ny), we need to be careful.
        # Let's assume s['d'] is (nx, ny) as per aXis convention.
        d_new[:nx, :ny] = s['d']
        
        s['y'] = y_new
        s['d'] = d_new
        
    else: # ny > nx
        # Extend x-dimension
        new_size = ny
        
        # New x-axis
        x_new = np.zeros(new_size)
        x_new[:nx] = s['x']
        dx = s['x'][-1] - s['x'][-2]
        x_new[nx:] = s['x'][-1] + np.arange(1, new_size - nx + 1) * dx
        
        # New data array
        d_new = np.full((new_size, new_size), dval, dtype=s['d'].dtype)
        d_new[:nx, :ny] = s['d']
        
        s['x'] = x_new
        s['d'] = d_new
        
    # Ensure energy field exists
    if 'e' not in s:
        s['e'] = 500.0
        
    # No explicit return needed as 's' is modified in-place

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing make_square ---")
    
    # --- Test 1: Extend Y dimension ---
    print("\n1. Testing extend Y dimension (nx > ny)...")
    s1 = {
        't': '2d',
        'x': np.arange(5),
        'y': np.arange(3) * 2, # [0, 2, 4]
        'd': np.ones((5, 3))
    }
    
    make_square(s1)
    
    print(f"  New shape: {s1['d'].shape}")
    print(f"  New y-axis: {s1['y']}")
    
    assert s1['d'].shape == (5, 5)
    assert len(s1['y']) == 5
    assert s1['y'][4] == 8 # 4 + 2*2
    assert s1['d'][0, 4] == np.max(np.ones((5,3))) # Padded value
    
    # --- Test 2: Extend X dimension ---
    print("\n2. Testing extend X dimension (ny > nx)...")
    s2 = {
        't': '2d',
        'x': np.arange(3) * 0.5, # [0, 0.5, 1.0]
        'y': np.arange(5),
        'd': np.ones((3, 5))
    }
    
    make_square(s2)
    
    print(f"  New shape: {s2['d'].shape}")
    print(f"  New x-axis: {s2['x']}")
    
    assert s2['d'].shape == (5, 5)
    assert len(s2['x']) == 5
    assert s2['x'][4] == 2.0 # 1.0 + 2*0.5
    
    print("\nAll tests passed.")
