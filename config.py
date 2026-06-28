"""Configuration and color definitions"""

import os
import json

class Colors:
    """Terminal color codes"""
    HEADER = '\033[95m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'
    GRAY = '\033[90m'
    MAGENTA = '\033[35m'
    ORANGE = '\033[33m'
    BG_BLACK = '\033[40m'
    BG_GRAY = '\033[100m'
    BG_DARK = '\033[48;5;236m'

class Settings:
    """Application settings"""
    def __init__(self, config_file="settings.json"):
        self.config_file = config_file
        self.data = {
            "save_interval": 30,
            "ping_timeout": 1.0,
            "sound_enabled": True,
            "theme": "dark",
            "sort_by": "status",
            "sort_order": "asc",
            "show_sparklines": True,
            "notification_thresholds": {
                "packet_loss_warning": 5.0,
                "packet_loss_critical": 10.0,
                "response_warning": 100.0,
                "response_critical": 200.0,
                "uptime_warning": 99.0
            }
        }
        self.load()
    
    def load(self):
        """Load settings from file"""
        try:
            if os.path.exists(self.config_file):
                with open(self.config_file, 'r') as f:
                    saved = json.load(f)
                    self.data.update(saved)
        except:
            pass
    
    def save(self):
        """Save settings to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.data, f, indent=2)
        except:
            pass
    
    def get(self, key, default=None):
        """Get a setting value"""
        return self.data.get(key, default)
    
    def set(self, key, value):
        """Set a setting value"""
        self.data[key] = value
        self.save()
