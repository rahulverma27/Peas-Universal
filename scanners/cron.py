"""
Cron job scanner - finds writable cron jobs and directories
"""
import os
import subprocess
from pathlib import Path
from scanners.registry import register
from core.models import Finding

@register("cron")
def scan():
    """Scan for vulnerable cron configurations"""
    findings = []
    
    cron_paths = [
        "/etc/crontab",
        "/etc/cron.d/",
        "/etc/cron.hourly/",
        "/etc/cron.daily/",
        "/etc/cron.weekly/",
        "/etc/cron.monthly/",
        "/var/spool/cron/crontabs/"
    ]
    
    for path in cron_paths:
        if os.path.exists(path):
            # Check if directory is writable
            if os.path.isdir(path) and os.access(path, os.W_OK):
                findings.append(Finding(
                    id="CRON-001",
                    title=f"Writable cron directory",
                    severity=4,
                    description=f"{path} is world-writable - can add cron jobs as root",
                    tags=["cron", "privesc", "persistence"]
                ))
            
            # Check individual cron files
            if os.path.isfile(path) and os.access(path, os.W_OK):
                findings.append(Finding(
                    id="CRON-002",
                    title=f"Writable cron file",
                    severity=4,
                    description=f"{path} is writable - can modify root cron jobs",
                    tags=["cron", "privesc"]
                ))
    
    # Check for cron jobs in user crontabs
    try:
        result = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
        if result.stdout:
            findings.append(Finding(
                id="CRON-003",
                title="User has active crontab",
                severity=2,
                description="User has scheduled cron jobs - check for privilege escalation",
                tags=["cron", "info"]
            ))
    except:
        pass
    
    return findings
