"""Utility functions"""

import os
import platform
import shutil

def get_terminal_width():
    """Get terminal width, default to 80 if can't determine"""
    try:
        return shutil.get_terminal_size().columns
    except:
        return 80

def clear_screen():
    """Clear the terminal screen"""
    os.system('cls' if platform.system().lower() == 'windows' else 'clear')

def draw_line(char="─", width=None):
    """Draw a horizontal line"""
    if width is None:
        width = get_terminal_width()
    return char * width

def truncate(text, max_len):
    """Truncate text with ellipsis"""
    if len(text) <= max_len:
        return text
    return text[:max_len-3] + "..."

def format_duration(seconds):
    """Format seconds into human readable duration"""
    if seconds < 60:
        return f"{seconds:.0f}s"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.0f}m"
    elif seconds < 86400:
        hours = seconds / 3600
        return f"{hours:.0f}h"
    else:
        days = seconds / 86400
        return f"{days:.0f}d"

def validate_ip(ip):
    """Validate IPv4 address format"""
    parts = ip.split('.')
    return len(parts) == 4 and all(part.isdigit() and 0 <= int(part) <= 255 for part in parts)
