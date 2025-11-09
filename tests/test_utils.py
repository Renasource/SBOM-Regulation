"""Tests for utility functions."""
import pytest
from sbom_validator.utils import (
    detect_format,
    calculate_grade,
    get_nested_value,
    get_color_for_score
)


def test_detect_format_spdx():
    """Test SPDX format detection."""
    # Would need actual file for full test
    pass


def test_calculate_grade():
    """Test grade calculation."""
    assert calculate_grade(95) == 'A'
    assert calculate_grade(85) == 'B'
    assert calculate_grade(75) == 'C'
    assert calculate_grade(65) == 'D'
    assert calculate_grade(50) == 'F'


def test_get_nested_value():
    """Test nested value extraction."""
    data = {
        'a': {
            'b': {
                'c': 123
            }
        },
        'list': [1, 2, 3]
    }
    
    assert get_nested_value(data, 'a.b.c') == 123
    assert get_nested_value(data, 'a.b.d', 'default') == 'default'
    assert get_nested_value(data, 'list.0') == 1
    assert get_nested_value(data, 'list.5', None) is None


def test_get_color_for_score():
    """Test color selection for scores."""
    assert get_color_for_score(95) == 'GREEN'
    assert get_color_for_score(75) == 'YELLOW'
    assert get_color_for_score(50) == 'RED'
