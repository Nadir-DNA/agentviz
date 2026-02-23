"""
Playwright configuration for AgentViz E2E tests
"""
import pytest
from pathlib import Path

# Base URL for file protocol
BASE_URL = Path("/home/nadir/openclaw-projet2-Agentviz").as_uri()

@pytest.fixture(scope="session")
def base_url():
    return BASE_URL

@pytest.fixture
def page(browser):
    """Create a new page with viewport"""
    context = browser.new_context(
        viewport={'width': 1280, 'height': 720},
        record_video_dir='videos/' if pytest.config.getoption('--record-video') else None
    )
    page = context.new_page()
    yield page
    context.close()

# Skip marker for optional tests
optional = pytest.mark.skip(reason="Optional test")
