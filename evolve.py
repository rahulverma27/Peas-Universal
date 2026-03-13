#!/usr/bin/env python3
"""
Evolutionary AI Improvement Agent
- Runs every 15 minutes
- Generates 20 candidate patches
- Tests each in Docker
- Keeps only the best that improves test score
"""
import os
import sys
import time
import json
import random
import subprocess
import tempfile
import shutil
from pathlib import Path

PROJECT_PATH = Path(__file__).parent.resolve()
DOCKER_IMAGE = "python:3.9-slim"
CANDIDATES_PER_CYCLE = 20
MAX_PATCH_LINES = 30

def git_commit(message):
    """Commit current state with message."""
    subprocess.run(["git", "add", "."], cwd=PROJECT_PATH, check=False)
    subprocess.run(["git", "commit", "-m", message], cwd=PROJECT_PATH, check=False)

def git_reset_hard():
    """Hard reset to last commit."""
    subprocess.run(["git", "reset", "--hard", "HEAD"], cwd=PROJECT_PATH, check=False)

def run_tests(project_path):
    """Run pytest and return score (number of passed tests)."""
    try:
        result = subprocess.run(
            ["pytest", "--json-report", "--quiet"],
            cwd=project_path,
            capture_output=True,
            text=True,
            timeout=30
        )
        # Parse JSON report
        report_path = Path(project_path) / ".report.json"
        if report_path.exists():
            with open(report_path) as f:
                report = json.load(f)
            report_path.unlink()  # clean up
            passed = report.get('summary', {}).get('passed', 0)
            total = report.get('summary', {}).get('total', 1)
            return passed / total * 100  # percentage
        return 0
    except Exception:
        return 0

def baseline_score():
    """Score of the current project."""
    return run_tests(PROJECT_PATH)

def generate_patches():
    """
    Yield (file_path, patch_diff) for each candidate.
    In a real system you would analyze code and generate mutations.
    For demonstration we generate one simple patch for scanners/suid.py.
    """
    # Example: add a deduplication set to suid.py
    file_rel = "scanners/suid.py"
    patch = """--- a/scanners/suid.py
+++ b/scanners/suid.py
@@ -10,6 +10,7 @@
 def scan():
     findings = []
     try:
+        seen = set()
         result = subprocess.run(
             ["find", "/", "-xdev", "-type", "f", "-perm", "-4000", "-ls", "2>/dev/null"],
             capture_output=True,
"""
    for i in range(CANDIDATES_PER_CYCLE):
        yield file_rel, patch

def test_patch_in_docker(file_rel, patch_diff):
    """Apply patch in Docker, run tests, return score or None."""
    with tempfile.TemporaryDirectory() as tmp:
        sandbox = Path(tmp) / "project"
        shutil.copytree(PROJECT_PATH, sandbox)

        # Apply patch
        patch_file = Path(tmp) / "patch.diff"
        patch_file.write_text(patch_diff)
        try:
            subprocess.run(
                ["patch", "-p1"],
                cwd=sandbox,
                stdin=patch_file.open(),
                check=True,
                capture_output=True
            )
        except subprocess.CalledProcessError:
            return None

        # Run tests in Docker
        cmd = [
            "docker", "run", "--rm",
            "--network", "none",
            "--read-only",
            "--tmpfs", "/tmp",
            "-v", f"{sandbox}:/workspace",
            "-w", "/workspace",
            DOCKER_IMAGE,
            "pytest", "--json-report", "--quiet"
        ]
        try:
            docker_result = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
            report_path = sandbox / ".report.json"
            if report_path.exists():
                with open(report_path) as f:
                    report = json.load(f)
                passed = report.get('summary', {}).get('passed', 0)
                total = report.get('summary', {}).get('total', 1)
                return (passed / total) * 100
        except Exception:
            return None
    return None

def improve():
    print(f"\n{'='*60}")
    print("Starting improvement cycle")
    print('='*60)

    # 1. Baseline
    base = baseline_score()
    print(f"Baseline score: {base:.2f}")

    # 2. Git checkpoint
    git_commit("checkpoint before AI cycle")

    # 3. Generate and test patches
    candidates = []
    for file_rel, patch_diff in generate_patches():
        score = test_patch_in_docker(file_rel, patch_diff)
        if score is not None and score > base:
            candidates.append((score, file_rel, patch_diff))

    if not candidates:
        print("No improvements found.")
        return

    # 4. Select best
    best = max(candidates, key=lambda x: x[0])
    print(f"Best patch score: {best[0]:.2f} (Δ+{best[0]-base:.2f})")

    # 5. Apply best patch safely
    try:
        # Apply patch to working tree
        patch_file = Path(tempfile.gettempdir()) / "best_patch.diff"
        patch_file.write_text(best[2])
        subprocess.run(["patch", "-p1"], cwd=PROJECT_PATH,
                       stdin=patch_file.open(), check=True)
        # Double-check with tests
        new_score = baseline_score()
        if new_score >= best[0] - 0.1:  # allow minor tolerance
            git_commit("AI improvement")
            print("✅ Patch applied and committed.")
        else:
            raise Exception("Post-apply test failed")
    except Exception as e:
        git_reset_hard()
        print(f"❌ Patch failed, rolled back. Error: {e}")

if __name__ == "__main__":
    # Ensure we start from a clean state
    git_commit("Initial commit before overnight run")
    while True:
        improve()
        time.sleep(15 * 60)  # 15 minutes
