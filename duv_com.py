# duv_com.py
# Converted from duv_com.pro
# This file defines a shared state dictionary for DUV stack data,
# mimicking the IDL COMMON block 'DUV_COM'.

DUV_STATE = {
    # Dimensions and axes for the overall scan/map
    'duv_nx': 0,
    'duv_ny': 0,
    'duv_x': None,  # Expected to be a numpy array
    'duv_y': None,  # Expected to be a numpy array
    
    # Total number of points
    'duv_npoints': 0,
    
    # Dimensions and axes for an individual image
    'duv_img_nx': 0,
    'duv_img_ny': 0,
    'duv_img_x': None, # Expected to be a numpy array
    'duv_img_y': None, # Expected to be a numpy array
    
    # Laser information fields
    'laser_info_1': '',
    'laser_info_2': '',
    'laser_info_3': '',
    'laser_info_4': ''
}

# To use this shared state in other modules, import the dictionary:
# from duv_com import DUV_STATE
#
# Example of accessing a value:
# nx = DUV_STATE['duv_nx']
#
# Example of setting a value:
# DUV_STATE['duv_nx'] = 100

if __name__ == "__main__":
    print("--- DUV_STATE Initial Values ---")
    for key, value in DUV_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    DUV_STATE['duv_nx'] = 25
    DUV_STATE['duv_ny'] = 25
    DUV_STATE['duv_img_nx'] = 512
    DUV_STATE['duv_img_ny'] = 512
    DUV_STATE['laser_info_1'] = "HeNe 633nm"
    
    print("\n--- DUV_STATE Modified Values ---")
    print(f"duv_nx: {DUV_STATE['duv_nx']}")
    print(f"duv_ny: {DUV_STATE['duv_ny']}")
    print(f"duv_img_nx: {DUV_STATE['duv_img_nx']}")
    print(f"duv_img_ny: {DUV_STATE['duv_img_ny']}")
    print(f"laser_info_1: {DUV_STATE['laser_info_1']}")
