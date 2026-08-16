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
import re
import webbrowser
from axis_log import log

def get_base_dir():
    """Returns the base directory of the aXis2000 repository."""
    return os.path.dirname(os.path.abspath(__file__))

def get_docs_dir():
    """Returns the absolute path to the docs directory."""
    return os.path.join(get_base_dir(), "docs")

def format_inline(text):
    """Formats bold, italic, code, and links in inline text for HTML generation."""
    def link_repl(m):
        label, url = m.group(1), m.group(2)
        if url.endswith('.md'):
            url = url[:-3] + '.html'
        elif '.md#' in url:
            url = url.replace('.md#', '.html#')
        return f'<a href="{url}">{label}</a>'
    
    text = re.sub(r'\[(.*?)\]\((.*?)\)', link_repl, text)
    text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
    text = re.sub(r'`(.*?)`', r'<code>\1</code>', text)
    text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
    return text

def convert_md_to_html(md_path):
    """
    Converts a Markdown file to a beautifully styled standalone HTML file.
    Uses pure Python standard library (no external dependencies required).
    Guarantees that help topics open directly in default web browsers (Edge/Chrome/Firefox/Safari)
    without triggering OS file association popups for text editors or IDEs.
    """
    if not os.path.exists(md_path):
        return md_path
        
    html_path = md_path[:-3] + ".html" if md_path.endswith(".md") else md_path + ".html"
    
    # Return cached html if up to date
    if os.path.exists(html_path) and os.path.getmtime(html_path) >= os.path.getmtime(md_path):
        return html_path

    try:
        with open(md_path, 'r', encoding='utf-8') as f:
            lines = f.readlines()

        html_lines = []
        in_code_block = False
        in_table = False
        in_list = False

        for line in lines:
            raw_line = line.rstrip('\r\n')
            
            # Code block toggle
            if raw_line.startswith('```'):
                if in_code_block:
                    html_lines.append('</code></pre>')
                    in_code_block = False
                else:
                    lang = raw_line[3:].strip()
                    html_lines.append(f'<pre><code class="{lang}">')
                    in_code_block = True
                continue

            if in_code_block:
                escaped = raw_line.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
                html_lines.append(escaped)
                continue

            # Blank line
            if not raw_line.strip():
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                if in_table:
                    html_lines.append('</table>')
                    in_table = False
                continue

            # Headings
            if raw_line.startswith('#'):
                if in_list: html_lines.append('</ul>'); in_list = False
                if in_table: html_lines.append('</table>'); in_table = False
                
                match = re.match(r'^(#{1,6})\s+(.*)$', raw_line)
                if match:
                    level = len(match.group(1))
                    title = match.group(2)
                    anchor_id = re.sub(r'[^\w\- ]', '', title.lower()).replace(' ', '-')
                    title_formatted = format_inline(title)
                    html_lines.append(f'<h{level} id="{anchor_id}">{title_formatted}</h{level}>')
                    continue

            # Horizontal rule
            if raw_line.strip() in ['---', '***', '___']:
                if in_list: html_lines.append('</ul>'); in_list = False
                if in_table: html_lines.append('</table>'); in_table = False
                html_lines.append('<hr>')
                continue

            # Unordered List items
            if raw_line.strip().startswith(('* ', '- ', '+ ')):
                if in_table: html_lines.append('</table>'); in_table = False
                if not in_list:
                    html_lines.append('<ul>')
                    in_list = True
                item_text = raw_line.strip()[2:]
                html_lines.append(f'<li>{format_inline(item_text)}</li>')
                continue

            # Table rows
            if '|' in raw_line:
                if in_list: html_lines.append('</ul>'); in_list = False
                parts = [p.strip() for p in raw_line.strip('|').split('|')]
                if all(re.match(r'^:?-+:?$', p) for p in parts if p):
                    continue
                if not in_table:
                    html_lines.append('<table>')
                    in_table = True
                    html_lines.append('<tr>' + ''.join(f'<th>{format_inline(p)}</th>' for p in parts) + '</tr>')
                else:
                    html_lines.append('<tr>' + ''.join(f'<td>{format_inline(p)}</td>' for p in parts) + '</tr>')
                continue

            # Normal Paragraph
            if in_list: html_lines.append('</ul>'); in_list = False
            if in_table: html_lines.append('</table>'); in_table = False
            html_lines.append(f'<p>{format_inline(raw_line)}</p>')

        if in_list: html_lines.append('</ul>')
        if in_table: html_lines.append('</table>')

        body_content = '\n'.join(html_lines)
        doc_title = os.path.basename(md_path).replace('.md', '').replace('_', ' ').title()

        full_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{doc_title} - aXis2000 Manual</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
            line-height: 1.6;
            color: #24292e;
            max-width: 900px;
            margin: 0 auto;
            padding: 20px 30px;
            background-color: #ffffff;
        }}
        header {{
            border-bottom: 2px solid #e1e4e8;
            padding-bottom: 10px;
            margin-bottom: 20px;
        }}
        header a {{
            color: #0366d6;
            text-decoration: none;
            font-weight: bold;
            margin-right: 15px;
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: #1565c0;
            margin-top: 24px;
            margin-bottom: 16px;
            font-weight: 600;
        }}
        h1 {{ font-size: 2em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }}
        h2 {{ font-size: 1.5em; border-bottom: 1px solid #eaecef; padding-bottom: 0.3em; }}
        a {{ color: #0366d6; text-decoration: none; }}
        a:hover {{ text-decoration: underline; }}
        code {{ background-color: rgba(27,31,35,0.05); padding: 0.2em 0.4em; border-radius: 3px; font-family: SFMono-Regular, Consolas, "Liberation Mono", Menlo, monospace; font-size: 85%; }}
        pre {{ background-color: #f6f8fa; padding: 16px; overflow: auto; border-radius: 6px; }}
        pre code {{ background-color: transparent; padding: 0; }}
        table {{ border-collapse: collapse; width: 100%; margin: 15px 0; }}
        th, td {{ border: 1px solid #dfe2e5; padding: 8px 13px; text-align: left; }}
        th {{ background-color: #f6f8fa; font-weight: bold; }}
        tr:nth-child(even) {{ background-color: #f8f9fa; }}
        hr {{ height: 0.25em; padding: 0; margin: 24px 0; background-color: #e1e4e8; border: 0; }}
        blockquote {{ padding: 0 1em; color: #6a737d; border-left: 0.25em solid #dfe2e5; margin: 0; }}
        .nav-bar {{ background-color: #f1f8ff; padding: 10px 15px; border-radius: 6px; border: 1px solid #c8e1ff; margin-bottom: 25px; }}
    </style>
</head>
<body>
    <div class="nav-bar">
        📖 <strong>aXis2000 Manual</strong> &nbsp;|&nbsp; 
        <a href="index.html">Home</a> &bull;
        <a href="getting_started.html">Getting Started</a> &bull;
        <a href="stack_processing.html">Stack Processing</a> &bull;
        <a href="alignment_guide.html">Alignment</a> &bull;
        <a href="filters_and_smoothing.html">Filters</a> &bull;
        <a href="pca_ca_analysis.html">PCA / CA</a> &bull;
        <a href="file_formats.html">Formats</a>
    </div>
    {body_content}
</body>
</html>"""

        with open(html_path, 'w', encoding='utf-8') as f:
            f.write(full_html)

        return html_path
    except Exception as e:
        log(f"Error compiling markdown to html: {e}")
        return md_path

def open_help(doc_name="index.md", anchor=None):
    """
    Opens the specified documentation topic in the user's default web browser.
    Ensures .html version is compiled so OS default web browser opens without UAC or IDE popups.
    
    Parameters:
        doc_name (str): The filename in docs/ (e.g. 'stack_processing.md', 'pca_ca_analysis.md').
        anchor (str): Optional heading anchor (e.g. 'energy-calibration').
    """
    if not doc_name.endswith('.md') and not doc_name.endswith('.html'):
        doc_name = f"{doc_name}.md"
        
    docs_dir = get_docs_dir()
    md_path = os.path.join(docs_dir, doc_name)
    
    if not os.path.exists(md_path):
        md_path = os.path.join(docs_dir, "index.md")

    # Render/compile to HTML to guarantee web browser launching across all platforms
    target_path = convert_md_to_html(md_path)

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
