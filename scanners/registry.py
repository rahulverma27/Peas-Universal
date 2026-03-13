"""
Scanner registry with decorator
"""

_scanner_registry = {}

def register(name=None):
    """Decorator to register scanners"""
    def decorator(func):
        scanner_name = name or func.__name__
        _scanner_registry[scanner_name] = func
        return func
    return decorator

def get_all_scanners(quick=False):
    """Get all registered scanners"""
    return _scanner_registry

def get_scanner(name):
    """Get specific scanner"""
    return _scanner_registry.get(name)
