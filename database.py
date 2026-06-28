"""JSON database handling for device storage"""

import json
import os
from datetime import datetime
from collections import deque

class Database:
    """Handle device data persistence"""
    
    def __init__(self, db_file="devices.json"):
        self.db_file = db_file
        self.devices = {}
        self.history = {}
        self.groups = {}
    
    def load(self):
        """Load devices from database"""
        try:
            if os.path.exists(self.db_file):
                with open(self.db_file, 'r') as f:
                    data = json.load(f)
                    
                    # Load groups
                    self.groups = data.get('groups', {})
                    
                    # Load devices
                    for ip, device_data in data.get('devices', {}).items():
                        self.devices[ip] = {
                            'name': device_data.get('name', ip),
                            'group': device_data.get('group', 'Default'),
                            'status': 'Unknown',
                            'last_response': 0,
                            'last_check': None,
                            'uptime_count': device_data.get('uptime_count', 0),
                            'total_checks': device_data.get('total_checks', 0),
                            'start_time': datetime.fromisoformat(device_data['start_time']) 
                                if 'start_time' in device_data else datetime.now(),
                            'downtime_since': None,
                            'avg_response': device_data.get('avg_response', 0),
                            'max_response': device_data.get('max_response', 0),
                            'min_response': device_data.get('min_response', float('inf')),
                            'packet_loss': device_data.get('packet_loss', 0),
                            'tags': device_data.get('tags', [])
                        }
                        self.history[ip] = deque(maxlen=20)
                        if 'history' in device_data:
                            for val in device_data['history']:
                                self.history[ip].append(val)
                
                return len(self.devices)
        except Exception as e:
            print(f"Error loading database: {e}")
        return 0
    
    def save(self):
        """Save devices to database"""
        try:
            data = {
                'groups': self.groups,
                'devices': {}
            }
            
            for ip, device in self.devices.items():
                data['devices'][ip] = {
                    'name': device['name'],
                    'group': device.get('group', 'Default'),
                    'uptime_count': device['uptime_count'],
                    'total_checks': device['total_checks'],
                    'start_time': device['start_time'].isoformat(),
                    'avg_response': device['avg_response'],
                    'max_response': device['max_response'],
                    'min_response': device['min_response'] 
                        if device['min_response'] != float('inf') else 0,
                    'packet_loss': device['packet_loss'],
                    'tags': device.get('tags', []),
                    'history': list(self.history.get(ip, []))
                }
            
            with open(self.db_file, 'w') as f:
                json.dump(data, f, indent=2)
        except Exception as e:
            print(f"Error saving database: {e}")
    
    def add_device(self, ip, name="", group="Default"):
        """Add a new device"""
        if ip in self.devices:
            return False
        
        if not name:
            name = ip
        
        self.devices[ip] = {
            'name': name,
            'group': group,
            'status': 'Unknown',
            'last_response': 0,
            'last_check': None,
            'uptime_count': 0,
            'total_checks': 0,
            'start_time': datetime.now(),
            'downtime_since': None,
            'avg_response': 0,
            'max_response': 0,
            'min_response': float('inf'),
            'packet_loss': 0,
            'tags': []
        }
        self.history[ip] = deque(maxlen=20)
        
        # Auto-create group if doesn't exist
        if group not in self.groups:
            self.groups[group] = {'description': '', 'color': 'white'}
        
        return True
    
    def remove_device(self, ip):
        """Remove a device"""
        if ip in self.devices:
            del self.devices[ip]
            if ip in self.history:
                del self.history[ip]
            return True
        return False
    
    def edit_device(self, ip, new_name=None, new_ip=None, new_group=None):
        """Edit device properties"""
        if ip not in self.devices:
            return False, "Device not found"
        
        device = self.devices[ip]
        
        # Change IP
        if new_ip and new_ip != ip:
            if new_ip in self.devices:
                return False, "New IP already exists"
            
            self.devices[new_ip] = device.copy()
            del self.devices[ip]
            if ip in self.history:
                self.history[new_ip] = self.history[ip]
                del self.history[ip]
            ip = new_ip
        
        # Change name
        if new_name:
            self.devices[ip]['name'] = new_name
        
        # Change group
        if new_group:
            self.devices[ip]['group'] = new_group
            if new_group not in self.groups:
                self.groups[new_group] = {'description': '', 'color': 'white'}
        
        return True, "Device updated"
    
    def get_devices_by_group(self, group=None):
        """Get devices filtered by group"""
        if group:
            return {ip: d for ip, d in self.devices.items() 
                   if d.get('group') == group}
        return self.devices
    
    def get_stats(self):
        """Get overall statistics"""
        total = len(self.devices)
        online = sum(1 for d in self.devices.values() if d['status'] == 'Online')
        offline = total - online
        
        total_checks = sum(d['total_checks'] for d in self.devices.values())
        total_uptime = sum(d['uptime_count'] for d in self.devices.values())
        overall_uptime = (total_uptime / total_checks * 100) if total_checks > 0 else 0
        
        return {
            'total': total,
            'online': online,
            'offline': offline,
            'overall_uptime': overall_uptime,
            'total_checks': total_checks
        }
