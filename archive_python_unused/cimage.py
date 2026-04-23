import numpy as np

class CImage:
    """
    A class for image processing, specifically for resetting the image range
    to remove outliers (very low and very high values).
    
    This is a Python conversion of the IDL object CIMAGE.
    """
    
    def __init__(self, image_data):
        """
        Initialize the CImage object.
        
        Args:
            image_data (np.ndarray): The 2D image data.
        """
        self.image_data = np.array(image_data, dtype=float)
        self.im_dim = self.image_data.shape
        self.minimum = np.nanmin(self.image_data)
        self.maximum = np.nanmax(self.image_data)
        self.top = self.maximum
        self.bottom = self.minimum
        
    def get_image_data(self):
        return self.image_data

    def reset_image_range(self):
        """
        Calculates a histogram and determines two levels (Top and Bottom)
        such that a small number of pixels (roughly 2 rows worth) are above
        and below these levels. This is used to scale the image robustly
        against outliers.
        """
        try:
            # Recalculate min/max ignoring NaNs
            self.maximum = np.nanmax(self.image_data)
            self.minimum = np.nanmin(self.image_data)
            
            if self.maximum == self.minimum:
                # Flat image, nothing to do
                self.top = self.maximum
                self.bottom = self.minimum
                return

            # Determine number of bins
            # IDL: nbins = UINT(self.Maximum-self.Minimum<1024)
            # This logic seems to cap bins at 1024 or the range if smaller.
            # Assuming integer data for the range check, but let's be general.
            data_range = self.maximum - self.minimum
            nbins = int(min(data_range, 1024))
            if nbins < 1: nbins = 1024 # Fallback for float data with small range
            
            # Calculate histogram
            hist, bin_edges = np.histogram(
                self.image_data[~np.isnan(self.image_data)], 
                bins=nbins, 
                range=(self.minimum, self.maximum)
            )
            
            # Locations are the left edges of the bins (IDL behavior approximation)
            locs = bin_edges[:-1]
            
            # Limit: 2 rows worth of pixels?
            # IDL: lim = ULONG(SQRT(FLOAT(self.ImDim[0])*FLOAT(self.ImDim[1])))*2
            # This actually looks like 2 * sqrt(total_pixels), which is roughly 2 * side_length
            # if square. So yes, roughly 2 rows/cols worth.
            total_pixels = self.im_dim[0] * self.im_dim[1]
            lim = int(np.sqrt(total_pixels)) * 2
            if lim == 0: lim = 1
            
            # Find Bottom level
            s = 0
            ind = 0
            while (s < lim) and (ind < len(locs)):
                s += hist[ind]
                ind += 1
            
            # Adjust index back one step as the loop overshoots the threshold bin
            if ind > 0: ind -= 1
            self.bottom = locs[ind]
            
            # Find Top level
            s = 0
            ind = len(locs) - 1
            while (s < lim) and (ind >= 0):
                s += hist[ind]
                ind -= 1
                
            # Adjust index forward one step
            if ind < len(locs) - 1: ind += 1
            self.top = locs[ind]
            
            # Ensure Top > Bottom
            if self.bottom >= self.top:
                self.top = self.bottom + 1.0 # Or some small epsilon
                
        except Exception as e:
            print(f"Error in reset_image_range: {e}")
            self.top = self.maximum
            self.bottom = self.minimum

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing CImage.reset_image_range ---")
    
    # Create a synthetic image with outliers
    # 100x100 image, mostly values around 50
    img = np.random.normal(50, 5, (100, 100))
    
    # Add some "dead" pixels (low outliers)
    img[0, 0:5] = 0
    
    # Add some "hot" pixels (high outliers)
    img[99, 95:100] = 255
    
    cimg = CImage(img)
    print(f"Original Range: {cimg.minimum:.2f} to {cimg.maximum:.2f}")
    
    cimg.reset_image_range()
    print(f"Robust Range:   {cimg.bottom:.2f} to {cimg.top:.2f}")
    
    # Verify that the robust range is tighter than the full range
    assert cimg.bottom > cimg.minimum
    assert cimg.top < cimg.maximum
    
    print("Test passed.")
