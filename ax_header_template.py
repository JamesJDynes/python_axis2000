# ax_header_template.py
# Converted from ax_header_template.pro

def ax_header_template():
    """
    Prints a multi-line header template to the console.
    This is a Python conversion of the IDL procedure AX_HEADER_TEMPLATE.
    """
    
    header = """
; Copyright (c) 1998-2010 A.P. Hitchcock  All rights reserved
;+
;NAME:
;		
;
;LAST CHANGED: ----------------------------------- 	
;
; PURPOSE:
;	This 
;
; CATEGORY:
;	
;
; CALLING SEQUENCE:
; for procedures:
;	
;
; INPUTS:
;
;
; KEYWORDS:
;
;
; OUTPUTS:
;
;
; COMMON BLOCKS:
;
;
; SIDE EFFECTS:
;
;
; RESTRICTIONS:
;
;
; PROCEDURE:
;
;
; EXAMPLE:
;
;
; MODIFICATION HISTORY:
;
;-
"""
    print(header)

if __name__ == "__main__":
    # Run the function to display the template
    ax_header_template()
