# nexus_com.py
# Converted from nexus_com.pro
# This file defines a shared state dictionary for the NeXus file reader widget,
# mimicking the IDL COMMON block 'NEXUS_EVENT'.

NEXUS_STATE = {
    # Widget ID for the main NeXus widget
    'nexus': None,
    
    # Header information
    'nexus_head': None,
    
    # Top-level widget ID
    'NEXUS_ID': None,
    
    # List of available detector channels
    'NEXUS_Channel_List': [],
    
    # List of available spatial regions
    'NEXUS_Region_List': [],
    
    # Index of the image in a stack
    'nexus_image': 0,
    
    # Currently selected detector channel
    'nexus_ch': None,
    
    # Currently selected spatial region
    'nexus_region': None,
    
    # Dwell time in ms
    'nexus_dwell': 0.0,
    
    # Path to NeXus files
    'nexus_path': '',
    
    # Last file accessed
    'nexus_lastfile': '',
    
    # Widget ID of the draw widget
    'draw_nexus': None,
    
    # Draw window ID value
    'NexusImg': None,
    
    # Flag: if True, do not auto-save the file read
    'Nexus_no_save': False,
    
    # Flag: if True, compute stack map
    'Nexus_map': False,
    
    # Base widget ID for the AX_NEXUS_VIEWER
    'AX_NEXUS_VIEWER_ID': None,
    
    # Last folder used by the viewer
    'anv_folder': '',
    
    # Flag for ptychography read mode
    'ptycho_flag': False,
    
    # List of HDF5 files for the viewer
    'anv_filelist': [],
    
    # Index of the currently viewed file
    'anv_current_file': 0,
    
    # Draw widget ID for the viewer display
    'ANV_NexusImg': None,
    
    # Flag to flip the image
    'NEXUS_flip': False,
    
    # Flag for preview mode (read & display immediately)
    'preview_flag': False,
    
    # Source of the NeXus file (e.g., 'pySTXM', 'pixelator')
    'nexus_source': '',
    
    # Ring current normalization value
    'nexus_norm_value': 0.0
}

if __name__ == "__main__":
    print("--- NEXUS_STATE Initial Values ---")
    for key, value in NEXUS_STATE.items():
        if value is None or isinstance(value, (bool, int, float, str, list)):
            print(f"{key}: {value}")
        else:
            print(f"{key}: <Object or Array>")
            
    # Demonstrate modifying the state
    NEXUS_STATE['nexus_path'] = '/data/nexus/'
    NEXUS_STATE['nexus_lastfile'] = 'scan_001.nxs'
    NEXUS_STATE['NEXUS_Channel_List'] = ['TEY', 'PFY_C', 'PFY_O']
    
    print("\n--- NEXUS_STATE Modified Values ---")
    print(f"nexus_path: {NEXUS_STATE['nexus_path']}")
    print(f"nexus_lastfile: {NEXUS_STATE['nexus_lastfile']}")
    print(f"NEXUS_Channel_List: {NEXUS_STATE['NEXUS_Channel_List']}")
