# sxm_acommon.py
# Converted from sxm_acommon.pro
# This file defines shared state dictionaries for NSLS cryo-STXM data handling,
# mimicking the IDL COMMON blocks.

# COMMON Sxm_widgets
SXM_WIDGETS_STATE = {
    'main_base': None,
    'main_control': None,
    'main_image': None,
    'scan_setup': None,
    'motors_points': None,
    'beamline_zp': None,
    'print_image': None,
    'save_restore': None,
    'ppzt': None,
    'pstep': None,
    'pfoc': None,
    'pspec': None,
    'motors': None,
    'points': None,
    'beamline': None,
    'zp_info': None,
    'relnotes': None,
    'info': None,
    'save': None,
    'notsaved': None,
    'spec_plot': None
}

# COMMON Sxm_motnum
SXM_MOTNUM_STATE = {
    'SXM_XMOT_MOTNUM': 0,
    'SXM_YMOT_MOTNUM': 0,
    'SXM_ZMOT_MOTNUM': 0,
    'SXM_XPZT_MOTNUM': 0,
    'SXM_YPZT_MOTNUM': 0,
    'SXM_ZPZT_MOTNUM': 0,
    'SXM_MONO_MOTNUM': 0,
    'SXM_ENS_MOTNUM': 0,
    'SXM_EXS_MOTNUM': 0
}

# COMMON Sxmwin_common
SXMWIN_COMMON_STATE = {
    'sxmwin': None
}

# COMMON Sxm_acommon
SXM_ACOMMON_STATE = {
    'sxm_gpib': None,
    'sxm_motors': None,
    'sxm_pztscan': None,
    'sxm_stepscan': None,
    'sxm_focscan': None,
    'sxm_specscan': None,
    'sxm_dispmode_list': [],
    'sxm_dispmode': 0,
    'sxm_i0mode_list': [],
    'sxm_i0mode': 0,
    'sxm_socket': None,
    'sxm_zp': None,
    'sxm_xpzt': None,
    'sxm_ypzt': None,
    'sxm_zpzt': None,
    'sxm_xmot': None,
    'sxm_ymot': None,
    'sxm_zmot': None,
    'sxm_mono': None,
    'sxm_ens': None,
    'sxm_exs': None,
    'sxm_mouse': None,
    'sxm_scan_was_saved': 0,
    'point_topindex': 0,
    'point_index': 0,
    'point_names': [],
    'point_xys': [],
    'point_thisname': '',
    'valid_scanline': 0,
    'khz_row': None,
    'khz_col': None,
    'khz_image': None,
    'data_row': None,
    'data_col': None,
    'data_image': None,
    'messages': [],
    'relnote_text': '',
    'zoom_vals': [],
    'zoom_ivals': [],
    'zoom_strings': [],
    'sxm_messagelist_xsize': 0,
    'sxm_messagelist_ysize': 0,
    'sxm_motfilename': '',
    'sxm_motfilelun': None,
    'sxm_mouse_um_maxmove': 0.0,
    'hc_nm_ev': 1239.842 # Planck's constant * c in eV*nm
}

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- SXM_ACOMMON_STATE Initial Values ---")
    import json
    # Use default=str to handle non-serializable types like None
    print(json.dumps(SXM_ACOMMON_STATE, indent=2, default=str))
        
    # Demonstrate modifying the state
    SXM_ACOMMON_STATE['sxm_dispmode'] = 1
    SXM_ACOMMON_STATE['sxm_motfilename'] = 'motors.dat'
    
    print("\n--- SXM_ACOMMON_STATE Modified Values ---")
    print(f"sxm_dispmode: {SXM_ACOMMON_STATE['sxm_dispmode']}")
    print(f"sxm_motfilename: '{SXM_ACOMMON_STATE['sxm_motfilename']}'")
    
    # Verification
    assert SXM_ACOMMON_STATE['sxm_dispmode'] == 1
    assert SXM_ACOMMON_STATE['sxm_motfilename'] == 'motors.dat'
    
    print("\nTest passed.")
