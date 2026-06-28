"""Main entry point for the Network Uptime Monitor"""

import sys
import time
from config import Colors, Settings
from database import Database
from alerts import AlertManager
from monitor import Monitor
from dashboard import Dashboard
from menu import Menu
from utils import clear_screen

def main():
    """Main application"""
    
    # Initialize components
    settings = Settings()
    database = Database()
    alert_manager = AlertManager(settings)
    monitor = Monitor(database, alert_manager)
    
    # Load data
    print(f"{Colors.CYAN}  Initializing Uptime Monitor...{Colors.RESET}")
    count = database.load()
    if count > 0:
        print(f"{Colors.GREEN}  Loaded {count} device(s) from database{Colors.RESET}")
    else:
        print(f"{Colors.GRAY}  No devices found. Add devices to get started.{Colors.RESET}")
    
    # Start monitoring
    monitor.start()
    alert_manager.log_event("Monitoring started")
    
    # Initialize UI components
    dashboard = Dashboard(database, monitor, settings)
    menu = Menu(database, monitor, settings)
    
    try:
        while True:
            choice = menu.draw_main_menu()
            
            if choice == '1':
                print(f"\n  {Colors.GRAY}Loading dashboard...{Colors.RESET}")
                time.sleep(0.3)
                dashboard.run()
                
            elif choice == '2':
                menu.add_device_menu()
                
            elif choice == '3':
                menu.remove_device_menu()
                
            elif choice == '4':
                menu.edit_device_menu()
                
            elif choice == '5':
                menu.export_menu()
                
            elif choice == '6':
                menu.settings_menu()
                
            elif choice == '7':
                clear_screen()
                print(f"\n  {Colors.YELLOW}Shutting down...{Colors.RESET}")
                monitor.stop()
                alert_manager.log_event("Monitoring stopped")
                print(f"  {Colors.GREEN}Goodbye!{Colors.RESET}\n")
                break
            
            else:
                print(f"\n  {Colors.RED}[!] Invalid option. Select 1-7.{Colors.RESET}")
                time.sleep(1)
                
    except KeyboardInterrupt:
        print(f"\n\n  {Colors.YELLOW}Shutting down...{Colors.RESET}")
        monitor.stop()
        alert_manager.log_event("Monitoring stopped (interrupted)")
        print(f"  {Colors.GREEN}Goodbye!{Colors.RESET}\n")
    except Exception as e:
        print(f"\n  {Colors.RED}Error: {e}{Colors.RESET}")
        monitor.stop()

if __name__ == "__main__":
    main()
