import webbrowser
import tkinter as tk

# Placeholder for common blocks or global state
# In a real application, these would be imported from a config module
# This mimics the @axis_com common block
AXIS_STATE = {
    'Uprompt': None,  # This will hold the Tkinter Text widget or similar
    'gr_scale': 1.0,
    'Net_command': '' # Not strictly needed with Python's webbrowser module, but kept for compatibility
}

def axis_web(event_x=0, event_y=0, site=None):
    """
    Opens a web browser to access synchrotron or other sites.
    
    :param event_x: X-value of pixel clicked (simulated)
    :param event_y: Y-value of pixel clicked (simulated)
    :param site: Code for web site to go to (optional)
    """
    global AXIS_STATE
    
    gr_scale = AXIS_STATE.get('gr_scale', 1.0)
    
    # Determine site based on coordinates if not provided
    if not site:
        site = 'nowhere'
        webx = int(float(event_x) / gr_scale)
        weby = int(float(event_y) / gr_scale)
        
        print(f"Coordinates: {webx}, {weby}")

        if 0 <= webx <= 120:
            if 250 <= weby <= 280: site = 'ALS'
            elif 230 <= weby <= 249: site = 'Alba'
            elif 200 <= weby <= 229: site = 'Bessy'
            elif 170 <= weby <= 195: site = 'CLS'
            elif 145 <= weby <= 165: site = 'Diamond'
            elif 115 <= weby <= 140: site = 'Elettra'
            elif 85 <= weby <= 110: site = 'Max IV'
            
        if 200 <= webx <= 360:
            if 250 <= weby <= 295: site = 'NSRRC'
            elif 230 <= weby <= 250: site = 'PLS'
            elif 185 <= weby <= 225: site = 'Photon Factory'
            elif 165 <= weby <= 185: site = 'SLS'
            elif 140 <= weby <= 165: site = 'Soleil'
            elif 110 <= weby <= 135: site = 'SSRL'
            elif 90 <= weby <= 110: site = 'UVSOR'
        else:
            # The original logic had an 'else' for the second block, 
            # but it was nested in a way that implied if NOT in the second block range
            # AND weby < 70.
            # Let's replicate the structure:
            if not (200 <= webx <= 360):
                if weby < 70: site = 'AXIS2000'

    site = site.strip()
    print(f'Contacting XRM web site: {site}')
    
    url = ""
    message = ""
    
    if site == 'ALS':
        message = 'contacting ALS web site . . .'
        url = 'https://als.lbl.gov/beamlines/5-3-2-2/'
    elif site == 'Alba':
        message = 'contacting Alba web site . . .'
        url = 'https://intranet.cells.es/Beamlines/XM/'
    elif site == 'Bessy':
        message = 'contacting Bessy MAXYMUS web site . . .'
        url = 'https://www.helmholtz-berlin.de/pubbin/igama_output?modus=einzel&sprache=en&gid=1885'
    elif site == 'CLS':
        message = 'contacting CLS web site . . .'
        url = 'https://sm.lightsource.ca/'
    elif site == 'Diamond':
        message = 'contacting Diamond STXM web site . . .'
        url = 'https://www.diamond.ac.uk/Instruments/Imaging-and-Microscopy/I08.html'
    elif site == 'Elettra':
        message = 'contacting ELETTRA Twinmic web site . . .'
        url = 'https://www.elettra.trieste.it/it/lightsources/elettra/elettra-beamlines/twinmic/twinmic.html'
    elif site == 'Max IV':
        message = 'contacting Max IV Softimax web site . . .'
        url = 'https://www.maxiv.lu.se/beamlines-accelerators/beamlines/softimax/'
    elif site == 'NSRRC':
        message = 'contacting NSRRC STXM web site . . .'
        url = 'https://www.nsrrc.org.tw/English/research8_1_peem.aspx/'
    elif site == 'PLS':
        message = 'contacting PLS web site . . .'
        url = 'http://pal.postech.ac.kr/paleng/bl/10A/'
    elif site == 'Photon Factory':
        message = 'contacting Photon Factory web site . . .'
        url = 'https://www.kek.jp/en/Facility/IMSS/PF/PFRing/Imaging/'
    elif site == 'SLS':
        message = 'contacting  SLS Pollux web site . . .'
        url = 'https://www.psi.ch/en/sls/pollux'
    elif site == 'Soleil':
        message = 'contacting Soleil HERMES web site . . .'
        url = 'https://www.synchrotron-soleil.fr/en/beamlines/hermes/'
    elif site == 'SSRL':
        message = 'contacting SSRL web site . . .'
        url = 'https://www-ssrl.slac.stanford.edu/content/beam-lines/bl13-1/'
    elif site == 'UVSOR':
        message = 'contacting UVSOR STXM web site . . .'
        url = 'https://www.uvsor.ims.ac.jp/staff/BL4U/index.html'
    elif site == 'AXIS2000':
        message = 'contacting aXis2000 web site . . .'
        url = 'http://unicorn.mcmaster.ca/aXis2000.html'
    else:
        print('This web site is unknown')
        return

    # Update UI if available
    uprompt = AXIS_STATE.get('Uprompt')
    if uprompt:
        try:
             if isinstance(uprompt, tk.Text):
                uprompt.insert(tk.END, message + '\n')
                uprompt.see(tk.END)
        except:
            pass
    else:
        print(message)

    # Open the URL
    if url:
        webbrowser.open(url)

if __name__ == '__main__':
    # Simple test
    print("--- Testing axis_web ---")
    
    # Test direct site access
    axis_web(site='AXIS2000')
    
    # Test coordinate access (simulating a click on the logo)
    # Example: weby < 70 -> AXIS2000
    # axis_web(event_x=50, event_y=50)
