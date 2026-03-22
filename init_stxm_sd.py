def init_stxm_sd():
    """
    Initializes and returns a dictionary representing the STXM_SD structure.
    
    This is a Python conversion of the IDL procedure init_stxm_sd.
    It creates a dictionary with all the fields from the STXM_SD common block,
    initialized to default zero or empty values.
    
    Returns:
        dict: A dictionary containing the STXM scan data structure.
    """
    
    sd = {
        'version_number': 0,
        'scan_driver_mode': 0,
        'scan_width': 0,
        'scan_height': 0,
        'i0_mode': 0,
        'clock_frequency': 0,
        'x_start': 0.0,
        'x_stop': 0.0,
        'y_start': 0.0,
        'y_stop': 0.0,
        'x_step_size': 0.0,
        'y_step_size': 0.0,
        'focus_position': 0.0,
        'dwell_time': 0.0,
        'x_prescan_distance': 0.0,
        'y_prescan_distance': 0.0,
        'x_postscan_distance': 0.0,
        'y_postscan_distance': 0.0,
        'flyback_velocity': 0.0,
        'entrance_slit': 0.0,
        'exit_slit': 0.0,
        'wavelength': 0.0,
        'date_time': "",
        'operator': "",
        'sample': "",
        'zone_plate': "",
        'comment1': "",
        'comment2': "",
        'file_name': "",
        'ring_current': 0.0,
        'undulator_gap': 0.0,
        'idling_time': 0.0,
        'auto_shutter': 0,
        'x_center': 0.0,
        'y_center': 0.0,
        'z_center': 0.0,
        'z_start': 0.0,
        'z_stop': 0.0,
        'z_step_size': 0.0,
        'x_pzt_offset': 0.0,
        'y_pzt_offset': 0.0,
        'initial_lambda': 0.0,
        'final_lambda': 0.0,
        'sgm_step_size': 0.0,
        'dx_dl': 0.0,
        'dy_dl': 0.0,
        'dz_de': 0.0
    }
    
    return sd

if __name__ == "__main__":
    # --- Test Harness ---
    print("--- Testing init_stxm_sd ---")
    
    # Call the function to get the initialized structure
    stxm_sd_struct = init_stxm_sd()
    
    # Verify a few key fields
    print(f"scan_driver_mode: {stxm_sd_struct['scan_driver_mode']}")
    print(f"x_start: {stxm_sd_struct['x_start']}")
    print(f"date_time: '{stxm_sd_struct['date_time']}'")
    
    assert stxm_sd_struct['scan_driver_mode'] == 0
    assert stxm_sd_struct['x_start'] == 0.0
    assert stxm_sd_struct['date_time'] == ""
    
    print("\nTest passed. Structure initialized with default values.")
