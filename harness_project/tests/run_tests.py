#!/usr/bin/env python3
"""Script to run all harness tests."""

import sys
import os

# Ensure project root is on path
project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, project_root)

import pytest

if __name__ == "__main__":
    test_dir = os.path.dirname(os.path.abspath(__file__))
    exit_code = pytest.main([test_dir, "-v", "--tb=short"])
    sys.exit(exit_code)
