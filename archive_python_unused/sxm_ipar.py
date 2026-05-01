import numpy as np

# Placeholder for common blocks or global state
try:
    from sxm_common import SXM_COMMON_STATE
except ImportError:
    # Fallback if sxm_common.py is not available
    SXM_COMMON_STATE = {'sxm_strlen': 0, 'sxm_par': None}

def sxm_ipar():
    """
    Initializes the sxm_par structure in the SXM_COMMON_STATE dictionary.
    
    This is a Python conversion of the IDL procedure SXM_IPAR.
    It sets up default values for various parameters related to NSLS cryo-STXM data.
    """
    
    # Define the string length constant
    sxm_strlen = 128
    SXM_COMMON_STATE['sxm_strlen'] = sxm_strlen

    # Check if sxm_par is already initialized (not None)
    if SXM_COMMON_STATE.get('sxm_par') is None:
        # Initialize the dictionary with default values
        # Note: IDL's bytarr creates an array of bytes (integers).
        # In Python, we can use numpy arrays of type uint8 or int8.
        
        sxm_par = {
            'Filever_num': 0,
            'Scan_type': 0,
            'Dig32_gpib_id': -1,
            'Dig80c0_gpib_id': -1,
            'Dig80c1_gpib_id': -1,
            'Dac_gpib_id': -1,
            'Adc_gpib_id': -1,
            'mm3000_gpib_id': -1,
            'vaxmot_socket': -1,
            'Main_data_channel': 0,
            'Clock_data_channel': 0,
            'Clock_divideby': 0,
            'Photodiode_channel': 0,
            'Xfast': 0,
            'Xnotfast_swapped': 0,
            'Bidirectional': 0,
            'Shutopen': 0,
            'Prescan_pixels': 0,
            'Mot_baserate': 0,
            'Mot_accelmsec': 0,
            'Xy_pix': 0,
            'Yz_pix': 0,
            'N_data': 0,
            'Xy_umstep': 0.0,
            'Yz_umstep': 0.0,
            'Msec_dwell': 0.0,
            'X_center_um': 0.0,
            'Y_center_um': 0.0,
            'Z_center_um': 0.0,
            'Now_nm': 0.0,
            'Start_nm': 0.0,
            'End_nm': 0.0,
            'Xum_per_zum': 0.0,
            'Yum_per_zum': 0.0,
            'Zp_d_um': 0.0,
            'Zp_delta_nm': 0.0,
            'Zp_stop_um': 0.0,
            'Zp_osa_um': 0.0,
            'Undulator_mm': 0.0,
            'Ring_gev': 0.0,
            'Ring_ma': 0.0,
            'Entrance_slit_um': 0.0,
            'Exit_slit_um': 0.0,
            'Sgm_position': 0.0,
            'Sgm_zero_order_steps': 0.0,
            'Sgm_steps_per_angstrom': 0.0,
            'Disp_min': 0.0,
            'Disp_max': 0.0,
            'Disp_gamma': 0.0,
            'Point_maxnum': 25,
            'pmt_voltage': 0.0,
            'holder_start_temperature': 0.0,
            'holder_end_temperature': 0.0,
            'ac_start_temperature': 0.0,
            'ac_end_temperature': 0.0,
            'New_line_available': 0,
            'Current_line_number': 0,
            'Scan_command': 0,
            'Scan_flag': 0,
            'Scan_complete': 0,
            'scan_par_shm_id': 0,
            'image_data_shm_id': 0,
            
            # Byte arrays in IDL
            'Scaler_divideby': np.zeros(8, dtype=np.uint8),
            'Scanmode': np.zeros(sxm_strlen, dtype=np.uint8),
            'Point_nameb': np.zeros(sxm_strlen * 25, dtype=np.uint8),
            'Point_xyb': np.zeros(sxm_strlen * 25, dtype=np.uint8),
            'Beamline': np.zeros(sxm_strlen, dtype=np.uint8),
            'Sample': np.zeros(sxm_strlen, dtype=np.uint8),
            'Operator': np.zeros(sxm_strlen, dtype=np.uint8),
            'Comments1': np.zeros(sxm_strlen, dtype=np.uint8),
            'Comments2': np.zeros(sxm_strlen, dtype=np.uint8),
            'Dirname': np.zeros(sxm_strlen, dtype=np.uint8),
            'Progver_name': np.zeros(sxm_strlen, dtype=np.uint8),
            'Systime': np.zeros(sxm_strlen, dtype=np.uint8),
            'Adc_channels_nameb': np.zeros(sxm_strlen * 8, dtype=np.uint8),
            'Other_pixel_channels': np.zeros(16, dtype=np.uint8),
            'Scanline_channels': np.zeros(16, dtype=np.uint8),
            'Zp_name': np.zeros(sxm_strlen, dtype=np.uint8),
            'Disp_mode': np.zeros(sxm_strlen, dtype=np.uint8),
            'Scaler_channels_nameb': np.zeros(sxm_strlen * 8, dtype=np.uint8),
            'Filename': np.zeros(sxm_strlen, dtype=np.uint8)
        }
        
        SXM_COMMON_STATE['sxm_par'] = sxm_par

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing sxm_ipar ---")
    
    # Run the initialization
    sxm_ipar()
    
    # Verify the state
    par = SXM_COMMON_STATE.get('sxm_par')
    
    if par:
        print("Successfully initialized sxm_par.")
        
        # Check a few values
        assert par['Filever_num'] == 0
        assert par['Dig32_gpib_id'] == -1
        assert par['Point_maxnum'] == 25
        assert par['Xy_umstep'] == 0.0
        
        # Check array dimensions
        assert len(par['Scaler_divideby']) == 8
        assert len(par['Filename']) == 128
        
        print("Test passed: Structure initialized correctly.")
    else:
        print("Test failed: sxm_par is None.")
