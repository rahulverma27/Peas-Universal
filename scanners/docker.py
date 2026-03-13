"""
Docker scanner
"""
import os
import subprocess
from scanners.registry import register
from core.models import Finding

@register("docker")
def scan():
    """Check docker permissions"""
    findings = []
    
    # Check docker group
    try:
        result = subprocess.run(["groups"], capture_output=True, text=True)
        if "docker" in result.stdout:
            findings.append(Finding(
                id="DOCKER-001",
                title="User in docker group",
                severity=5,
                description="User is in docker group - possible privilege escalation",
                tags=["docker", "privesc"]
            ))
    except:
        pass
    
    # Check docker socket
    if os.path.exists("/var/run/docker.sock"):
        findings.append(Finding(
            id="DOCKER-002",
            title="Docker socket accessible",
            severity=4,
            description="/var/run/docker.sock exists",
            tags=["docker"]
        ))
    
    return findings
