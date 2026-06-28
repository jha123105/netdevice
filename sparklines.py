"""ASCII sparkline graphs for response time visualization"""

class Sparkline:
    """Generate ASCII sparkline graphs"""
    
    # Unicode block characters for sparklines
    CHARS = ['▁', '▂', '▃', '▄', '▅', '▆', '▇', '█']
    
    @classmethod
    def generate(cls, values, width=10, min_val=None, max_val=None):
        """Generate a sparkline string from a list of values"""
        if not values:
            return ' ' * width
        
        if min_val is None:
            min_val = min(values)
        if max_val is None:
            max_val = max(values)
        
        # Pad values if less than width
        if len(values) < width:
            values = [0] * (width - len(values)) + list(values)
        elif len(values) > width:
            values = list(values)[-width:]
        
        # Generate sparkline
        if max_val == min_val:
            return cls.CHARS[0] * width
        
        result = []
        for val in values:
            # Normalize value to 0-1 range
            normalized = (val - min_val) / (max_val - min_val)
            # Map to character index
            idx = min(int(normalized * (len(cls.CHARS) - 1)), len(cls.CHARS) - 1)
            result.append(cls.CHARS[idx])
        
        return ''.join(result)
    
    @classmethod
    def generate_colored(cls, values, width=10):
        """Generate sparkline with color indicators"""
        if not values:
            return ' ' * width
        
        sparkline = cls.generate(values, width)
        
        # Add color based on last value
        from config import Colors
        last_val = values[-1] if values else 0
        
        if last_val < 50:
            color = Colors.GREEN
        elif last_val < 100:
            color = Colors.YELLOW
        else:
            color = Colors.RED
        
        return f"{color}{sparkline}{Colors.RESET}"
    
    @classmethod
    def generate_uptime_spark(cls, checks, width=10):
        """Generate sparkline for uptime (online/offline pattern)"""
        if not checks:
            return ' ' * width
        
        # Convert to binary (1=online, 0=offline)
        binary = [1 if c else 0 for c in checks[-width:]]
        
        if len(binary) < width:
            binary = [0] * (width - len(binary)) + binary
        
        from config import Colors
        result = []
        for val in binary:
            if val:
                result.append(f"{Colors.GREEN}█{Colors.RESET}")
            else:
                result.append(f"{Colors.RED}▌{Colors.RESET}")
        
        return ''.join(result)
