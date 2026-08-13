import unittest
import numpy as np
import tkinter as tk
from unittest.mock import MagicMock

from axis_com import AXIS_STATE
from axis_app_mixins_2 import AxisAppMixin2

class MockApp(AxisAppMixin2):
    def __init__(self):
        self.dialog = MagicMock()
        self.dialog.cursor_z.cget.return_value = " 0.50 "

    def _update_buffer_labels(self): pass
    def _update_thumbnails(self): pass
    def _update_working_buffer(self, buf): pass

class TestClickBehavior(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        
        self.app = MockApp()
        
        AXIS_STATE.clear()
        AXIS_STATE.update({
            'CurBuf': 1,
            'Data': [None] * 10,
            'Label': [f" {i} Empty" for i in range(10)],
            'Stack': None,
            'cursor_ref_pos': None
        })

    def tearDown(self):
        self.root.destroy()

    def test_single_image_click_sets_reference_no_spectrum(self):
        # Buffer 1 contains a single 2D image (is_stack_slice is False/None)
        single_img = {
            't': '2d',
            'd': np.ones((10, 10), dtype=np.float32),
            'x': np.linspace(0, 10, 10),
            'y': np.linspace(0, 10, 10),
            'dl': 'Single 2D Image'
        }
        AXIS_STATE['Data'][1] = single_img
        AXIS_STATE['CurBuf'] = 1

        # Mock event click at (3.0, 4.0)
        event = MagicMock()
        event.xdata = 3.0
        event.ydata = 4.0
        event.inaxes = MagicMock()
        event.inaxes.get_xlim.return_value = (0.0, 10.0)
        event.inaxes.get_ylim.return_value = (0.0, 10.0)
        AXIS_STATE['ax_main'] = event.inaxes

        # Simulate click
        self.app._on_plot_click(event)

        # Distance reference point set
        self.assertEqual(AXIS_STATE['cursor_ref_pos'], (3.0, 4.0, 0.5))
        # Buffer 2 is STILL empty (no spectrum extracted)
        self.assertIsNone(AXIS_STATE['Data'][2])

    def test_stack_slice_click_sets_reference_and_extracts_spectrum(self):
        # Create mock 3D stack in AXIS_STATE['Stack']
        nx, ny, nz = 10, 10, 5
        stack_3d = {
            't': '3d',
            'd': np.random.rand(nx, ny, nz),
            'x': np.linspace(0, 10, nx),
            'y': np.linspace(0, 10, ny),
            'z': np.linspace(280, 300, nz),
            'dl': 'Test Stack'
        }
        AXIS_STATE['Stack'] = stack_3d

        # Buffer 1 contains active slice of stack (is_stack_slice is True)
        stack_slice = {
            't': '2d',
            'd': stack_3d['d'][:, :, 0],
            'x': stack_3d['x'],
            'y': stack_3d['y'],
            'dl': 'Test Stack Slice 0',
            'is_stack_slice': True
        }
        AXIS_STATE['Data'][1] = stack_slice
        AXIS_STATE['CurBuf'] = 1

        # Mock event click at (2.0, 5.0)
        event = MagicMock()
        event.xdata = 2.0
        event.ydata = 5.0
        event.inaxes = MagicMock()
        event.inaxes.get_xlim.return_value = (0.0, 10.0)
        event.inaxes.get_ylim.return_value = (0.0, 10.0)
        AXIS_STATE['ax_main'] = event.inaxes

        # Simulate click
        self.app._on_plot_click(event)

        # Distance reference point set
        self.assertEqual(AXIS_STATE['cursor_ref_pos'], (2.0, 5.0, 0.5))
        # Buffer 2 populated with extracted 1D spectrum from stack
        self.assertIsNotNone(AXIS_STATE['Data'][2])
        self.assertEqual(AXIS_STATE['Data'][2]['t'], '1d')
        self.assertEqual(len(AXIS_STATE['Data'][2]['d']), nz)

if __name__ == '__main__':
    unittest.main()
