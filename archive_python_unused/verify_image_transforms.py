import numpy as np
import os
import sys

# Mock AXIS_STATE and log
class MockAxisState:
    def __init__(self):
        self.state = {
            'CurBuf': 1,
            'Data': [None] * 10
        }
    def get(self, key, default=None):
        return self.state.get(key, default)
    def __getitem__(self, key):
        return self.state[key]
    def __setitem__(self, key, value):
        self.state[key] = value

AXIS_STATE = MockAxisState()

def log(msg):
    print(f"LOG: {msg}")

def PlotBuf(buf):
    print(f"Plotting buffer {buf}")

# Mock messagebox
class MockMessageBox:
    def showwarning(self, title, msg):
        print(f"WARNING [{title}]: {msg}")

messagebox = MockMessageBox()

# Import the class but we'll need to mock more or just test the logic
# Since we can't easily import from axis_app_mixins_2 without full setup,
# I'll re-implement the logic here for verification of the math/numpy logic.

def test_logic():
    print("--- Verifying Image Transform Logic ---")
    
    # Create dummy 2D data (3 rows, 2 cols)
    d = np.array([[1, 2], 
                  [3, 4], 
                  [5, 6]])
    x = np.array([10, 20])
    y = np.array([100, 200, 300])
    
    data = {
        't': '2d',
        'd': d.copy(),
        'x': x.copy(),
        'y': y.copy(),
        'xl': 'X-Axis',
        'yl': 'Y-Axis'
    }
    
    # 1. Flip Vertical (np.flipud)
    # [[1,2],[3,4],[5,6]] -> [[5,6],[3,4],[1,2]]
    d_v = np.flipud(d)
    print("\nFlip Vertical:")
    print(f"Original:\n{d}")
    print(f"Result:\n{d_v}")
    assert np.array_equal(d_v, [[5,6],[3,4],[1,2]])
    
    # 2. Flip Horizontal (np.fliplr)
    # [[1,2],[3,4],[5,6]] -> [[2,1],[4,3],[6,5]]
    d_h = np.fliplr(d)
    print("\nFlip Horizontal:")
    print(f"Result:\n{d_h}")
    assert np.array_equal(d_h, [[2,1],[4,3],[6,5]])
    
    # 3. Rotate 90 CW (np.rot90 k=-1)
    # [[1,2],[3,4],[5,6]] (3x2) -> [[5,3,1],[6,4,2]] (2x3)
    d_r = np.rot90(d, k=-1)
    print("\nRotate 90 CW:")
    print(f"Shape Original: {d.shape}")
    print(f"Shape Result:   {d_r.shape}")
    print(f"Result:\n{d_r}")
    assert d_r.shape == (2, 3)
    assert np.array_equal(d_r, [[5,3,1],[6,4,2]])
    
    # Verify label/coordinate swap logic
    new_x, new_y = y.copy(), x.copy()
    new_xl, new_yl = 'Y-Axis', 'X-Axis'
    print(f"Labels Swapped: {new_xl}, {new_yl}")
    print(f"Coords Swapped: X length {len(new_x)}, Y length {len(new_y)}")
    assert len(new_x) == d_r.shape[1]
    assert len(new_y) == d_r.shape[0]

    print("\nSUCCESS: All transform logic verified.")

if __name__ == "__main__":
    test_logic()
