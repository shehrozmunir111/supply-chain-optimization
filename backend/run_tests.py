#!/usr/bin/env python
"""
Test runner script - runs each test file individually to avoid event loop issues
"""
import subprocess
import sys
from pathlib import Path

def main():
    test_files = [
        "tests/test_health.py",
        "tests/test_auth.py",
        "tests/test_auth_required.py",
        "tests/test_products.py",
        "tests/test_warehouses.py",
        "tests/test_inventory.py",
        "tests/test_orders.py",
        "tests/test_dashboard.py",
        "tests/test_forecasting.py",
        "tests/test_optimization.py",
    ]
    
    total_passed = 0
    total_failed = 0
    
    print("=" * 50)
    print("Running All Tests Individually")
    print("=" * 50)
    
    for test_file in test_files:
        print(f"\n{'=' * 50}")
        print(f"Running: {test_file}")
        print("=" * 50)
        
        result = subprocess.run(
            ["python", "-m", "pytest", test_file, "-v", "--tb=short"],
            cwd=Path(__file__).parent
        )
        
        if result.returncode == 0:
            total_passed += 1
            print(f"[PASS] {test_file}")
        else:
            total_failed += 1
            print(f"[FAIL] {test_file}")
    
    print("\n" + "=" * 50)
    print("TEST SUMMARY")
    print("=" * 50)
    print(f"Total test files: {len(test_files)}")
    print(f"Passed: {total_passed}")
    print(f"Failed: {total_failed}")
    print("=" * 50)
    
    return 1 if total_failed > 0 else 0

if __name__ == "__main__":
    sys.exit(main())
