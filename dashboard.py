"""Dashboard display module"""

import time
import threading
import sys
import select
import platform
from datetime import datetime
from config import Colors, Settings
from utils import get_terminal_width, clear_screen, draw_line, truncate
from sparklines import Sparkline

class Dashboard:
    """Interactive dashboard display"""
    
    def __init__(self, database, monitor, settings):
        self.db = database
        self.monitor = monitor
        self.settings = settings
        self.sort_by = settings.get('sort_by', 'status')
        self.sort_order = settings.get('sort_order', 'asc')
        self.show_sparklines = settings.get('show_sparklines', True)
        self.selected_group = None
        self.auto_refresh = True
        self.refresh_lock = threading.Lock()
        self.showing_menu = False
    
    def get_response_color(self, response_time):
        """Get color based on response time"""
        if response_time < 50:
            return Colors.GREEN
        elif response_time < 100:
            return Colors.YELLOW
        else:
            return Colors.RED
    
    def sort_devices(self, devices):
        """Sort devices based on current sort settings"""
        items = list(devices.items())
        
        if self.sort_by == 'status':
            items.sort(key=lambda x: (0 if x[1]['status'] == 'Online' else 1, x[1]['name'].lower()))
        elif self.sort_by == 'name':
            items.sort(key=lambda x: x[1]['name'].lower())
        elif self.sort_by == 'response':
            items.sort(key=lambda x: x[1]['last_response'] if x[1]['status'] == 'Online' else float('inf'))
        elif self.sort_by == 'uptime':
            items.sort(key=lambda x: (x[1]['uptime_count'] / x[1]['total_checks'] * 100) 
                      if x[1]['total_checks'] > 0 else 0, reverse=True)
        elif self.sort_by == 'group':
            items.sort(key=lambda x: (x[1].get('group', 'Default'), x[1]['name'].lower()))
        
        if self.sort_order == 'desc':
            items.reverse()
        
        return items
    
    def draw(self):
        """Draw the complete dashboard"""
        if self.showing_menu:
            return
            
        clear_screen()
        width = get_terminal_width()
        usable_width = width - 4
        
        # Get devices (filtered by group if selected)
        try:
            devices = self.db.get_devices_by_group(self.selected_group)
            devices = dict(self.sort_devices(devices))
        except Exception as e:
            print(f"Error loading devices: {e}")
            return
        
        # Responsive column widths
        if width >= 140:
            cols = {
                'device': 22, 'ip': 18, 'status': 10, 'response': 12,
                'uptime': 10, 'avg': 12, 'minmax': 14, 'loss': 8,
                'sparkline': 12
            }
        elif width >= 120:
            cols = {
                'device': 20, 'ip': 16, 'status': 10, 'response': 12,
                'uptime': 10, 'avg': 12, 'minmax': 14, 'loss': 8,
                'sparkline': 10
            }
        elif width >= 100:
            cols = {
                'device': 18, 'ip': 15, 'status': 9, 'response': 10,
                'uptime': 9, 'avg': 10, 'minmax': 12, 'loss': 7,
                'sparkline': 0
            }
        elif width >= 80:
            cols = {
                'device': 16, 'ip': 14, 'status': 8, 'response': 9,
                'uptime': 8, 'avg': 9, 'minmax': 12, 'loss': 7,
                'sparkline': 0
            }
        else:
            cols = {
                'device': 14, 'ip': 0, 'status': 6, 'response': 8,
                'uptime': 7, 'avg': 8, 'minmax': 0, 'loss': 6,
                'sparkline': 0
            }
        
        # Calculate and expand columns
        total_col_width = sum(cols.values())
        spaces_between = sum(1 for v in cols.values() if v > 0) - 1
        total_used = total_col_width + spaces_between
        
        if total_used < usable_width:
            cols['device'] += usable_width - total_used
        
        total_width = sum(cols.values()) + spaces_between
        
        # Header
        header_text = f" NETWORK UPTIME DASHBOARD "
        if self.monitor.paused:
            header_text += "[PAUSED] "
        if self.selected_group:
            header_text += f"[Group: {self.selected_group}] "
        
        print(f"{Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}{header_text}{' ' * (width - len(header_text))}{Colors.RESET}")
        
        # Info bar
        now = datetime.now().strftime('%H:%M:%S' if width < 100 else '%Y-%m-%d %H:%M:%S')
        stats = self.db.get_stats()
        
        if width >= 80:
            info = (f"  {Colors.CYAN}{now}{Colors.RESET}  "
                   f"{Colors.GRAY}Devices:{Colors.RESET} {stats['total']}  "
                   f"{Colors.GREEN}Online:{Colors.RESET} {stats['online']}  "
                   f"{Colors.RED}Offline:{Colors.RESET} {stats['offline']}  "
                   f"{Colors.GRAY}Uptime:{Colors.RESET} {stats['overall_uptime']:.1f}%")
            if width >= 100:
                info += f"  {Colors.GRAY}[q:quit s:sort g:group p:pause r:refresh e:export]{Colors.RESET}"
        else:
            info = (f"  {Colors.CYAN}{now}{Colors.RESET}  "
                   f"{Colors.GRAY}{stats['total']}d {Colors.GREEN}{stats['online']}↑{Colors.RESET} "
                   f"{Colors.RED}{stats['offline']}↓{Colors.RESET}  "
                   f"{Colors.GRAY}[q:quit]{Colors.RESET}")
        
        print(info)
        print()
        
        if not devices:
            msg = "No devices configured. Add devices from the main menu."
            print(f"  {Colors.GRAY}{msg:^{width-4}}{Colors.RESET}")
            print()
            self._draw_footer(width)
            return
        
        # Build header
        header_parts = []
        if cols['device'] > 0:
            header_parts.append(f"{'DEVICE':<{cols['device']}}")
        if cols['ip'] > 0:
            header_parts.append(f"{'IP ADDRESS':<{cols['ip']}}")
        if cols['status'] > 0:
            header_parts.append(f"{'STATUS':^{cols['status']}}")
        if cols['response'] > 0:
            header_parts.append(f"{'RESPONSE':>{cols['response']}}")
        if cols['uptime'] > 0:
            header_parts.append(f"{'UPTIME':>{cols['uptime']}}")
        if cols['avg'] > 0:
            header_parts.append(f"{'AVG':>{cols['avg']}}")
        if cols['minmax'] > 0:
            header_parts.append(f"{'MIN/MAX':>{cols['minmax']}}")
        if cols['loss'] > 0:
            header_parts.append(f"{'LOSS':>{cols['loss']}}")
        if cols['sparkline'] > 0 and self.show_sparklines:
            header_parts.append(f"{'TREND':^{cols['sparkline']}}")
        
        header = f"  {Colors.BOLD}{Colors.WHITE}{' '.join(header_parts)}{Colors.RESET}"
        print(header)
        print(f"  {Colors.GRAY}{draw_line('─', total_width)}{Colors.RESET}")
        
        # Device rows
        for ip, device in devices.items():
            try:
                self._draw_device_row(ip, device, cols, total_width)
            except Exception as e:
                print(f"  {Colors.RED}Error displaying {ip}: {e}{Colors.RESET}")
        
        self._draw_footer(width)
    
    def _draw_device_row(self, ip, device, cols, total_width):
        """Draw a single device row"""
        try:
            display_name = truncate(device['name'], max(1, cols['device']))
            display_ip = truncate(ip, max(1, cols['ip'])) if cols['ip'] > 0 else ""
            
            # Status
            status = device.get('status', 'Unknown')
            status_icon = "●" if status == 'Online' else "○"
            status_color = Colors.GREEN if status == 'Online' else Colors.RED
            status_text = f"{status_icon} {status}"
            
            # Response time
            if status == 'Online' and cols['response'] > 0:
                response = f"{device.get('last_response', 0):.1f}ms"
                response_color = self.get_response_color(device.get('last_response', 0))
            else:
                response = " -- " if cols['response'] > 0 else ""
                response_color = Colors.GRAY
            
            # Uptime
            if device.get('total_checks', 0) > 0 and cols['uptime'] > 0:
                uptime = f"{device['uptime_count'] / device['total_checks'] * 100:.1f}%"
            else:
                uptime = " -- " if cols['uptime'] > 0 else ""
            
            # Average
            if device.get('avg_response', 0) > 0 and cols['avg'] > 0:
                avg = f"{device['avg_response']:.1f}ms"
                avg_color = self.get_response_color(device['avg_response'])
            else:
                avg = " -- " if cols['avg'] > 0 else ""
                avg_color = Colors.GRAY
            
            # Min/Max
            if device.get('min_response', float('inf')) != float('inf') and cols['minmax'] > 0:
                min_max = f"{device['min_response']:.0f}/{device['max_response']:.0f}ms"
            else:
                min_max = " -- " if cols['minmax'] > 0 else ""
            
            # Packet loss
            if cols['loss'] > 0:
                loss = f"{device.get('packet_loss', 0):.1f}%"
                loss_color = Colors.YELLOW if device.get('packet_loss', 0) > 0 else Colors.GREEN
            else:
                loss = ""
                loss_color = Colors.RESET
            
            # Sparkline - safely handle
            sparkline = ""
            if cols['sparkline'] > 0 and self.show_sparklines:
                try:
                    history = list(self.db.history.get(ip, []))
                    if history and len(history) > 0:
                        sparkline = Sparkline.generate_colored(history, max(1, cols['sparkline']))
                    else:
                        sparkline = ' ' * cols['sparkline']
                except:
                    sparkline = ' ' * cols['sparkline']
            
            # Build row parts
            row_parts = []
            if cols['device'] > 0:
                row_parts.append(f"{Colors.WHITE}{display_name:<{cols['device']}}{Colors.RESET}")
            if cols['ip'] > 0:
                row_parts.append(f"{Colors.GRAY}{display_ip:<{cols['ip']}}{Colors.RESET}")
            if cols['status'] > 0:
                row_parts.append(f"{status_color}{status_text:^{cols['status']}}{Colors.RESET}")
            if cols['response'] > 0:
                row_parts.append(f"{response_color}{response:>{cols['response']}}{Colors.RESET}")
            if cols['uptime'] > 0:
                row_parts.append(f"{Colors.WHITE}{uptime:>{cols['uptime']}}{Colors.RESET}")
            if cols['avg'] > 0:
                row_parts.append(f"{avg_color}{avg:>{cols['avg']}}{Colors.RESET}")
            if cols['minmax'] > 0:
                row_parts.append(f"{Colors.WHITE}{min_max:>{cols['minmax']}}{Colors.RESET}")
            if cols['loss'] > 0:
                row_parts.append(f"{loss_color}{loss:>{cols['loss']}}{Colors.RESET}")
            if cols['sparkline'] > 0 and self.show_sparklines:
                row_parts.append(f"{sparkline}")
            
            row = f"  {' '.join(row_parts)}"
            print(row)
            
            # Downtime info
            if status == 'Offline' and device.get('downtime_since'):
                downtime = str(datetime.now() - device['downtime_since']).split('.')[0]
                print(f"  {Colors.RED}  Down for: {downtime}{Colors.RESET}")
            
            # Group tag
            if device.get('group') and device['group'] != 'Default':
                print(f"  {Colors.GRAY}  Group: {device['group']}{Colors.RESET}")
            
            print(f"  {Colors.GRAY}{draw_line('·', total_width)}{Colors.RESET}")
            
        except Exception as e:
            print(f"  {Colors.RED}  Error in row: {e}{Colors.RESET}")
    
    def _draw_footer(self, width):
        """Draw footer with legend and controls"""
        print()
        legend = (f"  {Colors.GREEN}● Online{Colors.RESET}  {Colors.RED}○ Offline{Colors.RESET}  "
                 f"{Colors.GRAY}|{Colors.RESET}  "
                 f"Response: {Colors.GREEN}<50ms{Colors.RESET} {Colors.YELLOW}50-100ms{Colors.RESET} {Colors.RED}>100ms{Colors.RESET}")
        print(legend)
        print(f"  {Colors.GRAY}{draw_line('─', width)}{Colors.RESET}")
    
    def handle_keypress(self, key):
        """Handle keyboard shortcuts"""
        if key == 'q':
            return False
        elif key == 's':
            self.showing_menu = True
            self._sort_menu()
            self.showing_menu = False
        elif key == 'g':
            self.showing_menu = True
            self._group_menu()
            self.showing_menu = False
        elif key == 'p':
            if self.monitor.paused:
                self.monitor.resume()
            else:
                self.monitor.pause()
        elif key == 'r':
            self.monitor.update_devices()
        elif key == 'e':
            self.showing_menu = True
            from export import export_report
            export_report(self.db)
            time.sleep(1.5)
            self.showing_menu = False
        return True
    
    def _sort_menu(self):
        """Quick sort menu"""
        clear_screen()
        print(f"\n")
        print(f"  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  SORT OPTIONS  {' ' * 50}{Colors.RESET}")
        print()
        print(f"  {Colors.WHITE}Sort devices by:{Colors.RESET}")
        print()
        
        options = [
            ('1', 'Status', 'Online devices first'),
            ('2', 'Name', 'Alphabetical order'),
            ('3', 'Response Time', 'Fastest first'),
            ('4', 'Uptime %', 'Highest first'),
            ('5', 'Group', 'Group then name')
        ]
        
        for num, label, desc in options:
            current = ""
            if num == '1' and self.sort_by == 'status':
                current = f" {Colors.GREEN}[CURRENT]{Colors.RESET}"
            elif num == '2' and self.sort_by == 'name':
                current = f" {Colors.GREEN}[CURRENT]{Colors.RESET}"
            elif num == '3' and self.sort_by == 'response':
                current = f" {Colors.GREEN}[CURRENT]{Colors.RESET}"
            elif num == '4' and self.sort_by == 'uptime':
                current = f" {Colors.GREEN}[CURRENT]{Colors.RESET}"
            elif num == '5' and self.sort_by == 'group':
                current = f" {Colors.GREEN}[CURRENT]{Colors.RESET}"
            
            print(f"  {Colors.GRAY}[{num}]{Colors.RESET} {Colors.WHITE}{label:<15}{Colors.RESET} {Colors.GRAY}- {desc}{Colors.RESET}{current}")
        
        print()
        print(f"  {Colors.GRAY}[0]{Colors.RESET} Cancel")
        print()
        
        try:
            choice = input(f"  {Colors.WHITE}Select sort [{self.sort_by}]:{Colors.RESET} ").strip()
            sort_options = {
                '1': 'status', 
                '2': 'name', 
                '3': 'response', 
                '4': 'uptime', 
                '5': 'group'
            }
            if choice in sort_options:
                self.sort_by = sort_options[choice]
                self.settings.set('sort_by', self.sort_by)
                print(f"\n  {Colors.GREEN}[+] Sorted by {self.sort_by}{Colors.RESET}")
                time.sleep(0.5)
        except:
            pass
    
    def _group_menu(self):
        """Group filter menu"""
        clear_screen()
        groups = list(self.db.groups.keys())
        
        print(f"\n")
        print(f"  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  FILTER BY GROUP  {' ' * 47}{Colors.RESET}")
        print()
        print(f"  {Colors.WHITE}Show devices from group:{Colors.RESET}")
        print()
        
        marker = f" {Colors.GREEN}[ACTIVE]{Colors.RESET}" if self.selected_group is None else ""
        print(f"  {Colors.GRAY}[0]{Colors.RESET} {Colors.WHITE}All Groups{Colors.RESET}{marker}")
        
        for idx, group in enumerate(groups, 1):
            marker = f" {Colors.GREEN}[ACTIVE]{Colors.RESET}" if group == self.selected_group else ""
            count = len([d for d in self.db.devices.values() if d.get('group') == group])
            print(f"  {Colors.GRAY}[{idx}]{Colors.RESET} {Colors.WHITE}{group}{Colors.RESET} {Colors.GRAY}({count} devices){Colors.RESET}{marker}")
        
        print()
        
        try:
            choice = input(f"  {Colors.WHITE}Select group:{Colors.RESET} ").strip()
            if choice == '0':
                self.selected_group = None
                print(f"\n  {Colors.GREEN}[+] Showing all groups{Colors.RESET}")
                time.sleep(0.5)
            else:
                idx = int(choice) - 1
                if 0 <= idx < len(groups):
                    self.selected_group = groups[idx]
                    print(f"\n  {Colors.GREEN}[+] Filtering by: {self.selected_group}{Colors.RESET}")
                    time.sleep(0.5)
        except:
            pass
    
    def run(self):
        """Run the interactive dashboard"""
        clear_screen()
        
        stop_display = threading.Event()
        
        def check_input():
            while not stop_display.is_set():
                if platform.system().lower() == 'windows':
                    import msvcrt
                    if msvcrt.kbhit():
                        key = msvcrt.getch().decode('utf-8', errors='ignore').lower()
                        if not self.handle_keypress(key):
                            stop_display.set()
                            break
                else:
                    if select.select([sys.stdin], [], [], 0.1)[0]:
                        key = sys.stdin.read(1).lower()
                        if not self.handle_keypress(key):
                            stop_display.set()
                            break
                time.sleep(0.1)
        
        input_thread = threading.Thread(target=check_input, daemon=True)
        input_thread.start()
        
        try:
            while not stop_display.is_set():
                if not self.showing_menu:
                    self.draw()
                time.sleep(1)
        finally:
            stop_display.set()
            input_thread.join(timeout=1)
