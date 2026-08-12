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
import scipy.ndimage
import scipy.fftpack
from skimage import filters
from skimage.registration import phase_cross_correlation

class StackAligner:
    def __init__(self):
        pass

    def _preprocess_image(self, img, gauss_sigma, edge_enhancement):
        if gauss_sigma > 0:
            img = scipy.ndimage.gaussian_filter(img, gauss_sigma)
        
        if edge_enhancement == 'sobel':
            img = scipy.ndimage.sobel(img)
        elif edge_enhancement == 'prewitt':
            img = scipy.ndimage.prewitt(img)
        elif edge_enhancement == 'farid':
            img = filters.farid(img)
            
        return img

    def smooth_shifts(self, shifts, window_size=5):
        """
        Apply median filtering to remove spikes/outliers from shift arrays.
        """
        if len(shifts) < window_size:
            return shifts
        return scipy.ndimage.median_filter(shifts, size=window_size)

    def calculate_shifts(self, image_stack, ref_index, upsample_factor=5, edge_enhancement='prewitt', gauss_sigma=0, max_shift=0, subregion=None, mode='neighbor'):
        """
        Calculate shifts for the entire stack relative to a reference image.
        image_stack: 3D numpy array (nx, ny, nz)
        ref_index: int, index of the reference image
        subregion: tuple (left, right, bottom, top) or None
        mode: 'neighbor' (compare consecutive slices) or 'reference' (compare directly to reference slice)
        """
        nz = image_stack.shape[2]
        x_shifts = np.zeros(nz)
        y_shifts = np.zeros(nz)
        errors = np.zeros(nz)
        
        def get_prep_img(idx):
            img_orig = image_stack[:, :, idx]
            if subregion is not None:
                left, right, bottom, top = subregion
                img_orig = img_orig[left:right, bottom:top]
            return self._preprocess_image(img_orig, gauss_sigma, edge_enhancement)
            
        if mode == 'reference':
            ref_img = get_prep_img(ref_index)
            for i in range(nz):
                if i == ref_index:
                    continue
                mov_img = get_prep_img(i)
                drift, error, _ = phase_cross_correlation(ref_img, mov_img, upsample_factor=upsample_factor, normalization=None)
                dx, dy = drift[0], drift[1]
                if max_shift > 0:
                    if abs(dx) > max_shift: dx = max_shift * np.sign(dx)
                    if abs(dy) > max_shift: dy = max_shift * np.sign(dy)
                x_shifts[i] = dx
                y_shifts[i] = dy
                errors[i] = error
        else: # 'neighbor' sequential accumulation
            # Walk forward from ref_index
            prev_img = get_prep_img(ref_index)
            cum_dx, cum_dy = 0.0, 0.0
            for i in range(ref_index + 1, nz):
                mov_img = get_prep_img(i)
                drift, error, _ = phase_cross_correlation(prev_img, mov_img, upsample_factor=upsample_factor, normalization=None)
                dx, dy = drift[0], drift[1]
                if max_shift > 0:
                    if abs(dx) > max_shift: dx = max_shift * np.sign(dx)
                    if abs(dy) > max_shift: dy = max_shift * np.sign(dy)
                cum_dx += dx
                cum_dy += dy
                x_shifts[i] = cum_dx
                y_shifts[i] = cum_dy
                errors[i] = error
                prev_img = mov_img
                
            # Walk backward from ref_index
            prev_img = get_prep_img(ref_index)
            cum_dx, cum_dy = 0.0, 0.0
            for i in range(ref_index - 1, -1, -1):
                mov_img = get_prep_img(i)
                drift, error, _ = phase_cross_correlation(prev_img, mov_img, upsample_factor=upsample_factor, normalization=None)
                dx, dy = drift[0], drift[1]
                if max_shift > 0:
                    if abs(dx) > max_shift: dx = max_shift * np.sign(dx)
                    if abs(dy) > max_shift: dy = max_shift * np.sign(dy)
                cum_dx += dx
                cum_dy += dy
                x_shifts[i] = cum_dx
                y_shifts[i] = cum_dy
                errors[i] = error
                prev_img = mov_img
            
        return x_shifts, y_shifts, errors

    def apply_shifts(self, image_stack, x_shifts, y_shifts, crop=False, fourier_shift=False, fill_value=0.0):
        """
        Applies pre-calculated shifts to the stack.
        fill_value: Value to use for pixels shifted out of the image boundaries.
                    Default is 0.0 (appropriate for Optical Density).
        """
        nx, ny, nz = image_stack.shape
        aligned_stack = np.zeros_like(image_stack)
        
        for i in range(nz):
            img = image_stack[:, :, i]
            # When phase_cross_correlation outputs drift (dx, dy), 
            # it means mov_img shifted by -drift matches ref_img.
            # So to align, we shift mov_img by -dx, -dy
            dx, dy = x_shifts[i], y_shifts[i]
            
            if dx == 0 and dy == 0:
                aligned_stack[:, :, i] = img
                continue
            
            if fourier_shift:
                padded = np.pad(img, ((10,10), (10,10)), mode="edge")
                shifted = scipy.ndimage.fourier_shift(np.fft.fft2(padded), [dx, dy])
                shifted = np.fft.ifft2(shifted).real
                aligned_stack[:, :, i] = shifted[10:-10, 10:-10]
            else:
                # Use fill_value instead of mean to avoid absorbance "shrouds" in OD data
                shifted_img = scipy.ndimage.shift(img, [dx, dy], mode='constant', cval=fill_value)
                aligned_stack[:, :, i] = shifted_img
                
        if crop:
            min_x = int(np.floor(np.min(x_shifts)))
            max_x = int(np.ceil(np.max(x_shifts)))
            min_y = int(np.floor(np.min(y_shifts)))
            max_y = int(np.ceil(np.max(y_shifts)))
            
            x_start = max(0, -min_x)
            x_end = min(nx, nx - max_x)
            y_start = max(0, -min_y)
            y_end = min(ny, ny - max_y)
            
            if x_end > x_start and y_end > y_start:
                aligned_stack = aligned_stack[x_start:x_end, y_start:y_end, :]
            
        return aligned_stack
