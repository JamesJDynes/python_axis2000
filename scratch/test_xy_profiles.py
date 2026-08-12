import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE
from axis_app_mixins_2 import AxisAppMixin2

class MockApp(AxisAppMixin2):
    def __init__(self, root):
        self.dialog = MagicMock()
        self.dialog.cursor_x = tk.Label(root)
        self.dialog.cursor_y = tk.Label(root)
        self.dialog.cursor_z = tk.Label(root)
        self.dialog.diff_x = tk.Label(root)
        self.dialog.diff_y = tk.Label(root)
        self.dialog.diff_z = tk.Label(root)

class TestXYProfiles(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.app = MockApp(self.root)
        
        self.fig_main = MagicMock()
        self.ax_main = MagicMock()
        self.canvas_main = MagicMock()
        self.ax_main.get_xlim.return_value = (0.0, 10.0)
        self.ax_main.get_ylim.return_value = (0.0, 10.0)

        self.fig_xz = MagicMock()
        self.ax_xz = MagicMock()
        self.canvas_xz = MagicMock()

        self.fig_yz = MagicMock()
        self.ax_yz = MagicMock()
        self.canvas_yz = MagicMock()

        AXIS_STATE.clear()
        AXIS_STATE.update({
            'CurBuf': 1,
            'Data': [None] * 10,
            'fig_main': self.fig_main,
            'ax_main': self.ax_main,
            'canvas_main': self.canvas_main,
            'fig_xz': self.fig_xz,
            'ax_xz': self.ax_xz,
            'canvas_xz': self.canvas_xz,
            'fig_yz': self.fig_yz,
            'ax_yz': self.ax_yz,
            'canvas_yz': self.canvas_yz,
            'cursor_ref_pos': (0.0, 0.0, 0.0)
        })

    def tearDown(self):
        self.root.destroy()

    def test_update_profiles_renders_both_axes(self):
        img_data = np.arange(100, dtype=np.float32).reshape((10, 10))
        s_2d = {
            't': '2d',
            'd': img_data,
            'x': np.arange(10, dtype=np.float32),
            'y': np.arange(10, dtype=np.float32),
            'xl': 'X (µm)',
            'yl': 'Y (µm)',
            'dl': 'Test 2D Image'
        }
        AXIS_STATE['Data'][1] = s_2d

        # Call update profiles at (3.0, 5.0)
        self.app._update_profiles(3.0, 5.0)

        # Verify ax_xz (X-profile) drew data plot and red line marker
        self.assertTrue(self.ax_xz.plot.called)
        self.assertTrue(self.ax_xz.axvline.called)

        # Verify ax_yz (Y-profile) drew data plot and red line marker
        self.assertTrue(self.ax_yz.plot.called)
        self.assertTrue(self.ax_yz.axhline.called)

        # Check cursor values updated
        self.assertIn("3.", self.app.dialog.cursor_x.cget("text"))
        self.assertIn("5.", self.app.dialog.cursor_y.cget("text"))

if __name__ == '__main__':
    unittest.main()
