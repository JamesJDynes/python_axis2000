from ax_config import load_config

# Default state
SDF_STATE = {
    'sdf_path': '',
    'sdf_lastfile': '',
    'norm_value': 220.0,
    'norm_flag': True,
    'xy_correct_flag': False,
    'sdf_silent': False,
    'sdf_string': '',
    'sdf_struct': None,
    'sdf_struct_name': ''
}

# Load saved state
saved_state = load_config()
if saved_state:
    SDF_STATE.update(saved_state)
