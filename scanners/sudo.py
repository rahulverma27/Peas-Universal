"""
Sudo vulnerability scanner
"""
import subprocess
import re
from scanners.registry import register
from core.models import Finding

@register("sudo")
def scan():
    """Check sudo version and configuration"""
    findings = []
    
    # Check sudo version
    try:
        result = subprocess.run(["sudo", "--version"], capture_output=True, text=True)
        version_match = re.search(r"Sudo version (\d+\.\d+\.\d+)", result.stdout)
        
        if version_match:
            version = version_match.group(1)
            version_parts = [int(x) for x in version.split('.')]
            
            # Check for known vulnerable versions
            if version_parts[0] == 1 and version_parts[1] < 9:
                findings.append(Finding(
                    id="SUDO-001",
                    title="Outdated sudo version",
                    severity=4,
                    description=f"Sudo version {version} is outdated. Consider updating.",
                    tags=["sudo", "update", "security"]
                ))
            
            # Check for specific CVEs
            if version == "1.8.31":
                findings.append(Finding(
                    id="SUDO-002",
                    title="Vulnerable to CVE-2021-3156 (Baron Samedit)",
                    severity=5,
                    description="Sudo 1.8.31 vulnerable to heap-based buffer overflow",
                    tags=["sudo", "cve", "critical"]
                ))
    except:
        pass
    
    # Check sudoers configuration
    try:
        result = subprocess.run(["sudo", "-l"], capture_output=True, text=True)
        if "NOPASSWD" in result.stdout:
            findings.append(Finding(
                id="SUDO-003",
                title="NOPASSWD sudo entries found",
                severity=3,
                description="Some commands can be run with sudo without password",
                tags=["sudo", "misconfiguration"]
            ))
        
        if "ALL" in result.stdout and "ALL" in result.stdout:
            findings.append(Finding(
                id="SUDO-004",
                title="User has ALL sudo access",
                severity=4,
                description="User can run all commands as root via sudo",
                tags=["sudo", "privesc"]
            ))
    except:
        pass
    
    return findings
