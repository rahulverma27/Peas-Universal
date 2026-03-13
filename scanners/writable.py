"""
Writable files and directories scanner
"""
import os
from pathlib import Path
from scanners.registry import register
from core.models import Finding

@register("writable")
def scan():
    """Find world-writable files and directories"""
    findings = []
    
    sensitive_paths = [
        "/etc/passwd",
        "/etc/shadow",
        "/etc/sudoers",
        "/etc/group",
        "/etc/crontab",
        "/root/.bashrc",
        "/root/.ssh/authorized_keys",
        "/var/www/html",
        "/tmp",
        "/dev/shm"
    ]
    
    for path in sensitive_paths:
        if os.path.exists(path):
            try:
                is_writable = os.access(path, os.W_OK)
                if is_writable:
                    severity = 5 if "passwd" in path or "shadow" in path else 4
                    
                    findings.append(Finding(
                        id=f"WRITABLE-{path.replace('/', '-').upper()}",
                        title=f"Writable: {path}",
                        severity=severity,
                        description=f"{path} is writable by current user - potential privilege escalation",
                        tags=["writable", "privesc", "file-permissions"]
                    ))
            except:
                pass
    
    # Check PATH for writable directories
    path_env = os.environ.get('PATH', '')
    for dir_path in path_env.split(':'):
        if os.path.isdir(dir_path):
            try:
                if os.access(dir_path, os.W_OK):
                    findings.append(Finding(
                        id="PATH-WRITABLE",
                        title=f"Writable directory in PATH",
                        severity=3,
                        description=f"{dir_path} is in PATH and writable - possible binary hijacking",
                        tags=["path", "hijacking", "privesc"]
                    ))
            except:
                pass
    
    return findings
