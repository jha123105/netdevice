"""Core monitoring engine"""

import time
import threading
import subprocess
import platform
from datetime import datetime

class Monitor:
    """Main monitoring engine"""
    
    def __init__(self, database, alert_manager):
        self.db = database
        self.alerts = alert_manager
        self.running = False
        self.paused = False
        self.thread = None
        self.lock = threading.Lock()
        self.last_save_time = time.time()
        self.save_interval = 30
    
    def ping_device(self, ip_address):
        """Ping a device and return (status, response_time_ms)"""
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        command = ['ping', param, '1', '-w', '1000', ip_address]
        
        try:
            output = subprocess.run(command, capture_output=True, text=True, timeout=2)
            if output.returncode == 0:
                for line in output.stdout.split('\n'):
                    if 'time=' in line or 'time<' in line:
                        time_str = line.split('time=')[-1] if 'time=' in line else line.split('time<')[-1]
                        time_str = time_str.replace('ms', '').strip()
                        return True, float(time_str)
                return True, 0.0
            return False, 0.0
        except:
            return False, 0.0
    
    def update_devices(self):
        """Update all devices"""
        if self.paused:
            return
        
        with self.lock:
            ips = list(self.db.devices.keys())
        
        for ip in ips:
            status, response_time = self.ping_device(ip)
            
            with self.lock:
                if ip not in self.db.devices:
                    continue
                
                device = self.db.devices[ip]
                old_status = device['status']
                device['last_check'] = datetime.now()
                device['total_checks'] += 1
                
                if status:
                    device['status'] = 'Online'
                    device['last_response'] = response_time
                    device['uptime_count'] += 1
                    
                    self.db.history[ip].append(response_time)
                    if len(self.db.history[ip]) > 0:
                        device['avg_response'] = sum(self.db.history[ip]) / len(self.db.history[ip])
                    device['max_response'] = max(device['max_response'], response_time)
                    device['min_response'] = min(device['min_response'], response_time)
                    
                    if device['downtime_since']:
                        device['downtime_since'] = None
                else:
                    device['status'] = 'Offline'
                    device['last_response'] = 0
                    if not device['downtime_since']:
                        device['downtime_since'] = datetime.now()
                
                if device['total_checks'] > 0:
                    device['packet_loss'] = ((device['total_checks'] - device['uptime_count']) / device['total_checks']) * 100
                
                # Check alerts
                self.alerts.alert_status_change(device, ip, old_status, device['status'])
                if device['status'] == 'Online':
                    self.alerts.check_thresholds(device, ip)
        
        # Auto-save
        if time.time() - self.last_save_time >= self.save_interval:
            self.db.save()
            self.last_save_time = time.time()
    
    def start(self):
        """Start monitoring"""
        self.running = True
        self.thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.thread.start()
    
    def stop(self):
        """Stop monitoring"""
        self.running = False
        self.db.save()
        if self.thread:
            self.thread.join(timeout=1)
    
    def pause(self):
        """Pause monitoring"""
        self.paused = True
    
    def resume(self):
        """Resume monitoring"""
        self.paused = False
    
    def _monitor_loop(self):
        """Background monitoring loop"""
        while self.running:
            self.update_devices()
            time.sleep(1)
