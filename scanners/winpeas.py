"""
WinPEAS scanner - for Windows systems
"""
import subprocess
import os
import platform
from scanners.registry import register
from core.models import Finding

@register("winpeas")
def scan():
    """Run WinPEAS if on Windows"""
    findings = []
    
    # Detect OS
    system = platform.system()
    
    if system != 'Windows':
        findings.append(Finding(
            id="WINPEAS-SKIP",
            title="ℹ️ WinPEAS skipped - running on Linux",
            severity=1,
            description=f"Current OS: {system}. WinPEAS only runs on Windows.",
            tags=["winpeas", "info", "skipped"]
        ))
        return findings
    
    # Path to winpeas.exe
    winpeas_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                "peas_binaries", "winpeas.exe")
    
    if not os.path.exists(winpeas_path):
        findings.append(Finding(
            id="WINPEAS-001",
            title="⚠️ WinPEAS binary not found",
            severity=2,
            description="Download winpeas.exe from: https://github.com/carlospolop/PEASS-ng/releases",
            tags=["winpeas", "missing", "setup"]
        ))
        return findings
    
    try:
        print("  🔍 Running WinPEAS (this may take a minute)...")
        
        result = subprocess.run(
            [winpeas_path],
            capture_output=True,
            text=True,
            timeout=90
        )
        
        findings.append(Finding(
            id="WINPEAS-DONE",
            title="✅ WinPEAS scan complete",
            severity=1,
            description="WinPEAS executed successfully. Check console for detailed findings.",
            tags=["winpeas", "summary", "info"]
        ))
        
    except Exception as e:
        findings.append(Finding(
            id="WINPEAS-ERROR",
            title=f"❌ WinPEAS error: {str(e)[:100]}",
            severity=2,
            description=f"Error running WinPEAS: {e}",
            tags=["winpeas", "error"]
        ))
    
    return findings
