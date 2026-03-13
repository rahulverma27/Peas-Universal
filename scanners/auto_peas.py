"""
Auto-detect OS and run appropriate PEAS scanner
"""
import platform
import os
from scanners.registry import register
from core.models import Finding

@register("auto_peas")
def scan():
    """Auto-detect OS and run appropriate scanner"""
    findings = []
    system = platform.system()
    
    findings.append(Finding(
        id="OS-DETECT",
        title=f"🖥️ Operating System: {system}",
        severity=1,
        description=f"Detected {system} - running appropriate PEAS scanner",
        tags=["os", "fingerprint", "info"]
    ))
    
    try:
        if system == 'Linux':
            from scanners.linpeas import scan as linpeas_scan
            findings.extend(linpeas_scan())
        elif system == 'Windows':
            from scanners.winpeas import scan as winpeas_scan
            findings.extend(winpeas_scan())
        else:
            findings.append(Finding(
                id="OS-UNSUPPORTED",
                title=f"⚠️ Unsupported OS: {system}",
                severity=2,
                description=f"PEAS-UNIVERSAL doesn't have a scanner for {system} yet",
                tags=["os", "error", "unsupported"]
            ))
    except Exception as e:
        findings.append(Finding(
            id="AUTO-ERROR",
            title="❌ Auto-detection error",
            severity=2,
            description=f"Error running auto-detection: {e}",
            tags=["error", "auto"]
        ))
    
    return findings
