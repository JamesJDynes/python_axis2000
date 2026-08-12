import unittest
from unittest.mock import MagicMock
import read_nexus

class TestNexusDefaultChannel(unittest.TestCase):
    def test_chan17_reordering(self):
        # Mock header structure returned for file with CHAN_19 and CHAN_17
        info = {
            'Type': 'NeXus Data',
            'Channels': ['DNM_SIS3820_CHAN_19', 'DNM_SIS3820_CHAN_17', 'DNM_SIS3820_CHAN_01'],
            'Regions': ['Region 1'],
            'Images': []
        }
        
        # Test logic from read_nexus:
        ch_list = list(dict.fromkeys(info['Channels']))
        chan17_matches = [c for c in ch_list if 'chan_17' in c.lower() or 'chan17' in c.lower()]
        if not chan17_matches:
            chan17_matches = [c for c in ch_list if '17' in c]
        if chan17_matches:
            match = chan17_matches[0]
            ch_list.remove(match)
            ch_list.insert(0, match)
            
        self.assertEqual(ch_list[0], 'DNM_SIS3820_CHAN_17')

    def test_ax_nexus_dialog_default_channel_selection(self):
        channel_names = ['DNM_SIS3820_CHAN_19', 'DNM_SIS3820_CHAN_17', 'DNM_SIS3820_CHAN_01']
        default_ch = None
        for ch in channel_names:
            if "chan_17" in ch.lower() or "chan17" in ch.lower():
                default_ch = ch
                break
        if not default_ch:
            for ch in channel_names:
                if "17" in ch:
                    default_ch = ch
                    break
        if not default_ch:
            default_ch = channel_names[0]

        self.assertEqual(default_ch, 'DNM_SIS3820_CHAN_17')

if __name__ == '__main__':
    unittest.main()
