import pytest
import sys
from pathlib import Path

# Add project root to Python path so imports work
sys.path.insert(0, str(Path(__file__).parent.parent))

def test_finding_class():
    """Verify the core Finding class works."""
    from core.models import Finding
    f = Finding(id="TEST-001", title="Test Finding", severity=3,
                description="This is a test", tags=["test", "demo"])
    assert f.id == "TEST-001"
    assert f.severity == 3
    assert f.tags == ["test", "demo"]
    # Test serialization
    d = f.to_dict()
    assert d["id"] == "TEST-001"

def test_scanner_registry():
    """Verify scanners can be registered and retrieved."""
    from scanners.registry import register, get_all_scanners

    # Register a dummy scanner
    @register("dummy_test")
    def dummy_scan():
        return []

    scanners = get_all_scanners()
    assert "dummy_test" in scanners
    assert callable(scanners["dummy_test"])
