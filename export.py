"""Export module for reports"""

import csv
import json
from datetime import datetime
from config import Colors

def export_report(database, filename=None, format='csv'):
    """Export device statistics to file"""
    if not filename:
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        extension = 'csv' if format == 'csv' else 'json'
        filename = f"uptime_report_{timestamp}.{extension}"
    
    try:
        if format == 'csv':
            return _export_csv(database, filename)
        elif format == 'json':
            return _export_json(database, filename)
        else:
            return False, f"Unsupported format: {format}"
    except Exception as e:
        return False, str(e)

def _export_csv(database, filename):
    """Export to CSV format"""
    with open(filename, 'w', newline='') as f:
        writer = csv.writer(f)
        
        # Header
        writer.writerow([
            'Device Name', 'IP Address', 'Group', 'Status', 
            'Last Response (ms)', 'Avg Response (ms)', 
            'Min Response (ms)', 'Max Response (ms)',
            'Uptime %', 'Total Checks', 'Packet Loss %',
            'Monitoring Since', 'Last Check'
        ])
        
        # Data rows
        for ip, device in database.devices.items():
            uptime_pct = (device['uptime_count'] / device['total_checks'] * 100) \
                if device['total_checks'] > 0 else 0
            
            writer.writerow([
                device['name'],
                ip,
                device.get('group', 'Default'),
                device['status'],
                f"{device['last_response']:.1f}" if device['last_response'] > 0 else 'N/A',
                f"{device['avg_response']:.1f}" if device['avg_response'] > 0 else 'N/A',
                f"{device['min_response']:.1f}" if device['min_response'] != float('inf') else 'N/A',
                f"{device['max_response']:.1f}" if device['max_response'] > 0 else 'N/A',
                f"{uptime_pct:.2f}%",
                device['total_checks'],
                f"{device['packet_loss']:.2f}%",
                device['start_time'].strftime('%Y-%m-%d %H:%M:%S'),
                device['last_check'].strftime('%Y-%m-%d %H:%M:%S') if device['last_check'] else 'Never'
            ])
    
    return True, filename

def _export_json(database, filename):
    """Export to JSON format"""
    data = {
        'export_time': datetime.now().isoformat(),
        'summary': database.get_stats(),
        'devices': {}
    }
    
    for ip, device in database.devices.items():
        data['devices'][ip] = {
            'name': device['name'],
            'group': device.get('group', 'Default'),
            'status': device['status'],
            'last_response': device['last_response'],
            'avg_response': device['avg_response'],
            'min_response': device['min_response'] if device['min_response'] != float('inf') else 0,
            'max_response': device['max_response'],
            'uptime_count': device['uptime_count'],
            'total_checks': device['total_checks'],
            'packet_loss': device['packet_loss'],
            'start_time': device['start_time'].isoformat(),
            'last_check': device['last_check'].isoformat() if device['last_check'] else None,
            'downtime_since': device['downtime_since'].isoformat() if device.get('downtime_since') else None,
            'history': list(database.history.get(ip, []))
        }
    
    with open(filename, 'w') as f:
        json.dump(data, f, indent=2)
    
    return True, filename
