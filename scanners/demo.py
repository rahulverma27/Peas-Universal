"""
Demo scanner - shows realistic privilege escalation findings
"""
from scanners.registry import register
from core.models import Finding

@register("demo")
def scan():
    """Return realistic demo findings"""
    return [
        Finding(
            id="DEMO-001",
            title="🔴 CRITICAL: Root SSH Key Found",
            severity=5,
            description="Root SSH private key found in /root/.ssh/id_rsa - immediate compromise",
            tags=["ssh", "credentials", "critical"]
        ),
        Finding(
            id="DEMO-002",
            title="🟠 HIGH: Sudo Vulnerability",
            severity=4,
            description="Sudo version 1.8.31 vulnerable to CVE-2021-3156 (Baron Samedit)",
            tags=["sudo", "privesc", "high"]
        ),
        Finding(
            id="DEMO-003",
            title="🟡 MEDIUM: Writable Cron Job",
            severity=3,
            description="/etc/cron.d/backup is world-writable - can execute code as root",
            tags=["cron", "persistence", "medium"]
        )
    ]
