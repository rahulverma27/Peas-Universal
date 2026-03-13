#!/usr/bin/env python3
"""
PEAS-UNIVERSAL - Privilege Escalation Analysis System
"""
import sys
import os
import webbrowser
sys.path.insert(0, os.path.dirname(__file__))

try:
    from core.parallel import run_scanners
    from engine.graph import build_graph
    from server.http import start_server
except ImportError as e:
    print(f"⚠ Import error: {e}")
    print("Some modules may not be fully implemented yet.")
    sys.exit(1)

def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true")
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    
    print("🔍 Running PEAS-UNIVERSAL scanners...")
    try:
        findings = run_scanners(quick=args.quick)
        print(f"✓ Found {len(findings)} potential issues")
        
        graph = build_graph(findings)
        print(f"✓ Built attack graph with {len(graph.get('nodes', []))} nodes")
        
        if not args.no_browser:  # Fixed: args.no_browser not args.no
            webbrowser.open(f"http://localhost:{args.port}")
        
        print(f"🌐 Starting web interface on port {args.port}")
        start_server(port=args.port, findings=findings, graph=graph)
    except Exception as e:
        print(f"❌ Error: {e}")
        print("This is a development build. Some features may not work yet.")
        print("Check the generated files in each directory.")

if __name__ == "__main__":
    main()
