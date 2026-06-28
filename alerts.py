"""Alert and notification system"""

import sys
import platform
import time
from datetime import datetime

class AlertManager:
    """Manage alerts and notifications"""
    
    def __init__(self, settings):
        self.settings = settings
        self.log_file = "uptime.log"
        self.alert_cooldown = {}  # Prevent alert spam
        self.cooldown_seconds = 300  # 5 minutes between repeat alerts
    
    def play_sound(self, sound_type="alert"):
        """Play different sound patterns"""
        if not self.settings.get('sound_enabled', True):
            return
        
        try:
            if platform.system().lower() == 'windows':
                import winsound
                if sound_type == "alert":
                    winsound.Beep(1000, 200)
                    time.sleep(0.1)
                    winsound.Beep(800, 300)
                elif sound_type == "warning":
                    winsound.Beep(600, 150)
                    time.sleep(0.05)
                    winsound.Beep(600, 150)
                elif sound_type == "recovery":
                    winsound.Beep(800, 100)
                    time.sleep(0.05)
                    winsound.Beep(1000, 200)
            else:
                # Linux/Mac
                if sound_type == "alert":
                    sys.stdout.write('\a\a')
                elif sound_type == "warning":
                    sys.stdout.write('\a')
                elif sound_type == "recovery":
                    sys.stdout.write('\a')
                sys.stdout.flush()
        except:
            pass
    
    def log_event(self, message, level="INFO"):
        """Log event to file"""
        try:
            timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            with open(self.log_file, 'a') as f:
                f.write(f"[{timestamp}] [{level}] {message}\n")
        except:
            pass
    
    def check_thresholds(self, device, ip):
        """Check if device exceeds notification thresholds"""
        alerts = []
        thresholds = self.settings.get('notification_thresholds', {})
        
        # Check packet loss
        packet_loss = device.get('packet_loss', 0)
        if packet_loss >= thresholds.get('packet_loss_critical', 10):
            alerts.append(('critical', f"CRITICAL packet loss on {device['name']}: {packet_loss:.1f}%"))
        elif packet_loss >= thresholds.get('packet_loss_warning', 5):
            alerts.append(('warning', f"High packet loss on {device['name']}: {packet_loss:.1f}%"))
        
        # Check response time
        response = device.get('avg_response', 0)
        if response >= thresholds.get('response_critical', 200):
            alerts.append(('critical', f"CRITICAL response time on {device['name']}: {response:.1f}ms"))
        elif response >= thresholds.get('response_warning', 100):
            alerts.append(('warning', f"High response time on {device['name']}: {response:.1f}ms"))
        
        # Trigger alerts with cooldown
        for level, message in alerts:
            if self._can_alert(ip, level):
                self.log_event(message, level.upper())
                if level == 'critical':
                    self.play_sound('alert')
                else:
                    self.play_sound('warning')
                self._set_cooldown(ip, level)
        
        return alerts
    
    def alert_status_change(self, device, ip, old_status, new_status):
        """Alert on status changes"""
        if old_status == new_status:
            return
        
        if new_status == 'Offline':
            message = f"ALERT: {device['name']} ({ip}) went OFFLINE!"
            self.log_event(message, "CRITICAL")
            self.play_sound('alert')
        elif new_status == 'Online' and old_status == 'Offline':
            downtime = device.get('downtime_since')
            if downtime:
                duration = str(datetime.now() - downtime).split('.')[0]
                message = f"RECOVERY: {device['name']} ({ip}) back online after {duration}"
            else:
                message = f"RECOVERY: {device['name']} ({ip}) back online"
            self.log_event(message, "INFO")
            self.play_sound('recovery')
    
    def _can_alert(self, ip, level):
        """Check if alert cooldown has passed"""
        key = f"{ip}_{level}"
        if key in self.alert_cooldown:
            return time.time() - self.alert_cooldown[key] > self.cooldown_seconds
        return True
    
    def _set_cooldown(self, ip, level):
        """Set alert cooldown"""
        self.alert_cooldown[f"{ip}_{level}"] = time.time()
