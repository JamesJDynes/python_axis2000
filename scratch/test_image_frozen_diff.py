import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE
from axis_app_mixins_2 import AxisAppMixin2, FERRIHYDRITE_COLOR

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

class TestImageFrozenDiff(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.app = MockApp(self.root)
        
        self.fig_main = MagicMock()
        self.ax_main = MagicMock()
        self.canvas_main = MagicMock()
        self.ax_main.get_xlim.return_value = (0.0, 10.0)
        self.ax_main.get_ylim.return_value = (0.0, 10.0)

        # Mock line drawing plot call
        self.mock_line = MagicMock()
        self.ax_main.plot.return_value = [self.mock_line]

        AXIS_STATE.clear()
        AXIS_STATE.update({
            'CurBuf': 1,
            'Data': [None] * 10,
            'Label': [f" {i} Empty" for i in range(10)],
            'fig_main': self.fig_main,
            'ax_main': self.ax_main,
            'canvas_main': self.canvas_main,
            'cursor_ref_pos': None,
            'cursor_point2_pos': None,
            'diff_frozen': False,
            'frozen_diff': None,
            'diff_line': None
        })

        # 2D image dataset (10x10)
        # d[x, y] = x * 10 + y
        img_data = np.zeros((10, 10), dtype=np.float32)
        for x in range(10):
            for y in range(10):
                img_data[x, y] = x * 10 + y
        
        self.s_2d = {
            't': '2d',
            'd': img_data,
            'x': np.arange(10, dtype=np.float32),
            'y': np.arange(10, dtype=np.float32),
            'xl': 'X (um)',
            'yl': 'Y (um)',
            'dl': 'Test 2D Image'
        }
        AXIS_STATE['Data'][1] = self.s_2d

    def tearDown(self):
        self.root.destroy()

    def test_two_point_click_freeze_and_unfreeze_flow(self):
        event_p1 = MagicMock()
        event_p1.xdata = 2.0
        event_p1.ydata = 3.0
        event_p1.inaxes = self.ax_main

        # --- Click 1: Set Point 1 ---
        self.app._on_plot_click(event_p1)

        self.assertFalse(AXIS_STATE.get('diff_frozen', False))
        rx, ry, rz = AXIS_STATE['cursor_ref_pos']
        self.assertEqual(rx, 2.0)
        self.assertEqual(ry, 3.0)
        self.assertEqual(rz, 23.0) # img_data[2, 3] = 23.0

        # Hover over (5.0, 4.0) before Click 2
        self.app._update_profiles(5.0, 4.0)
        self.assertEqual(self.app.dialog.cursor_x.cget("text"), "5.0000")
        self.assertEqual(self.app.dialog.cursor_y.cget("text"), "4.0000")
        self.assertEqual(self.app.dialog.cursor_z.cget("text"), "54.0000")
        # Unfrozen diffs should update dynamically
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "3.0000") # 5 - 2
        self.assertEqual(self.app.dialog.diff_y.cget("text"), "1.0000") # 4 - 3
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "31.0000") # 54 - 23

        # --- Click 2: Set Point 2 & Freeze ---
        event_p2 = MagicMock()
        event_p2.xdata = 6.0
        event_p2.ydata = 7.0
        event_p2.inaxes = self.ax_main

        self.app._on_plot_click(event_p2)

        self.assertTrue(AXIS_STATE.get('diff_frozen', True))
        self.assertIsNotNone(AXIS_STATE.get('diff_line'))
        # Check orange line drawing call
        self.assertTrue(self.ax_main.plot.called)
        plot_args, plot_kwargs = self.ax_main.plot.call_args
        self.assertEqual(plot_args[0], [2.0, 6.0]) # x coordinates
        self.assertEqual(plot_args[1], [3.0, 7.0]) # y coordinates
        self.assertEqual(plot_kwargs.get('color'), 'orange')

        # Difference labels should freeze at P2 - P1: dX = 4, dY = 4, dZ = 67 - 23 = 44
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "4.0000")
        self.assertEqual(self.app.dialog.diff_y.cget("text"), "4.0000")
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "44.0000")

        # --- Mouse move while FROZEN ---
        # Move cursor to (8.0, 1.0)
        self.app._update_profiles(8.0, 1.0)

        # Cursor labels should be ACTIVE and update to (8.0, 1.0, 81.0)
        self.assertEqual(self.app.dialog.cursor_x.cget("text"), "8.0000")
        self.assertEqual(self.app.dialog.cursor_y.cget("text"), "1.0000")
        self.assertEqual(self.app.dialog.cursor_z.cget("text"), "81.0000")

        # Difference labels MUST REMAIN FROZEN at (4.0, 4.0, 44.0)!
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "4.0000")
        self.assertEqual(self.app.dialog.diff_y.cget("text"), "4.0000")
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "44.0000")

        # --- Click 3: Unfreeze & set new Point 1 ---
        event_p3 = MagicMock()
        event_p3.xdata = 1.0
        event_p3.ydata = 1.0
        event_p3.inaxes = self.ax_main

        self.app._on_plot_click(event_p3)

        # Should unfreeze state and remove line
        self.assertFalse(AXIS_STATE.get('diff_frozen', True))
        self.assertTrue(self.mock_line.remove.called)
        self.assertIsNone(AXIS_STATE.get('diff_line'))
        # New reference point P1 set to (1.0, 1.0)
        rx3, ry3, rz3 = AXIS_STATE['cursor_ref_pos']
        self.assertEqual(rx3, 1.0)
        self.assertEqual(ry3, 1.0)

if __name__ == '__main__':
    unittest.main()
