"""
Real LinPEAS scanner - runs actual linpeas.sh
"""
import subprocess
import os
import re
import threading
import time
from scanners.registry import register
from core.models import Finding

@register("linpeas")
def scan():
    """Run actual LinPEAS and parse results"""
    findings = []
    
    # Path to linpeas.sh
    linpeas_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 
                                "peas_binaries", "linpeas.sh")
    
    if not os.path.exists(linpeas_path):
        # Don't add as finding, just log
        print("  ⚠️ LinPEAS binary not found - skipping")
        return findings
    
    try:
        print("  🔍 Running LinPEAS (this may take 60-90 seconds)...")
        
        # Run with longer timeout
        result = subprocess.run(
            [linpeas_path],
            capture_output=True,
            text=True,
            timeout=120,  # Increased timeout
            env={**os.environ, 'TERM': 'dumb'}
        )
        
        output = result.stdout
        
        # Parse interesting findings
        lines = output.split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue
            
            # Look for critical findings
            if any(x in line.lower() for x in ['vulnerable', 'cve-']):
                findings.append(Finding(
                    id=f"LINPEAS-{len(findings)}",
                    title=line[:100],
                    severity=5,
                    description=line,
                    tags=["linpeas", "vulnerability", "critical"]
                ))
            
            # Look for writable sensitive files
            elif 'writable' in line.lower() and any(x in line.lower() for x in ['passwd', 'shadow']):
                findings.append(Finding(
                    id=f"LINPEAS-{len(findings)}",
                    title=line[:100],
                    severity=5,
                    description=line,
                    tags=["linpeas", "writable", "critical"]
                ))
            
            # Look for SUID binaries
            elif 'suid' in line.lower():
                findings.append(Finding(
                    id=f"LINPEAS-{len(findings)}",
                    title=line[:100],
                    severity=4,
                    description=line,
                    tags=["linpeas", "suid", "privesc"]
                ))
        
        print(f"  ✓ LinPEAS found {len(findings)} issues")
        
    except subprocess.TimeoutExpired:
        # Don't add as finding - just log
        print("  ⚠️ LinPEAS timed out after 120s - system may be slow")
        # Try a quick scan instead
        try:
            result = subprocess.run(
                [linpeas_path, "-q"],  # Quick mode
                capture_output=True,
                text=True,
                timeout=30
            )
            # Parse quick results
            if "Vulnerable" in result.stdout:
                findings.append(Finding(
                    id="LINPEAS-QUICK",
                    title="Potential vulnerabilities detected",
                    severity=3,
                    description="LinPEAS quick scan found issues. Run full scan for details.",
                    tags=["linpeas", "info"]
                ))
        except:
            pass
            
    except Exception as e:
        # Log error but don't add to findings
        print(f"  ⚠️ LinPEAS error: {e}")
    
    return findings
