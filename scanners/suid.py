"""
SUID binary scanner
"""
import subprocess
from scanners.registry import register
from core.models import Finding

@register("suid")
def scan():
    """Find all SUID binaries"""
    findings = []
    try:
        result = subprocess.run(
            ["find", "/", "-xdev", "-type", "f", "-perm", "-4000", "-ls", "2>/dev/null"],
            capture_output=True,
            text=True,
            timeout=30
        )
        for line in result.stdout.split('\n')[:10]:  # Limit output
            if line.strip():
                findings.append(Finding(
                    id="SUID-001",
                    title="SUID Binary Found",
                    severity=4,
                    description=line[:100],
                    tags=["privesc", "suid"]
                ))
    except Exception:
        pass
    return findings
