"""
System information detection
"""
import platform
import subprocess
import os

def get_system_info():
    """Get detailed system information"""
    info = {
        'hostname': platform.node(),
        'kernel': platform.release(),
        'os': platform.system(),
        'user': os.environ.get('USER', 'unknown'),
        'arch': platform.machine()
    }
    
    # Get more details on Linux
    if platform.system() == 'Linux':
        try:
            with open('/etc/os-release') as f:
                for line in f:
                    if line.startswith('PRETTY_NAME='):
                        info['os'] = line.split('=')[1].strip().strip('"')
                        break
        except:
            pass
    
    return info
