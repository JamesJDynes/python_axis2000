import numpy as np

def sm_ipar():
    """
    Initializes the sm_par structure, which contains parameters for the SM data format.
    
    :return: A dictionary representing the sm_par structure with default values.
    """
    
    # Constants from the original file
    SM_PAR_ADC_PORTS = 8
    SM_PAR_DAC_PORTS = 4
    SM_PAR_SCALER_PORTS = 8
    SM_PAR_MAXPOINTLIST = 25
    SM_PAR_STRLEN = 128

    sm_par = {
        'filever': 0,
        'progver': 0,
        'col_device': 0,
        'row_device': 0,
        'strlen': SM_PAR_STRLEN,
        'adc_ports': SM_PAR_ADC_PORTS,
        'scaler_ports': SM_PAR_SCALER_PORTS,
        'dac_ports': SM_PAR_DAC_PORTS,
        'maxpointlist': SM_PAR_MAXPOINTLIST,
        'n_cols': 0,
        'n_rows': 0,
        'n_data': 0,
        'prescan_pixels': 0,
        'shutopen': 0,
        'bidirectional': 0,
        'clock_data_channel': 0,
        'pixel_channels': 0,
        'n_oneread_channels': 0,
        'oneread_channels': 0,
        'n_pointlist': 0,
        'disp_num_channels': 0,
        'disp_denom_channels': 0,
        'disp_raw': 0,
        'col_pixel_um': 0.0,
        'row_pixel_um': 0.0,
        'x_center_um': 0.0,
        'y_center_um': 0.0,
        'z_center_um': 0.0,
        'x_pzt_um': 0.0,
        'y_pzt_um': 0.0,
        'z_pzt_um': 0.0,
        'x_stg_um': 0.0,
        'y_stg_um': 0.0,
        'z_stg_um': 0.0,
        'x_det_um': 0.0,
        'y_det_um': 0.0,
        'z_det_um': 0.0,
        'z_osa_um': 0.0,
        'col_start_um': 0.0,
        'col_stop_um': 0.0,
        'row_start_um': 0.0,
        'row_stop_um': 0.0,
        'start_ev': 0.0,
        'stop_ev': 0.0,
        'dwell_msec': 0.0,
        'ring_gev': 0.0,
        'ring_ma': 0.0,
        'undulator_gap_mm': 0.0,
        'undulator_period_mm': 0.0,
        'ens_slit_um': 0.0,
        'exs_slit_um': 0.0,
        'exsy_slit_um': 0.0,
        'sgm_zero_order_steps': 0.0,
        'sgm_steps_per_angstrom': 0.0,
        'zp_d_um': 0.0,
        'zp_delta_nm': 0.0,
        'zp_stop_um': 0.0,
        'zp_osa_um': 0.0,
        'zp_osa_z_um': 0.0,
        'tilt_degrees': 0.0,
        'xpzt_nm_per_volt': 0.0,
        'ypzt_nm_per_volt': 0.0,
        'zpzt_nm_per_volt': 0.0,
        'xum_per_zum': 0.0,
        'yum_per_zum': 0.0,
        'clock_hertz': 0.0,
        'det1_volt1': 0.0,
        'det1_volt2': 0.0,
        'det2_volt1': 0.0,
        'det2_volt2': 0.0,
        'temp1_celsius': 0.0,
        'temp2_celsius': 0.0,
        'disp_min': 0.0,
        'disp_max': 0.0,
        'disp_gamma': 0.0,
        'disp_num_factors': np.zeros(SM_PAR_ADC_PORTS + SM_PAR_SCALER_PORTS + 1, dtype=float),
        'disp_denom_factors': np.zeros(SM_PAR_ADC_PORTS + SM_PAR_SCALER_PORTS + 1, dtype=float),
        'adc_voltsperbit': np.zeros(SM_PAR_ADC_PORTS, dtype=float),
        'adc_voltsoffset': np.zeros(SM_PAR_ADC_PORTS, dtype=float),
        'dac_voltsperbit': np.zeros(SM_PAR_DAC_PORTS, dtype=float),
        'dac_voltsoffset': np.zeros(SM_PAR_DAC_PORTS, dtype=float),
        # In Python, byte arrays for strings are better handled as empty strings
        # or fixed-size bytearrays if binary compatibility is needed.
        'col_title': bytearray(SM_PAR_STRLEN),
        'row_title': bytearray(SM_PAR_STRLEN),
        'beamline': bytearray(SM_PAR_STRLEN),
        'systime': bytearray(SM_PAR_STRLEN),
        'scientist': bytearray(SM_PAR_STRLEN),
        'sample': bytearray(SM_PAR_STRLEN),
        'comments1': bytearray(SM_PAR_STRLEN),
        'comments2': bytearray(SM_PAR_STRLEN),
        'original_filename': bytearray(SM_PAR_STRLEN),
        'zp_name': bytearray(SM_PAR_STRLEN),
        'temp1_name': bytearray(SM_PAR_STRLEN),
        'temp2_name': bytearray(SM_PAR_STRLEN),
        'scaler_divideby': bytearray(SM_PAR_SCALER_PORTS),
        'adc_channel_names': bytearray(SM_PAR_ADC_PORTS * SM_PAR_STRLEN),
        'scaler_channel_names': bytearray(SM_PAR_SCALER_PORTS * SM_PAR_STRLEN),
        'point_namestr': bytearray(SM_PAR_MAXPOINTLIST * SM_PAR_STRLEN),
        'point_xystr': bytearray(SM_PAR_MAXPOINTLIST * SM_PAR_STRLEN),
        'disp_name': bytearray(SM_PAR_STRLEN),
        'oneread_data': np.zeros(SM_PAR_ADC_PORTS + SM_PAR_SCALER_PORTS, dtype=int)
    }
    
    return sm_par

if __name__ == "__main__":
    # Test the initialization
    sm_parameters = sm_ipar()
    print("sm_par structure initialized:")
    print(f"Number of keys: {len(sm_parameters)}")
    print(f"File version: {sm_parameters['filever']}")
    print(f"ADC ports: {sm_parameters['adc_ports']}")
    print(f"Shape of disp_num_factors: {sm_parameters['disp_num_factors'].shape}")
    print(f"Length of col_title: {len(sm_parameters['col_title'])}")
