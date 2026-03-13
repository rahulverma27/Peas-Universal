"""
Attack graph engine
"""

def build_graph(findings):
    """Build attack graph from findings"""
    graph = {
        'nodes': [],
        'edges': []
    }
    
    # Group findings by tag
    tag_map = {}
    for finding in findings:
        for tag in finding.tags:
            if tag not in tag_map:
                tag_map[tag] = []
            tag_map[tag].append(finding)
    
    # Create nodes from tags
    for tag, findings_list in tag_map.items():
        graph['nodes'].append({
            'id': tag,
            'label': tag,
            'findings': [f.to_dict() for f in findings_list],
            'severity': max((f.severity for f in findings_list), default=1)
        })
    
    return graph
