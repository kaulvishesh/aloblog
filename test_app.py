import pytest
from app import get_google_fonts

def test_get_google_fonts():
    """Test that get_google_fonts returns a list of strings with expected fonts."""
    fonts = get_google_fonts()

    # Assert return type
    assert isinstance(fonts, list)

    # Assert list is not empty
    assert len(fonts) > 0

    # Assert elements are strings
    assert all(isinstance(font, str) for font in fonts)

    # Assert specific expected fonts are present
    expected_fonts = ["Arial", "Helvetica", "Times New Roman", "Roboto", "Open Sans"]
    for font in expected_fonts:
        assert font in fonts
