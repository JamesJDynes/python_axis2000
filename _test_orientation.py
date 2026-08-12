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
import matplotlib.pyplot as plt

def test_orientation():
    # 2x2 image
    # [[1, 2],
    #  [3, 4]]
    # Index (0,0) = 1, (1,0) = 2, (0,1) = 3, (1,1) = 4
    img = np.array([[1, 2], [3, 4]])
    
    fig, (ax1, ax2) = plt.subplots(1, 2)
    
    # Python (Current)
    # img.T = [[1, 3], [2, 4]]
    # origin='lower'
    # Row 0 (bottom): [1, 2]
    # Row 1 (top): [3, 4]
    ax1.imshow(img.T, origin='lower')
    ax1.set_title("Current (Lower)")
    
    # IDL Style?
    # origin='upper'
    # Row 0 (top): [1, 2]
    # Row 1 (bottom): [3, 4]
    ax2.imshow(img.T, origin='upper')
    ax2.set_title("IDL Style? (Upper)")
    
    plt.show()

if __name__ == "__main__":
    # In this environment I can't show plots, but I can print indices.
    img = np.array([[1, 2], [3, 4]])
    # (x, y) coordinates
    # i=0, j=0 -> 1
    # i=1, j=0 -> 2
    # i=0, j=1 -> 3
    # i=1, j=1 -> 4
    
    print(f"img[0,0] = {img[0,0]}")
    print(f"img[1,0] = {img[1,0]}")
    print(f"img[0,1] = {img[0,1]}")
    print(f"img[1,1] = {img[1,1]}")
