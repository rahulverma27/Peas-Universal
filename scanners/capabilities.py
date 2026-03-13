"""
Capabilities scanner
"""
import subprocess
from scanners.registry import register
from core.models import Finding

@register("capabilities")
def scan():
    """Find binaries with dangerous capabilities"""
    findings = []
    dangerous_caps = ["cap_sys_admin", "cap_dac_override", "cap_setuid"]
    
    try:
        result = subprocess.run(["getcap", "-r", "/"], capture_output=True, text=True, timeout=30)
        for line in result.stdout.split('\n'):
            for cap in dangerous_caps:
                if cap in line:
                    findings.append(Finding(
                        id="CAP-001",
                        title=f"Dangerous capability: {cap}",
                        severity=4,
                        description=line,
                        tags=["capabilities", "privesc"]
                    ))
    except:
        pass
    
    return findings
