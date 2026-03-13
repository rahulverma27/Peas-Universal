"""
Parallel scanner execution
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
from scanners.registry import get_all_scanners

def run_scanners(quick=False, max_workers=None):
    """Run all scanners in parallel"""
    scanners = get_all_scanners(quick)
    findings = []
    
    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        future_to_scanner = {
            executor.submit(scanner): name 
            for name, scanner in scanners.items()
        }
        
        for future in as_completed(future_to_scanner):
            name = future_to_scanner[future]
            try:
                result = future.result(timeout=30)
                findings.extend(result)
                print(f"✓ Scanner {name} found {len(result)} findings")
            except Exception as e:
                print(f"✗ Scanner {name} failed: {e}")
    
    return findings
