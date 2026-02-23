"""
Full E2E Test Suite Runner
Run all tests with: python3 -m pytest playwright-tests/ -v
"""
import pytest
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))
