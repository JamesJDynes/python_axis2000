import numpy as np

def distance(pt1, pt2):
    """
    Computes the distance between two points in Cartesian space.
    
    This is a Python conversion of the IDL function DISTANCE.
    
    Args:
        pt1 (list or tuple or np.ndarray): [x1, y1] coordinates of the first point.
        pt2 (list or tuple or np.ndarray): [x2, y2] coordinates of the second point.
        
    Returns:
        float: The Euclidean distance between the two points.
    """
    
    # Ensure inputs are numpy arrays for vectorized operations
    p1 = np.asarray(pt1)
    p2 = np.asarray(pt2)
    
    # Calculate the squared differences, sum them, and take the square root
    dist = np.sqrt(np.sum((p1 - p2)**2))
    
    return dist

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing distance ---")
    
    # Test case 1: Simple right triangle (3-4-5)
    point1 = [0, 0]
    point2 = [3, 4]
    d = distance(point1, point2)
    print(f"Distance between {point1} and {point2} is {d}")
    assert np.isclose(d, 5.0)
    print("Test 1 passed.")
    
    # Test case 2: Negative coordinates
    point1 = [-1, -2]
    point2 = [2, 2]
    # dx = 3, dy = 4 -> should be 5
    d = distance(point1, point2)
    print(f"Distance between {point1} and {point2} is {d}")
    assert np.isclose(d, 5.0)
    print("Test 2 passed.")
    
    # Test case 3: Using numpy arrays as input
    point1 = np.array([10, 20])
    point2 = np.array([10, 30])
    d = distance(point1, point2)
    print(f"Distance between {point1} and {point2} is {d}")
    assert np.isclose(d, 10.0)
    print("Test 3 passed.")
    
    print("\nAll tests passed.")
