"""Menu system module"""

import time
from config import Colors
from utils import get_terminal_width, clear_screen, truncate, validate_ip
from export import export_report

class Menu:
    """Main menu system"""
    
    def __init__(self, database, monitor, settings):
        self.db = database
        self.monitor = monitor
        self.settings = settings
    
    def draw_main_menu(self):
        """Draw the main menu"""
        width = get_terminal_width()
        clear_screen()
        
        print()
        
        header = " UPTIME MONITOR v3.0 "
        if width > 60:
            print(f"  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}{header}{' ' * (width - len(header) - 2)}{Colors.RESET}")
        else:
            print(f"  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}{'UPTIME MONITOR':^{width-2}}{Colors.RESET}")
        
        print()
        
        if width >= 70:
            print(f"  {Colors.WHITE}Advanced network device uptime monitoring with alerts & analytics{Colors.RESET}")
        else:
            print(f"  {Colors.WHITE}Network uptime monitoring{Colors.RESET}")
        
        print()
        
        items = [
            (Colors.GREEN, '1', 'View Dashboard', 'Live monitoring with sparklines & sorting'),
            (Colors.BLUE, '2', 'Add Device', 'Add new IP to monitor with group assignment'),
            (Colors.YELLOW, '3', 'Remove Device', 'Stop monitoring a device'),
            (Colors.MAGENTA, '4', 'Edit Device', 'Rename, change IP, or reassign group'),
            (Colors.CYAN, '5', 'Export Report', 'Save statistics to CSV/JSON file'),
            (Colors.ORANGE, '6', 'Settings', 'Configure thresholds & preferences'),
            (Colors.RED, '7', 'Exit', 'Close application')
        ]
        
        for color, num, label, desc in items:
            if width >= 70:
                print(f"  {color}[{num}]{Colors.RESET}  {Colors.WHITE}{label:<18}{Colors.RESET} {Colors.GRAY}- {desc}{Colors.RESET}")
            elif width >= 50:
                print(f"  {color}[{num}]{Colors.RESET}  {Colors.WHITE}{label}{Colors.RESET}")
            else:
                print(f"  {color}{num}.{Colors.RESET} {Colors.WHITE}{label}{Colors.RESET}")
        
        print()
        
        # Status overview
        if self.db.devices:
            stats = self.db.get_stats()
            if width >= 70:
                status_line = (f"  {Colors.GRAY}Monitoring {stats['total']} device(s) - "
                             f"{Colors.GREEN}{stats['online']} online{Colors.GRAY}, "
                             f"{Colors.RED}{stats['offline']} offline{Colors.RESET}")
            else:
                status_line = (f"  {Colors.GRAY}{stats['total']} devices: "
                             f"{Colors.GREEN}{stats['online']}↑{Colors.RESET} "
                             f"{Colors.RED}{stats['offline']}↓{Colors.RESET}")
            print(status_line)
            print()
        
        return input(f"  {Colors.BOLD}Select [{Colors.GREEN}1{Colors.RESET}{Colors.BOLD}-{Colors.RED}7{Colors.RESET}{Colors.BOLD}]:{Colors.RESET} ").strip()
    
    def add_device_menu(self):
        """Add device menu"""
        width = get_terminal_width()
        clear_screen()
        
        print(f"\n  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  ADD NEW DEVICE  {' ' * (width - 20)}{Colors.RESET}")
        print()
        
        ip = input(f"  {Colors.WHITE}IP Address:{Colors.RESET} ").strip()
        
        if not validate_ip(ip):
            print(f"\n  {Colors.RED}[!] Invalid IP address format{Colors.RESET}")
            input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
            return
        
        name = input(f"  {Colors.WHITE}Device Name (optional):{Colors.RESET} ").strip()
        
        # Group selection
        print(f"\n  {Colors.WHITE}Available groups:{Colors.RESET}")
        groups = list(self.db.groups.keys())
        for idx, group in enumerate(groups, 1):
            print(f"  {Colors.GRAY}[{idx}]{Colors.RESET} {group}")
        print(f"  {Colors.GRAY}[0]{Colors.RESET} Create new group")
        
        group_choice = input(f"\n  {Colors.WHITE}Select group (default=1):{Colors.RESET} ").strip()
        group = 'Default'
        
        if group_choice == '0':
            group = input(f"  {Colors.WHITE}New group name:{Colors.RESET} ").strip()
            if not group:
                group = 'Default'
        elif group_choice.isdigit():
            idx = int(group_choice) - 1
            if 0 <= idx < len(groups):
                group = groups[idx]
        
        if self.db.add_device(ip, name, group):
            self.db.save()
            print(f"\n  {Colors.GREEN}[+] Device '{name or ip}' added to group '{group}'{Colors.RESET}")
        else:
            print(f"\n  {Colors.YELLOW}[!] Device already exists{Colors.RESET}")
        
        input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
    
    def remove_device_menu(self):
        """Remove device menu"""
        width = get_terminal_width()
        clear_screen()
        
        print(f"\n  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  REMOVE DEVICE  {' ' * (width - 19)}{Colors.RESET}")
        print()
        
        if not self.db.devices:
            print(f"  {Colors.YELLOW}No devices to remove{Colors.RESET}")
            input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"  {Colors.WHITE}Current devices:{Colors.RESET}")
        print()
        
        for idx, (ip, device) in enumerate(self.db.devices.items(), 1):
            status_icon = Colors.GREEN + "●" if device['status'] == 'Online' else Colors.RED + "○"
            print(f"  {Colors.GRAY}[{idx}]{Colors.RESET} {status_icon}{Colors.RESET} "
                  f"{Colors.WHITE}{device['name']}{Colors.RESET} "
                  f"{Colors.GRAY}({ip}) [{device.get('group', 'Default')}]{Colors.RESET}")
        
        print()
        ip = input(f"  {Colors.WHITE}Enter IP to remove:{Colors.RESET} ").strip()
        
        if self.db.remove_device(ip):
            self.db.save()
            print(f"\n  {Colors.GREEN}[+] Device removed{Colors.RESET}")
        else:
            print(f"\n  {Colors.RED}[!] Device not found{Colors.RESET}")
        
        input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
    
    def edit_device_menu(self):
        """Edit device menu"""
        width = get_terminal_width()
        clear_screen()
        
        print(f"\n  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  EDIT DEVICE  {' ' * (width - 17)}{Colors.RESET}")
        print()
        
        if not self.db.devices:
            print(f"  {Colors.YELLOW}No devices to edit{Colors.RESET}")
            input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"  {Colors.WHITE}Select device to edit:{Colors.RESET}")
        print()
        
        device_list = list(self.db.devices.items())
        for idx, (ip, device) in enumerate(device_list, 1):
            print(f"  {Colors.GRAY}[{idx}]{Colors.RESET} {Colors.WHITE}{device['name']}{Colors.RESET} "
                  f"{Colors.GRAY}({ip}) [{device.get('group', 'Default')}]{Colors.RESET}")
        
        print()
        try:
            choice = input(f"  {Colors.WHITE}Select number (or 0 to cancel):{Colors.RESET} ").strip()
            idx = int(choice)
            
            if idx == 0:
                return
            
            if idx < 1 or idx > len(device_list):
                print(f"\n  {Colors.RED}[!] Invalid selection{Colors.RESET}")
                input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
                return
            
            ip, device = device_list[idx - 1]
            
            print(f"\n  {Colors.WHITE}Editing: {device['name']} ({ip}){Colors.RESET}")
            print(f"  {Colors.GRAY}Leave blank to keep current value{Colors.RESET}")
            print()
            
            new_name = input(f"  {Colors.WHITE}New name [{device['name']}]:{Colors.RESET} ").strip()
            new_ip = input(f"  {Colors.WHITE}New IP [{ip}]:{Colors.RESET} ").strip()
            new_group = input(f"  {Colors.WHITE}New group [{device.get('group', 'Default')}]:{Colors.RESET} ").strip()
            
            if not new_name and not new_ip and not new_group:
                print(f"\n  {Colors.YELLOW}[!] No changes made{Colors.RESET}")
            else:
                if new_ip and not validate_ip(new_ip):
                    print(f"\n  {Colors.RED}[!] Invalid IP address format{Colors.RESET}")
                    input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
                    return
                
                success, message = self.db.edit_device(
                    ip,
                    new_name if new_name else None,
                    new_ip if new_ip else None,
                    new_group if new_group else None
                )
                
                if success:
                    self.db.save()
                    print(f"\n  {Colors.GREEN}[+] {message}{Colors.RESET}")
                else:
                    print(f"\n  {Colors.RED}[!] {message}{Colors.RESET}")
        
        except ValueError:
            print(f"\n  {Colors.RED}[!] Invalid input{Colors.RESET}")
        
        input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
    
    def export_menu(self):
        """Export report menu"""
        width = get_terminal_width()
        clear_screen()
        
        print(f"\n  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  EXPORT REPORT  {' ' * (width - 19)}{Colors.RESET}")
        print()
        
        if not self.db.devices:
            print(f"  {Colors.YELLOW}No devices to export{Colors.RESET}")
            input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
            return
        
        print(f"  {Colors.WHITE}Export Format:{Colors.RESET}")
        print(f"  {Colors.GRAY}[1]{Colors.RESET} CSV (Excel compatible)")
        print(f"  {Colors.GRAY}[2]{Colors.RESET} JSON (detailed)")
        print()
        
        format_choice = input(f"  {Colors.WHITE}Select format [{Colors.GREEN}1{Colors.RESET}{Colors.WHITE}/{Colors.GREEN}2{Colors.RESET}{Colors.WHITE}]:{Colors.RESET} ").strip()
        format_type = 'csv' if format_choice == '2' else 'csv'
        
        print(f"\n  {Colors.WHITE}Exporting report...{Colors.RESET}")
        success, result = export_report(self.db, format=format_type)
        
        if success:
            print(f"\n  {Colors.GREEN}[+] Report saved to: {result}{Colors.RESET}")
            import os
            try:
                size = os.path.getsize(result)
                print(f"  {Colors.GRAY}    File size: {size:,} bytes{Colors.RESET}")
            except:
                pass
        else:
            print(f"\n  {Colors.RED}[!] Export failed: {result}{Colors.RESET}")
        
        input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
    
    def settings_menu(self):
        """Settings menu"""
        width = get_terminal_width()
        clear_screen()
        
        print(f"\n  {Colors.BG_GRAY}{Colors.WHITE}{Colors.BOLD}  SETTINGS  {' ' * (width - 14)}{Colors.RESET}")
        print()
        
        thresholds = self.settings.get('notification_thresholds', {})
        
        print(f"  {Colors.WHITE}Current Settings:{Colors.RESET}")
        print(f"  {Colors.GRAY}1.{Colors.RESET} Sound Alerts: {Colors.GREEN if self.settings.get('sound_enabled') else Colors.RED}{self.settings.get('sound_enabled', True)}{Colors.RESET}")
        print(f"  {Colors.GRAY}2.{Colors.RESET} Packet Loss Warning: {Colors.YELLOW}{thresholds.get('packet_loss_warning', 5)}%{Colors.RESET}")
        print(f"  {Colors.GRAY}3.{Colors.RESET} Packet Loss Critical: {Colors.RED}{thresholds.get('packet_loss_critical', 10)}%{Colors.RESET}")
        print(f"  {Colors.GRAY}4.{Colors.RESET} Response Warning: {Colors.YELLOW}{thresholds.get('response_warning', 100)}ms{Colors.RESET}")
        print(f"  {Colors.GRAY}5.{Colors.RESET} Response Critical: {Colors.RED}{thresholds.get('response_critical', 200)}ms{Colors.RESET}")
        print(f"  {Colors.GRAY}6.{Colors.RESET} Show Sparklines: {self.settings.get('show_sparklines', True)}")
        print(f"  {Colors.GRAY}0.{Colors.RESET} Back to Main Menu")
        print()
        
        choice = input(f"  {Colors.WHITE}Select setting to change:{Colors.RESET} ").strip()
        
        try:
            if choice == '1':
                current = self.settings.get('sound_enabled', True)
                self.settings.set('sound_enabled', not current)
                print(f"\n  {Colors.GREEN}[+] Sound alerts {'enabled' if not current else 'disabled'}{Colors.RESET}")
            elif choice == '2':
                val = float(input(f"  {Colors.WHITE}New warning threshold (%):{Colors.RESET} "))
                thresholds['packet_loss_warning'] = val
                self.settings.set('notification_thresholds', thresholds)
                print(f"\n  {Colors.GREEN}[+] Packet loss warning set to {val}%{Colors.RESET}")
            elif choice == '3':
                val = float(input(f"  {Colors.WHITE}New critical threshold (%):{Colors.RESET} "))
                thresholds['packet_loss_critical'] = val
                self.settings.set('notification_thresholds', thresholds)
                print(f"\n  {Colors.GREEN}[+] Packet loss critical set to {val}%{Colors.RESET}")
            elif choice == '4':
                val = float(input(f"  {Colors.WHITE}New warning threshold (ms):{Colors.RESET} "))
                thresholds['response_warning'] = val
                self.settings.set('notification_thresholds', thresholds)
                print(f"\n  {Colors.GREEN}[+] Response warning set to {val}ms{Colors.RESET}")
            elif choice == '5':
                val = float(input(f"  {Colors.WHITE}New critical threshold (ms):{Colors.RESET} "))
                thresholds['response_critical'] = val
                self.settings.set('notification_thresholds', thresholds)
                print(f"\n  {Colors.GREEN}[+] Response critical set to {val}ms{Colors.RESET}")
            elif choice == '6':
                current = self.settings.get('show_sparklines', True)
                self.settings.set('show_sparklines', not current)
                print(f"\n  {Colors.GREEN}[+] Sparklines {'enabled' if not current else 'disabled'}{Colors.RESET}")
        except ValueError:
            print(f"\n  {Colors.RED}[!] Invalid value{Colors.RESET}")
        
        if choice != '0':
            input(f"\n  {Colors.GRAY}Press Enter to continue...{Colors.RESET}")
