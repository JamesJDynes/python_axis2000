# ax_select_com.py
# Converted from ax_select_com.pro
# This file defines a shared state dictionary for the ax_select functionality,
# mimicking the IDL COMMON block.

AX_SELECT_STATE = {
    'r_min': 0.0,
    'r_max': 0.0,
    'Ar_min': 0.0,
    'Ar_max': 0.0,
    'r_mask': None,
    'ax_mask_flag': 0,
    'axis_on': 0,
    's_margin': 0,
    'hist_bins': 0,
    'r_hist': None,
    'lo_index': 0,
    'hi_index': 0,
    'Select_display': None,
    'select_hist_ID': None,
    'select_axis_on': 0,
    'select_tiff': None,
    'pic': None
}

# To use this state in other modules:
# from ax_select_com import AX_SELECT_STATE
#
# Example:
# AX_SELECT_STATE['r_min'] = 10.0
