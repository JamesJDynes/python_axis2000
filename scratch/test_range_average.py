import unittest
import numpy as np
import os
import sys

from axb_save import axb_save
from axb_load import axb_load

class TestRangeAverageImage(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_range_avg.axb"
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_average_image_calculation_and_save(self):
        # Create dummy 3D stack: 5x5 spatial, 10 energy slices
        nx, ny, nz = 5, 5, 10
        x = np.linspace(0, 10, nx)
        y = np.linspace(0, 10, ny)
        z = np.linspace(280, 300, nz)
        
        # 3D stack data where slice i has values i+1
        stack_d = np.zeros((nx, ny, nz), dtype=np.float32)
        for i in range(nz):
            stack_d[:, :, i] = i + 1.0

        # Suppose Export Range picks slice 2 to slice 5 (indices 2 to 5 -> values 3, 4, 5, 6)
        sub_z = z[2:6]
        sub_d = stack_d[:, :, 2:6]
        avg_d = np.mean(sub_d, axis=2) # expected value = 4.5 everywhere
        
        self.assertEqual(avg_d.shape, (nx, ny))
        np.testing.assert_allclose(avg_d, 4.5)

        # Prepare 2D image dict for axb_save
        data = {
            't': '2d',
            'd': avg_d,
            'x': x,
            'y': y,
            'xl': 'X (um)',
            'yl': 'Y (um)',
            'dl': 'test_avg_4imgs',
            'e': float(np.mean(sub_z))
        }

        # Save to file
        saved = axb_save(data, file=self.test_file, silent=True)
        self.assertIsNotNone(saved)
        self.assertTrue(os.path.exists(self.test_file))

        # Reload and check structure
        loaded = axb_load(self.test_file, silent=True)
        self.assertEqual(loaded['t'], '2d')
        self.assertEqual(loaded['d'].shape, (nx, ny))
        np.testing.assert_allclose(loaded['d'], 4.5, rtol=1e-5)
        self.assertAlmostEqual(loaded['e'], float(np.mean(sub_z)), places=2)

if __name__ == '__main__':
    unittest.main()
