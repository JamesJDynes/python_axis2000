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
