"""
HTTP server with API - COMPLETE FIXED VERSION
All routes working with debug output
"""
import os
import json
import socketserver
import sys
from http.server import SimpleHTTPRequestHandler
from urllib.parse import urlparse

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

print("🔥 SERVER LOADED - http.py")
print(f"📂 Working directory: {os.getcwd()}")
print(f"📍 File location: {__file__}")

class PEASHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, findings=None, graph=None, **kwargs):
        self.findings = findings or []
        self.graph = graph or {'nodes': [], 'edges': []}
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        parsed = urlparse(self.path)
        print(f"\n📡 REQUEST: {self.path}")

        # ===== PROFESSIONAL ATTACK GRAPH =====
        if parsed.path == '/graph':
            print("   ✅ Route: /graph (Professional Attack Graph)")
            graph_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'ui', 'professional_graph.html'
            )
            if os.path.exists(graph_path):
                self.path = '/ui/professional_graph.html'
                return super().do_GET()

        
        # ===== TEST ENDPOINT =====
        if parsed.path == '/ping':
            print("   ✅ PONG - Server is alive")
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'pong')
            return
        
        # ===== API: FINDINGS =====
        if parsed.path == '/api/findings':
            print("   ✅ Route: /api/findings")
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps([f.to_dict() for f in self.findings]).encode())
            return
        
        # ===== API: GRAPH =====
        if parsed.path == '/api/graph':
            print("   ✅ Route: /api/graph")
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            self.wfile.write(json.dumps(self.graph).encode())
            return
        
        # ===== API: ATTACK PATHS =====
        if parsed.path == '/api/paths':
            print("   ✅ Route: /api/paths")
            try:
                # Import here to avoid circular imports
                from engine.attack_paths import AttackPathEngine
                print("      📦 Imported AttackPathEngine")
                
                engine = AttackPathEngine(self.findings)
                paths = engine.find_paths()
                print(f"      📊 Found {len(paths)} attack paths")
                
                # Convert findings to dict for JSON serialization
                for path in paths:
                    path['findings'] = [f.to_dict() for f in path['findings']]
                
                response = {
                    'paths': paths,
                    'total': len(paths)
                }
                
                self.send_response(200)
                self.send_header('Content-type', 'application/json')
                self.send_header('Access-Control-Allow-Origin', '*')
                self.end_headers()
                self.wfile.write(json.dumps(response, default=str).encode())
                print("      ✅ Response sent")
                return
                
            except Exception as e:
                print(f"      ❌ ERROR: {e}")
                self.send_response(500)
                self.send_header('Content-type', 'application/json')
                self.end_headers()
                self.wfile.write(json.dumps({'error': str(e)}).encode())
                return
        
        # ===== ATTACK PATHS VISUALIZATION =====
        if parsed.path == '/attack-paths':
            print("   ✅ Route: /attack-paths")
            # Try multiple possible locations
            possible_paths = [
                'ui/attack_paths.html',
                'ui/attack-paths.html',
                'attack_paths.html',
                'attack-paths.html'
            ]
            
            for rel_path in possible_paths:
                full_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), rel_path)
                if os.path.exists(full_path):
                    print(f"      📄 Found file: {rel_path}")
                    self.path = '/' + rel_path
                    return super().do_GET()
            
            print("      ❌ File not found in any location")
            self.send_response(404)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            # Use string, not bytes, to allow Unicode characters
            self.wfile.write('''
            <html>
            <head><title>404 - Not Found</title></head>
            <body style="background:#0a0c0f;color:#e6edf3;font-family:monospace;padding:50px;">
                <h1>🔍 Attack Paths File Not Found</h1>
                <p>The attack paths visualization file is missing.</p>
                <p>Please run: cp ui/attack_paths.html ./attack_paths.html</p>
                <p><a href="/" style="color:#2b7bff;">Return to Dashboard</a></p>
            </body>
            </html>
            '''.encode())
            return
        
        # ===== BLOODHOUND GRAPH =====
        if parsed.path == '/bloodhound-graph':
            print("   ✅ Route: /bloodhound-graph")
            bloodhound_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)),
                'ui', 'bloodhound_graph.html'
            )
            if os.path.exists(bloodhound_path):
                print("      📄 Found bloodhound graph")
                self.path = '/ui/bloodhound_graph.html'
                return super().do_GET()
        
        # ===== MAIN DASHBOARD =====
        if parsed.path == '/':
            print("   ✅ Route: / (main dashboard)")
            self.path = '/ui/index.html'
            return super().do_GET()
        
        # ===== STATIC FILES =====
        print(f"   ℹ️  Serving static file: {self.path}")
        return super().do_GET()
    
    def log_message(self, format, *args):
        # Suppress default logging
        pass

def start_server(port=8000, findings=None, graph=None):
    """Start HTTP server"""
    handler = lambda *args: PEASHandler(*args, findings=findings, graph=graph)
    
    try:
        # Change to project root
        project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        os.chdir(project_root)
        
        with socketserver.TCPServer(("", port), handler) as httpd:
            print(f"\n{'='*60}")
            print(f"🚀 PEAS-UNIVERSAL Server Running")
            print(f"{'='*60}")
            print(f"📍 Test:        http://localhost:{port}/ping")
            print(f"📊 Dashboard:   http://localhost:{port}")
            print(f"📡 API:         http://localhost:{port}/api/findings")
            print(f"🕸️  Paths API:   http://localhost:{port}/api/paths")
            print(f"🎯 Attack Paths: http://localhost:{port}/attack-paths")
            print(f"🩸 BloodHound:  http://localhost:{port}/bloodhound-graph")
            print(f"{'='*60}")
            print(f"Press Ctrl+C to stop")
            print(f"{'='*60}\n")
            
            httpd.serve_forever()
            
    except OSError as e:
        print(f"❌ Port {port} error: {e}")
        print(f"Trying port {port+1}...")
        start_server(port + 1, findings, graph)
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
