# 
#   This file is part of aXis2000 (Python Version).
# 
#   Copyright (C) 2026 James J. Dynes
# 
#   aXis2000 is free software: you can redistribute it and/or modify
#   it under the terms of the GNU General Public License as published by
#   the Free Software Foundation, either version 3 of the License, or
#   (at your option) any later version.
# 
#   aXis2000 is distributed in the hope that it will be useful,
#   but WITHOUT ANY WARRANTY; without even the implied warranty of
#   MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#   GNU General Public License for more details <https://www.gnu.org/licenses/>.
# 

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
