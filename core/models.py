"""
Core models for PEAS-UNIVERSAL
"""

class Finding:
    """Privilege escalation finding"""
    def __init__(self, id: str, title: str, severity: int, description: str, tags: list):
        self.id = id
        self.title = title
        self.severity = severity
        self.description = description
        self.tags = tags
        self.evidence = {}
        self.remediation = None
    
    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'severity': self.severity,
            'description': self.description,
            'tags': self.tags
        }
