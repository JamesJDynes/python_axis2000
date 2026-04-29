import numpy as np

def test_symmetry():
    nx, ny = 100, 100
    cy, cx = nx // 2, ny // 2
    
    # Test point (60, 70)
    iy1, iy2 = 60, 65
    ix1, ix2 = 70, 75
    
    # Selection: [60:66, 70:76]
    
    # Symmetry:
    # sy1 = 2*50 - 65 = 35
    # sy2 = 2*50 - 60 = 40
    # sx1 = 2*50 - 75 = 25
    # sx2 = 2*50 - 70 = 30
    
    sy1, sy2 = 2*cy - iy2, 2*cy - iy1
    sx1, sx2 = 2*cx - ix2, 2*cx - ix1
    
    print(f"Original: Y[{iy1}, {iy2}], X[{ix1}, {ix2}]")
    print(f"Symmetric: Y[{sy1}, {sy2}], X[{sx1}, {sx2}]")
    
    # Check distances from center
    # Original center: (62.5, 72.5) -> (62.5-50, 72.5-50) = (12.5, 22.5)
    # Symmetric center: (37.5, 27.5) -> (37.5-50, 27.5-50) = (-12.5, -22.5)
    # Correct!
    
    assert (sy1 + sy2) / 2 - cy == -( (iy1 + iy2) / 2 - cy )
    assert (sx1 + sx2) / 2 - cx == -( (ix1 + ix2) / 2 - cx )
    print("Symmetry check passed!")

if __name__ == "__main__":
    test_symmetry()
