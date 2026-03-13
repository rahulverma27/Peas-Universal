"""
Kernel vulnerability scanner - checks for known privilege escalation CVEs
"""
import subprocess
import re
from scanners.registry import register
from core.models import Finding

@register("kernel")
def scan():
    """Check kernel version for known vulnerabilities"""
    findings = []
    
    try:
        # Get kernel version
        result = subprocess.run(["uname", "-r"], capture_output=True, text=True)
        kernel = result.stdout.strip()
        
        # Known vulnerable versions
        vulns = [
            {
                "cve": "CVE-2016-5195",
                "name": "Dirty Cow",
                "versions": ["2.6.22", "3.0", "3.1", "3.2", "3.3", "3.4", "3.5", "3.6", "3.7", "3.8", "3.9", "3.10", "3.11", "3.12", "3.13", "3.14", "3.15", "3.16", "3.17", "3.18", "3.19", "4.0", "4.1", "4.2", "4.3", "4.4", "4.5", "4.6", "4.7", "4.8"],
                "severity": 5,
                "description": "Race condition in memory management allows local privilege escalation"
            },
            {
                "cve": "CVE-2017-1000112",
                "name": "Dirty Cred",
                "versions": ["4.8", "4.9", "4.10", "4.11", "4.12"],
                "severity": 4,
                "description": "Memory corruption in UDP fragmentation"
            },
            {
                "cve": "CVE-2021-3156",
                "name": "Baron Samedit",
                "versions": ["5.8", "5.9", "5.10"],
                "severity": 5,
                "description": "Heap-based buffer overflow in sudo"
            },
            {
                "cve": "CVE-2022-0847",
                "name": "Dirty Pipe",
                "versions": ["5.8", "5.9", "5.10", "5.11", "5.12", "5.13", "5.14", "5.15", "5.16"],
                "severity": 5,
                "description": "Uninitialized variable allows overwriting files"
            },
            {
                "cve": "CVE-2023-2640",
                "name": "GameOverlay",
                "versions": ["5.19", "6.0", "6.1", "6.2"],
                "severity": 4,
                "description": "Privilege escalation in Ubuntu kernel"
            }
        ]
        
        kernel_main = re.search(r'(\d+\.\d+)', kernel)
        if kernel_main:
            main_version = kernel_main.group(1)
            
            for vuln in vulns:
                if any(main_version in v for v in vuln["versions"]):
                    findings.append(Finding(
                        id=f"KERNEL-{vuln['cve'].replace('-', '')}",
                        title=f"{vuln['name']} - {vuln['cve']}",
                        severity=vuln["severity"],
                        description=f"{vuln['description']}. Kernel {kernel} may be vulnerable.",
                        tags=["kernel", "cve", "privesc", vuln["name"].lower().replace(" ", "-")]
                    ))
        
        # General kernel info
        findings.append(Finding(
            id="KERNEL-INFO",
            title=f"Kernel Version: {kernel}",
            severity=1,
            description=f"Current kernel version. Check for exploits at exploit-db.com",
            tags=["kernel", "info", "fingerprint"]
        ))
        
    except Exception as e:
        findings.append(Finding(
            id="KERNEL-ERROR",
            title="Could not determine kernel version",
            severity=1,
            description=f"Error: {e}",
            tags=["kernel", "error"]
        ))
    
    return findings
