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

    def _update_buffer_labels(self): pass
    def _update_thumbnails(self): pass
    def _update_working_buffer(self, buf): pass

class TestSpectrumCursorClick(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.app = MockApp(self.root)
        
        self.fig_main = MagicMock()
        self.ax_main = MagicMock()
        self.canvas_main = MagicMock()
        self.ax_main.get_xlim.return_value = (280.0, 300.0)
        self.ax_main.get_ylim.return_value = (0.0, 2.0)

        AXIS_STATE.clear()
        AXIS_STATE.update({
            'CurBuf': 1,
            'Data': [None] * 10,
            'Label': [f" {i} Empty" for i in range(10)],
            'fig_main': self.fig_main,
            'ax_main': self.ax_main,
            'canvas_main': self.canvas_main,
            'cursor_ref_pos': None
        })

        # 1D Spectrum dataset
        # Energy axis from 280 to 300 eV (21 points, step 1.0 eV)
        # Intensity values: d[i] = i * 0.1
        self.x_axis = np.linspace(280.0, 300.0, 21)
        self.y_data = np.linspace(0.0, 2.0, 21)
        self.s_1d = {
            't': '1d',
            'd': self.y_data,
            'x': self.x_axis,
            'xl': 'Energy (eV)',
            'yl': 'Intensity',
            'dl': 'Test 1D Spectrum'
        }
        AXIS_STATE['Data'][1] = self.s_1d

    def tearDown(self):
        self.root.destroy()

    def test_spectrum_mouse_move_updates_cursor_position(self):
        # Hover near 285.0 eV (index 5, y=0.5)
        self.app._update_profiles(285.0, 0.5)

        # cursor_x should report energy position (285.0000)
        self.assertEqual(self.app.dialog.cursor_x.cget("text"), "285.0000")
        # cursor_z should report spectrum intensity at 285 eV (0.5000)
        self.assertEqual(self.app.dialog.cursor_z.cget("text"), "0.5000")

    def test_spectrum_click_sets_reference_and_calculates_delta(self):
        # Click 1 at 285.0 eV (intensity = 0.5)
        event1 = MagicMock()
        event1.xdata = 285.0
        event1.ydata = 0.5
        event1.inaxes = self.ax_main
        AXIS_STATE['ax_main'] = self.ax_main

        self.app._on_plot_click(event1)

        # Verify reference position set
        self.assertIsNotNone(AXIS_STATE['cursor_ref_pos'])
        rx, ry, rz = AXIS_STATE['cursor_ref_pos']
        self.assertAlmostEqual(rx, 285.0)
        self.assertAlmostEqual(rz, 0.5)

        # Move / Hover to Point 2 at 290.0 eV (index 10, intensity = 1.0)
        self.app._update_profiles(290.0, 1.0)

        # Verify Cursor labels updated for point 2
        self.assertEqual(self.app.dialog.cursor_x.cget("text"), "290.0000")
        self.assertEqual(self.app.dialog.cursor_z.cget("text"), "1.0000")

        # Verify Difference labels:
        # dX (Energy delta) = 290.0 - 285.0 = 5.0000
        # dZ (Intensity delta) = 1.0 - 0.5 = 0.5000
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "5.0000")
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "0.5000")

if __name__ == '__main__':
    unittest.main()
