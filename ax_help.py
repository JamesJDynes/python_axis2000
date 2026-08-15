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

import os
import sys
import webbrowser
from axis_log import log

def get_base_dir():
    """Returns the base directory of the aXis2000 repository."""
    return os.path.dirname(os.path.abspath(__file__))

def get_docs_dir():
    """Returns the absolute path to the docs directory."""
    return os.path.join(get_base_dir(), "docs")

def open_help(doc_name="index.md", anchor=None):
    """
    Opens the specified documentation topic in the user's default web browser.
    
    Parameters:
        doc_name (str): The filename in docs/ (e.g. 'stack_processing.md', 'pca_ca_analysis.md').
        anchor (str): Optional heading anchor (e.g. 'energy-calibration').
    """
    if not doc_name.endswith('.md') and not doc_name.endswith('.html'):
        doc_name = f"{doc_name}.md"
        
    docs_dir = get_docs_dir()
    target_path = os.path.join(docs_dir, doc_name)
    
    # Check if a built MkDocs HTML site exists in site/
    site_html = os.path.join(get_base_dir(), "site", doc_name.replace('.md', '.html'))
    if os.path.exists(site_html):
        target_path = site_html

    if not os.path.exists(target_path):
        # Fallback to index.md if specified doc doesn't exist
        target_path = os.path.join(docs_dir, "index.md")

    # Format URL with file:// scheme
    norm_path = os.path.normpath(target_path).replace('\\', '/')
    file_url = f"file:///{norm_path}"
    if anchor:
        file_url += f"#{anchor.lstrip('#')}"
        
    log(f"Opening User Help: {file_url}")
    try:
        webbrowser.open(file_url)
        return True
    except Exception as e:
        log(f"Error opening help URL {file_url}: {e}")
        return False
