"""
Easy demo scanner - simple findings
"""
from scanners.registry import register
from core.models import Finding

@register("easy_demo")
def scan():
    """Return simple findings"""
    return [
        Finding(
            id="EASY-001",
            title="Test Finding 1",
            severity=3,
            description="This is a test finding",
            tags=["test"]
        ),
        Finding(
            id="EASY-002",
            title="Test Finding 2",
            severity=4,
            description="Another test finding",
            tags=["test", "demo"]
        )
    ]
