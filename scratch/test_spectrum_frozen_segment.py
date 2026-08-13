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

class TestSpectrumFrozenSegment(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.app = MockApp(self.root)
        
        self.fig_main = MagicMock()
        self.ax_main = MagicMock()
        self.canvas_main = MagicMock()
        self.ax_main.get_xlim.return_value = (280.0, 300.0)
        self.ax_main.get_ylim.return_value = (0.0, 2.0)

        self.mock_artist = MagicMock()
        self.ax_main.plot.return_value = [self.mock_artist]
        self.ax_main.annotate.return_value = self.mock_artist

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
            'diff_line': None,
            'spec_seg_artists': []
        })

    def tearDown(self):
        self.root.destroy()

    def test_image_diff_line_color_is_orange(self):
        self.ax_main.get_xlim.return_value = (0.0, 10.0)
        self.ax_main.get_ylim.return_value = (0.0, 10.0)

        s_2d = {
            't': '2d',
            'd': np.zeros((10, 10), dtype=np.float32),
            'x': np.arange(10, dtype=np.float32),
            'y': np.arange(10, dtype=np.float32),
            'xl': 'X (um)',
            'yl': 'Y (um)',
            'dl': 'Test 2D Image'
        }
        AXIS_STATE['Data'][1] = s_2d

        # Click 1
        ev1 = MagicMock(xdata=2.0, ydata=3.0, inaxes=self.ax_main)
        self.app._on_plot_click(ev1)

        # Click 2
        ev2 = MagicMock(xdata=6.0, ydata=7.0, inaxes=self.ax_main)
        self.app._on_plot_click(ev2)

        self.assertTrue(self.ax_main.plot.called)
        plot_args, plot_kwargs = self.ax_main.plot.call_args
        self.assertEqual(plot_kwargs.get('color'), 'orange')

    def test_spectrum_two_point_freeze_black_segment_and_callouts(self):
        x_axis = np.linspace(280.0, 300.0, 21) # 280, 281, ..., 300
        y_data = np.linspace(0.0, 2.0, 21)
        s_1d = {
            't': '1d',
            'd': y_data,
            'x': x_axis,
            'xl': 'Energy (eV)',
            'yl': 'Intensity',
            'dl': 'Test 1D Spectrum'
        }
        AXIS_STATE['Data'][1] = s_1d

        # Click 1 at 285.0 eV (index 5, intensity = 0.5)
        ev1 = MagicMock(xdata=285.0, ydata=0.5, inaxes=self.ax_main)
        self.app._on_plot_click(ev1)

        self.assertFalse(AXIS_STATE.get('diff_frozen', False))

        # Click 2 at 290.0 eV (index 10, intensity = 1.0)
        ev2 = MagicMock(xdata=290.0, ydata=1.0, inaxes=self.ax_main)
        self.app._on_plot_click(ev2)

        # State should freeze difference at dX = 5.0, dZ = 0.5
        self.assertTrue(AXIS_STATE.get('diff_frozen', True))
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "5.0000")
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "0.5000")

        # Verify black segment line plot call
        self.assertTrue(self.ax_main.plot.called)
        plot_call = [call for call in self.ax_main.plot.call_args_list if call[1].get('color') == 'black']
        self.assertTrue(len(plot_call) > 0)

        # Verify annotate text callouts created for P1 and P2
        self.assertTrue(self.ax_main.annotate.called)
        self.assertGreaterEqual(len(self.ax_main.annotate.call_args_list), 2)
        
        ann_texts = [call[0][0] for call in self.ax_main.annotate.call_args_list]
        p1_has_text = any("285" in txt for txt in ann_texts)
        p2_has_text = any("290" in txt for txt in ann_texts)
        self.assertTrue(p1_has_text and p2_has_text)

        # Mouse hover while frozen: cursor labels should remain ACTIVE
        self.app._update_profiles(295.0, 1.5)
        self.assertEqual(self.app.dialog.cursor_x.cget("text"), "295.0000")
        self.assertEqual(self.app.dialog.cursor_z.cget("text"), "1.5000")
        # Difference labels must remain FROZEN at 5.0000 and 0.5000
        self.assertEqual(self.app.dialog.diff_x.cget("text"), "5.0000")
        self.assertEqual(self.app.dialog.diff_z.cget("text"), "0.5000")

        # Click 3 at 282.0 eV: Should unfreeze, clear artists, and set new P1
        ev3 = MagicMock(xdata=282.0, ydata=0.2, inaxes=self.ax_main)
        self.app._on_plot_click(ev3)

        self.assertFalse(AXIS_STATE.get('diff_frozen', True))
        self.assertTrue(self.mock_artist.remove.called)
        self.assertEqual(AXIS_STATE.get('spec_seg_artists'), [])

if __name__ == '__main__':
    unittest.main()
