import numpy as np

def init_sd():
    """
    Initializes the SD (Scan Data) structure.
    This structure contains parameters used by the NSLS1 X1A STXM (old data formats - *.nc).
    
    Returns:
        dict: A dictionary representing the SD structure with default values.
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
        # Byte arrays in IDL are typically strings or byte buffers in Python.
        # Initializing as bytearrays of specific length to match IDL behavior if needed,
        # or just empty strings/bytes.
        'date_time': bytearray(24),
        'operator': bytearray(80),
        'sample': bytearray(80),
        'zone_plate': bytearray(80),
        'comment1': bytearray(80),
        'comment2': bytearray(80),
        'file_name': bytearray(256),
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
    # Test the initialization
    scan_data = init_sd()
    print("SD Structure Initialized:")
    print(f"Keys: {list(scan_data.keys())}")
    print(f"Sample type: {type(scan_data['sample'])}")
