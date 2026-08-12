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

import json
import os

# Use user's home directory or current directory
CONFIG_FILE = os.path.join(os.getcwd(), "axis_config.json")

def load_config():
    print(f"DEBUG: Loading config from {CONFIG_FILE}")
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, 'r') as f:
                data = json.load(f)
                print(f"DEBUG: Config loaded: {data}")
                return data
        except Exception as e:
            print(f"DEBUG: Error loading config: {e}")
            return {}
    else:
        print("DEBUG: Config file not found.")
    return {}

def save_config(state):
    print(f"DEBUG: Saving config to {CONFIG_FILE}")
    try:
        with open(CONFIG_FILE, 'w') as f:
            json.dump(state, f, indent=4)
        print("DEBUG: Config saved.")
    except Exception as e:
        print(f"DEBUG: Error saving config: {e}")
