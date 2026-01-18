#!/usr/bin/env python3
import sys
import os
import argparse

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from runner.test_runner import TestRunner


def main():
    parser = argparse.ArgumentParser(
        description="AVI Load Balancer Test Automation Framework"
    )
    parser.add_argument(
        "--sequential", 
        action="store_true",
        help="Run tests sequentially instead of in parallel"
    )
    parser.add_argument(
        "--verbose",
        action="store_true", 
        help="Enable verbose output"
    )
    
    args = parser.parse_args()
    
    runner = TestRunner()
    runner.run(parallel=not args.sequential)
    
    passed = sum(1 for r in runner.results if r.status.value == "PASSED")
    total = len(runner.results)
    
    sys.exit(0 if passed == total else 1)


if __name__ == "__main__":
    main()
