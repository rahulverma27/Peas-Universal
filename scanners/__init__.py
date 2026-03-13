"""Scanner package - auto-import all scanners"""

import os
import importlib

# All scanner modules
scanner_modules = [
    'registry', 
    'suid', 'docker', 'capabilities', 
    'sudo', 'cron', 'kernel', 'writable',
    'linpeas', 'winpeas', 'auto_peas'
]

loaded_scanners = []

for module in scanner_modules:
    try:
        module_obj = importlib.import_module(f'.{module}', __package__)
        loaded_scanners.append(module)
        print(f"✅ Loaded scanner: {module}")
    except Exception as e:
        print(f"⚠️  Could not load {module}: {e}")

from .registry import register, get_all_scanners, get_scanner
scanners_list = list(get_all_scanners().keys())
print(f"\n✅ Scanner package initialized with {len(scanners_list)} scanners")
print(f"   Available: {', '.join(scanners_list)}")
